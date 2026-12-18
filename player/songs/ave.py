"""Ave Verum Corpus K. 618 (Mozart), SATB, Pueri Cantores edition.

All four voices are hand transcriptions of the PDF (Audiveris got too much
wrong); the organ part is left out. The loud and quiet marks are transcribed
from the PDF too, and shown (not played); the player ignores "poco rit.", "a
tempo" and "rit.".
"""
from music21 import meter, stream

from scorelib import add_loudness, add_lyrics, load_abc, make_score, to_tenor_clef

ID = "ave"
TITLE = "Ave Verum Corpus"
COMPOSER = "W. A. Mozart"
TEMPO = 66  # Adagio, quarter = 66 in this edition
MY_PART = "Bass"
NAMES = ["Soprano", "Alto", "Tenor", "Bass"]
ABBREVIATIONS = ["S", "A", "T", "B"]
# transcribed from the PDF, see scorelib.add_lyrics for the format
LYRICS = {
    "Soprano": """ | | A- ve, _ | a- _ ve | ve- _ rum _ | cor- _ pus, | na- tum |
        de Ma- rí- a | vír- _ gi- | ne, | ve- re | pas- _ sum | im- _ mo- | lá- _ tum in |
        cru- | _ ce pro | hó- _ mi- | ne. | | | | Cu- jus |
        la- _ tus | per- _ fo- _ | rá- _ tum | un- da | flu- _ xit et | sán- _ _ gui- | ne, | es- to |
        no- _ bis _ | præ- gu- | stá- _ tum in | mor- | _ tis ex- | á- _ mi- | ne, in | mor- |
        _ | _ _ _ _ | _ _ _ tis ex- | á- _ mi- | ne. | | | """,
    "Alto": """ | | A- ve, | a- ve | ve- _ rum _ | cor- _ pus, | na- tum |
        de Ma- rí- a | vír- _ gi- | ne, | ve- re | pas- sum | im- mo- | lá- _ tum |
        in | cru- ce pro | hó- mi- | ne. | | | | Cu- jus |
        la- tus | per- fo- | rá- _ tum | un- da | flu- _ xit et | sán- _ _ gui- | ne, | es- to |
        no- _ bis _ | præ- gu- | stá- _ tum in | mor- | _ tis ex- | á- _ mi- | ne, | in |
        mor- _ | _ | _ _ tis ex- | á- _ mi- | ne. | | | """,
    "Tenor": """ | | A- ve, | a- ve | ve- rum | cor- pus, | na- tum |
        de Ma- rí- a | vír- gi- | ne, | ve- re | pas- _ sum | im- mo- | lá- _ tum |
        in | cru- ce pro | hó- mi- | ne. | | | | Cu- jus |
        la- tus _ | per- _ _ fo- | rá- _ tum | un- da | flu- _ xit et | sán- _ gui- | ne, | |
        es- to | no- _ bis _ | præ- gu- | stá- _ tum in | mor- tis ex- | á- mi- | ne, | in |
        mor- _ | _ _ _ _ | _ tis ex- | á- _ mi- | ne. | | | """,
    "Bass": """ | | A- ve, | a- ve | ve- rum | cor- pus, | na- tum |
        de Ma- rí- a | vír- gi- | ne, | ve- re | pas- _ sum | im- mo- | lá- _ tum |
        in | cru- ce pro | hó- mi- | ne. | | | | Cu- jus |
        la- _ tus | per- fo- | rá- _ tum | un- da | flu- _ xit et | sán- _ gui- | ne, | |
        es- to | no- _ bis _ | præ- gu- | stá- _ tum in | mor- tis ex- | á- mi- | ne, | in |
        mor- _ | _ | _ tis ex- | á- mi- | ne. | | | """,
}

# transcribed from the PDF, see scorelib.add_loudness for the format: what
# every voice has, then each voice's own
LOUDNESS_ALL = """
    3:1 p
    3:1 sotto voce
    11:1-11:5 <
    12:1-12:5 >
    17:3-18:5 >
    22:1 p
    23:3-23:5 <
    25:3-25:5 >
    26:1-26:5 <
    28:3-29:2 >
    41:1-41:5 >
    42:1 mp
"""
LOUDNESS = {
    # the soprano's diminuendo in bar 14 stops at the mp on its last note
    "Soprano": """13:1-13:5 <
        14:1-14:4 >
        14:4 mp
        30:1 cresc
        31:1 poco
        33:1 a
        34:1 poco
        37:3 mf""",
    "Alto": """13:1-13:5 <
        14:1-14:5 >
        16:3 mp
        30:1 cresc
        31:1 poco
        33:1 a
        34:1 poco
        38:3 mf""",
    "Tenor": """13:1-13:5 <
        14:1-14:5 >
        16:3 mp
        31:1 cresc
        32:1 poco
        33:1 a
        34:1 poco
        38:3 mf""",
    # the basses come in half way through bar 13
    "Bass": """13:3-13:5 <
        14:1-14:5 >
        16:3 mp
        31:1 cresc
        32:1 poco
        33:1 a
        34:1 poco
        38:3 mf""",
}


def build() -> stream.Score:
    parts = [load_abc(f"ave-{voice}.abc") for voice in ("soprano", "alto", "tenor", "bass")]
    to_tenor_clef(parts[2])
    for part in parts:
        for ts in part.recurse().getElementsByClass(meter.TimeSignature):
            ts.symbol = "cut"  # the edition writes alla breve, not 2/2
    # soprano bars 12 and 17 are A, G sharp, G sharp: the ABC has to sharpen
    # the second G too (music21 doesn't carry the sharp on), but the edition
    # doesn't print a second sharp, so hide it
    for bar in (12, 17):
        parts[0].measure(bar).notes.last().pitch.accidental.displayStatus = False
    score = make_score(parts, NAMES, ABBREVIATIONS, TITLE, COMPOSER)
    for part in parts:
        add_lyrics(part, LYRICS[part.partName])
        add_loudness(part, LOUDNESS_ALL + LOUDNESS[part.partName])
    return score
