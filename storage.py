"""Small JSON files kept in the data/ folder."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"


def load(name, default):
    try:
        return json.loads((DATA / name).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default


def save(name, value):
    DATA.mkdir(exist_ok=True)
    temporary = DATA / (name + ".tmp")
    temporary.write_text(json.dumps(value, indent=2), encoding="utf-8")
    temporary.replace(DATA / name)
