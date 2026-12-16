"""Fullscreen: a toolbar button fills the screen with the app where the browser
can (Android, iPad, computers), and is remembered: the next visit goes back to
fullscreen on the first tap, since a page can't go fullscreen on its own. On
an iPhone, which can't, the button is hidden and the help says to add the app
to the home screen instead, which a web app manifest makes open without
Safari's bars."""

from playwright.sync_api import sync_playwright

VOICE = "localStorage.setItem('choir.voice', JSON.stringify('Soprano'))"
IS_FULL = "!!document.fullscreenElement"
STORED = "JSON.parse(localStorage.getItem('choir.fullscreen'))"
# what an iPhone's Safari is like: no fullscreen for anything but video
IPHONE = """
Object.defineProperty(Document.prototype, 'fullscreenEnabled', { get: () => false });
Object.defineProperty(Document.prototype, 'webkitFullscreenEnabled', { get: () => undefined });
"""
HELP_NOTES = "[...document.querySelectorAll('#help-notes p')].map(p => p.textContent).join(' ')"
HELP_CONTROLS = "[...document.querySelectorAll('#help-controls li')].map(li => li.textContent).join(' ')"


def open_song(page, server, query=""):
    page.goto(f"{server}/{query}#ave")
    page.wait_for_function("songId === 'ave' && !loading")


def test_button_toggles_fullscreen_and_is_remembered(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.add_init_script(VOICE)
        open_song(page, server)
        button = page.locator("#fullscreen")
        assert button.is_visible()
        assert button.get_attribute("aria-pressed") == "false"
        button.click()
        page.wait_for_function(IS_FULL)
        # the browser tells the page a moment after
        page.wait_for_selector("#fullscreen[aria-pressed=true]")
        assert page.evaluate(STORED) is True
        button.click()
        page.wait_for_function(f"!({IS_FULL})")
        page.wait_for_selector("#fullscreen[aria-pressed=false]")
        assert page.evaluate(STORED) is False
        browser.close()


def test_remembered_fullscreen_comes_back_on_first_tap(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.add_init_script(VOICE)
        page.add_init_script("localStorage.setItem('choir.fullscreen', 'true')")
        page.goto(f"{server}/")
        page.wait_for_function("document.querySelectorAll('#song-list a').length > 0")
        page.wait_for_timeout(300)
        assert not page.evaluate(IS_FULL)  # not until a tap
        page.click('#song-list a[data-song="ave"]')
        page.wait_for_function(IS_FULL)
        page.wait_for_function("songId === 'ave' && !loading")
        page.wait_for_selector("#fullscreen[aria-pressed=true]")
        browser.close()


def test_not_remembered_stays_out_of_fullscreen(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.add_init_script(VOICE)
        open_song(page, server)
        page.click("#home-button")
        page.wait_for_timeout(300)
        assert not page.evaluate(IS_FULL)
        browser.close()


def test_iphone_hides_button_and_help_says_add_to_home_screen(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for lang, words in (("en", "Add to Home Screen"), ("es", "Añadir a pantalla de inicio")):
            page = browser.new_page()
            page.add_init_script(VOICE)
            page.add_init_script(IPHONE)
            open_song(page, server, f"?lang={lang}")
            assert not page.locator("#fullscreen").is_visible()
            page.click("#home-button")
            page.click("#help-button")
            assert words in page.evaluate(HELP_NOTES)
            page.close()
        # already opened from the home screen: no need to say so
        page = browser.new_page()
        page.add_init_script(VOICE)
        page.add_init_script(IPHONE)
        page.add_init_script("Object.defineProperty(navigator, 'standalone', { get: () => true })")
        page.goto(f"{server}/")
        page.click("#help-button")
        assert "Add to Home Screen" not in page.evaluate(HELP_NOTES)
        browser.close()


def test_help_explains_the_button_where_it_works(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.add_init_script(VOICE)
        page.goto(f"{server}/")
        page.click("#help-button")
        assert "Fill the screen" in page.evaluate(HELP_CONTROLS)
        assert "Add to Home Screen" not in page.evaluate(HELP_NOTES)
        browser.close()


def test_manifest_opens_without_browser_bars(server):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(f"{server}/")
        href = page.get_attribute("link[rel=manifest]", "href")
        manifest = page.request.get(f"{server}/{href}").json()
        assert manifest["display"] == "standalone"
        assert manifest["start_url"] == "./"
        for icon in manifest["icons"]:
            response = page.request.get(f"{server}/{icon['src']}")
            assert response.ok and response.headers["content-type"] == "image/png"
        touch = page.get_attribute("link[rel=apple-touch-icon]", "href")
        assert page.request.get(f"{server}/{touch}").ok
        browser.close()
