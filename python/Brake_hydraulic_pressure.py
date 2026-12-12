"""Fit and plot the low- and high-expansion brake hose curves."""

import matplotlib.pyplot as plt
import numpy as np


def main():
    pressures = [6.9, 10.3, 20]
    fit_pressures = np.linspace(0, 20, 201)
    evaluation_pressure = 5.67
    standards = (
        ("低膨脹係數標準", [1080, 1380, 2000]),
        ("高膨脹係數標準", [2170, 2590, 4000]),
    )

    with plt.rc_context({"font.family": "sans-serif", "font.sans-serif": [
        "Microsoft JhengHei", "PingFang TC", "Noto Sans CJK TC", "DejaVu Sans",
    ]}):
        for title, expansion in standards:
            coefficients = np.polyfit(pressures, expansion, 2)
            fitted_expansion = np.polyval(coefficients, fit_pressures)
            value = np.polyval(coefficients, evaluation_pressure)
            print(f"{title} ({evaluation_pressure:g} MPa) = {value:.4f} mm³/m")

            _, ax = plt.subplots()
            ax.plot(pressures, expansion)
            ax.plot(fit_pressures, fitted_expansion)
            ax.set(title=title, xlabel="油管內壓力 (MPa)", ylabel="膨脹係數 (mm³/m)")

        plt.show()


if __name__ == "__main__":
    main()
