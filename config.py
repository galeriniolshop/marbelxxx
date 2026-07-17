"""Global configuration for Marble Generator Pro v2."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASSETS_DIR = ROOT / "assets"
OUTPUT_DIR = ROOT / "output"
PRESETS_DIR = ROOT / "presets"

MIN_SIZE = 256
MAX_SIZE = 8192
DEFAULT_SIZE = 2048
DEFAULT_DPI = 300
BATCH_LIMIT = 1000

SUPPORTED_FORMATS = ("PNG", "JPEG", "TIFF")

for d in (ASSETS_DIR, OUTPUT_DIR, PRESETS_DIR):
    d.mkdir(parents=True, exist_ok=True)
