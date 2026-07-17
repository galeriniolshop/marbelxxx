"""Color palette system: gradient ramps for marble types."""
import numpy as np


def make_ramp(stops):
    """Build a 256-entry RGB lookup table from a list of (pos, rgb) stops."""
    stops = sorted(stops, key=lambda s: s[0])
    ramp = np.zeros((256, 3), dtype=np.float32)
    for i in range(256):
        t = i / 255.0
        for k in range(len(stops) - 1):
            p0, c0 = stops[k]
            p1, c1 = stops[k + 1]
            if p0 <= t <= p1:
                a = (t - p0) / max(p1 - p0, 1e-8)
                ramp[i] = np.array(c0, dtype=np.float32) * (1 - a) + \
                    np.array(c1, dtype=np.float32) * a
                break
        else:
            ramp[i] = stops[-1][1]
    return np.clip(ramp, 0.0, 255.0).astype(np.float32)


def apply_ramp(field, ramp):
    """Map a [0,1] field through a 256-entry RGB ramp."""
    idx = np.clip((field * 255.0).astype(np.int32), 0, 255)
    return ramp[idx]


PALETTE_PRESETS = {
    "carrara": [
        (0.00, (245, 247, 250)),
        (0.45, (230, 234, 240)),
        (0.55, (210, 215, 225)),
        (0.80, (150, 158, 170)),
        (1.00, (70, 78, 90)),
    ],
    "calacatta": [
        (0.00, (252, 250, 246)),
        (0.40, (240, 235, 228)),
        (0.55, (200, 180, 150)),
        (0.80, (160, 130, 90)),
        (1.00, (90, 70, 40)),
    ],
    "nero": [
        (0.00, (15, 15, 18)),
        (0.50, (25, 25, 30)),
        (0.75, (45, 45, 55)),
        (1.00, (200, 200, 210)),
    ],
    "onyx": [
        (0.00, (20, 30, 50)),
        (0.40, (40, 80, 120)),
        (0.70, (90, 150, 200)),
        (1.00, (200, 230, 255)),
    ],
    "panda": [
        (0.00, (15, 15, 15)),
        (0.50, (60, 60, 60)),
        (0.80, (180, 180, 180)),
        (1.00, (250, 250, 250)),
    ],
    "travertine": [
        (0.00, (225, 210, 185)),
        (0.50, (200, 180, 150)),
        (0.80, (160, 135, 100)),
        (1.00, (110, 85, 55)),
    ],
    "gold": [
        (0.00, (250, 240, 200)),
        (0.40, (220, 180, 90)),
        (0.70, (180, 130, 40)),
        (1.00, (120, 80, 20)),
    ],
    "emerald": [
        (0.00, (200, 240, 220)),
        (0.40, (80, 180, 130)),
        (0.80, (30, 110, 70)),
        (1.00, (10, 50, 30)),
    ],
    "rose": [
        (0.00, (255, 235, 240)),
        (0.40, (230, 170, 190)),
        (0.80, (200, 110, 150)),
        (1.00, (140, 60, 100)),
    ],
    "concrete": [
        (0.00, (200, 200, 200)),
        (0.50, (170, 170, 170)),
        (0.80, (130, 130, 130)),
        (1.00, (90, 90, 90)),
    ],
}


def random_palette(seed=None):
    """Generate a random 5-stop palette in [0,1] x [0,255] RGB."""
    rng = np.random.default_rng(seed)
    stops = []
    base_h = rng.uniform(0, 360)
    for i in range(5):
        p = i / 4.0
        h = (base_h + rng.uniform(-30, 30)) % 360
        s = rng.uniform(0.1, 0.6)
        v = rng.uniform(60, 255 if i < 3 else 120)
        rgb = _hsv_to_rgb(h, s, v / 255.0)
        stops.append((p, tuple(int(c * 255) for c in rgb)))
    return stops


def _hsv_to_rgb(h, s, v):
    c = v * s
    x = c * (1 - abs((h / 60.0) % 2 - 1))
    m = v - c
    if h < 60:
        r, g, b = c, x, 0
    elif h < 120:
        r, g, b = x, c, 0
    elif h < 180:
        r, g, b = 0, c, x
    elif h < 240:
        r, g, b = 0, x, c
    elif h < 300:
        r, g, b = x, 0, c
    else:
        r, g, b = c, 0, x
    return (r + m, g + m, b + m)
