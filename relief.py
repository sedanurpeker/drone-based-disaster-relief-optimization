"""Clustering and route planning for drone relief delivery."""

from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from sklearn.cluster import KMeans

DRONE_CAPACITY = 30
DATA_DIR = Path(__file__).parent / "data"


@dataclass
class Trip:
    depot: str
    stops: list[str]
    load: int
    distance: float

    @property
    def route(self) -> list[str]:
        return [self.depot, *self.stops, self.depot]


def load_data(data_dir: Path = DATA_DIR) -> tuple[pd.DataFrame, pd.Series]:
    """Return the distance matrix (km) and the total demand of each point."""
    distances = pd.read_excel(data_dir / "distances.xlsx", index_col=0)
    demand = pd.read_excel(data_dir / "demand.xlsx", index_col="Need Point").sum(axis=1)
    return distances, demand


def cluster_points(distances: pd.DataFrame, n_clusters: int = 5) -> list[list[str]]:
    """Group need points that have similar distances to the other points."""
    points = [name for name in distances.index if not name.startswith("Depo_")]
    model = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    labels = model.fit_predict(distances.loc[points, points].to_numpy())
    return [[p for p, label in zip(points, labels) if label == c] for c in range(n_clusters)]


def nearest_depot(points: list[str], distances: pd.DataFrame) -> str:
    """Return the depot with the lowest total distance to the points."""
    depots = [name for name in distances.columns if name.startswith("Depo_")]
    return distances.loc[points, depots].sum().idxmin()


def route_length(route: list[str], distances: pd.DataFrame) -> float:
    return float(sum(distances.at[a, b] for a, b in zip(route, route[1:])))


def nearest_neighbour(depot: str, points: list[str], distances: pd.DataFrame) -> list[str]:
    """Build a round trip by always flying to the closest unvisited point."""
    route, remaining = [depot], list(points)
    while remaining:
        closest = min(remaining, key=lambda p: distances.at[route[-1], p])
        remaining.remove(closest)
        route.append(closest)
    return [*route, depot]


def two_opt(route: list[str], distances: pd.DataFrame) -> list[str]:
    """Reverse parts of the route for as long as this makes it shorter."""
    improved = True
    while improved:
        improved = False
        for i in range(1, len(route) - 2):
            for j in range(i + 1, len(route) - 1):
                candidate = route[:i] + route[i : j + 1][::-1] + route[j + 1 :]
                if route_length(candidate, distances) < route_length(route, distances) - 1e-9:
                    route, improved = candidate, True
    return route


def split_by_capacity(stops: list[str], demand: pd.Series, capacity: int) -> list[list[str]]:
    """Start a new trip whenever the next stop would exceed the drone capacity."""
    trips: list[list[str]] = [[]]
    load = 0
    for stop in stops:
        need = int(demand[stop])
        if need > capacity:
            raise ValueError(f"{stop} needs {need} units, more than one drone can carry")
        if load + need > capacity:
            trips.append([])
            load = 0
        trips[-1].append(stop)
        load += need
    return trips


def plan(
    distances: pd.DataFrame,
    demand: pd.Series,
    n_clusters: int = 5,
    capacity: int = DRONE_CAPACITY,
) -> list[Trip]:
    trips = []
    for points in cluster_points(distances, n_clusters):
        depot = nearest_depot(points, distances)
        route = two_opt(nearest_neighbour(depot, points, distances), distances)
        for stops in split_by_capacity(route[1:-1], demand, capacity):
            trip_route = two_opt([depot, *stops, depot], distances)
            trips.append(
                Trip(
                    depot=depot,
                    stops=trip_route[1:-1],
                    load=int(demand[stops].sum()),
                    distance=route_length(trip_route, distances),
                )
            )
    return trips
