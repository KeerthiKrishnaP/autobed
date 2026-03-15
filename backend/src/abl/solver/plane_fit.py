"""Least-squares plane fitting for the bed mesh."""

import numpy as np

from abl.models.mesh import BedMesh


def fit_plane(mesh: BedMesh) -> tuple[float, float, float]:
    """
    Fit z = a*x + b*y + c to the measured points.
    Returns (a, b, c) coefficients.
    """
    xs, ys, zs = [], [], []
    for pt in mesh.points:
        if pt.z is not None:
            xs.append(pt.x)
            ys.append(pt.y)
            zs.append(pt.z)

    if len(xs) < 3:
        raise ValueError("Need at least 3 measured points to fit a plane")

    # Build matrix A = [[x, y, 1], ...] and solve A @ [a, b, c]^T = z
    A = np.column_stack([xs, ys, np.ones(len(xs))])
    z = np.array(zs)
    result, _, _, _ = np.linalg.lstsq(A, z, rcond=None)
    return float(result[0]), float(result[1]), float(result[2])


def plane_deviation(mesh: BedMesh) -> float:
    """Max absolute deviation from the best-fit plane."""
    a, b, c = fit_plane(mesh)
    max_dev = 0.0
    for pt in mesh.points:
        if pt.z is not None:
            expected = a * pt.x + b * pt.y + c
            dev = abs(pt.z - expected)
            max_dev = max(max_dev, dev)
    return max_dev


def mesh_range(mesh: BedMesh) -> float:
    """Simple max - min of all Z values."""
    zs = [pt.z for pt in mesh.points if pt.z is not None]
    if not zs:
        return 0.0
    return max(zs) - min(zs)
