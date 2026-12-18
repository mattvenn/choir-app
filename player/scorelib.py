"""Helpers for building the player's scores with music21."""
import bisect
import copy
import re
from pathlib import Path

from music21 import (bar, clef, converter, dynamics, expressions, key, layout, metadata, meter,
                     note, repeat, spanner, stream, tempo)

SOURCES = Path(__file__).resolve().parent / "sources"


def load_abc(name: str) -> stream.Part:
    """One part from an ABC transcription in player/sources/."""
    part = converter.parse(str(SOURCES / name)).parts[0]
    # the ABC import numbers bars from 0; tempo comes from the song instead
    for m in part.getElementsByClass(stream.Measure):
        m.number += 1
    for mark in part.recurse().getElementsByClass(tempo.MetronomeMark):
        mark.activeSite.remove(mark)
    return part


def load_finale(name: str, tempo_changes: bool = False) -> list[stream.Part]:
    """The parts of a MusicXML file the director exported from Finale, in
    player/sources/, without what the player ignores: tempo (the song sets it)
    and text other than "cresc." and "dim.". With `tempo_changes` the tempo
    marks stay, and the player follows them relative to the first (see events).
    The loud and quiet marks stay, to be shown (the player doesn't play them):
    where only the top line has them, they're copied to every line."""
    parts = list(converter.parse(str(SOURCES / name)).parts)
    for part in parts:
        ignored = [t for t in part.recurse().getElementsByClass(expressions.TextExpression)
                   if not LOUDNESS_WORDS.match(t.content)]
        if not tempo_changes:
            ignored += list(part.recurse().getElementsByClass(tempo.MetronomeMark))
        part.remove(ignored, recurse=True)
        for n in part.recurse().notes:
            # Finale marks where a held syllable ends with a lyric of its own,
            # which comes in with no text, and sometimes writes a lyric twice
            lyrics = []
            for lyric in n.lyrics:
                if lyric.text and not any(l.text == lyric.text for l in lyrics):
                    lyrics.append(lyric)
            # the tie of an elision ("su‿os") comes out as a capital I
            for lyric in lyrics:
                lyric.text = re.sub(r"(?<=[a-zñáéíóú])I(?=[a-zñáéíóú])", "‿", lyric.text)
            n.lyrics = lyrics
    loudness_on_every_part(parts)
    return parts


# text that says to get louder or quieter, kept with the dynamics
LOUDNESS_WORDS = re.compile(r"^\s*(cresc|decresc|dim)", re.IGNORECASE)


def loudness_marks(part: stream.Part) -> tuple[list, list]:
    """A part's dynamics and "cresc."/"dim." text, and its hairpins."""
    marks = [d for d in part.recurse().getElementsByClass([dynamics.Dynamic, expressions.TextExpression])
             if isinstance(d, dynamics.Dynamic) or LOUDNESS_WORDS.match(d.content)]
    return marks, list(part.spanners.getElementsByClass(dynamics.DynamicWedge))


def bar_and_offset(el) -> tuple[int, float]:
    """The bar number something is in, and where in the bar."""
    m = el.getContextByClass(stream.Measure)
    return m.number, float(el.getOffsetInHierarchy(m))


def loudness_on_every_part(parts: list[stream.Part]) -> None:
    """The director sometimes marks loud and quiet on the top line only, for
    everyone: a part with no marks of its own gets the top line's, so a part
    printed on its own has them. Each goes on the part's own note or rest
    where it starts or just after, as its notes don't start where the top
    line's do (a hairpin runs to its note or rest where the top line's ends)."""
    top = parts[0]
    marks, wedges = loudness_marks(top)
    for part in parts[1:]:
        if any(loudness_marks(part)):
            continue
        sounds = [(float(n.getOffsetInHierarchy(part)), n) for n in part.recurse().notesAndRests]

        def from_(el):
            when = float(el.getOffsetInHierarchy(top))
            return next((n for at, n in sounds if at >= when), sounds[-1][1])

        def to(el):
            when = float(el.getOffsetInHierarchy(top))
            return [n for at, n in sounds if at <= when][-1]

        for mark in marks:
            number, offset = bar_and_offset(from_(mark))
            part.measure(number).insert(offset, copy.deepcopy(mark))
        for wedge in wedges:
            first, last = from_(wedge.getFirst()), to(wedge.getLast())
            if last.getOffsetInHierarchy(part) < first.getOffsetInHierarchy(part):
                last = first
            part.insert(0, type(wedge)(first, last))


