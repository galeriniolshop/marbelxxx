"""Soft cloud layer for subtle background variation."""
import numpy as np

from .fbm import fbm


def cloud_layer(width, height, scale=3, octaves=5, persistence=0.55,
                lacunarity=2.1, seed=0):
    """Low-frequency cloud-like FBM field in [0,1]."""
    c = fbm(width, height, octaves=octaves, scale=scale,
            persistence=persistence, lacunarity=lacunarity, seed=seed)
    c = np.power(c, 1.3)
    return np.clip(c, 0.0, 1.0).astype(np.float32)
