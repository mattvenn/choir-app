"""When each song's music was last changed, for the printouts' footers: the
date of the last commit that changed any of its built scores in
player/static/scores/ (so a correction to its notes, words or repeats counts,
whatever source it came from). Written when the site is deployed (see
.github/workflows/pages.yml), which needs the whole git history.

    python player/dates.py player/static/scores/dates.json
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCORES = ROOT / "player/static/scores"


def last_changed(song: str) -> str:
    """The date (YYYY-MM-DD) of the last commit to change `song`'s scores:
    <song>.*, and its other versions <song>-short.* and <song>-print.*."""
    files = [str(p.relative_to(ROOT)) for p in SCORES.iterdir()
             if p.stem == song or p.stem.startswith(f"{song}-")]
    return subprocess.run(["git", "log", "-1", "--format=%cs", "--", *files], cwd=ROOT,
                          capture_output=True, text=True, check=True).stdout.strip()


def main() -> None:
    songs = [s["id"] for s in json.loads((SCORES / "index.json").read_text())]
    Path(sys.argv[1]).write_text(json.dumps({song: last_changed(song) for song in songs}))


if __name__ == "__main__":
    main()
