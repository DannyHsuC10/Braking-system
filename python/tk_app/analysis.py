import csv
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from Brake_force import calculate_forces


def defaults(module):
    if module == "Brake_hydraulic_pressure":
        return dict(pressure=5.67, p1=6.9, p2=10.3, p3=20, low1=1080, low2=1380,
                    low3=2000, high1=2170, high2=2590, high3=4000)
    path = ROOT.parent / "matlab" / module / "data/data.csv"
    with path.open(encoding="utf-8-sig", newline="") as stream:
        values = {r["name"]: float(r["value"]) for r in csv.DictReader(stream)}
    if module == "pedal_box":
        values["pedal_push_theta_deg"] = 11.89
    if module == "Brake_force":
        values.pop("mu_w", None)
    return values


def grid(start, end, count):
    return [start + (end - start) * i / (count - 1) for i in range(count)]


def bias(d):
    levels = grid(0.1, d["mu"], 10)
    front, rear = [], []
    for level in levels:
        transfer = level * d["h"] / d["L"]
        force = d["m"] * 9.81 * level / (d["rf"] + d["rr"])
        front.append((d["rf"] + transfer) * force)
        rear.append((d["rr"] - transfer) * force)
    slope = sum(x*y for x, y in zip(front, rear)) / sum(x*x for x in front)
    fit = grid(0, max(front), 100)
    return [("理想煞車曲線", "前軸煞車力 (N)", "後軸煞車力 (N)", [
        ("理想分配", front, rear), ("線性回歸", fit, [x*slope for x in fit])])], [
        f"前軸比例  {1/(1+slope):.2%}", f"後軸比例  {slope/(1+slope):.2%}"]


def pedal(d):
    mass, friction, radius = d["m"], d["mu_w"], d["r_w"]
    height_ratio = d["h"] / d["L"]
    weight = mass * 9.81
    transfer = weight * friction * height_ratio
    disc_radius = d["r_disc_o"] / 2 - d["d_gap"]
    master_force = 0
    results = []
    # Retain the original scalar rf/rr mapping and 50/50 torque curves.
    for axle, label, load in (("f", "前", weight*d["rr"] + transfer),
                              ("r", "後", weight*d["rf"] - transfer)):
        force = load * friction
        torque = force * radius / 2
        pad = torque / disc_radius / (2*d["mu_pad"])
        area = d[f"N_caliper_{axle}"] / 2 * math.pi * (d[f"D_caliper_{axle}"]/2)**2
        master = math.pi * (d[f"D_mc_{axle}"]/2)**2
        pressure = pad / area
        master_force += pressure * master
        results.extend([f"{label}軸正向力  {load:.1f} N", f"{label}軸摩擦力  {force:.1f} N",
                        f"{label}輪扭矩  {torque:.1f} Nm", f"{label}管路壓力  {pressure/1e6:.3f} MPa",
                        f"{label}面積比  {area/master:.4f}", f"{label}卡鉗力  {pad:.1f} N"])
    ratio = master_force / d["F_driver"] * d["SF"]
    results.insert(0, f"踏板比 PR  {ratio:.2f}")
    acceleration = grid(0.01, friction*9.81, 200)
    front, rear = [], []
    for a in acceleration:
        delta = mass * a * height_ratio
        front.append((weight/2 + delta) * a / 9.81 * radius)
        rear.append((weight/2 - delta) * a / 9.81 * radius)
    total = [x+y for x, y in zip(front, rear)]
    share = d["balance_bar"]
    return [
        ("煞車扭矩需求", "減速度 (m/s²)", "軸扭矩 (Nm)", [("前軸", acceleration, front), ("後軸", acceleration, rear)]),
        ("前後軸扭矩分配", "前軸扭矩 (Nm)", "後軸扭矩 (Nm)", [
            ("理想分配", front, rear), ("設定分配", [v*share for v in total], [v*(1-share) for v in total])]),
    ], results


def motion_samples(d):
    angles = grid(0, d["pedal_push_theta_deg"], 101)

    def trajectory(radius, initial):
        radians = [math.radians(initial+a) for a in angles]
        return [radius*math.sin(a) for a in radians], [radius*math.cos(a) for a in radians]

    px, py = trajectory(d["r_pedal"], d["pedal_i_angle_deg"])
    sx, sy = trajectory(d["r_sensor"], d["sensor_i_angle_deg"])
    lengths = [math.hypot(d["px"]-x, d["py"]-y) for x, y in zip(sx, sy)]
    return angles, px, py, sx, sy, lengths


def motion(d):
    angles, px, py, sx, sy, lengths = motion_samples(d)
    changes = [a-b for a, b in zip(lengths, lengths[1:])]
    displacement = [x-px[0] for x in px]
    series = [("感測器軌跡", sx, sy), ("踏板軌跡", px, py)]
    for label, x, y, ax, ay in (("感測器", sx, sy, d["px"], d["py"]), ("踏板", px, py, 0, 0)):
        series.append((label+"起點", [x[0], ax], [y[0], ay]))
        series.append((label+"終點", [x[-1], ax], [y[-1], ay]))
    charts = [("機構運動軌跡", "X (mm)", "Y (mm)", series)]
    for name, values, start in (("感測器長度", lengths, 0), ("每步長度變化", changes, 1)):
        for title, unit, x in (("踏板角度", "°", angles), ("踏板水平位移", "mm", displacement)):
            charts.append((f"{title}與{name}", f"{title} ({unit})", name+" (mm)", [(name, x[start:], values)]))
    return charts, [f"水平位移  {displacement[-1]:.2f} mm", f"初始長度  {lengths[0]:.2f} mm",
                    f"最終長度  {lengths[-1]:.2f} mm"]


def force(d):
    driver, master, front, rear = calculate_forces(d)
    inputs = grid(0, driver, 101)
    series = [(label, inputs, grid(0, value, 101))
              for label, value in (("前軸", front), ("後軸", rear), ("合計", front+rear))]
    return [("踏力與煞車力", "車手踏力 (N)", "煞車力 (N)", series)], [
        f"{label}  {value:.2f} N" for label, value in (
            ("總煞車力", front+rear), ("前軸", front), ("後軸", rear), ("主缸力", master), ("車手踏力", driver))]


def hydraulic(d):
    pressures = [d[f"p{i}"] for i in (1, 2, 3)]
    if not pressures[0] < pressures[1] < pressures[2]:
        raise ValueError("三個標準壓力須由小到大排列")
    charts, results = [], []
    samples = grid(0, max(20, pressures[-1], d["pressure"]), 201)
    for key, label in (("low", "低膨脹"), ("high", "高膨脹")):
        values = [d[f"{key}{i}"] for i in (1, 2, 3)]

        def evaluate(x):
            # Lagrange interpolation through the three reference pressures.
            return sum(values[i] * math.prod((x-p)/(pressures[i]-p)
                       for j, p in enumerate(pressures) if j != i) for i in range(3))

        value = evaluate(d["pressure"])
        results.append(f"{label}係數  {value:.4f} mm³/m")
        charts.append((label+"係數標準", "油管內壓力 (MPa)", "膨脹係數 (mm³/m)", [
            ("標準資料", pressures, values), ("二次擬合", samples, [evaluate(x) for x in samples]),
            ("查詢點", [d["pressure"]], [value])]))
    return charts, results
