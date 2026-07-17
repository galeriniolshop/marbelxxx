"""Mineral crystal layer: crystalline texture via Voronoi-like cells."""
import numpy as np

from .noise import value_noise


def crystal_layer(width, height, cells=40, jitter=0.8, seed=0):
    """Return a crystal cell intensity map in [0,1].

    Uses a jittered grid of seed points and computes the distance to the
    nearest point, producing a Voronoi-like facet pattern.
    """
    rng = np.random.default_rng(seed)

    sx = max(2, int(round(cells * width / max(width, height))))
    sy = max(2, int(round(cells * height / max(width, height))))

    pts = []
    for j in range(sy + 1):
        for i in range(sx + 1):
            cx = (i + (rng.random() - 0.5) * jitter) * (width / sx)
            cy = (j + (rng.random() - 0.5) * jitter) * (height / sy)
            pts.append((cx, cy))
    pts = np.array(pts, dtype=np.float32)

    xs = np.linspace(0, width, width, endpoint=False, dtype=np.float32)
    ys = np.linspace(0, height, height, endpoint=False, dtype=np.float32)
    xv, yv = np.meshgrid(xs, ys)

    min_d = np.full((height, width), np.inf, dtype=np.float32)
    for (cx, cy) in pts:
        d = (xv - cx) ** 2 + (yv - cy) ** 2
        min_d = np.minimum(min_d, d)

    min_d = np.sqrt(min_d)
    max_d = min_d.max() if min_d.max() > 0 else 1.0
    out = 1.0 - (min_d / max_d)
    return np.clip(out, 0.0, 1.0).astype(np.float32)


def quartz_layer(width, height, scale=8, octaves=4, seed=0):
    """Soft quartz cloud layer blended beneath veins."""
    n = value_noise(width, height, scale=scale, seed=seed)
    for o in range(1, octaves):
        n += 0.5 ** o * value_noise(width, height, scale=scale * (2 ** o),
                                    seed=seed + o)
    n /= sum(0.5 ** o for o in range(octaves))
    return np.clip(n, 0.0, 1.0).astype(np.float32)
