"""Marble vein generation: turbulent ridges and multi-layer veining."""
import numpy as np

from .fbm import fbm, turbulence
from .warp import domain_warp


def vein_field(width, height, scale=6, octaves=6, warp_strength=2.0,
               vein_count=3, vein_sharpness=4.0, seed=0):
    """Generate a vein intensity field in [0,1].

    Combines multiple warped turbulence octaves with a ridge function so
    the result looks like branching marble veins rather than soft clouds.
    """
    field = np.zeros((height, width), dtype=np.float32)
    for i in range(vein_count):
        wx, wy = domain_warp(width, height, strength=warp_strength,
                             scale=scale + i, octaves=5,
                             seed=seed + i * 17)
        t = turbulence(width, height, octaves=octaves, scale=scale + i,
                       persistence=0.55, lacunarity=2.1, seed=seed + i * 53)
        ridge = 1.0 - np.abs(t * 2.0 - 1.0)
        ridge = np.power(np.clip(ridge, 0.0, 1.0), vein_sharpness)
        field += ridge
    field /= max(vein_count, 1)
    return np.clip(field, 0.0, 1.0).astype(np.float32)


def thin_veins(width, height, scale=10, octaves=5, threshold=0.85, seed=0):
    """Sharp thin vein lines via thresholded turbulence."""
    t = turbulence(width, height, octaves=octaves, scale=scale,
                   persistence=0.5, lacunarity=2.0, seed=seed)
    sharp = np.power(t, 3.0)
    mask = (sharp > threshold).astype(np.float32)
    mask = _blur_mask(mask, passes=1)
    return mask.astype(np.float32)


def _blur_mask(mask, passes=1):
    """Cheap separable box blur for softening vein masks."""
    k = np.array([1.0, 2.0, 1.0], dtype=np.float32) / 4.0
    out = mask
    for _ in range(passes):
        out = _conv_separable(out, k)
    return out


def _conv_separable(arr, kernel):
    """Apply a 1D kernel along both axes using np.convolve per row/col."""
    h, w = arr.shape
    rows = np.array([np.convolve(arr[r, :], kernel, mode="same")
                     for r in range(h)])
    cols = np.array([np.convolve(rows[:, c], kernel, mode="same")
                     for c in range(w)]).T
    return cols.astype(np.float32)
