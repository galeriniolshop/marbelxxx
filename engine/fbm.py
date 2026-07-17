"""Fractal Brownian Motion: stacked octaves of value noise."""
import numpy as np

from .noise import value_noise, gradient_noise


def fbm(width, height, octaves=6, scale=8, persistence=0.5, lacunarity=2.0,
        seed=0, kind="value"):
    """Fractal Brownian Motion sum of noise octaves.

    Returns a float32 array in [0, 1] with shape (height, width).
    """
    out = np.zeros((height, width), dtype=np.float32)
    amplitude = 1.0
    freq = float(scale)
    norm = 0.0
    noise_fn = gradient_noise if kind == "gradient" else value_noise

    for o in range(octaves):
        n = noise_fn(width, height, scale=max(2, int(round(freq))),
                     seed=seed + o * 101)
        out += amplitude * n
        norm += amplitude
        amplitude *= persistence
        freq *= lacunarity

    out /= max(norm, 1e-8)
    return np.clip(out, 0.0, 1.0).astype(np.float32)


def turbulence(width, height, octaves=6, scale=8, persistence=0.5,
                lacunarity=2.0, seed=0):
    """Absolute-value turbulence (used for veining)."""
    out = np.zeros((height, width), dtype=np.float32)
    amplitude = 1.0
    freq = float(scale)
    norm = 0.0

    for o in range(octaves):
        n = value_noise(width, height, scale=max(2, int(round(freq))),
                        seed=seed + o * 131)
        out += amplitude * np.abs(n - 0.5) * 2.0
        norm += amplitude
        amplitude *= persistence
        freq *= lacunarity

    out /= max(norm, 1e-8)
    return np.clip(out, 0.0, 1.0).astype(np.float32)
