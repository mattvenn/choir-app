"""Scrolling on a phone, sized as an Android phone turned on its side.

Back to the song list from a song goes back to where you were in the list,
with the song you opened where it was on screen, even if the phone was turned
in between. And while a song plays, the next line of the score is on screen
before its first bar starts, so you can read ahead without touching the phone.
"""

from playwright.sync_api import sync_playwright

VOICE = "localStorage.setItem('choir.voice', JSON.stringify('Soprano'))"
PORTRAIT = {"width": 412, "height": 915}
LANDSCAPE = {"width": 915, "height": 412}
SONG_TOP = "id => document.querySelector(`#song-list a[data-song='${id}']`).getBoundingClientRect().top"


def open_list(page, server):
    page.add_init_script(VOICE)
    page.goto(server)
    page.wait_for_function("document.querySelectorAll('#song-list a').length > 0")


def scroll_list_to(page, song, top):
    """Scroll the list so `song` is `top` pixels down the screen."""
    page.evaluate(f"id => window.scrollBy(0, ({SONG_TOP})(id) - {top})", song)
    page.wait_for_timeout(200)


def back_home_lands_on(page, song, turn_to=None):
    """Open `song`, scroll down its score, maybe turn the phone, and go home:
    where the song's link ends up on screen."""
    page.click(f"#song-list a[data-song='{song}']")
    page.wait_for_function(f"songId === '{song}' && !loading")
    if turn_to:
        page.set_viewport_size(turn_to)
        page.wait_for_timeout(500)  # the score is redrawn after a resize
    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    page.wait_for_timeout(200)
    page.click("#home-button")
    page.wait_for_timeout(200)
    return page.evaluate(SONG_TOP, song)


def test_back_home_keeps_place_in_list(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport=LANDSCAPE)
        open_list(page, server)
        scroll_list_to(page, "shalala", 150)
        before = page.evaluate(SONG_TOP, "shalala")
        assert abs(back_home_lands_on(page, "shalala") - before) < 2
        browser.close()


def test_back_home_keeps_place_after_turning_phone(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport=PORTRAIT)
        open_list(page, server)
        scroll_list_to(page, "triste", 200)
        before = page.evaluate(SONG_TOP, "triste")
        assert abs(back_home_lands_on(page, "triste", turn_to=LANDSCAPE) - before) < 2
        browser.close()


# Each time the highlight starts a new line, notes whether that whole line
# was already on screen, below the sticky header.
RECORD_LINES = """() => {
window.lines = [];
let lastTop = null;
const shownBar = showBar;
showBar = index => {
  const box = barBox(index);
  if (transport.state === "started" && box && lastTop !== null && box.top > lastTop) {
    const header = document.querySelector("header").offsetHeight;
    const top = $("score").getBoundingClientRect().top + box.top;
    lines.push({ index, top, bottom: top + box.height, header, height: innerHeight });
  }
  if (box) lastTop = box.top;
  shownBar(index);
};
}"""


def test_next_line_on_screen_before_it_starts(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport=LANDSCAPE)
        page.add_init_script(VOICE)
        page.goto(f"{server}/#ave")
        page.wait_for_selector("#play:not([disabled])", timeout=60_000)
        page.evaluate(RECORD_LINES)
        page.evaluate("transport.bpm.value = 200")
        page.click("#play")
        page.wait_for_function("lines.length >= 3", timeout=60_000)
        page.click("#play")  # pause
        lines = page.evaluate("lines")
        browser.close()
    for line in lines:
        assert line["top"] >= line["header"] and line["bottom"] <= line["height"], line
