from itertools import permutations

import pandas as pd
import pytest

from relief import (
    cluster_points,
    load_data,
    nearest_neighbour,
    plan,
    route_length,
    split_by_capacity,
    two_opt,
)


@pytest.fixture(scope="module")
def data():
    return load_data()


def test_every_point_is_served_once_within_capacity(data):
    distances, demand = data
    trips = plan(distances, demand)
    served = [stop for trip in trips for stop in trip.stops]

    assert sorted(served) == sorted(demand.index)
    assert all(trip.load <= 30 for trip in trips)
    assert sum(trip.load for trip in trips) == demand.sum()


def test_smaller_capacity_needs_more_trips(data):
    distances, demand = data
    trips = plan(distances, demand, capacity=10)

    assert len(trips) > 5
    assert all(trip.load <= 10 for trip in trips)


def test_two_opt_never_makes_a_route_longer(data):
    distances, _ = data
    for points in cluster_points(distances):
        start = nearest_neighbour("Depo_Dogu", points, distances)
        assert route_length(two_opt(start, distances), distances) <= route_length(start, distances)


def test_two_opt_finds_the_best_route_for_a_small_case(data):
    distances, _ = data
    points = cluster_points(distances)[0][:6]
    route = two_opt(nearest_neighbour("Depo_Dogu", points, distances), distances)
    best = min(
        route_length(["Depo_Dogu", *order, "Depo_Dogu"], distances) for order in permutations(points)
    )

    assert route_length(route, distances) == pytest.approx(best)


def test_demand_above_capacity_is_rejected():
    with pytest.raises(ValueError):
        split_by_capacity(["A"], pd.Series({"A": 31}), capacity=30)
