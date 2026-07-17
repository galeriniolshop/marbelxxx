"""Renderer: composite all layers into a final RGB image."""
import numpy as np

from .palettes import make_ramp, apply_ramp, PALETTE_PRESETS


def render(field, veins, crystal, cloud, quartz, palette_stops,
           vein_intensity=0.85, crystal_intensity=0.15,
           cloud_intensity=0.2, quartz_intensity=0.1,
           vein_color=(40, 40, 40), contrast=1.1, brightness=0.0):
    """Composite marble layers into an 8-bit RGB array.

    Parameters
    ----------
    field : ndarray (h,w)
        Base marble field driving the color ramp.
    veins : ndarray (h,w)
        Vein mask in [0,1].
    crystal : ndarray (h,w)
        Crystal facet intensity.
    cloud : ndarray (h,w)
        Soft cloud layer.
    quartz : ndarray (h,w)
        Quartz background layer.
    palette_stops : list of (pos, rgb)
        Color ramp stops.
    """
    ramp = make_ramp(palette_stops)
    base = apply_ramp(field, ramp)

    cloud_rgb = cloud[:, :, None] * np.array([255, 255, 255],
                                             dtype=np.float32)
    base = base * (1.0 - cloud_intensity) + cloud_rgb * cloud_intensity

    quartz_rgb = quartz[:, :, None] * np.array([230, 230, 240],
                                               dtype=np.float32)
    base = base * (1.0 - quartz_intensity) + quartz_rgb * quartz_intensity

    crystal_rgb = crystal[:, :, None] * np.array([255, 255, 255],
                                                  dtype=np.float32)
    base = base * (1.0 - crystal_intensity) + crystal_rgb * crystal_intensity

    vein_rgb = np.array(vein_color, dtype=np.float32)
    v = (veins * vein_intensity)[:, :, None]
    base = base * (1.0 - v) + vein_rgb * v

    base = (base - 128.0) * contrast + 128.0 + brightness * 255.0
    base = np.clip(base, 0.0, 255.0).astype(np.uint8)
    return base


def palette_for(name):
    """Return the palette stops for a preset name, or a default."""
    return PALETTE_PRESETS.get(name, PALETTE_PRESETS["carrara"])
