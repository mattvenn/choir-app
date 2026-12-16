"""Double-tapping play plays on a loop: at the end of the last bar it goes back
to bar 1 and carries on in time, as at a repeat sign, until play is tapped
again (pause) or stop. The play button shows looping arrows meanwhile.
One tap plays once through, as before.

The phone's sound delay is faked (see test_highlight_sync.py), as on a phone.
"""

import pytest
from playwright.sync_api import sync_playwright

from test_highlight_sync import FAKE_LATENCY
from test_jump import RECORD_BARS, tap

LAST = "song.measures.length - 1"
SHOWN = """[...document.querySelectorAll('#play path')]
  .filter(p => getComputedStyle(p).display !== 'none').map(p => p.getAttribute('class'))"""


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        yield browser
        browser.close()


def open_song(browser, server, lang="en"):
    page = browser.new_page()
    page.add_init_script(FAKE_LATENCY)
    page.add_init_script('localStorage.setItem("choir.voice", \'"Bass"\')')
    page.goto(f"{server}/?lang={lang}#ave")
    # the piano samples come from the network
    page.wait_for_selector("#play:not([disabled])", timeout=60_000)
    # twice the score's tempo, to get to the end sooner
    page.evaluate("setTempo(song.tempo * 2)")
    page.evaluate(RECORD_BARS)
    return page


def near_the_end(page):
    """Go on from the bar before last, as a tap there would."""
    last = page.evaluate(LAST)
    tap(page, last - 1)
    page.wait_for_function(f"heard.includes({last - 1})")
    return last


def test_double_tap_loops(browser, server):
    page = open_song(browser, server)
    page.dblclick("#play")
    page.wait_for_function("transport.state === 'started'")
    assert page.evaluate(SHOWN) == ["icon-loop"]
    assert page.get_attribute("#play", "aria-label") == "Playing on a loop. Tap to pause."
    last = near_the_end(page)
    # the last bar, then back to the start and on
    page.wait_for_function(f"heard.includes({last}) && heard.lastIndexOf(1) > heard.indexOf({last})",
                           timeout=20_000)
    heard = page.evaluate("heard")
    assert heard[heard.index(last) + 1] == 0
    assert page.evaluate("transport.state") == "started"
    assert page.evaluate(SHOWN) == ["icon-loop"]
    # and round again
    page.evaluate("heard = []")
    near_the_end(page)
    page.wait_for_function("heard.includes(1)", timeout=20_000)
    page.close()


def test_one_tap_plays_once(browser, server):
    page = open_song(browser, server)
    page.click("#play")
    page.wait_for_function("transport.state === 'started'")
    assert page.evaluate(SHOWN) == ["icon-pause"]
    near_the_end(page)
    page.wait_for_function("transport.state === 'stopped'", timeout=20_000)
    assert page.evaluate("heard.filter(b => b === 0).length") <= 1
    assert page.evaluate(SHOWN) == ["icon-play"]
    page.close()


def test_slow_taps_pause(browser, server):
    # a tap, then another a moment later, is play then pause
    page = open_song(browser, server)
    page.click("#play")
    page.wait_for_timeout(800)
    page.click("#play")
    assert page.evaluate("transport.state") == "paused"
    assert page.evaluate(SHOWN) == ["icon-play"]
    page.close()


@pytest.mark.parametrize("button, state", [("#play", "paused"), ("#stop", "stopped")])
def test_tap_ends_the_loop(browser, server, button, state):
    page = open_song(browser, server)
    page.dblclick("#play")
    page.wait_for_function("transport.state === 'started'")
    page.click(button)
    assert page.evaluate("transport.state") == state
    assert page.evaluate(SHOWN) == ["icon-play"]
    # playing again with one tap (not straight after, which is a double tap)
    # plays once through
    page.wait_for_timeout(600)
    page.click("#play")
    page.wait_for_function("transport.state === 'started'")
    assert page.evaluate(SHOWN) == ["icon-pause"]
    near_the_end(page)
    page.wait_for_function("transport.state === 'stopped'", timeout=20_000)
    page.close()


def test_double_tap_while_playing(browser, server):
    # playing already: pause and straight back on, on a loop
    page = open_song(browser, server)
    page.click("#play")
    page.wait_for_timeout(800)
    page.dblclick("#play")
    page.wait_for_timeout(200)
    assert page.evaluate("transport.state") == "started"
    assert page.evaluate(SHOWN) == ["icon-loop"]
    page.close()


def test_double_tap_in_the_last_bar(browser, server):
    page = open_song(browser, server)
    page.click("#play")
    last = near_the_end(page)
    page.wait_for_function(f"heard.includes({last})")
    page.dblclick("#play")
    page.wait_for_function(f"heard.lastIndexOf(1) > heard.indexOf({last})", timeout=20_000)
    assert page.evaluate("transport.state") == "started"
    page.close()


def test_spanish(browser, server):
    page = open_song(browser, server, "es")
    page.dblclick("#play")
    page.wait_for_function("transport.state === 'started'")
    assert page.get_attribute("#play", "aria-label") == "Reproduciendo en bucle. Toca para pausar."
    page.close()


def test_double_tap_doesnt_zoom(browser, server):
    page = open_song(browser, server)
    assert page.evaluate("getComputedStyle($('play')).touchAction") == "manipulation"
    page.close()


@pytest.mark.parametrize("lang, said", [("en", "Double-tap play"), ("es", "Toca dos veces")])
def test_help_explains_the_loop(browser, server, lang, said):
    # the play button's picture has play, pause and loop in it: the help's play
    # line shows only play, and the loop has a line of its own, with its arrows
    page = browser.new_page()
    page.add_init_script('localStorage.setItem("choir.voice", \'"Bass"\')')
    page.goto(f"{server}/?lang={lang}")
    page.click("#help-button")
    rows = page.evaluate("""[...document.querySelectorAll('#help-controls li')].map(li =>
      [[...li.querySelectorAll('path')].map(p => p.getAttribute('class')), li.textContent])""")
    play = [r for r in rows if "icon-play" in r[0]]
    loop = [r for r in rows if "icon-loop" in r[0]]
    assert len(play) == 1 and play[0][0] == ["icon-play"]
    assert len(loop) == 1 and loop[0][0] == ["icon-loop"]
    assert said in loop[0][1]
    assert said not in play[0][1]
    page.close()
