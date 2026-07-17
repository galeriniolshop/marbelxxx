"""Batch ZIP exporter with metadata CSV."""
import io
import zipfile
from pathlib import Path

import pandas as pd

from config import OUTPUT_DIR, DEFAULT_DPI, BATCH_LIMIT
from export.exporter import save_image
from export.metadata import build_metadata_row
from export.keywords import generate_keywords


def export_batch_zip(generator, count=10, size=2048, fmt="PNG",
                     dpi=DEFAULT_DPI, preset_name="custom",
                     base_seed=0, progress_cb=None):
    """Generate `count` marble images and return a ZIP file bytes object.

    generator : MarbleGenerator instance
    count     : number of images (capped at BATCH_LIMIT)
    size      : output resolution in pixels
    fmt       : PNG / JPEG / TIFF
    dpi       : print DPI metadata
    preset_name : used for filenames and metadata
    base_seed  : starting seed; each image uses base_seed + i
    progress_cb : optional callable(frac, label) for UI updates
    """
    count = min(int(count), BATCH_LIMIT)
    buf = io.BytesIO()
    rows = []

    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for i in range(count):
            seed = base_seed + i
            arr = generator.generate(size=size, seed=seed)
            ext = {"PNG": "png", "JPEG": "jpg", "TIFF": "tiff"}[fmt.upper()]
            fname = f"{preset_name}_{i+1:04d}_{seed}.{ext}"
            img_path = OUTPUT_DIR / fname
            save_image(arr, img_path, fmt=fmt, dpi=dpi)
            zf.write(img_path, fname)

            row = build_metadata_row(fname, preset_name, size, dpi, seed)
            row["Keywords"] = generate_keywords(preset_name)
            rows.append(row)

            if progress_cb:
                progress_cb((i + 1) / count, fname)

        df = pd.DataFrame(rows)
        csv_bytes = df.to_csv(index=False).encode("utf-8")
        zf.writestr("metadata.csv", csv_bytes)

    buf.seek(0)
    return buf.getvalue()
