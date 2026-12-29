"""Draw the Vela channel comparison from the saved score matrix."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm


def plot(matrix):
    colours = LinearSegmentedColormap.from_list("match", ["#bf7153", "#102438", "#64ffe3"])
    fig, ax = plt.subplots(figsize=(10, 4.9), facecolor="#102438")
    fig.subplots_adjust(left=.09, right=.91, top=.77, bottom=.20)
    image = ax.imshow(matrix, extent=(1324, 1488, 7.5, -0.5), aspect="auto",
                      interpolation="nearest", cmap=colours,
                      norm=TwoSlopeNorm(vmin=-.15, vcenter=0, vmax=.26))
    for i in range(8):
        ax.add_patch(plt.Rectangle((1344+16*i, i-.48), 16, .96, fill=False,
                                   lw=1.1, edgecolor="#e8f2ff"))
    ax.set_xticks(np.arange(1344,1473,16))
    ax.set_yticks(range(8))
    ax.tick_params(colors="#d4e6f6", length=0, pad=7)
    for spine in ax.spines.values():
        spine.set_color("#50677e")
    ax.set_ylabel("Classroom channel", color="white", labelpad=10)
    ax.set_xlabel("Archive frequency (MHz)", color="white", labelpad=10)
    fig.text(.05, .90, "Vela  /  Which channels share the same background?", color="white", fontsize=16)
    fig.text(.05, .82, "10 December 2026    •    White boxes mark the proposed 16 MHz groups",
             color="#d4e6f6", fontsize=11)
    bar = fig.colorbar(image, ax=ax, fraction=.035, pad=.02, ticks=[-.1, 0, .1, .2])
    bar.outline.set_visible(False)
    bar.ax.tick_params(colors="white", length=0, labelsize=9)
    fig.text(.05,.04,"Off-pulse correlation minus other dates    •    Data from Hobbs et al. (2026), CSIRO P595 / PULSE@Parkes",
             color="#b9ccdf", fontsize=9)
    fig.savefig(Path("results/december-map.png"), dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    plot(np.loadtxt("results/december-map.csv", delimiter=","))
