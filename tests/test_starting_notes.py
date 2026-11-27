"""Starting notes, for the director: an ear button where the singers have the
other voices' slider plays each voice's first note in the song, one at a time,
top voice down to bottom; a voice that comes in late still gets its own first
note, and instruments get none. Tapping it again stops it."""

from playwright.sync_api import sync_playwright

# what the piano is asked to play, and when (in seconds from the first)
SPY = """() => {
  window.heard = [];
  const play = myPiano.triggerAttackRelease.bind(myPiano);
  myPiano.triggerAttackRelease = (note, ...rest) => {
    heard.push([Tone.Frequency(note).toMidi(), performance.now() / 1000]);
    return play(note, ...rest);
  };
}"""
PITCHES = "heard.map(([pitch]) => pitch)"


def open_song(page, server, song, query="?director"):
    page.goto(f"{server}/{query}#{song}")
    page.wait_for_function(f"songId === '{song}' && !loading")
    page.wait_for_selector("#play:not([disabled])", timeout=60_000)
    page.wait_for_selector("#starting-notes:not([disabled])")


def hear(page, count):
    page.evaluate(SPY)
    page.click("#starting-notes")
    page.wait_for_function(f"heard.length >= {count}", timeout=10_000)
    page.wait_for_timeout(1500)  # nothing more after them
    return page.evaluate(PITCHES)


def test_each_voice_top_to_bottom_one_at_a_time(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 915, "height": 412})  # a phone, sideways
        open_song(page, server, "ave")
        assert page.locator("#starting-notes").is_visible()
        assert page.get_attribute("#starting-notes", "aria-pressed") == "false"
        # soprano A4, alto F#4, tenor A3, bass D3
        assert hear(page, 4) == [69, 66, 57, 50]
        times = page.evaluate("heard.map(([, time]) => time)")
        gaps = [b - a for a, b in zip(times, times[1:])]
        assert all(0.7 < gap < 1.5 for gap in gaps), gaps
        assert page.get_attribute("#starting-notes", "aria-pressed") == "false"
        # in the toolbar, at its right-hand end
        ear = page.locator("#starting-notes").bounding_box()
        assert ear["x"] + ear["width"] > 915 - 80 and ear["y"] < 60
        browser.close()


def test_late_entries_get_their_own_first_note(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        # Miserere: the baritones start, the sopranos come in four bars later
        open_song(page, server, "miserere")
        assert hear(page, 4) == [64, 64, 52, 52]
        browser.close()


def test_instruments_get_no_note(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        # Esa estrella: Soprano 1, Soprano 2, Baritone, and a cello
        open_song(page, server, "esa")
        assert hear(page, 3) == [65, 65, 53]
        browser.close()


def test_tapping_again_stops_it(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        open_song(page, server, "ave")
        page.evaluate(SPY)
        page.click("#starting-notes")
        page.wait_for_function("heard.length === 1")
        assert page.get_attribute("#starting-notes", "aria-pressed") == "true"
        page.click("#starting-notes")
        page.wait_for_timeout(2500)
        assert page.evaluate(PITCHES) == [69]
        assert page.get_attribute("#starting-notes", "aria-pressed") == "false"
        browser.close()


def test_not_while_the_song_plays_and_play_stops_it(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        open_song(page, server, "ave")
        page.evaluate(SPY)
        page.click("#starting-notes")
        page.wait_for_function("heard.length === 1")
        page.click("#play")
        page.wait_for_function("document.body.classList.contains('playing')")
        assert page.is_disabled("#starting-notes")
        assert page.get_attribute("#starting-notes", "aria-pressed") == "false"
        # Ave Verum is 8 beats' rest for everyone at the start, so anything
        # heard in the next second and a half would be the starting notes
        page.wait_for_timeout(1500)
        assert page.evaluate(PITCHES) == [69]
        page.click("#play")  # pause
        assert not page.is_disabled("#starting-notes")
        browser.close()


def test_only_for_the_director(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.add_init_script("localStorage.setItem('choir.voice', JSON.stringify('Alto'))")
        page.goto(f"{server}/#ave")
        page.wait_for_function("songId === 'ave' && !loading")
        assert not page.locator("#starting-notes").is_visible()
        page.click("#home-button")
        page.click("#help-button")
        assert "starting note" not in page.inner_text("#help-controls")
        browser.close()


def test_named_and_explained_in_both_languages(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for lang, name, help_words in (("en", "Starting notes", "starting note"),
                                       ("es", "Notas de inicio", "nota de inicio")):
            page = browser.new_page()
            page.goto(f"{server}/?director&lang={lang}#ave")
            page.wait_for_function("songId === 'ave' && !loading")
            assert page.get_attribute("#starting-notes", "aria-label") == name
            page.click("#home-button")
            page.click("#help-button")
            assert help_words in page.inner_text("#help-controls")
            page.close()
        browser.close()
