"""While a song plays, the screen is kept on (the Screen Wake Lock API), so the
phone doesn't go to sleep and stop the music during a long practice or the
loop. Pausing, stopping or the song ending lets it sleep again. The phone
drops the lock when the app goes to the background; it's taken again when the
app comes back while still playing. Phones without the API play as before.

The phone's wake lock is faked: headless Chromium has no screen to keep on.
"""

import pytest
from playwright.sync_api import sync_playwright

# records each lock asked for; the phone can drop one (`drop`), as when the
# app goes to the background
FAKE_WAKE_LOCK = """
window.locks = [];
Object.defineProperty(navigator, "wakeLock", { value: { request: async type => {
  const lock = new EventTarget();
  Object.assign(lock, { type, released: false });
  lock.release = async () => {
    if (lock.released) return;
    lock.released = true;
    lock.dispatchEvent(new Event("release"));
  };
  locks.push(lock);
  return lock;
} } });
"""
HELD = "locks.filter(l => !l.released).map(l => l.type)"
LAST = "song.measures.length - 1"


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        yield browser
        browser.close()


def open_song(browser, server, script=FAKE_WAKE_LOCK):
    page = browser.new_page()
    page.add_init_script(script)
    page.add_init_script('localStorage.setItem("choir.voice", \'"Bass"\')')
    page.goto(f"{server}/#ave")
    # the piano samples come from the network
    page.wait_for_selector("#play:not([disabled])", timeout=60_000)
    return page


def held(page):
    page.wait_for_timeout(100)  # the request is async
    return page.evaluate(HELD)


def test_screen_kept_on_while_playing(browser, server):
    page = open_song(browser, server)
    assert held(page) == []
    page.click("#play")
    assert held(page) == ["screen"]
    page.wait_for_timeout(500)  # a tap straight after would be a double tap
    page.click("#play")  # pause
    assert held(page) == []
    page.wait_for_timeout(500)
    page.click("#play")
    assert held(page) == ["screen"]
    page.click("#stop")
    assert held(page) == []
    page.close()


def test_let_go_when_the_song_ends(browser, server):
    page = open_song(browser, server)
    page.evaluate(f"seek({LAST})")
    page.wait_for_function("transport.state === 'started'")
    assert held(page) == ["screen"]
    page.wait_for_function("transport.state === 'stopped'", timeout=30_000)
    assert held(page) == []
    page.close()


def test_taken_again_back_from_the_background(browser, server):
    page = open_song(browser, server)
    page.click("#play")
    assert held(page) == ["screen"]
    # the phone drops it as the app goes to the background, and the app comes back
    page.evaluate("locks[0].release()")
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    assert held(page) == ["screen"]
    # stopped, coming back doesn't take it
    page.click("#stop")
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    assert held(page) == []
    page.close()


def test_one_lock_however_often_play_is_pressed(browser, server):
    page = open_song(browser, server)
    page.click("#play")
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    page.evaluate("seek(3)")
    assert held(page) == ["screen"]
    page.close()


@pytest.mark.parametrize("script", [
    'Object.defineProperty(navigator, "wakeLock", { value: undefined });',
    # refused, as by a phone in low power mode
    'Object.defineProperty(navigator, "wakeLock", { value: { request: async () => { throw new DOMException("no", "NotAllowedError"); } } });',
])
def test_plays_without_it(browser, server, script):
    page = open_song(browser, server, script)
    errors = []
    page.on("pageerror", lambda e: errors.append(e))
    page.click("#play")
    page.wait_for_function("transport.state === 'started' && transport.ticks > 0")
    page.click("#stop")
    assert errors == []
    page.close()


def test_kept_on_while_looping(browser, server):
    page = open_song(browser, server)
    page.dblclick("#play")
    assert held(page) == ["screen"]
    page.click("#play")
    assert held(page) == []
    page.close()
