"""Songs coming up: the songs the director has chosen to practise next, listed
in upcoming.json, are marked in the song list in English and Spanish, and a
missing or empty list marks none."""

import json

from playwright.sync_api import sync_playwright

MARKED = """[...document.querySelectorAll("#song-list a.upcoming")].map(a => a.dataset.song)"""
LABELS = """[...document.querySelectorAll("#song-list a.upcoming .upcoming-tag")].map(s => s.textContent)"""


def open_list(page, server, upcoming, lang="en"):
    if upcoming is None:
        page.route("**/upcoming.json*", lambda route: route.fulfill(status=404))
    else:
        page.route("**/upcoming.json*", lambda route: route.fulfill(
            content_type="application/json", body=json.dumps(upcoming)))
    page.add_init_script("localStorage.setItem('choir.voice', JSON.stringify('Soprano'))")
    page.goto(f"{server}/?lang={lang}")
    page.wait_for_function("document.querySelectorAll('#song-list a').length > 0")


def test_upcoming_songs_marked(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        open_list(page, server, ["ave", "triste"])
        page.wait_for_function("document.querySelectorAll('#song-list a.upcoming').length === 2")
        assert page.evaluate(MARKED) == ["ave", "triste"]
        assert page.evaluate(LABELS) == ["Coming up", "Coming up"]
        # the border is green
        border = page.eval_on_selector('#song-list a[data-song="ave"]', "a => getComputedStyle(a).borderColor")
        r, g, b = map(int, border[border.index("(") + 1:border.index(")")].split(",")[:3])
        assert g > r and g > b
        page.close()

        page = browser.new_page()
        open_list(page, server, ["ave"], lang="es")
        page.wait_for_function("document.querySelectorAll('#song-list a.upcoming').length === 1")
        assert page.evaluate(LABELS) == ["Próximamente"]
        browser.close()


def test_no_upcoming_list(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for upcoming in (None, []):
            page = browser.new_page()
            open_list(page, server, upcoming)
            page.wait_for_timeout(500)
            assert page.evaluate(MARKED) == []
            # the list still works: every song is there
            assert page.evaluate("document.querySelectorAll('#song-list a').length") == 13
            page.close()
        browser.close()