def add_loudness(part: stream.Part, marks: str) -> None:
    """Loud and quiet marks for a hand transcription, shown (not played), one
    per line: "3:1 p" puts p at bar 3, beat 1 (in quarter notes); "11:1-11:5 <"
    is a hairpin getting louder from there to the end of bar 11 (">" quieter);
    anything else ("30:1 cresc", "3:1 sotto voce") is written as text."""
    def at(place: str, end: bool = False):
        """The note or rest that starts there (for a hairpin's end, the one
        sounding there), or a point in the bar if one is part way through."""
        number, beat = place.split(":")
        m, offset = part.measure(int(number)), float(beat) - 1
        sounds = list(m.notesAndRests)
        if end:
            return [n for n in sounds if n.offset < offset][-1]
        here = [n for n in sounds if n.offset == offset]
        if here:
            return here[0]
        anchor = spanner.SpannerAnchor()
        m.insert(offset, anchor)
        return anchor

    for line in filter(None, (line.strip() for line in marks.splitlines())):
        place, what = line.split(maxsplit=1)
        if what in ("<", ">"):
            start, end = place.split("-")
            wedge = dynamics.Crescendo if what == "<" else dynamics.Diminuendo
            part.insert(0, wedge(at(start), at(end, end=True)))
            continue
        number, beat = place.split(":")
        if re.fullmatch("[pmf]+", what):
            mark = dynamics.Dynamic(what)
        else:
            mark = expressions.TextExpression(what)
            mark.style.fontStyle = "italic"
        mark.placement = "above"  # as the PDF prints them, above the notes
        part.measure(int(number)).insert(float(beat) - 1, mark)


def to_tenor_clef(part: stream.Part) -> None:
    """Transcribed at written pitch in treble clef: sound an octave lower, show treble-8vb."""
    part.transpose(-12, inPlace=True)
    for c in list(part.recurse().getElementsByClass(clef.Clef)):
        c.activeSite.replace(c, clef.Treble8vbClef())


def write_out_repeats(part: stream.Part, order: list[int], renumber: bool = True) -> stream.Part:
    """The player plays straight through, so repeats are written out: a new part
    with the bars numbered `order` in that order, renumbered from 1 unless
    `renumber` is false (bars are left out, but none comes twice)."""
    bars = {m.number: m for m in part.getElementsByClass(stream.Measure)}
    out = stream.Part()
    offset = 0.0
    shown = {}  # the clef, key, time and tempo in force, by kind
    copies = []  # the bars written out, in order
    for number, n in enumerate(order, 1):
        m = copy.deepcopy(bars[n])
        copies.append(m)
        if renumber:
            m.number = number
        # a repeated bar would show the clef, key, time and tempo again; only a change shows
        for kind in (clef.Clef, key.KeySignature, meter.TimeSignature, tempo.MetronomeMark):
            for el in list(m.getElementsByClass(kind)):
                if repr(el) == shown.get(kind):
                    m.remove(el)
                shown[kind] = repr(el)
        # written out, the repeat signs are wrong
        m.removeByClass(bar.Repeat)
        out.insert(offset, m)
        offset += m.duration.quarterLength
    copy_hairpins(part, bars, order, copies, out)
    return out


def copy_hairpins(part: stream.Part, bars: dict, order: list[int], copies: list,
                  out: stream.Part) -> None:
    """Hairpins belong to the part, not the bar, so a bar's copy doesn't have
    them: each goes from its first to its last bar wherever those bars come
    one after the other in `order`, between the same notes (or points) there."""
    def place(el):
        number, _ = bar_and_offset(el)
        anchors = list(bars[number].recurse().getElementsByClass(
            [note.GeneralNote, spanner.SpannerAnchor]))
        return number, anchors.index(el)

    for wedge in part.spanners.getElementsByClass(dynamics.DynamicWedge):
        (first, start), (last, end) = place(wedge.getFirst()), place(wedge.getLast())
        span = list(range(first, last + 1))
        for i in range(len(order) - len(span) + 1):
            if order[i:i + len(span)] != span:
                continue
            ends = [list(copies[j].recurse().getElementsByClass(
                        [note.GeneralNote, spanner.SpannerAnchor]))[k]
                    for j, k in ((i, start), (i + len(span) - 1, end))]
            out.insert(0, type(wedge)(*ends))


def add_repeats(part: stream.Part, signs: list[str]) -> None:
    """Repeat signs a transcription left out, as printed: "8|:" starts a repeat
    at bar 8, "16:|" ends one after bar 16."""
    for sign in signs:
        m = part.measure(int(sign.strip("|:")))
        if sign.endswith("|:"):
            m.leftBarline = bar.Repeat(direction="start")
        else:
            m.rightBarline = bar.Repeat(direction="end")


