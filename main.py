"""Print the delivery plan and save a map of the routes."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from relief import DRONE_CAPACITY, Trip, load_data, plan


def coordinates(distances: pd.DataFrame) -> pd.DataFrame:
    """Recover 2D positions from the distance matrix (classical MDS)."""
    squared = distances.to_numpy(dtype=float) ** 2
    n = len(squared)
    centering = np.eye(n) - 1 / n
    values, vectors = np.linalg.eigh(-0.5 * centering @ squared @ centering)
    return pd.DataFrame(vectors[:, -2:] * np.sqrt(values[-2:]), index=distances.index)


def draw_map(trips: list[Trip], distances: pd.DataFrame, path: Path) -> None:
    xy = coordinates(distances)
    colors = ["#1f77b4", "#d1495b", "#2a9d8f", "#8e6bbf", "#e09f3e"]
    fig, ax = plt.subplots(figsize=(9, 6))
    for i, trip in enumerate(trips):
        line = xy.loc[trip.route]
        ax.plot(line[0], line[1], "-o", ms=5, lw=1.6, color=colors[i % len(colors)],
                label=f"Trip {i + 1}: {trip.distance:.0f} km, {trip.load} units")
    depots = xy[xy.index.str.startswith("Depo_")]
    ax.scatter(depots[0], depots[1], marker="s", s=110, color="black", zorder=5, label="Depot")
    ax.set(title="Planned drone trips", xlabel="km", ylabel="km", aspect="equal")
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1), frameon=False)
    fig.savefig(path, dpi=130, bbox_inches="tight")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clusters", type=int, default=5)
    parser.add_argument("--capacity", type=int, default=DRONE_CAPACITY)
    parser.add_argument("--map", type=Path, default=Path("docs/routes.png"))
    args = parser.parse_args()

    distances, demand = load_data()
    trips = plan(distances, demand, args.clusters, args.capacity)
    for i, trip in enumerate(trips, start=1):
        print(f"Trip {i}: {trip.load}/{args.capacity} units, {trip.distance:.1f} km")
        print("  " + " -> ".join(name.replace("Ihtiyac_Noktasi_", "") for name in trip.route))
    print(f"Total: {len(trips)} trips, {sum(t.distance for t in trips):.1f} km")

    args.map.parent.mkdir(parents=True, exist_ok=True)
    draw_map(trips, distances, args.map)


if __name__ == "__main__":
    main()
