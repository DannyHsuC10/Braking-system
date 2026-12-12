"""Simulate pedal and sensor motion and plot the resulting kinematics."""

import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def clockwise_trajectory(radius, initial_angle_deg, rotation):
    initial_angle = np.deg2rad(initial_angle_deg)
    x = radius * np.sin(initial_angle)
    y = radius * np.cos(initial_angle)
    cos_rotation = np.cos(rotation)
    sin_rotation = np.sin(rotation)
    return x * cos_rotation + y * sin_rotation, -x * sin_rotation + y * cos_rotation


def main():
    csv_path = Path(__file__).resolve().parents[1] / "matlab/pedal_box/data/data.csv"
    with csv_path.open(encoding="utf-8-sig", newline="") as data_file:
        data = {row["name"]: float(row["value"]) for row in csv.DictReader(data_file)}

    pedal_axis = (0.0, 0.0)
    sensor_axis = (data["px"], data["py"])
    # The MATLAB script overrides the CSV's pedal_push_theta_deg with 11.89.
    rotation = np.linspace(0, np.deg2rad(11.89), 101)
    rotation_deg = np.rad2deg(rotation)

    pedal_x, pedal_y = clockwise_trajectory(data["r_pedal"], data["pedal_i_angle_deg"], rotation)
    sensor_x, sensor_y = clockwise_trajectory(data["r_sensor"], data["sensor_i_angle_deg"], rotation)
    sensor_length = np.hypot(sensor_axis[0] - sensor_x, sensor_axis[1] - sensor_y)
    sensor_length_change = -np.diff(sensor_length)
    pedal_x_displacement = pedal_x - pedal_x[0]

    _, ax = plt.subplots()
    ax.plot(sensor_x, sensor_y, label="Sensor Trajectory")
    ax.plot(pedal_x, pedal_y, label="Pedal Trajectory")
    for name, x, y, axis in (
        ("Sensor", sensor_x, sensor_y, sensor_axis),
        ("Pedal", pedal_x, pedal_y, pedal_axis),
    ):
        ax.plot([x[0], axis[0]], [y[0], axis[1]], label=f"{name} Initial")
        ax.plot([x[-1], axis[0]], [y[-1], axis[1]], label=f"{name} Final")
    ax.set_title("Mechanism Movement Diagram")
    ax.set_aspect("equal")
    ax.grid(True)
    ax.legend()

    for x_label, x_title, x in (
        ("Pedal Angle [deg]", "Pedal Angle", rotation_deg),
        ("Pedal X Displacement [mm]", "Pedal X", pedal_x_displacement),
    ):
        _, ax = plt.subplots()
        ax.plot(x, sensor_length)
        ax.set(xlabel=x_label, ylabel="Sensor Length [mm]", title=f"{x_title} vs Sensor Length")
        ax.grid(True)

    for x_label, x_title, x in (
        ("Pedal Angle [deg]", "Pedal Angle", rotation_deg),
        ("Pedal X Displacement [mm]", "Pedal X", pedal_x_displacement),
    ):
        _, ax = plt.subplots()
        ax.plot(x[1:], sensor_length_change)
        ax.set(xlabel=x_label, ylabel="Sensor Length Change [mm]",
               title=f"{x_title} vs Sensor Length Change")
        ax.grid(True)

    plt.show()


if __name__ == "__main__":
    main()
