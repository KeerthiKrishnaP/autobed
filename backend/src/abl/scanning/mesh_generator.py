"""Generate probe point grids for bed scanning."""

import numpy as np

from abl.models.mesh import BedMesh
from abl.models.point import ProbePoint


def generate_grid(
    x_min: float,
    x_max: float,
    y_min: float,
    y_max: float,
    rows: int,
    cols: int,
) -> BedMesh:
    """Create an evenly-spaced grid of probe points."""
    xs = np.linspace(x_min, x_max, cols)
    ys = np.linspace(y_min, y_max, rows)

    points: list[ProbePoint] = []
    for y in ys:
        for x in xs:
            points.append(ProbePoint(x=float(x), y=float(y)))

    return BedMesh(rows=rows, cols=cols, points=points)
