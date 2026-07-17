"""Keyword generator for Adobe Stock metadata."""
from .metadata import PRESET_TITLES


BASE_KEYWORDS = [
    "marble", "texture", "seamless", "background", "surface",
    "pattern", "stone", "tileable", "high resolution", "material",
    "architectural", "design", "luxury", "elegant", "natural",
]

PRESET_KEYWORDS = {
    "carrara": ["carrara", "white marble", "italian marble", "veined"],
    "calacatta": ["calacatta", "gold veins", "luxury marble"],
    "statuario": ["statuario", "statuary marble", "pure white"],
    "arabescato": ["arabescato", "arabesque", "flowing veins"],
    "panda": ["panda marble", "black and white", "contrasting"],
    "nero": ["nero marquina", "black marble", "white veins"],
    "emperador": ["emperador", "brown marble", "dark marble"],
    "botticino": ["botticino", "beige marble", "warm"],
    "crema_marfil": ["crema marfil", "cream marble", "soft"],
    "onyx": ["onyx", "translucent", "crystalline"],
    "blue_onyx": ["blue onyx", "blue crystal", "gemstone"],
    "green_onyx": ["green onyx", "green crystal", "gemstone"],
    "patagonia_quartz": ["patagonia", "quartz", "crystal", "gold"],
    "white_quartz": ["white quartz", "quartzite", "bright"],
    "travertine": ["travertine", "limestone", "classical"],
    "concrete": ["concrete", "cement", "industrial", "raw"],
    "terrazzo": ["terrazzo", "speckled", "colorful chips"],
    "luxury_gold": ["gold", "luxury", "opulent", "metallic"],
    "black_gold": ["black and gold", "luxury", "dramatic"],
    "rose_quartz": ["rose quartz", "pink", "gemstone", "crystal"],
    "emerald_stone": ["emerald", "green stone", "precious", "gem"],
}


def generate_keywords(preset_name, max_keywords=49):
    """Return a comma-separated keyword string for Adobe Stock."""
    kws = list(BASE_KEYWORDS)
    kws += PRESET_KEYWORDS.get(preset_name, [])
    seen = set()
    out = []
    for k in kws:
        if k.lower() not in seen:
            out.append(k)
            seen.add(k.lower())
    return ", ".join(out[:max_keywords])
