"""High-level MarbleGenerator orchestrator.

Combines noise, warp, veins, crystal, clouds, and renderer into one call.
"""
import json
from pathlib import Path

import numpy as np

from .fbm import fbm
from .warp import warped_fbm
from .veins import vein_field, thin_veins
from .crystal import crystal_layer, quartz_layer
from .clouds import cloud_layer
from .renderer import render
from .palettes import PALETTE_PRESETS, random_palette
from config import PRESETS_DIR


DEFAULT_PARAMS = {
    "size": 2048,
    "seed": 0,
    "octaves": 6,
    "scale": 6,
    "persistence": 0.5,
    "lacunarity": 2.0,
    "warp_strength": 2.0,
    "warp_scale": 4,
    "warp_octaves": 5,
    "vein_count": 3,
    "vein_sharpness": 4.0,
    "vein_intensity": 0.85,
    "vein_color": [40, 40, 40],
    "crystal_cells": 40,
    "crystal_jitter": 0.8,
    "crystal_intensity": 0.15,
    "cloud_scale": 3,
    "cloud_octaves": 5,
    "cloud_intensity": 0.2,
    "quartz_scale": 8,
    "quartz_octaves": 4,
    "quartz_intensity": 0.1,
    "palette": "carrara",
    "palette_stops": None,
    "contrast": 1.1,
    "brightness": 0.0,
}


class MarbleGenerator:
    """Generate marble textures from parameters or preset files."""

    def __init__(self, **overrides):
        self.params = dict(DEFAULT_PARAMS)
        self.params.update(overrides)

    @classmethod
    def from_preset(cls, name):
        path = PRESETS_DIR / f"{name}.json"
        if not path.exists():
            raise FileNotFoundError(f"Preset not found: {name}")
        with open(path) as f:
            data = json.load(f)
        return cls(**data)

    @classmethod
    def random(cls, seed=None):
        rng = np.random.default_rng(seed)
        params = dict(DEFAULT_PARAMS)
        params["seed"] = int(rng.integers(0, 10_000_000))
        params["warp_strength"] = float(rng.uniform(1.0, 4.0))
        params["vein_count"] = int(rng.integers(2, 6))
        params["vein_sharpness"] = float(rng.uniform(2.0, 8.0))
        params["scale"] = int(rng.integers(4, 10))
        params["palette_stops"] = random_palette(seed=rng.integers(0, 10**9))
        return cls(**params)

    def generate(self, size=None, seed=None):
        p = dict(self.params)
        if size is not None:
            p["size"] = size
        if seed is not None:
            p["seed"] = seed
        w = h = int(p["size"])

        field = warped_fbm(w, h, octaves=p["octaves"], scale=p["scale"],
                          persistence=p["persistence"],
                          lacunarity=p["lacunarity"],
                          warp_strength=p["warp_strength"],
                          warp_scale=p["warp_scale"],
                          warp_octaves=p["warp_octaves"], seed=p["seed"])

        veins = vein_field(w, h, scale=p["scale"], octaves=p["octaves"],
                          warp_strength=p["warp_strength"],
                          vein_count=p["vein_count"],
                          vein_sharpness=p["vein_sharpness"], seed=p["seed"] + 1)
        thin = thin_veins(w, h, scale=p["scale"] * 2, octaves=4,
                          threshold=0.88, seed=p["seed"] + 2)
        veins = np.clip(veins + 0.5 * thin, 0.0, 1.0)

        crystal = crystal_layer(w, h, cells=p["crystal_cells"],
                                jitter=p["crystal_jitter"],
                                seed=p["seed"] + 3)
        cloud = cloud_layer(w, h, scale=p["cloud_scale"],
                            octaves=p["cloud_octaves"], seed=p["seed"] + 4)
        quartz = quartz_layer(w, h, scale=p["quartz_scale"],
                              octaves=p["quartz_octaves"], seed=p["seed"] + 5)

        stops = p["palette_stops"] or PALETTE_PRESETS.get(p["palette"],
                                                          PALETTE_PRESETS["carrara"])
        img = render(field, veins, crystal, cloud, quartz, stops,
                     vein_intensity=p["vein_intensity"],
                     crystal_intensity=p["crystal_intensity"],
                     cloud_intensity=p["cloud_intensity"],
                     quartz_intensity=p["quartz_intensity"],
                     vein_color=p["vein_color"],
                     contrast=p["contrast"], brightness=p["brightness"])
        return img

    def generate_preview(self, size=512):
        return self.generate(size=size)
