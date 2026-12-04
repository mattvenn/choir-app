"""Miserere (Antonio Lotti), in E minor, for Soprano, Alto, Tenor and Baritone.

From the director's MusicXML, exported from Finale (sources/miserere.musicxml),
which has all four parts; the PDF is the Soprano part only, and the
Soprano's lyrics match it. The whole song, bars 1-28, is repeated: build()
writes the repeat out, so the second time is bars 29-56, and build_short()
sings it once; build_print() is the score as printed, with its repeat signs. The PDF says the repeat is a "Da capo, coro pequeño hasta
secundum magnam" (the small choir sings it up to bar 12); the player plays
all of it both times. The tempo is the file's (quarter = 90; the score has no
marking); the dynamics are shown (not played); the player
ignores "rit.".

Misprints in the lyrics are corrected as the other parts sing them: the
Baritone's "se-cum-dum" (bar 11) is "se-cun-dum", and the Alto's "mul-ti-tu-di-em"
(bars 20-21) is "-di-nem" and "mi-se-re-ti-o-num" (bars 22-23) is "mi-se-ra-ti-o-num".
"""
from music21 import stream

from scorelib import load_finale, make_score, write_out_repeats

ID = "miserere"
TITLE = "Miserere"
COMPOSER = "Antonio Lotti"
TEMPO = 90  # quarter notes per minute, the file's
MY_PART = "Baritone"
NAMES = ["Soprano", "Alto", "Tenor", "Baritone"]
ABBREVIATIONS = ["S", "A", "T", "B"]

ORDER = [*range(1, 29), *range(1, 29)]
# misprints: by part, (bar, old) → new
MISPRINTS = {
    "Alto": {(21, "em"): "nem", (22, "re"): "ra"},
    "Baritone": {(11, "cum"): "cun"},
}


def load_parts() -> list[stream.Part]:
    parts = load_finale("miserere.musicxml")
    for part, name in zip(parts, NAMES, strict=True):
        for (bar, old), new in MISPRINTS.get(name, {}).items():
            found = [l for n in part.measure(bar).notes for l in n.lyrics if l.text == old]
            if len(found) != 1:
                raise ValueError(f"Miserere: {name} bar {bar} has {len(found)} '{old}'")
            found[0].text = new
    return parts


def build() -> stream.Score:
    parts = [write_out_repeats(part, ORDER) for part in load_parts()]
    return make_score(parts, NAMES, ABBREVIATIONS, TITLE, COMPOSER)


def build_short() -> stream.Score:
    parts = [write_out_repeats(part, list(range(1, 29)), renumber=False) for part in load_parts()]
    return make_score(parts, NAMES, ABBREVIATIONS, TITLE, COMPOSER)


def build_print() -> stream.Score:
    return make_score(load_parts(), NAMES, ABBREVIATIONS, TITLE, COMPOSER)
