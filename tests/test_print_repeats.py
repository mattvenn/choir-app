"""Printed parts look like the director's original: where it has repeats, the
printout shows them (repeat signs, first and second endings, D.C. and Fine),
whichever way the repeats button is set. Each song's index entry names the
score drawn for printing ("print"); a song without one has no repeats and
prints as the player shows it.

The repeats here are read off the original PDFs in music/.
"""

import json
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

SCORES = Path(__file__).parent.parent / "player" / "static" / "scores"
INDEX = {s["id"]: s for s in json.loads((SCORES / "index.json").read_text())}

# song: bars, repeat signs ("7:|" ends a repeat after bar 7, "8|:" starts one
# at bar 8), endings (number, first bar, last bar), and marks (bar, text)
ORIGINALS = {
    "boga": (20, ["7:|", "8|:", "16:|"], [], []),
    "adeste": (21, ["10|:", "21:|"], [], [(21, "D.C.")]),
    "esa": (38, ["2|:", "9:|", "11|:", "18:|", "21|:", "28:|", "30|:", "37:|"],
            [(1, 9, 9), (2, 10, 10), (1, 17, 18), (2, 19, 19), (1, 28, 28), (2, 29, 29),
             (1, 37, 37), (2, 38, 38)],
            [(10, "Fine"), (29, "D.C. al Fine"), (38, "Fine")]),
    "no": (20, ["8:|", "10|:", "17:|"], [(1, 8, 8), (2, 9, 9), (1, 17, 17), (2, 18, 18)], []),
    "miserere": (28, ["1|:", "28:|"], [], []),
    "shalala": (13, ["13:|"], [], []),
    "triste": (58, ["32|:", "41:|"], [], []),
}
NO_REPEATS = ["foc", "ave", "hacia", "ich", "wellcome", "agnus"]


def as_printed(part):
    """A part's bar count, repeat signs, endings and marks, as in ORIGINALS."""
    bars = part.findall("measure")
    signs, endings, marks, open_endings = [], [], [], {}
    for m in bars:
        n = int(m.get("number"))
        for barline in m.findall("barline"):
            r = barline.find("repeat")
            if r is not None:
                signs.append(f"{n}|:" if r.get("direction") == "forward" else f"{n}:|")
            e = barline.find("ending")
            if e is not None:
                if e.get("type") == "start":
                    open_endings[e.get("number")] = n
                else:
                    endings.append((int(e.get("number")), open_endings.pop(e.get("number")), n))
        for words in m.iter("words"):
            if words.text and words.text.strip() in ("D.C.", "D.C. al Fine", "Fine"):
                marks.append((n, words.text.strip()))
    return len(bars), signs, sorted(endings, key=lambda e: e[1]), marks


@pytest.mark.parametrize("song", ORIGINALS)
def test_every_part_prints_the_originals_repeats(song):
    printed = INDEX[song].get("print")
    assert printed, f"{song} has no score for printing"
    root = ET.parse(SCORES / f"{printed}.musicxml").getroot()
    parts = root.findall("part")
    assert len(parts) == len(json.loads((SCORES / f"{song}.json").read_text())["parts"])
    for part in parts:
        assert as_printed(part) == ORIGINALS[song], part.get("id")


@pytest.mark.parametrize("song", NO_REPEATS)
def test_songs_without_repeats_print_as_shown(song):
    assert "print" not in INDEX[song]
    root = ET.parse(SCORES / f"{song}.musicxml").getroot()
    assert not root.findall(".//repeat")
