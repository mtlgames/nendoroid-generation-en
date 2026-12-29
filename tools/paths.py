"""The repo's fixed paths: the original dump, its DLC folder and the built image."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom/Nendoroid_Generation_JPN_PSP-Caravan.iso"
DLC = ROOT / "rom/ULJS00441"
BUILD = ROOT / "build/nendoroid_generation_en.iso"
