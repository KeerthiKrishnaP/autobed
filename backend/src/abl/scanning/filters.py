"""Post-processing filters for mesh data."""

import numpy as np
from scipy.ndimage import median_filter


def apply_median_filter(matrix: np.ndarray, size: int = 3) -> np.ndarray:
    """Apply a median filter to smooth out noisy readings."""
    return median_filter(matrix, size=size)


def remove_outliers(matrix: np.ndarray, sigma: float = 2.0) -> np.ndarray:
    """Replace values more than `sigma` std devs from the mean with NaN."""
    mean = np.nanmean(matrix)
    std = np.nanstd(matrix)
    result = matrix.copy()
    result[np.abs(result - mean) > sigma * std] = np.nan
    return result
