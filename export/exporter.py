"""Image exporter: PNG, JPEG, TIFF with DPI metadata."""
from pathlib import Path

import numpy as np
from PIL import Image

from config import DEFAULT_DPI


def save_image(arr, path, fmt="PNG", dpi=DEFAULT_DPI):
    """Save an RGB uint8 array to disk in the requested format."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    img = Image.fromarray(arr, mode="RGB")
    fmt = fmt.upper()
    if fmt == "JPEG":
        img.save(path, format="JPEG", quality=95, dpi=(dpi, dpi))
    elif fmt == "TIFF":
        img.save(path, format="TIFF", dpi=(dpi, dpi),
                 compression="tiff_lzw")
    else:
        img.save(path, format="PNG", dpi=(dpi, dpi))
    return path
