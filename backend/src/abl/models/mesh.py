from dataclasses import dataclass, field

import numpy as np

from abl.models.point import ProbePoint


@dataclass
class BedMesh:
    """Grid of measured probe points representing the bed surface."""

    rows: int
    cols: int
    points: list[ProbePoint] = field(default_factory=list)

    def as_matrix(self) -> np.ndarray:
        """Return Z values as a (rows, cols) numpy array. Unmeasured points are NaN."""
        matrix = np.full((self.rows, self.cols), np.nan)
        for i, pt in enumerate(self.points):
            r = i // self.cols
            c = i % self.cols
            if pt.z is not None:
                matrix[r, c] = pt.z
        return matrix

    def is_complete(self) -> bool:
        return all(pt.z is not None for pt in self.points)
