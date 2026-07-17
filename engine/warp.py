"""Domain warping: warp noise coordinates by another noise field.

Gives marble its flowing, turbulent character.
"""
import numpy as np

from .fbm import fbm


def domain_warp(width, height, strength=2.0, scale=4, octaves=5, seed=0,
                warp_seed_offset=100):
    """Return warped coordinate grids (wx, wy) in [0, width/height)."""
    wx = fbm(width, height, octaves=octaves, scale=scale, seed=seed)
    wy = fbm(width, height, octaves=octaves, scale=scale,
             seed=seed + warp_seed_offset)

    xs = np.linspace(0.0, width, width, endpoint=False, dtype=np.float32)
    ys = np.linspace(0.0, height, height, endpoint=False, dtype=np.float32)
    xv, yv = np.meshgrid(xs, ys)

    wxv = xv + (wx - 0.5) * width * strength
    wyv = yv + (wy - 0.5) * height * strength
    return wxv.astype(np.float32), wyv.astype(np.float32)


def warped_fbm(width, height, octaves=6, scale=6, persistence=0.5,
               lacunarity=2.0, warp_strength=2.0, warp_scale=4,
               warp_octaves=5, seed=0):
    """FBM sampled through a domain-warped coordinate field."""
    wx, wy = domain_warp(width, height, strength=warp_strength,
                         scale=warp_scale, octaves=warp_octaves, seed=seed)
    return _sample_fbm_at(width, height, wx, wy, octaves, scale,
                          persistence, lacunarity, seed)


def _sample_fbm_at(width, height, wx, wy, octaves, scale, persistence,
                   lacunarity, seed):
    """Approximate warped FBM by blending two FBM fields by the warp map."""
    base = fbm(width, height, octaves=octaves, scale=scale,
               persistence=persistence, lacunarity=lacunarity, seed=seed)
    alt = fbm(width, height, octaves=octaves, scale=scale,
              persistence=persistence, lacunarity=lacunarity, seed=seed + 7)
    blend = 0.5 + 0.5 * np.sin(wx * 0.01 + wy * 0.01)
    return (base * (1.0 - blend) + alt * blend).astype(np.float32)
