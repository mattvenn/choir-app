"""Tapping a bar while the song plays: when the bar playing ends, it goes on
from the bar tapped, so the beat carries on. That has to work in the last
bar too, and in the beat after it, while its last note rings, rather than
the song stopping there.

The phone's sound delay is faked (see test_highlight_sync.py), so the bar
heard is a little behind the bar being worked out, as on a phone.
"""

import pytest
from playwright.sync_api import sync_playwright

from test_highlight_sync import FAKE_LATENCY

# every bar highlighted while playing, in order
RECORD_BARS = """() => {
window.heard = [];
const shownBar = showBar;
showBar = index => {
  if (transport.state === "started") heard.push(index);
  shownBar(index);
};
}"""
LAST = "song.measures.length - 1"


@pytest.fixture
def page(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.add_init_script(FAKE_LATENCY)
        page.add_init_script('localStorage.setItem("choir.voice", \'"Bass"\')')
        page.goto(f"{server}/#ave")
        # the piano samples come from the network
        page.wait_for_selector("#play:not([disabled])", timeout=60_000)
        # twice the score's tempo, to get to the end sooner
        page.evaluate("setTempo(song.tempo * 2)")
        page.evaluate(RECORD_BARS)
        yield page
        browser.close()


def tap(page, index):
    """A tap in the middle of bar `index` (from 0) on the score, as a finger's."""
    box = page.evaluate(f"barBox({index})")
    page.click("#score", position={"x": box["left"] + box["width"] / 2,
                                   "y": box["top"] + box["height"] / 2})


def goes_on_from(page, index):
    """After the jump, bar `index` is heard and the song plays on past it."""
    page.wait_for_function(f"heard.includes({index}) && heard.includes({index + 1})",
                           timeout=15_000)
    assert page.evaluate("transport.state") == "started"
    assert page.evaluate("pendingBar") is None


def test_tap_back_mid_song(page):
    # what already works: playing from bar 10, a tap on bar 3 goes there next
    tap(page, 9)
    page.wait_for_function("heard.includes(9)")
    tap(page, 2)
    assert page.evaluate("pendingBar") == 2
    goes_on_from(page, 2)


def test_tap_back_in_the_last_bar(page):
    tap(page, page.evaluate(LAST))
    page.wait_for_function(f"heard.includes({LAST})")
    tap(page, 2)
    goes_on_from(page, 2)


def test_tap_back_while_the_last_note_rings(page):
    # the beat after the last bar, before the song stops: on a phone, with
    # the sound behind, this is still the last bar being heard
    tap(page, page.evaluate(LAST))
    page.wait_for_function("transport.ticks > barTicks[barTicks.length - 1]")
    tap(page, 2)
    goes_on_from(page, 2)
