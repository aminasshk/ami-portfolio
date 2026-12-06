"""Check the built portfolio in a headless browser against its acceptance criteria."""

import argparse
import json
from pathlib import Path
from urllib.parse import urljoin

from playwright.sync_api import expect, sync_playwright

LOCALES = {"ru": "/", "kk": "/kk/", "en": "/en/", "es": "/es/", "de": "/de/"}
SECTIONS = ("about", "education", "projects", "plans")
GITHUB = "https://github.com/aminasshk"


def check(browser, url, axe_file):
    context = browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
    page = context.new_page()
    errors = []
    failed_requests = []
    response_paths = set()
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("requestfailed", lambda request: failed_requests.append(request.url))
    page.on("response", lambda response: response_paths.add(response.url) if response.status >= 400 else None)

    for locale, path in LOCALES.items():
        response = page.goto(urljoin(url, path), wait_until="networkidle")
        assert response and response.ok, locale
        expect(page.locator("html")).to_have_attribute("lang", locale)
        expect(page.locator("h1")).to_have_text("Ami.")
        assert "Ami" in page.title()
        assert len(page.locator('meta[name="description"]').get_attribute("content")) > 50
        assert page.evaluate("document.characterSet") == "UTF-8"
        expect(page.locator(".languages a")).to_have_count(5)
        expect(page.locator(".languages [aria-current=page]")).to_have_attribute("hreflang", locale)
        expect(page.locator(".course-row")).to_have_count(12)
        expect(page.locator(".hero-photo img")).not_to_have_attribute("alt", "")
        assert page.locator(".hero-photo img").evaluate("(img) => img.complete && img.naturalWidth > 0")
        expect(page.locator(".project-card h3")).to_have_text("AirWatch")
        expect(page.locator(".project-info .tags li")).to_have_count(4)
        expect(page.locator(".interests li")).to_have_count(3)
        expect(page.locator(".footer-button")).to_have_attribute("href", GITHUB)
        assert page.locator("form, iframe").count() == 0

        first_year, second_year = page.locator(".course-group").all()
        for group in (first_year, second_year):
            group.locator("summary").click()
            expect(group).to_have_attribute("open", "")
            expect(group.locator(".course-row").first).to_be_visible()
            group.locator("summary").click()
        page.locator(".privacy summary").click()
        expect(page.locator(".privacy p")).to_be_visible()

        for section in SECTIONS:
            expect(page.locator(f".primary-nav a[href='#{section}']")).to_be_visible()
            assert page.locator(f"#{section}").count() == 1

        if axe_file:
            page.add_script_tag(path=axe_file)
            violations = page.evaluate("async () => (await axe.run()).violations")
            assert not violations, (locale, [(item["id"], item["nodes"][0]["target"]) for item in violations])

    starting_path = "/#projects"
    for locale, path in tuple(LOCALES.items())[1:] + (("ru", "/"),):
        page.goto(urljoin(url, starting_path), wait_until="networkidle")
        page.locator(f".languages a[hreflang='{locale}']").click()
        expect(page).to_have_url(urljoin(url, path + "#projects"))
        expect(page.locator("html")).to_have_attribute("lang", locale)
        starting_path = path + "#projects"

    for width in (320, 390, 768, 1440):
        page.set_viewport_size({"width": width, "height": 850})
        for locale, path in LOCALES.items():
            page.goto(urljoin(url, path), wait_until="load")
            page.evaluate("document.fonts.ready")
            assert page.evaluate("document.documentElement.scrollWidth === innerWidth"), (width, locale)
            for group in page.locator(".course-group").all():
                group.locator("summary").click()
            assert page.evaluate("document.documentElement.scrollWidth === innerWidth"), (width, locale, "courses")

    page.goto(url, wait_until="load")
    page.keyboard.press("Tab")
    expect(page.locator(".skip-link")).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.locator("main")).to_be_focused()
    page.locator(".course-group summary").first.focus()
    page.keyboard.press("Enter")
    expect(page.locator(".course-group").first).to_have_attribute("open", "")
    page.locator(".primary-nav a[href='#education']").focus()
    page.keyboard.press("Enter")
    expect(page).to_have_url(url + "#education")
    page.locator(".languages a[hreflang='kk']").focus()
    page.keyboard.press("Enter")
    expect(page).to_have_url(urljoin(url, "/kk/#education"))

    page.goto(url, wait_until="networkidle")
    resources = page.evaluate(
        """() => performance.getEntriesByType('resource').map(
          ({name, decodedBodySize}) => ({name, bytes: decodedBodySize}))"""
    )
    assert all(resource["name"].startswith(url) for resource in resources), resources
    total = sum(resource["bytes"] for resource in resources)
    assert 0 < total < 1_000_000, total

    scripts_off = browser.new_context(java_script_enabled=False)
    fallback = scripts_off.new_page()
    fallback.goto(url)
    fallback.locator(".languages a[hreflang='de']").click()
    expect(fallback.locator("html")).to_have_attribute("lang", "de")
    expect(fallback.locator(".hero-role")).to_contain_text("Informationssysteme")
    assert not errors and not failed_requests and not response_paths, (errors, failed_requests, response_paths)
    print(json.dumps({
        "browser": f"{browser.browser_type.name} {browser.version}",
        "language_pages": len(LOCALES),
        "viewport_language_checks": 4 * len(LOCALES),
        "course_descriptions_per_page": 12,
        "localized_section_switches": 5,
        "keyboard": "pass",
        "javascript_disabled": "pass",
        "accessibility_axe": f"0 violations across {len(LOCALES)} pages" if axe_file else "not run",
        "resource_body_bytes": total,
        "request_errors": 0,
    }, ensure_ascii=False))
    scripts_off.close()
    context.close()


def main():
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("--url", default="http://127.0.0.1:3000/")
    cmd.add_argument("--browser", choices=("chromium", "firefox"), default="chromium")
    cmd.add_argument("--executable", type=Path)
    cmd.add_argument("--axe-file", type=Path)
    args = cmd.parse_args()
    with sync_playwright() as playwright:
        browser_type = getattr(playwright, args.browser)
        browser = browser_type.launch(executable_path=args.executable)
        try:
            check(browser, args.url, args.axe_file)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