def marks_on_every_part(parts: list[stream.Part]) -> None:
    """D.C., Fine and the like, written on one line of the score, go on every
    line, so a part printed on its own has them."""
    for part in parts:
        for mark in part.recurse().getElementsByClass(repeat.RepeatExpression):
            number, offset = mark.activeSite.number, mark.offset
            for other in parts:
                m = other.measure(number)
                if not any(type(r) is type(mark) and r.offset == offset
                           for r in m.getElementsByClass(repeat.RepeatExpression)):
                    m.insert(offset, copy.deepcopy(mark))


def make_score(parts: list[stream.Part], names: list[str], abbreviations: list[str],
               title: str, composer: str) -> stream.Score:
    for part, name, abbr in zip(parts, names, abbreviations, strict=True):
        part.partName, part.partAbbreviation = name, abbr
        part.id = abbr
        # let OSMD lay out the systems itself
        for el in part.recurse().getElementsByClass(layout.LayoutBase):
            el.activeSite.remove(el)
    score = stream.Score(parts)
    score.insert(0, metadata.Metadata(title=title, composer=composer, movementName=title))
    return score



def add_lyrics(part: stream.Part, text: str, verse: int = 1) -> None:
    """Lyrics are written one entry per bar, separated by "|". Each syllable goes
    on the next note that isn't the continuation of a tie: "na-" continues the
    word on the next syllable, "_" holds the previous syllable over this note.
    Verse 2 and up go on further lines under verse 1."""
    bars = [b.split() for b in text.split("|")]
    measures = list(part.getElementsByClass(stream.Measure))
    if len(bars) != len(measures):
        raise ValueError(f"{part.partName}: {len(bars)} bars of lyrics, {len(measures)} in score")
    in_word = False
    for m, syllables in zip(measures, bars):
        sung = [n for n in m.notes if not (n.tie and n.tie.type in ("stop", "continue"))]
        if len(sung) != len(syllables):
            raise ValueError(f"{part.partName} bar {m.number}: {len(sung)} notes, "
                             f"lyrics {syllables}")
        for n, syl in zip(sung, syllables):
            if syl == "_":
                continue
            continues = syl.endswith("-")
            lyric = note.Lyric(syl.rstrip("-"), number=verse)
            lyric.syllabic = ({(False, False): "single", (False, True): "begin",
                               (True, True): "middle", (True, False): "end"}
                              [(in_word, continues)])
            n.lyrics = [lyric] if verse == 1 else n.lyrics + [lyric]
            in_word = continues


def check(score: stream.Score) -> None:
    """Every part has the same bar count and every bar is full."""
    for part in score.parts:
        bars = part.getElementsByClass(stream.Measure)
        bad = [m.number for m in bars if m.duration.quarterLength != m.barDuration.quarterLength]
        print(f"  {part.partName}: {len(bars)} bars" + (f", wrong length: {bad}" if bad else ""))


def events(score: stream.Score) -> dict:
    """Note events per part, in quarter notes at the song's tempo, for the
    browser to play. Where the score has tempo marks, a bar after a change is
    stretched or squeezed to play at its tempo relative to the first mark's."""
    bars = list(score.parts[0].getElementsByClass(stream.Measure))
    starts = [float(m.offset) for m in bars]
    speeds, beats = [], []  # per bar: its tempo relative to the first, and its beat
    first = qpm = None
    time_sig = None
    for m in bars:
        for mark in m.getElementsByClass(tempo.MetronomeMark):
            qpm = mark.getQuarterBPM()
            first = first or qpm
        time_sig = m.timeSignature or time_sig
        speeds.append(qpm / first if qpm else 1.0)
        # for the metronome: 3/4 is 3 beats of 1 quarter, cut time 2 beats of 2,
        # 12/8 4 beats of a dotted quarter
        beats.append([float(time_sig.beatDuration.quarterLength) / speeds[-1], time_sig.beatCount])
    played = [0.0]  # where each bar starts when played, then the end
    for m, speed in zip(bars, speeds):
        played.append(played[-1] + float(m.duration.quarterLength) / speed)

    def when(offset: float) -> float:
        i = max(bisect.bisect_right(starts, offset) - 1, 0)
        return played[i] + (offset - starts[i]) / speeds[i]

    parts = []
    for part in score.parts:
        notes = []
        for n in part.stripTies().flatten().notes:
            start, end = float(n.offset), float(n.offset + n.quarterLength)
            notes += [[p.midi, when(start), when(end) - when(start)] for p in n.pitches]
        parts.append({"name": part.partName, "notes": notes})
    data = {
        "measures": played[:-1],
        "beat": beats[0][0],
        "beatsPerBar": beats[0][1],
        "length": played[-1],
        "parts": parts,
    }
    # where the metre or tempo changes, each bar's beat length and count
    if any(b != beats[0] for b in beats):
        data["bars"] = beats
    return data
