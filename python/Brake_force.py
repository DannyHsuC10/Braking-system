"""Calculate front, rear, and total braking force from the hydraulic system."""

import csv
from math import pi
from pathlib import Path


def calculate_forces(data):
    driver_force = data["F_driver"]
    master_cylinder_force = driver_force * data["PR"]
    front_share = data["balance_bar"]
    disc_radius = data["r_disc_o"] / 2 - data["d_gap"]
    wheel_radius = data["r_w"]

    axle_forces = []
    for axle, share in (("f", front_share), ("r", 1 - front_share)):
        master_cylinder_area = pi * (data[f"D_mc_{axle}"] / 2) ** 2
        line_pressure = master_cylinder_force * share / master_cylinder_area
        caliper_area = data[f"N_caliper_{axle}"] * pi * (data[f"D_caliper_{axle}"] / 2) ** 2
        pad_force = line_pressure * data["mu_pad"] * caliper_area
        axle_forces.append(pad_force * disc_radius * 2 / wheel_radius)

    return driver_force, master_cylinder_force, *axle_forces


def main():
    csv_path = Path(__file__).resolve().parents[1] / "matlab/Brake_force/data/data.csv"
    with csv_path.open(encoding="utf-8-sig", newline="") as data_file:
        data = {row["name"]: float(row["value"]) for row in csv.DictReader(data_file)}

    driver_force, master_cylinder_force, front_force, rear_force = calculate_forces(data)
    print(f"F_driver = {driver_force:.2f}")
    print(f"F_mc = {master_cylinder_force:.2f}")
    print(f"F_brake_f = {front_force:.2f}")
    print(f"F_brake_r = {rear_force:.2f}")
    print(f"F_brake = {rear_force + front_force:.2f}")


if __name__ == "__main__":
    main()
