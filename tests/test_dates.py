"""Each printout's footer says when that song's music was last changed: the
date of the last commit that changed its built scores (notes, words, repeats),
which player/dates.py writes to scores/dates.json when the site is deployed.
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
SCORES = ROOT / "player" / "static" / "scores"


def git_date(*paths):
    return subprocess.run(["git", "log", "-1", "--format=%cs", "--", *paths], cwd=ROOT,
                          capture_output=True, text=True, check=True).stdout.strip()


def test_dates_of_each_songs_last_change(tmp_path):
    out = tmp_path / "dates.json"
    subprocess.run([sys.executable, str(ROOT / "player" / "dates.py"), str(out)], check=True)
    dates = json.loads(out.read_text())
    songs = [s["id"] for s in json.loads((SCORES / "index.json").read_text())]
    assert sorted(dates) == sorted(songs)
    for song in songs:
        # every version of the song counts, not another song's whose id starts the same
        files = sorted(str(p.relative_to(ROOT)) for p in SCORES.iterdir()
                       if p.stem == song or p.stem.startswith(f"{song}-"))
        assert dates[song] == git_date(*files), song
    # Boga's print version is new; its other files are older
    assert dates["boga"] == git_date("player/static/scores/boga-print.musicxml")
