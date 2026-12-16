"""When the app starts from the home screen, the phone shows the logo in the
middle of the manifest's background colour: it has to match the logo's own
background, or the logo shows as a square on it."""

import json
from pathlib import Path

import pytest
from PIL import Image

STATIC = Path(__file__).parent.parent / "player" / "static"
MANIFEST = json.loads((STATIC / "manifest.json").read_text())


def hex_colour(rgb):
    return "#" + "".join(f"{c:02x}" for c in rgb[:3])


@pytest.mark.parametrize("icon", [i["src"] for i in MANIFEST["icons"]])
def test_splash_background_matches_the_logo(icon):
    image = Image.open(STATIC / icon).convert("RGB")
    w, h = image.size
    corners = {hex_colour(image.getpixel(p)) for p in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]}
    assert corners == {MANIFEST["background_color"].lower()}
