"""Shalala-Bon nadal (D. Basomba), arranged for S, A1, A2 and Baritone.
The score's Alto 1 is the altos' line and Alto 2 the tenors', so they're
named Alto and Tenor.

From the director's MusicXML, exported from Finale 2014 (sources/shalala.musicxml).
The whole song is repeated; build() writes the repeat out, so bar numbers after
13 don't match the score. build_short() is the score as printed, each bar once.
The dynamics, hairpins and "cresc.", marked on the top line only, are shown on
every line (not played). The player ignores the fermatas on the last bar,
and the file's tempo (quarter = 50, for Finale's playback) gives way to the
choir's.

The altos' "Wei-nach-ten" is spelt "Weih-nach-ten", as in the soprano.
"""
from music21 import stream

from scorelib import load_finale, make_score, write_out_repeats

ID = "shalala"
TITLE = "Shalala-Bon nadal"
COMPOSER = "D. Basomba"
TEMPO = 56  # the choir's choice
MY_PART = "Baritone"
NAMES = ["Soprano", "Alto", "Tenor", "Baritone"]
ABBREVIATIONS = ["S", "A", "T", "B"]
ORDER = [*range(1, 14), *range(1, 14)]


def load_parts() -> list[stream.Part]:
    parts = load_finale("shalala.musicxml")
    for part in parts:
        for n in part.recurse().notes:
            for lyric in n.lyrics:
                if lyric.text == "Wei":
                    lyric.text = "Weih"
    return parts


def build() -> stream.Score:
    parts = [write_out_repeats(part, ORDER) for part in load_parts()]
    return make_score(parts, NAMES, ABBREVIATIONS, TITLE, COMPOSER)


def build_short() -> stream.Score:
    return make_score(load_parts(), NAMES, ABBREVIATIONS, TITLE, COMPOSER)


# printed as the score is: build_short(), with its repeat signs
build_print = build_short
