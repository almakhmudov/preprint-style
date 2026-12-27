"""Example figures of preprint-style v0.1.0, drawn with figure-style v0.3.0 and synthetic data.

column.pdf/png: one column, 84.7 mm wide (ACS single column; the text column is 85 mm).
fullwidth.pdf/png: the full text block, 177.8 mm wide (ACS double column).

Usage: pixi run -e figures figures
"""

from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

import figure_style as fs

mpl.use("Agg")

JOURNAL = "jctc"  # ACS widths: 84.7 mm and 177.8 mm
SEED = 20261227
HERE = Path(__file__).parent


def column() -> plt.Figure:
    """Three damped oscillations and noisy samples of the first one."""
    rng = np.random.default_rng(SEED)
    fig, ax = plt.subplots(figsize=fs.figsize(JOURNAL, "single", aspect=0.68), layout="constrained")
    time = np.linspace(0, 10, 300)
    for k, tau in enumerate((2.0, 3.5, 6.0)):
        ax.plot(time, np.exp(-time / tau) * np.cos(1.6 * time), label=f"$\\tau$ = {tau:g} s", zorder=3 - k)
    sample = np.linspace(0.25, 9.75, 20)
    noisy = np.exp(-sample / 2.0) * np.cos(1.6 * sample) + rng.normal(0, 0.04, sample.size)
    ax.plot(sample, noisy, "o", color="black", markerfacecolor="white", label="Samples", zorder=4)
    ax.set_xlabel(fs.label("Time", "s", JOURNAL))
    ax.set_ylabel(fs.label("Displacement", "mm", JOURNAL))
    ax.set_xlim(0, 10)
    ax.set_ylim(-1.0, 1.45)
    ax.legend(ncols=2, loc="upper right")
    return fig


def fullwidth() -> plt.Figure:
    """Three panels: a histogram with a fitted curve, a scatter with a line, and a field map."""
    rng = np.random.default_rng(SEED)
    fig, axes = plt.subplots(1, 3, figsize=fs.figsize(JOURNAL, "double", height_mm=52), layout="constrained")

    values = rng.normal(1.0, 0.25, 4000)
    axes[0].hist(values, bins=40, density=True, histtype="stepfilled", color="#56B4E9", edgecolor="#0072B2")
    grid = np.linspace(0, 2, 200)
    axes[0].plot(grid, np.exp(-((grid - 1.0) ** 2) / (2 * 0.25**2)) / (0.25 * np.sqrt(2 * np.pi)), color="black")
    axes[0].set_xlabel(fs.label("Length", "mm", JOURNAL))
    axes[0].set_ylabel(fs.label("Density", "mm$^{-1}$", JOURNAL))

    x = rng.uniform(0, 10, 60)
    y = 0.8 * x + 1.0 + rng.normal(0, 0.6, x.size)
    axes[1].plot(x, y, "o", label="Measured")
    slope, intercept = np.polyfit(x, y, 1)
    axes[1].plot([0, 10], [intercept, intercept + 10 * slope], color="black", label="Fit")
    axes[1].set_xlabel(fs.label("Load", "N", JOURNAL))
    axes[1].set_ylabel(fs.label("Extension", "mm", JOURNAL))
    axes[1].legend(loc="upper left")

    g = np.linspace(-3, 3, 61)
    xx, yy = np.meshgrid(g, g)
    field = xx * np.exp(-(xx**2 + yy**2) / 2)
    limit = float(np.abs(field).max())
    mesh = axes[2].pcolormesh(g, g, field, cmap="figure_style.diverging", vmin=-limit, vmax=limit, rasterized=True)
    bar = fig.colorbar(mesh, ax=axes[2])
    bar.set_label(fs.label("Potential", "V", JOURNAL))
    axes[2].set_xlabel(fs.label("$x$", "cm", JOURNAL))
    axes[2].set_ylabel(fs.label("$y$", "cm", JOURNAL))
    axes[2].set_aspect("equal")

    fs.panel_labels(axes, JOURNAL)
    return fig


def main() -> None:
    fs.use(JOURNAL)
    for name, draw in (("column", column), ("fullwidth", fullwidth)):
        fig = draw()
        problems = fs.check(fig, JOURNAL)
        if problems:
            raise SystemExit(f"{name}: {problems}")
        fs.save(fig, HERE / name, JOURNAL, formats=("pdf", "png"), dpi=600)
        plt.close(fig)


if __name__ == "__main__":
    main()
