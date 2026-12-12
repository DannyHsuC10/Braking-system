"""Plot the ideal front/rear braking curve and its origin-constrained fit."""

import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def main():
    csv_path = Path(__file__).resolve().parents[1] / "matlab/brake_ratio/data/data.csv"
    with csv_path.open(encoding="utf-8-sig", newline="") as data_file:
        data = {row["name"]: float(row["value"]) for row in csv.DictReader(data_file)}

    gravity = 9.81
    mass = data["m"]
    front_static_load = data["rf"] * mass * gravity
    rear_static_load = data["rr"] * mass * gravity
    static_load = front_static_load + rear_static_load

    deceleration_g = np.linspace(0.1, data["mu"], 10)
    deceleration = deceleration_g * gravity
    total_force = mass * deceleration
    load_transfer = mass * deceleration * data["h"] / data["L"]
    front_force = (front_static_load + load_transfer) / static_load * total_force
    rear_force = (rear_static_load - load_transfer) / static_load * total_force

    slope = np.dot(front_force, rear_force) / np.dot(front_force, front_force)
    fit_front_force = np.linspace(0, front_force.max(), 100)
    front_bias = 1 / (1 + slope)
    rear_bias = slope / (1 + slope)
    print(f"等效前後比例 Fbf:Fbr = {front_bias:.1f} : {rear_bias:.1f}")

    with plt.rc_context({"font.family": "sans-serif", "font.sans-serif": [
        "Microsoft JhengHei", "PingFang TC", "Noto Sans CJK TC", "DejaVu Sans",
    ]}):
        _, ax = plt.subplots()
        ax.plot(front_force, rear_force, "b-", linewidth=2, label="理想煞車曲線")
        ax.plot(fit_front_force, slope * fit_front_force, "r--", linewidth=2,
                label="線性回歸 (等效 balance bar)")
        for front, rear, g_value in zip(front_force, rear_force, deceleration_g):
            ax.text(front, rear, f"{g_value:.1f}g")

        ax.set(
            xlabel=r"前軸煞車力 $F_{bf}$ (N)",
            ylabel=r"後軸煞車力 $F_{br}$ (N)",
            title="理想煞車曲線 + 煞車力分配 (Brake Force Diagram)",
        )
        ax.grid(True)
        ax.legend()
        plt.show()


if __name__ == "__main__":
    main()
