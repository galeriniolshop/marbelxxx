"""Perlin-style value noise built on NumPy.

Vectorized lattice gradient noise with a smooth quintic interpolant.
Used as the base primitive for all marble textures.
"""
import numpy as np


def _hash_grid(shape, seed=0):
    rng = np.random.default_rng(seed)
    return rng.random(shape).astype(np.float32)


def _fade(t):
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


def value_noise(width, height, scale=8, seed=0):
    """Generate a single octave of value noise.

    Parameters
    ----------
    width, height : int
        Output resolution.
    scale : int
        Lattice density (number of cells along the shorter axis).
    seed : int
        RNG seed for reproducibility.
    """
    sx = max(2, int(round(scale * width / max(width, height))))
    sy = max(2, int(round(scale * height / max(width, height))))

    lattice = _hash_grid((sy + 2, sx + 2), seed)

    xs = np.linspace(0.0, sx, width, endpoint=False, dtype=np.float32)
    ys = np.linspace(0.0, sy, height, endpoint=False, dtype=np.float32)
    xv, yv = np.meshgrid(xs, ys)

    x0 = np.floor(xv).astype(np.int32)
    y0 = np.floor(yv).astype(np.int32)
    fx = _fade(xv - x0)
    fy = _fade(yv - y0)

    x0 %= sx
    y0 %= sy
    x1 = (x0 + 1) % sx
    y1 = (y0 + 1) % sy

    v00 = lattice[y0, x0]
    v10 = lattice[y0, x1]
    v01 = lattice[y1, x0]
    v11 = lattice[y1, x1]

    top = v00 + (v10 - v00) * fx
    bot = v01 + (v11 - v01) * fx
    out = top + (bot - top) * fy
    return out.astype(np.float32)


def gradient_noise(width, height, scale=8, seed=0):
    """Perlin-style gradient noise using pseudo-random lattice gradients."""
    sx = max(2, int(round(scale * width / max(width, height))))
    sy = max(2, int(round(scale * height / max(width, height))))

    rng = np.random.default_rng(seed)
    angles = rng.uniform(0.0, 2.0 * np.pi, (sy + 2, sx + 2)).astype(np.float32)
    gx = np.cos(angles)
    gy = np.sin(angles)

    xs = np.linspace(0.0, sx, width, endpoint=False, dtype=np.float32)
    ys = np.linspace(0.0, sy, height, endpoint=False, dtype=np.float32)
    xv, yv = np.meshgrid(xs, ys)

    x0 = np.floor(xv).astype(np.int32)
    y0 = np.floor(yv).astype(np.int32)
    fx = _fade(xv - x0)
    fy = _fade(yv - y0)

    x0 %= sx
    y0 %= sy
    x1 = (x0 + 1) % sx
    y1 = (y0 + 1) % sy

    def dot(gxi, gyi, dx, dy):
        return gxi * dx + gyi * dy

    d00 = dot(gx[y0, x0], gy[y0, x0], xv - x0, yv - y0)
    d10 = dot(gx[y0, x1], gy[y0, x1], xv - (x0 + 1), yv - y0)
    d01 = dot(gx[y1, x0], gy[y1, x0], xv - x0, yv - (y0 + 1))
    d11 = dot(gx[y1, x1], gy[y1, x1], xv - (x0 + 1), yv - (y0 + 1))

    top = d00 + (d10 - d00) * fx
    bot = d01 + (d11 - d01) * fx
    out = top + (bot - top) * fy
    return (out * 0.5 + 0.5).astype(np.float32)


def white_noise(width, height, seed=0):
    rng = np.random.default_rng(seed)
    return rng.random((height, width), dtype=np.float32)
