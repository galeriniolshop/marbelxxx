"""Adobe Stock metadata row builder."""
import datetime


PRESET_TITLES = {
    "carrara": "Carrara White Marble Texture",
    "calacatta": "Calacatta Gold Marble Texture",
    "statuario": "Statuario White Marble Texture",
    "arabescato": "Arabescato Marble Texture",
    "panda": "Panda White Marble Texture",
    "nero": "Nero Marquina Black Marble Texture",
    "emperador": "Emperador Dark Marble Texture",
    "botticino": "Botticino Marble Texture",
    "crema_marfil": "Crema Marfil Marble Texture",
    "onyx": "Onyx Stone Texture",
    "blue_onyx": "Blue Onyx Stone Texture",
    "green_onyx": "Green Onyx Stone Texture",
    "patagonia_quartz": "Patagonia Quartz Texture",
    "white_quartz": "White Quartz Stone Texture",
    "travertine": "Travertine Stone Texture",
    "concrete": "Concrete Texture",
    "terrazzo": "Terrazzo Texture",
    "luxury_gold": "Luxury Gold Marble Texture",
    "black_gold": "Black Gold Marble Texture",
    "rose_quartz": "Rose Quartz Stone Texture",
    "emerald_stone": "Emerald Green Stone Texture",
}


def build_metadata_row(filename, preset_name, size, dpi, seed,
                       categories=("Textures", "Materials"),
                       releases=0):
    """Return a dict matching Adobe Stock CSV upload schema."""
    title = PRESET_TITLES.get(preset_name, f"{preset_name.title()} Marble Texture")
    return {
        "Filename": filename,
        "Title": title,
        "Description": (
            f"High-resolution {title.lower()} seamless texture, "
            f"{size}x{size} pixels at {dpi} DPI. "
            "Ideal for architectural visualization, 3D rendering, "
            "game design, and print materials."
        ),
        "Keywords": "",  # filled by keywords.generate_keywords
        "Categories": "; ".join(categories),
        "Releases": releases,
        "Content Type": "Image",
        "Editorial": "No",
        "AI Generated": "Yes",
        "Created Date": datetime.date.today().isoformat(),
        "Preset": preset_name,
        "Size px": size,
        "DPI": dpi,
        "Seed": seed,
    }
