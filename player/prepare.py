"""Build the player's score files, for every song in songs/.

For each song writes
  player/static/scores/<id>.musicxml  (drawn by OpenSheetMusicDisplay)
  player/static/scores/<id>.json      (note events played by the browser piano)
plus <id>-short.musicxml/.json, each bar once, for songs whose repeats are
written out, <id>-print.musicxml, the score as the director's original prints
it (repeat signs, endings, D.C.), for songs with repeats whose other versions
don't show them, and player/static/scores/index.json listing the songs.

    .venv/bin/python player/prepare.py
"""
import json
import re
from pathlib import Path

from music21 import converter, stream

from scorelib import check, events
from songs import adeste, agnus, ave, boga, esa, foc, hacia, ich, miserere, no, shalala, triste, wellcome

# in the order listed; the main choir's first, then each other group's
SONGS = [foc, ave, no, boga, adeste, shalala, miserere, hacia, triste, ich, wellcome, agnus, esa]
OUT = Path(__file__).resolve().parent / "static/scores"


def reproducible(musicxml: str) -> str:
    """The scores are committed and CI checks they're up to date, so a rebuild
    must give the same file: drop the date and renumber music21's random part
    and instrument ids (P1, P2, ..., I1, I2, ... in order of appearance)."""
    musicxml = re.sub(r"\s*<encoding-date>.*?</encoding-date>", "", musicxml)
    new_ids: dict[str, str] = {}

    def renumber(m: re.Match) -> str:
        tag, old = m.groups()
        if old not in new_ids:
            kind = "P" if tag.endswith("part") else "I"
            count = sum(v.startswith(kind) for v in new_ids.values())
            new_ids[old] = f"{kind}{count + 1}"
        return f'<{tag} id="{new_ids[old]}"'

    tags = "score-part|part|score-instrument|midi-instrument|instrument"
    return re.sub(rf'<({tags}) id="([^"]+)"', renumber, musicxml)


def write_score(name: str, score: stream.Score) -> stream.Score:
    """Write <name>.musicxml; the score as read back from it."""
    xml = OUT / f"{name}.musicxml"
    score.write("musicxml", fp=str(xml))
    xml.write_text(reproducible(xml.read_text()))
    # re-read so bar offsets reflect any fixed durations
    score = converter.parse(str(xml))
    check(score)
    return score


def write(song, name: str, score: stream.Score) -> None:
    score = write_score(name, score)
    data = {"title": song.TITLE, "tempo": song.TEMPO, "myPart": song.MY_PART,
            **events(score)}
    # with the repeats written out, which printed bar each bar is, so practice
    # on a bar counts for it in both versions; otherwise bar i is printed bar i
    if name == song.ID and hasattr(song, "ORDER"):
        data["printedBars"] = song.ORDER
    # a version without repeats that leaves out bars (first endings) says which it has
    if name != song.ID and hasattr(song, "SHORT_ORDER"):
        data["printedBars"] = song.SHORT_ORDER
    (OUT / f"{name}.json").write_text(json.dumps(data))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    index = []
    for song in SONGS:
        print(song.TITLE)
        write(song, song.ID, song.build())
        entry = {"id": song.ID, "title": song.TITLE}
        # songs for another group than the main choir are listed under its name
        if hasattr(song, "GROUP"):
            entry["group"] = song.GROUP
        # the player's "no repeats" checkbox switches to this version
        if hasattr(song, "build_short"):
            print("  without repeats:")
            write(song, f"{song.ID}-short", song.build_short())
            entry["short"] = True
        # printing your parts draws the score as the original prints it: a
        # version of its own, or the one without repeats where that's it
        if hasattr(song, "build_print"):
            if song.build_print is getattr(song, "build_short", None):
                entry["print"] = f"{song.ID}-short"
            else:
                print("  for printing:")
                write_score(f"{song.ID}-print", song.build_print())
                entry["print"] = f"{song.ID}-print"
        index.append(entry)
    (OUT / "index.json").write_text(json.dumps(index))
    print(f"wrote {len(SONGS)} songs to {OUT}")


if __name__ == "__main__":
    main()
