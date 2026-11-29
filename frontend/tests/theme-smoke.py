from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser = p.chromium.launch()
    for width in (390, 1440):
        page = browser.new_page(viewport={"width": width, "height": 900})
        page.goto("http://127.0.0.1:3000")
        page.get_by_role("heading", name="Your medical document workspace").wait_for()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        for theme in ("dark", "light", "system"):
            page.get_by_label("Theme").select_option(theme)
            page.wait_for_function("(theme) => document.documentElement.dataset.theme === theme", arg=theme)
            page.reload()
            page.wait_for_function("(theme) => document.documentElement.dataset.theme === theme", arg=theme)
        page.keyboard.press("Tab")
        assert page.evaluate("document.activeElement.textContent.includes('Skip to content')")
        page.close()
    browser.close()
