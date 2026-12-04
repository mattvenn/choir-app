"""Hacia Belén va una burra (popular andaluza, arr. D. Basomba), in G major,
3/8, for Soprano, Alto, Tenor and Baritone.

From the director's MusicXML, exported from Finale 2014 (sources/hacia.musicxml),
45 bars with no repeats. The export lost some words that the PDF has: the
elided syllables ("va‿u", "me‿e-ché‿un", "su‿a", ...), and the sopranos' and
altos' "co", "to" and "tán" in bars 42-44. They're filled in here from the
PDF, and the sopranos' "co-rrien-dó" (bars 29 and 37) is "do" as the PDF and
the altos have it. In bars 34-40 the PDF gives the tenors and baritones
different, partly misplaced words ("a rí-a cá rrien-do", "co to tán"); the
MusicXML's, which repeat bars 26-32, are kept. The tempo is the file's
(quarter = 70; the score has no marking); the dynamics, marked on the top line only,
are shown on every line (not played); the player ignores the fermatas.
"""
from music21 import note, stream

from scorelib import load_finale, make_score

ID = "hacia"
TITLE = "Hacia Belén va una burra"
COMPOSER = "Popular andaluza, arr. D. Basomba"
TEMPO = 70  # quarter notes per minute, the file's
MY_PART = "Baritone"
NAMES = ["Soprano", "Alto", "Tenor", "Baritone"]
ABBREVIATIONS = ["S", "A", "T", "B"]

# words missing from the MusicXML, from the PDF: by part, (bar, note, not
# counting rests) → (syllable, syllabic)
MISSING = {
    "Soprano": {(3, 0): ("va‿u", "begin"), (7, 2): ("me‿e", "begin"), (7, 3): ("ché‿un", "end"),
                (19, 2): ("me‿e", "begin"), (19, 3): ("ché‿un", "end"),
                (23, 0): ("llo‿y", "end"), (23, 1): ("su‿a", "single"),
                (29, 1): ("que‿el", "single"), (31, 2): ("lo‿es", "begin"),
                (41, 1): ("que‿el", "single"), (42, 0): ("co", "middle"), (43, 0): ("to", "end"),
                (43, 2): ("lo‿es", "begin"), (44, 0): ("tán", "end")},
    "Alto": {(3, 0): ("va‿u", "begin"), (23, 2): ("su‿a", "single"), (31, 2): ("lo‿es", "begin"),
             (41, 1): ("que‿el", "single"), (42, 0): ("co", "middle"), (43, 0): ("to", "end"),
             (43, 2): ("lo‿es", "begin"), (44, 0): ("tán", "end")},
    "Tenor": {(7, 0): ("yo‿un", "single"), (23, 2): ("su‿a", "single"), (43, 1): ("to‿es", "begin")},
    "Baritone": {(4, 0): ("va‿u", "begin"), (19, 0): ("de‿un", "single"),
                 (23, 2): ("su‿a", "single"), (43, 1): ("to‿es", "begin")},
}
# misprints: by part, (bar, old) → new
MISPRINTS = {"Soprano": {(29, "dó"): "do", (37, "dó"): "do"}}


def build() -> stream.Score:
    parts = load_finale("hacia.musicxml")
    for part, name in zip(parts, NAMES, strict=True):
        for (bar, i), (text, syllabic) in MISSING.get(name, {}).items():
            n = list(part.measure(bar).notes)[i]
            if n.lyrics:
                raise ValueError(f"Hacia Belén: {name} bar {bar} note {i} already has words")
            lyric = note.Lyric(text)
            lyric.syllabic = syllabic
            n.lyrics = [lyric]
        for (bar, old), new in MISPRINTS.get(name, {}).items():
            found = [l for n in part.measure(bar).notes for l in n.lyrics if l.text == old]
            if len(found) != 1:
                raise ValueError(f"Hacia Belén: {name} bar {bar} has {len(found)} '{old}'")
            found[0].text = new
    return make_score(parts, NAMES, ABBREVIATIONS, TITLE, COMPOSER)
