"""The loud and quiet marks (p, mf, f..., hairpins, "cresc.", "dim.") are shown
in the player and printed, as in the director's scores: each bar of every
version of a song (repeats written out, each bar once, as printed) has the
marks of the score's bar it is. Where the director marked only the top line
(Shalala, Hacia Belén, Ich grolle nicht), every line gets them.

Playing ignores them: every part is played at the same volume.
"""

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
SCORES = ROOT / "player" / "static" / "scores"
SOURCES = ROOT / "player" / "sources"
INDEX = {s["id"]: s for s in json.loads((SCORES / "index.json").read_text())}
# the songs built from the director's MusicXML
FINALE = ["foc", "no", "shalala", "miserere", "hacia", "triste", "ich", "wellcome", "agnus", "esa"]
# marks the director's file has on the Soprano only, for phrases every voice
# sings together, added to the other voices: by song, part, bar
ADDED = {
    "miserere": {
        1: {"11": [("f",)], "13": [("p",)], "15": [("f",)], "18": [("wedge", "diminuendo")]},
        2: {"11": [("f",)], "13": [("p",)], "15": [("f",)]},
        3: {"11": [("f",)], "13": [("p",)], "15": [("f",)]},
    },
}
LOUDNESS_WORDS = re.compile(r"^\s*(cresc|decresc|dim)", re.IGNORECASE)


def marks_in(directions):
    """The loud and quiet marks in some <direction>s, as ("p",),
    ("wedge", "crescendo"), ("words", "cresc.")."""
    found = []
    for direction in directions:
        for kind in direction.iter("direction-type"):
            for d in kind.findall("dynamics"):
                found += [(child.tag,) for child in d]
            for w in kind.findall("wedge"):
                if w.get("type") in ("crescendo", "diminuendo"):
                    found.append(("wedge", w.get("type")))
            for words in kind.findall("words"):
                if words.text and LOUDNESS_WORDS.match(words.text):
                    found.append(("words", words.text.strip()))
    return found


def by_bar(part):
    """A part's marks, bar by bar in order. A mark after a bar's last note
    starts with the next bar's (Finale puts some there; music21 moves them)."""
    bars, carried = [], []
    for m in part.findall("measure"):
        children = list(m)
        notes = [i for i, el in enumerate(children) if el.tag == "note"]
        last = notes[-1] if notes else len(children)
        here = [el for el in children[:last + 1] if el.tag == "direction"]
        bars.append(sorted(carried + marks_in(here)))
        carried = marks_in(el for el in children[last + 1:] if el.tag == "direction")
    return bars


def numbered(part):
    """by_bar, by bar number."""
    return dict(zip((m.get("number") for m in part.findall("measure")), by_bar(part)))


def versions(song):
    """Each built score of the song, with the score's bar each of its bars is."""
    out = []
    for name in {song, f"{song}-short" if INDEX[song].get("short") else None,
                 INDEX[song].get("print")} - {None}:
        root = ET.parse(SCORES / f"{name}.musicxml").getroot()
        numbers = [m.get("number") for m in root.find("part").findall("measure")]
        data = SCORES / f"{name}.json"
        printed = json.loads(data.read_text()).get("printedBars") if data.exists() else None
        out.append((name, root.findall("part"), [str(n) for n in printed] if printed else numbers))
    return out


@pytest.mark.parametrize("song", FINALE)
def test_every_bar_has_the_scores_marks(song):
    source = [numbered(p) for p in ET.parse(SOURCES / f"{song}.musicxml").getroot().findall("part")]
    for i, bars in ADDED.get(song, {}).items():
        for bar, marks in bars.items():
            source[i][bar] = sorted(source[i][bar] + marks)
    top = source[0]
    for name, parts, printed in versions(song):
        assert len(parts) == len(source), name
        for i, (part, own) in enumerate(zip(parts, source)):
            got = by_bar(part)
            if any(own.values()):
                assert got == [own[n] for n in printed], f"{name} part {i + 1}"
            else:
                # the top line's, each on this part's next note or rest from
                # where the top line has it: in that bar or at the next's start
                want = [top[n] for n in printed]
                assert sorted(sum(got, [])) == sorted(sum(want, [])), f"{name} part {i + 1}"
                for bar, found in enumerate(got):
                    for mark in found:
                        assert mark in want[bar] or (bar and mark in want[bar - 1]), (
                            f"{name} part {i + 1} bar {bar + 1}: {mark}")


@pytest.mark.parametrize("song", FINALE)
def test_hairpins_end(song):
    for name, parts, _ in versions(song):
        for i, part in enumerate(parts):
            starts = len([w for w in part.iter("wedge") if w.get("type") != "stop"])
            stops = len([w for w in part.iter("wedge") if w.get("type") == "stop"])
            assert starts == stops, f"{name} part {i + 1}"


