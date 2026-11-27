"""The home page ends with a "Made with Claude" badge, in the page's language,
linking to Claude Code."""

import pytest
from playwright.sync_api import sync_playwright


@pytest.mark.parametrize("lang,text", [("en", "Made with Claude"), ("es", "Hecho con Claude")])
def test_made_with_claude_badge_at_bottom_of_home(server, lang, text):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(f"{server}/?lang={lang}")
        badge = page.locator("#home .made-with")
        badge.wait_for()
        assert badge.inner_text().strip() == text
        assert badge.get_attribute("href") == "https://claude.com/claude-code"
        # nothing in the home page comes after it
        assert page.evaluate("document.querySelector('#home').lastElementChild.contains("
                             "document.querySelector('#home .made-with'))")
        browser.close()
