"""The home page's "Print music": a panel with a tick box for each song, the
songs coming up ticked to start with, and your ticks remembered. "Make PDF"
makes one PDF of your part in each ticked song; "Save PDF" then shares it
where the phone can (an iPhone home screen app can't download), or downloads it.
"""

import json

import pytest
from playwright.sync_api import sync_playwright

UPCOMING = ["hacia", "foc", "ave"]
TICKED = "[...document.querySelectorAll('#print-list input:checked')].map(i => i.value)"
LISTED = "[...document.querySelectorAll('#print-list input')].map(i => i.value)"
SONG_LIST = "[...document.querySelectorAll('#song-list a')].map(a => a.dataset.song)"


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        yield browser
        browser.close()


def home(browser, server, lang="en", voice="Alto", stored=None, share=False):
    context = browser.new_context(accept_downloads=True)
    page = context.new_page()
    if voice:
        page.add_init_script(f'localStorage.setItem("choir.voice", \'"{voice}"\')')
    else:
        page.add_init_script('localStorage.setItem("choir.director", "true")')
    if stored is not None:
        page.add_init_script(
            f"localStorage.setItem('choir.printSongs', {json.dumps(json.dumps(stored))})")
    if share:
        # a phone's share sheet: records what it's given
        page.add_init_script("""
          navigator.canShare = data => Boolean(data.files);
          navigator.share = async data => { window.shared = data.files.map(f => [f.name, f.type, f.size]); };
        """)
    page.route("**/upcoming.json*", lambda route: route.fulfill(json=UPCOMING))
    page.goto(f"{server}/?lang={lang}")
    page.wait_for_selector("#song-list a.upcoming")
    return page


def open_panel(page):
    page.click("#print-button")
    page.wait_for_selector("#print[open]")


def make(page):
    page.click("#print-make")
    page.wait_for_selector("#print-save:not([hidden])", timeout=60_000)


@pytest.mark.parametrize("lang, button, make_label, save_label", [
    ("en", "Print music", "Make PDF", "Save PDF"),
    ("es", "Imprimir partituras", "Crear PDF", "Guardar PDF"),
])
def test_panel_lists_every_song_with_upcoming_ticked(browser, server, lang, button, make_label,
                                                     save_label):
    page = home(browser, server, lang)
    assert page.text_content("#print-button") == button
    open_panel(page)
    assert page.evaluate(LISTED) == page.evaluate(SONG_LIST)
    assert sorted(page.evaluate(TICKED)) == sorted(UPCOMING)
    assert page.text_content("#print-make") == make_label
    assert page.text_content("#print-save") == save_label
    # the other group's songs come under its name, as in the song list
    assert "Jóvenes" in page.text_content("#print-list")
    page.close()


def test_ticks_remembered(browser, server):
    page = home(browser, server)
    open_panel(page)
    page.click("#print-none")
    assert page.evaluate(TICKED) == []
    assert page.is_disabled("#print-make")
    page.check("#print-list input[value=boga]")
    page.check("#print-list input[value=esa]")
    page.reload()
    page.wait_for_selector("#song-list a.upcoming")
    open_panel(page)
    assert page.evaluate(TICKED) == ["boga", "esa"]
    page.click("#print-all")
    assert page.evaluate(TICKED) == page.evaluate(LISTED)
    page.close()


def test_make_and_download(browser, server):
    page = home(browser, server, stored=["foc", "ave"])
    open_panel(page)
    calls = []
    page.expose_function("seen", lambda ids: calls.append(ids))
    page.evaluate("""() => { const real = partsPdf;
      partsPdf = (ids, options) => { seen(ids); return real(ids, options); }; }""")
    make(page)
    # in the song list's order, not the order ticked
    assert calls == [["foc", "ave"]]
    assert "pages" in page.text_content("#print-status")
    with page.expect_download() as download:
        page.click("#print-save")
    assert download.value.suggested_filename == "Choir Practice - Alto.pdf"
    assert download.value.path().read_bytes().startswith(b"%PDF")
    # a change of ticks needs a new PDF
    page.uncheck("#print-list input[value=ave]")
    assert page.is_hidden("#print-save")
    make(page)
    with page.expect_download() as download:
        page.click("#print-save")
    assert download.value.suggested_filename == "Foc de Nadal - Alto.pdf"
    page.close()


def test_phone_shares_the_pdf(browser, server):
    page = home(browser, server, stored=["ave"], share=True)
    open_panel(page)
    make(page)
    page.click("#print-save")
    page.wait_for_function("window.shared")
    [(name, kind, size)] = page.evaluate("window.shared")
    assert (name, kind) == ("Ave Verum Corpus - Alto.pdf", "application/pdf")
    assert size > 1000
    page.close()


def test_director_prints_full_scores(browser, server):
    page = home(browser, server, voice=None, stored=["ave"])
    open_panel(page)
    assert page.text_content("#print h2") == "Print full scores"
    page.evaluate("""() => { const real = partsPdf;
      partsPdf = async (ids, options) => { window.options = options; return real(ids, options); }; }""")
    make(page)
    assert page.evaluate("window.options.allParts") is True
    page.close()


def test_your_voice_in_title(browser, server):
    page = home(browser, server, lang="es", voice="Tenor")
    open_panel(page)
    assert page.text_content("#print h2") == "Imprimir la voz: Tenor"
    page.close()
