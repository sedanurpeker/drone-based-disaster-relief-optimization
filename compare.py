"""Save a map that compares the first version of the routes with the current plan."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from main import coordinates
from relief import cluster_points, load_data, plan, route_length

COLORS = ["#1f77b4", "#d1495b", "#2a9d8f", "#8e6bbf", "#e09f3e"]


def first_version(distances: pd.DataFrame) -> list[list[str]]:
    """Visit the points of each group in order of their distance from the depot."""
    depots = [name for name in distances.index if name.startswith("Depo_")]
    routes = []
    for points in cluster_points(distances):
        # The depot that is closest to most points of the group.
        depot = distances.loc[points, depots].idxmin(axis=1).mode()[0]
        stops = sorted(points, key=lambda point: distances.loc[depot, point])
        routes.append([depot, *stops, depot])
    return routes


def main() -> None:
    distances, demand = load_data()
    xy = coordinates(distances)
    depots = xy[xy.index.str.startswith("Depo_")]
    versions = {
        "First version": first_version(distances),
        "Current version": [trip.route for trip in plan(distances, demand)],
    }

    fig, axes = plt.subplots(1, 2, figsize=(11, 6.2), sharex=True, sharey=True, layout="constrained")
    for ax, (name, routes) in zip(axes, versions.items()):
        for i, route in enumerate(routes):
            line = xy.loc[route]
            ax.plot(line[0], line[1], "-o", ms=4.5, lw=1.5, color=COLORS[i % len(COLORS)])
        ax.scatter(depots[0], depots[1], marker="s", s=90, color="black", zorder=5, label="Depot")
        total = sum(route_length(route, distances) for route in routes)
        ax.set(title=f"{name}: {total:.1f} km", xlabel="km", aspect="equal")
        print(f"{name}: {total:.1f} km")
    axes[0].set_ylabel("km")
    axes[0].legend(loc="upper left", frameon=False)
    fig.savefig("docs/comparison.png", dpi=130)


if __name__ == "__main__":
    main()
