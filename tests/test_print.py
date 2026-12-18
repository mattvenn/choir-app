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


@pytest.mark.parametrize("repeats", ["true", "false"])
@pytest.mark.parametrize("song, drawn", [("boga", "boga-print"), ("shalala", "shalala-short"),
                                         ("foc", "foc")])
def test_prints_the_score_as_written_whatever_the_repeats_button(page, repeats, song, drawn):
    # see test_print_repeats.py for what each song's score for printing has
    page.evaluate(f"$('repeats').setAttribute('aria-pressed', '{repeats}')")
    asked = []
    page.on("request", lambda r: asked.append(r.url.split("/")[-1].split("?")[0]))
    pdf(page, [song])
    assert [a for a in asked if a.endswith(".musicxml")] == [f"{drawn}.musicxml"]


def test_repeat_marks_print_on_every_part(page):
    # Esa estrella's Fine and D.C. al Fine are only on the top line in the
    # director's file; the Soprano 2 (the altos') printout has them too
    everything = "\n".join(text(pdf(page, ["esa"])))
    assert "Soprano 2" in everything and "Soprano 1" not in everything
    assert "D.C. al Fine" in everything
    assert everything.count("Fine") >= 3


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


def sizes(reader):
    """Each piece of text in the PDF, with its size as printed."""
    found = []
    for page in reader.pages:
        def visit(text, cm, tm, font, size):
            if text.strip():
                found.append((text.strip(), abs(size * tm[3] * cm[3])))
        page.extract_text(visitor_text=visit)
    return found


def test_all_text_readable(page):
    # OSMD gives some sizes in points ("12pt"), which came out as nothing:
    # Esa estrella's Fine, D.C. al Fine and ending numbers were invisible
    found = sizes(pdf(page, ["esa"]))
    assert [t for t, _ in found if t in ("Fine", "D.C. al Fine")] == [
        "Fine", "D.C. al Fine", "Fine"]
    tiny = [(t, s) for t, s in found if s < 4]
    assert not tiny


@pytest.mark.parametrize("song", ["foc", "ave", "hacia", "boga"])
@pytest.mark.parametrize("voice", ["Soprano", "Alto", "Tenor", "Bass"])
def test_short_songs_fit_one_page(page, song, voice):
    # they used to spill a line onto a second page; tighter spacing, and
    # shrinking a little where that saves a page, keeps them on one sheet
    assert len(pdf(page, [song], voice=voice).pages) == 1


def test_long_songs_not_shrunk_to_fit(page):
    # Triste reloj can't fit on one page at a readable size: shrinking stops
    # at 85%, so it stays on several pages with its words at least 85% of the
    # size of Ave Verum's (whose Alto part fits one page at full size); the
    # words of loud and quiet marks ("cresc", "poco") are bigger, so they're left out
    marks = {"cresc", "poco", "sotto", "voce", "dim"}

    def word_size(reader):
        return max(s for t, s in sizes(reader)
                   if t.isalpha() and len(t) > 2 and t[0].islower() and t not in marks)
    triste = pdf(page, ["triste"])
    assert len(triste.pages) >= 2
    assert word_size(triste) >= 0.85 * word_size(pdf(page, ["ave"])) - 0.01


@pytest.mark.parametrize("lang, said", [("en", "Music updated 7 November 2026"),
                                        ("es", "Música actualizada el 7 de noviembre de 2026")])
def test_footer_says_when_the_music_last_changed(browser, server, lang, said):
    # dates.json is written when the site is deployed (player/dates.py)
    page = alto(browser)
    page.route("**/scores/dates.json*", lambda route: route.fulfill(json={"foc": "2026-11-07"}))
    page.goto(f"{server}/?lang={lang}")
    page.wait_for_selector("#song-list a")
    for n, page_text in enumerate(text(pdf(page, ["foc"])), 1):
        assert f"Foc de Nadal · Alto · {n}/" in page_text
        assert said in page_text
    page.close()


def test_footer_without_dates(page):
    # run locally there's no dates.json: the footer leaves the date out
    pages = text(pdf(page, ["foc"]))
    assert "Foc de Nadal · Alto · 1/1" in pages[0]
    assert "updated" not in pages[0] and "actualizada" not in pages[0]
