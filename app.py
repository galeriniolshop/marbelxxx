"""Marble Generator Pro v2 - Streamlit UI."""
import io
import json
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image

from config import (
    DEFAULT_SIZE, DEFAULT_DPI, MIN_SIZE, MAX_SIZE, BATCH_LIMIT,
    PRESETS_DIR, OUTPUT_DIR,
)
from engine import MarbleGenerator
from engine.palettes import PALETTE_PRESETS, random_palette
from export.exporter import save_image
from export.metadata import build_metadata_row
from export.keywords import generate_keywords
from export.zip_export import export_batch_zip

st.set_page_config(
    page_title="Marble Generator Pro v2",
    page_icon="🪨",
    layout="wide",
)

PRESET_FILES = sorted(PRESETS_DIR.glob("*.json"))
PRESET_NAMES = [p.stem for p in PRESET_FILES]


@st.cache_data(show_spinner=False)
def generate_image(preset_name, size, seed, overrides):
    gen = MarbleGenerator.from_preset(preset_name)
    for k, v in overrides.items():
        if v is not None and v != "":
            gen.params[k] = v
    arr = gen.generate(size=size, seed=seed)
    return arr


def arr_to_png_bytes(arr):
    img = Image.fromarray(arr, mode="RGB")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf.getvalue()


st.title("Marble Generator Pro v2")
st.markdown(
    "Procedural marble texture generator with 20+ presets, "
    "domain warping, crystal layers, and Adobe Stock metadata export."
)

left, right = st.columns([1, 2])

with left:
    st.subheader("Parameters")

    preset_name = st.selectbox("Preset", PRESET_NAMES, index=0)
    preset_path = PRESETS_DIR / f"{preset_name}.json"
    preset_data = json.loads(preset_path.read_text())

    size = st.slider(
        "Resolution (px)", MIN_SIZE, MAX_SIZE, DEFAULT_SIZE, step=256,
        help="Output image dimensions (square)."
    )
    seed = st.number_input("Random Seed", 0, 10_000_000, 0, step=1)

    st.markdown("**Advanced**")
    warp_strength = st.slider(
        "Warp Strength", 0.0, 5.0,
        float(preset_data.get("warp_strength", 2.0)), 0.1)
    vein_count = st.slider(
        "Vein Layers", 1, 8, int(preset_data.get("vein_count", 3)), 1)
    vein_sharpness = st.slider(
        "Vein Sharpness", 1.0, 10.0,
        float(preset_data.get("vein_sharpness", 4.0)), 0.5)
    vein_intensity = st.slider(
        "Vein Intensity", 0.0, 1.0,
        float(preset_data.get("vein_intensity", 0.85)), 0.05)
    crystal_intensity = st.slider(
        "Crystal Intensity", 0.0, 0.5,
        float(preset_data.get("crystal_intensity", 0.15)), 0.05)
    cloud_intensity = st.slider(
        "Cloud Intensity", 0.0, 0.5,
        float(preset_data.get("cloud_intensity", 0.2)), 0.05)
    quartz_intensity = st.slider(
        "Quartz Intensity", 0.0, 0.5,
        float(preset_data.get("quartz_intensity", 0.1)), 0.05)
    contrast = st.slider(
        "Contrast", 0.5, 2.0,
        float(preset_data.get("contrast", 1.1)), 0.05)
    brightness = st.slider(
        "Brightness", -0.2, 0.2,
        float(preset_data.get("brightness", 0.0)), 0.01)

    overrides = {
        "warp_strength": warp_strength,
        "vein_count": vein_count,
        "vein_sharpness": vein_sharpness,
        "vein_intensity": vein_intensity,
        "crystal_intensity": crystal_intensity,
        "cloud_intensity": cloud_intensity,
        "quartz_intensity": quartz_intensity,
        "contrast": contrast,
        "brightness": brightness,
    }

    col_a, col_b, col_c = st.columns(3)
    random_seed = col_a.button("Random Seed")
    random_palette_btn = col_b.button("Random Palette")
    favorite_btn = col_c.button("Save as Favorite")

    if random_seed:
        seed = int(np.random.default_rng().integers(0, 10_000_000))
        st.session_state["seed"] = seed

    if "seed" in st.session_state:
        seed = st.session_state["seed"]

    if random_palette_btn:
        stops = random_palette(seed=np.random.default_rng().integers(0, 10**9))
        st.session_state["palette_stops"] = stops

    if "palette_stops" in st.session_state:
        overrides["palette_stops"] = st.session_state["palette_stops"]

    if favorite_btn:
        fav_path = PRESETS_DIR / f"favorite_{preset_name}_{seed}.json"
        fav_data = dict(preset_data)
        fav_data.update(overrides)
        fav_data["size"] = size
        fav_data["seed"] = seed
        fav_path.write_text(json.dumps(fav_data, indent=2))
        st.success(f"Saved favorite preset: {fav_path.name}")

with right:
    st.subheader("Live Preview")
    preview_size = min(512, size)
    arr = generate_image(preset_name, preview_size, int(seed), overrides)
    st.image(arr, caption=f"{preset_name} - {preview_size}x{preview_size}",
             use_column_width=True)

    st.markdown("---")
    st.subheader("Export")

    fmt = st.selectbox("Format", ["PNG", "JPEG", "TIFF"], index=0)
    dpi = st.number_input("DPI", 72, 600, DEFAULT_DPI, step=1)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Single Image**")
        if st.button("Generate & Download"):
            full_arr = generate_image(preset_name, size, int(seed), overrides)
            fname = f"{preset_name}_{seed}.{fmt.lower() if fmt != 'JPEG' else 'jpg'}"
            img_path = OUTPUT_DIR / fname
            save_image(full_arr, img_path, fmt=fmt, dpi=dpi)
            png_bytes = arr_to_png_bytes(full_arr)
            st.download_button(
                label=f"Download {fname}",
                data=png_bytes,
                file_name=fname,
                mime="image/png",
            )
            st.success(f"Saved to {img_path}")

    with col2:
        st.markdown("**Batch Export (ZIP)**")
        batch_count = st.number_input(
            "Count", 1, BATCH_LIMIT, 10, step=1, key="batch_count")
        if st.button("Generate Batch ZIP"):
            gen = MarbleGenerator.from_preset(preset_name)
            for k, v in overrides.items():
                gen.params[k] = v
            progress = st.progress(0.0)
            status = st.empty()

            def cb(frac, label):
                progress.progress(frac)
                status.text(f"Generating {label}...")

            zip_bytes = export_batch_zip(
                gen, count=batch_count, size=size, fmt=fmt, dpi=dpi,
                preset_name=preset_name, base_seed=int(seed),
                progress_cb=cb,
            )
            progress.empty()
            status.empty()
            st.download_button(
                label=f"Download ZIP ({batch_count} images)",
                data=zip_bytes,
                file_name=f"{preset_name}_batch_{batch_count}.zip",
                mime="application/zip",
            )
            st.success("Batch complete with metadata.csv")

    st.markdown("---")
    st.subheader("Adobe Stock Metadata Preview")
    row = build_metadata_row(
        f"{preset_name}_{seed}.png", preset_name, size, dpi, int(seed))
    row["Keywords"] = generate_keywords(preset_name)
    st.dataframe(pd.DataFrame([row]), use_container_width=True)
