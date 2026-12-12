"""Calculate the pedal ratio and plot the axle torque requirements."""

import csv
from math import pi
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def main():
    csv_path = Path(__file__).resolve().parents[1] / "matlab/Pedal_ratio/data/data.csv"
    with csv_path.open(encoding="utf-8-sig", newline="") as data_file:
        data = {row["name"]: float(row["value"]) for row in csv.DictReader(data_file)}

    gravity = 9.81
    mass = data["m"]
    wheel_friction = data["mu_w"]
    wheel_radius = data["r_w"]
    max_deceleration = wheel_friction * gravity
    load_transfer = mass * max_deceleration * data["h"] / data["L"]
    # Match the MATLAB scalar calculation's rf/rr mapping.
    front_load = mass * gravity * data["rr"] + load_transfer
    rear_load = mass * gravity * data["rf"] - load_transfer

    front_friction_force = wheel_friction * front_load
    rear_friction_force = wheel_friction * rear_load
    front_wheel_torque = front_friction_force * wheel_radius / 2
    rear_wheel_torque = rear_friction_force * wheel_radius / 2

    print(f"N_f = {front_load:.1f} N (front wheels)")
    print(f"N_r = {rear_load:.1f} N (rear wheels)")
    print(f"f_f_max = {front_friction_force:.1f} N (front wheels)")
    print(f"f_r_max = {rear_friction_force:.1f} N (rear wheels)")
    print(f"M_fw = {front_wheel_torque:.1f} Nm (front wheel)")
    print(f"M_rw = {rear_wheel_torque:.1f} Nm (rear wheel)")

    disc_radius = data["r_disc_o"] / 2 - data["d_gap"]
    master_cylinder_forces = []
    print(f"\n{'Wheel':<8} {'AreaRatio':>10} {'CaliperForce':>14} {'LinePressure':>14}")
    for axle, label, wheel_torque in (
        ("f", "Front", front_wheel_torque),
        ("r", "Rear", rear_wheel_torque),
    ):
        disc_force = wheel_torque / disc_radius
        caliper_force = disc_force / (2 * data["mu_pad"])
        caliper_area = data[f"N_caliper_{axle}"] / 2 * pi * (data[f"D_caliper_{axle}"] / 2) ** 2
        line_pressure = caliper_force / caliper_area
        master_cylinder_area = pi * (data[f"D_mc_{axle}"] / 2) ** 2
        master_cylinder_forces.append(line_pressure * master_cylinder_area)
        area_ratio = caliper_area / master_cylinder_area
        print(f"{label:<8} {area_ratio:>10.5g} {caliper_force:>14.5g} {line_pressure:>14.5g}")

    pedal_ratio = sum(master_cylinder_forces) / data["F_driver"] * data["SF"]
    print(f"\nPedal Ratio PR = {pedal_ratio:.2f}")

    deceleration = np.linspace(0.01, max_deceleration, 200)
    load_transfer_curve = mass * deceleration * data["h"] / data["L"]
    # The MATLAB torque curves assume equal static axle loads.
    static_axle_load = mass * gravity / 2
    equivalent_friction = deceleration / gravity
    front_torque = (static_axle_load + load_transfer_curve) * equivalent_friction * wheel_radius
    rear_torque = (static_axle_load - load_transfer_curve) * equivalent_friction * wheel_radius

    _, ax = plt.subplots()
    ax.plot(deceleration, front_torque, label="Front axle torque (demand)")
    ax.plot(deceleration, rear_torque, label="Rear axle torque (demand)")
    ax.set(xlabel="Deceleration a [m/s²]", ylabel="Brake Torque [Nm]")
    ax.legend()
    ax.grid(True)

    total_torque = front_torque + rear_torque
    front_share = data["balance_bar"]
    _, ax = plt.subplots()
    ax.plot(front_torque, rear_torque, label="Ideal brake torque distribution")
    ax.plot(total_torque * front_share, total_torque * (1 - front_share), "--",
            label="Set brake torque distribution")
    ax.set(xlabel="Front axle torque [Nm]", ylabel="Rear axle torque [Nm]")
    ax.legend()
    ax.grid(True)
    plt.show()


if __name__ == "__main__":
    main()
