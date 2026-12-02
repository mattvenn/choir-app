"""Printing your parts: partsPdf draws chosen parts of one or more songs on A4
pages and gives back a PDF, with only those parts, a footer naming the song,
parts and page, and the lyrics as written (elisions too). The player's own
score is left as it was.
"""

import base64
import io

import pytest
from playwright.sync_api import sync_playwright
from pypdf import PdfReader

# partsPdf's PDF, as base64 to come back from the page
PDF = """async ([ids, options]) => {
  const blob = await partsPdf(ids, options);
  const bytes = new Uint8Array(await blob.arrayBuffer());
  let s = ""; for (const b of bytes) s += String.fromCharCode(b);
  return btoa(s);
}"""


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        yield browser
        browser.close()


def alto(browser):
    page = browser.new_page()
    page.add_init_script('localStorage.setItem("choir.voice", \'"Alto"\')')
    return page


@pytest.fixture(scope="module")
def page(browser, server):
    page = alto(browser)
    page.goto(server)
    page.wait_for_selector("#song-list a")
    return page


def pdf(page, ids, **options):
    data = base64.b64decode(page.evaluate(PDF, [ids, options]))
    assert data.startswith(b"%PDF")
    return PdfReader(io.BytesIO(data))


def text(reader):
    return [p.extract_text() for p in reader.pages]


def test_your_voices_part_only(page):
    reader = pdf(page, ["ave"])
    pages = text(reader)
    assert "Ave Verum Corpus" in pages[0]
    assert reader.metadata.title == "Ave Verum Corpus"
    everything = "\n".join(pages)
    assert "Alto" in everything
    for other in ["Soprano", "Tenor", "Bass"]:
        assert other not in everything
    # every page has its footer: song, part, page of pages
    for n, page_text in enumerate(pages, 1):
        assert f"Ave Verum Corpus · Alto · {n}/{len(pages)}" in page_text


@pytest.mark.parametrize("voice, part", [("Soprano", "Soprano"), ("Tenor", "Tenor"),
                                         ("Bass", "Baritone")])
def test_another_voice_finds_its_part(page, voice, part):
    # Foc de Nadal is Soprano, Alto, Tenor, Baritone: the basses sing the Baritone
    pages = text(pdf(page, ["foc"], voice=voice))
    assert f"Foc de Nadal · {part} · 1/" in pages[0]


def test_chosen_parts(page):
    # the parts to print given per song, a flag per part as in `mine`
    pages = text(pdf(page, ["ave"], parts={"ave": [True, False, False, True]}))
    assert "Ave Verum Corpus · Soprano, Bass · 1/" in pages[0]


def test_several_songs_in_one_pdf(page):
    pages = text(pdf(page, ["ave", "foc"]))
    ave = [p for p in pages if "Ave Verum Corpus · Alto" in p]
    foc = [p for p in pages if "Foc de Nadal · Alto" in p]
    assert ave and foc and len(ave) + len(foc) == len(pages)
    # each song's pages are numbered from 1, and it starts on a page of its own
    assert f"1/{len(foc)}" in foc[0]
    assert foc[0].count("Foc de Nadal") == 2  # the title, and the footer


def test_without_repeats_prints_each_bar_once(page):
    asked = []
    page.on("request", lambda r: asked.append(r.url.split("/")[-1].split("?")[0]))
    pdf(page, ["boga"], repeats=False)
    assert "boga-short.musicxml" in asked
    asked.clear()
    pdf(page, ["boga"], repeats=True)
    assert "boga.musicxml" in asked and "boga-short.musicxml" not in asked


def test_elisions_print(page):
    # "no‿hi" in Foc de Nadal: the PDF fonts have no ‿, which came out as "?"
    everything = "\n".join(text(pdf(page, ["foc"])))
    assert "?" not in everything
    assert "no hi" in everything


def test_player_score_left_as_it_was(browser, server):
    page = alto(browser)
    page.goto(f"{server}/#ave")
    page.wait_for_function("songId === 'ave' && !loading")
    drawn = "osmd.Sheet.Instruments.map(i => i.Visible)"
    before = page.evaluate(drawn)
    svgs = page.evaluate("document.querySelectorAll('#score svg').length")
    page.evaluate(PDF, [["foc"], {"voice": "Bass"}])
    assert page.evaluate("songId") == "ave"
    assert page.evaluate(drawn) == before == [False, True, False, False]
    assert page.evaluate("document.querySelectorAll('#score svg').length") == svgs
    assert page.evaluate("document.querySelectorAll('.print-drawing').length") == 0
    page.close()


LYRICS_FIX = ("Object.getPrototypeOf(osmd.graphic.calculator).calculateLyricsPosition"
              ".toString().includes('calculateLyricsExtendsAndDashes(lineEntries)')")


@pytest.mark.parametrize("print_first", [False, True])
def test_hyphens_laid_out_after_lyrics(browser, server, print_first):
    # the player's fix for hyphens carried onto the next line is in place
    # whether a song or a print is drawn first
    page = alto(browser)
    page.goto(server)
    page.wait_for_selector("#song-list a")
    if print_first:
        page.evaluate(PDF, [["ave"], {}])
    page.goto(f"{server}/#ave")
    page.wait_for_function("songId === 'ave' && !loading")
    assert page.evaluate(LYRICS_FIX)
    page.close()
