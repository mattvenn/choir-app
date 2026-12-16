"""The nudge to the other voices' slider: after playing a song on your own 4
times without ever having moved the slider, a hint pointing at it asks if
you'd like to try with the rest of the choir. Yes brings the others in at
25%; Yes or No, it never comes back."""

from playwright.sync_api import sync_playwright

VOICE = "localStorage.setItem('choir.voice', JSON.stringify('Soprano'))"
SHOWN = "!document.getElementById('others-hint').hidden"
STORED = "key => JSON.parse(localStorage.getItem('choir.' + key))"


def open_song(page, server, song="ave", query=""):
    page.goto(f"{server}/{query}#{song}")
    page.wait_for_function(f"songId === '{song}' && !loading")
    page.wait_for_selector("#play:not([disabled])", timeout=60_000)


def play_and_stop(page, times):
    for _ in range(times):
        page.click("#play")
        page.wait_for_function("document.body.classList.contains('playing')")
        page.click("#stop")


def test_hint_after_four_plays_on_your_own(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 915, "height": 412})  # a phone, sideways
        page.add_init_script(VOICE)
        open_song(page, server)
        play_and_stop(page, 3)
        assert not page.evaluate(SHOWN)
        play_and_stop(page, 1)
        page.wait_for_function(SHOWN)
        text = page.inner_text("#others-hint")
        assert "rest of the choir" in text
        # it points at the slider: just below it, and across it
        hint = page.locator("#others-hint").bounding_box()
        slider = page.locator("#others").bounding_box()
        assert slider["y"] + slider["height"] <= hint["y"] < slider["y"] + slider["height"] + 40
        assert hint["x"] < slider["x"] + slider["width"] and hint["x"] + hint["width"] > slider["x"]
        assert hint["x"] >= 0 and hint["x"] + hint["width"] <= 915
        browser.close()


def test_pausing_counts_and_shows_it(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.add_init_script(VOICE)
        page.add_init_script("localStorage.setItem('choir.soloPlays.ave', '3')")
        open_song(page, server)
        page.click("#play")
        page.wait_for_function("document.body.classList.contains('playing')")
        assert not page.evaluate(SHOWN)  # not while singing
        page.wait_for_timeout(500)  # a tap straight after would be a double tap
        page.click("#play")  # pause
        page.wait_for_function(SHOWN)
        browser.close()


def test_yes_brings_the_others_in_and_never_asks_again(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.add_init_script(VOICE)
        open_song(page, server)
        play_and_stop(page, 4)
        page.wait_for_function(SHOWN)
        page.click("#others-hint-yes")
        assert not page.evaluate(SHOWN)
        assert page.input_value("#others") == "25"
        assert page.evaluate(f"({STORED})('others.ave')") == 25
        # and the others are heard at that level (after a short ramp)
        page.wait_for_function("Math.abs(othersGain.gain.value - 0.25) < 0.01")
        # another song, on your own 4 times: no hint
        open_song(page, server, "boga")
        play_and_stop(page, 4)
        page.wait_for_timeout(300)
        assert not page.evaluate(SHOWN)
        browser.close()


def test_no_goes_away_for_good(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.add_init_script(VOICE)
        open_song(page, server)
        play_and_stop(page, 4)
        page.wait_for_function(SHOWN)
        page.click("#others-hint-no")
        assert not page.evaluate(SHOWN)
        assert page.input_value("#others") == "0"
        play_and_stop(page, 2)
        page.reload()
        page.wait_for_function("songId === 'ave' && !loading")
        page.wait_for_selector("#play:not([disabled])", timeout=60_000)
        play_and_stop(page, 1)
        open_song(page, server, "boga")
        play_and_stop(page, 4)
        page.wait_for_timeout(300)
        assert not page.evaluate(SHOWN)
        browser.close()


def test_not_shown_once_the_slider_has_been_moved(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.add_init_script(VOICE)
        open_song(page, server, "boga")
        # moved up and back down again, on another song
        page.fill("#others", "50")
        page.fill("#others", "0")
        open_song(page, server)
        play_and_stop(page, 4)
        page.wait_for_timeout(300)
        assert not page.evaluate(SHOWN)
        browser.close()


def test_not_counted_with_the_others_in(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.add_init_script(VOICE)
        # brought in on this song some other time (e.g. before this hint existed)
        page.add_init_script("localStorage.setItem('choir.others.ave', '40')")
        open_song(page, server)
        play_and_stop(page, 4)
        page.wait_for_timeout(300)
        assert not page.evaluate(SHOWN)
        browser.close()


def test_spanish(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.add_init_script(VOICE)
        page.add_init_script("localStorage.setItem('choir.soloPlays.ave', '4')")
        open_song(page, server, query="?lang=es")
        play_and_stop(page, 1)
        page.wait_for_function(SHOWN)
        assert "resto del coro" in page.inner_text("#others-hint")
        assert page.inner_text("#others-hint-yes") == "Sí"
        assert page.inner_text("#others-hint-no") == "No"
        browser.close()


def test_never_in_the_directors_view(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.add_init_script("localStorage.setItem('choir.soloPlays.ave', '4')")
        open_song(page, server, query="?director")
        play_and_stop(page, 1)
        page.wait_for_timeout(300)
        assert not page.evaluate(SHOWN)
        browser.close()


def test_hidden_on_leaving_the_song(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.add_init_script(VOICE)
        page.add_init_script("localStorage.setItem('choir.soloPlays.ave', '4')")
        open_song(page, server)
        play_and_stop(page, 1)
        page.wait_for_function(SHOWN)
        page.click("#home-button")
        assert not page.evaluate(SHOWN)
        browser.close()
