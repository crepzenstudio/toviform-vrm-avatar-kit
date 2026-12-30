"""Validate an agent-authored appearance recipe before any Blender operation."""
import json
import re
import sys
from pathlib import Path

COLORS = {"skin", "hair", "eyes", "top", "bottom", "shoes"}
SHAPES = {"eye_opening", "brow_angle", "hair_volume", "face_width"}
def validate(recipe):
    if not isinstance(recipe, dict) or set(recipe) - {"name", "colors", "shapes"}:
        raise ValueError("Unknown recipe fields")
    name = recipe.get("name")
    if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 _-]{0,47}", name):
        raise ValueError("Invalid character name")
    colors, shapes = recipe.get("colors", {}), recipe.get("shapes", {})
    if not isinstance(colors, dict) or not isinstance(shapes, dict):
        raise ValueError("Expected color and shape objects")
    for k, v in colors.items():
        if k not in COLORS or not isinstance(v, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", v):
            raise ValueError("Invalid color: " + str(k))
    for k, v in shapes.items():
        if k not in SHAPES or type(v) not in (int, float) or not -1 <= v <= 1:
            raise ValueError("Invalid shape: " + str(k))
    return {"name": name, "colors": colors, "shapes": shapes}

if __name__ == "__main__":
    print(json.dumps(validate(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))), indent=2))
