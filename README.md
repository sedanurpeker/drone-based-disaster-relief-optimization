# Drone Disaster Relief Optimization

[![CI](https://github.com/sedanurpeker/drone-based-disaster-relief-optimization/actions/workflows/ci.yml/badge.svg)](https://github.com/sedanurpeker/drone-based-disaster-relief-optimization/actions/workflows/ci.yml)

Plans drone trips that deliver medical and food supplies from 3 depots to 40 need points after an earthquake.

![Map of the five planned drone trips](docs/routes.png)

## Results

| | Total distance |
|---|---|
| First version | 967.6 km |
| Nearest neighbour | 732.8 km |
| Nearest neighbour + 2-opt | **710.2 km** |

The final plan is 26.6% shorter than the first version. It uses 5 trips to deliver 115 units, and no trip exceeds the 30-unit capacity.

The first version visited points in order of their distance from the depot. This ignored how far the points were from each other and made the drones fly back and forth.

![First version and current version of the routes](docs/comparison.png)

## How it works

1. **Clustering:** K-Means groups need points with similar distances to the other points.
2. **Depot selection:** each group is served by the depot with the lowest total distance.
3. **Route:** nearest neighbour builds a first route.
4. **Improvement:** 2-opt reverses parts of the route while this makes it shorter.
5. **Capacity:** a route is split into more trips when the load exceeds the drone capacity.

## Run locally

Requires Python 3.10 or later. The commands are for Windows Command Prompt.

```bash
git clone https://github.com/sedanurpeker/drone-based-disaster-relief-optimization.git
cd drone-based-disaster-relief-optimization
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

The number of clusters and the drone capacity can be changed:

```bash
python main.py --clusters 6 --capacity 20
```

Recreate the comparison image:

```bash
python compare.py
```

## Tests

```bash
pip install pytest
python -m pytest
```

## Limitations

- The distances and demands are sample data from a course project.
- 2-opt finds good routes but does not guarantee the shortest one.
- Battery range, weather and delivery priority are not modelled.

## Authors

Course project by Esmanur Yıldız and Sedanur Peker for Introduction to Machine Learning. Sedanur Peker later restructured the code and added the route improvement, map and tests.