def test_miserere_marks_on_the_phrases_first_note():
    # the altos and tenors come in a beat late at "secundum magnam" (bar 11);
    # every voice rests for a beat before each "misericordiam" (13 and 15)
    for name, parts, printed in versions("miserere"):
        for i, entry in enumerate([1, 2, 2, 1]):
            for m, bar in zip(parts[i].findall("measure"), printed):
                if bar not in ("11", "13", "15") or (i == 0 and bar == "11"):
                    continue  # Finale puts the Soprano's f at the end of bar 10
                unit = None
                time, at = 0, []
                for el in m:
                    if el.tag == "note" and el.find("chord") is None:
                        if unit is None and el.findtext("type") == "quarter":
                            unit = int(el.findtext("duration"))
                        time += int(el.findtext("duration"))
                    elif el.tag == "direction" and marks_in([el]):
                        at.append(time)
                beat = entry if bar == "11" else 2
                assert at == [(beat - 1) * unit if unit else 0], f"{name} part {i + 1} bar {bar}"


def test_some_marks_shown():
    # what the director's scores have, as a check the test reads them
    assert ("f",) in sum(by_bar(ET.parse(SOURCES / "foc.musicxml").getroot().find("part")), [])


# Ave Verum's voices are hand transcriptions, so its marks are too: what the
# PDF prints, bar by bar, on every voice, then each voice's own
AVE_ALL = {3: [("p",)], 11: [("wedge", "crescendo")], 12: [("wedge", "diminuendo")],
           13: [("wedge", "crescendo")], 14: [("wedge", "diminuendo")],
           17: [("wedge", "diminuendo")], 22: [("p",)], 23: [("wedge", "crescendo")],
           25: [("wedge", "diminuendo")], 26: [("wedge", "crescendo")],
           28: [("wedge", "diminuendo")], 41: [("wedge", "diminuendo")], 42: [("mp",)]}
AVE_OWN = {
    "Soprano": {14: [("mp",)], 30: [("words", "cresc")], 37: [("mf",)]},
    "Alto": {16: [("mp",)], 30: [("words", "cresc")], 38: [("mf",)]},
    "Tenor": {16: [("mp",)], 31: [("words", "cresc")], 38: [("mf",)]},
    "Bass": {16: [("mp",)], 31: [("words", "cresc")], 38: [("mf",)]},
}


def by_bar_timed(part):
    """A part's marks, bar by bar, by when they come in the bar (following
    <backup> and <forward>) rather than where they are in the file: a hairpin
    starting part way through a held note comes after it in the file."""
    bars = []
    for m in part.findall("measure"):
        time, length, found = 0, 0, []
        for el in m:
            if el.tag in ("note", "forward") and el.find("chord") is None:
                time += int(el.findtext("duration"))
            elif el.tag == "backup":
                time -= int(el.findtext("duration"))
            elif el.tag == "direction":
                found.append((time, marks_in([el])))
            length = max(length, time)
        bars.append((length, found))
    # a mark at the very end of a bar is the next bar's
    out = [[] for _ in bars]
    for i, (length, found) in enumerate(bars):
        for time, marks in found:
            out[i + 1 if time and time == length and i + 1 < len(bars) else i] += marks
    return [sorted(b) for b in out]


def test_ave_verum_has_the_pdfs_marks():
    parts = ET.parse(SCORES / "ave.musicxml").getroot().findall("part")
    assert len(parts) == 4
    for part, voice in zip(parts, AVE_OWN):
        got = by_bar_timed(part)
        assert len(got) == 46, voice
        for bar, found in enumerate(got, 1):
            want = sorted(AVE_ALL.get(bar, []) + AVE_OWN[voice].get(bar, []))
            assert found == want, f"{voice} bar {bar}"


def test_ave_verum_hairpins_end():
    for i, part in enumerate(ET.parse(SCORES / "ave.musicxml").getroot().findall("part")):
        starts = len([w for w in part.iter("wedge") if w.get("type") != "stop"])
        stops = len([w for w in part.iter("wedge") if w.get("type") == "stop"])
        assert starts == stops == 10, f"part {i + 1}"


# Adeste Fideles' voices are hand transcriptions too: the PDF prints its marks
# on both staves (soprano and alto, tenor and bass) alike, so every voice has
# them. Bars as the score numbers them (bar 1 is the upbeat).
ADESTE = {1: [("mp",), ("wedge", "crescendo")], 3: [("wedge", "diminuendo")],
          5: [("p",), ("wedge", "diminuendo")], 8: [("wedge", "diminuendo")],
          10: [("f",)], 13: [("p",), ("wedge", "diminuendo")], 16: [("words", "cresc.")],
          17: [("f",)], 20: [("wedge", "diminuendo")]}


def test_adeste_has_the_pdfs_marks_in_every_version():
    names = set()
    for name, parts, printed in versions("adeste"):
        names.add(name)
        assert len(parts) == 4, name
        for i, part in enumerate(parts):
            got = by_bar_timed(part)
            assert len(got) == len(printed), name
            for bar, (n, found) in enumerate(zip(printed, got), 1):
                assert found == sorted(ADESTE.get(int(n), [])), f"{name} part {i + 1} bar {bar}"
            starts = len([w for w in part.iter("wedge") if w.get("type") != "stop"])
            stops = len([w for w in part.iter("wedge") if w.get("type") == "stop"])
            assert starts == stops == 6 * len(printed) // 21, f"{name} part {i + 1}"
    assert names == {"adeste", "adeste-short", "adeste-print"}
