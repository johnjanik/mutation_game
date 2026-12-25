"""Optional headless browser comparison with the arithmetic calculator."""

from pathlib import Path
from shutil import which

from playwright.sync_api import sync_playwright

from multiplicity import MODELS, invert, ranks, total, units


def numbers(values):
    return [int(value.replace("−", "-")) for value in values if value]


def check(page):
    views = cells = 0
    choices = numbers(page.locator("#moduli button").all_text_contents())
    for i, model in enumerate(MODELS):

        def read(b, mode=model):
            return total(b, mode)

        page.locator("#models button").nth(i).click()
        for j, B in enumerate(choices):
            page.locator("#moduli button").nth(j).click()
            pos, neg = ranks(B, model)
            results = numbers(page.locator(".metrics strong").all_text_contents())
            assert results == [read(B), invert(B, read), pos[1 % B] - neg[1 % B]], (
                model,
                B,
                results,
            )
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            rows = page.locator("#rows tr").evaluate_all(
                "(rows)=>rows.map(row=>Array.from(row.cells).map(cell=>cell.textContent))"
            )
            for r, row in zip(units(B), rows, strict=True):
                assert numbers(row) == [
                    r,
                    neg[r],
                    pos[r],
                    pos[r] + neg[r],
                    pos[r] - neg[r],
                ], (model, B, r, row)
                cells += 5
            views += 1
    return views, cells


if __name__ == "__main__":
    with sync_playwright() as runner:
        browser = runner.chromium.launch(
            headless=True, executable_path=which("chromium")
        )
        page = browser.new_page(viewport={"width": 1040, "height": 850})
        errors = []
        page.on("pageerror", lambda error: errors.append(error))
        page.set_content(Path(__file__).with_name("ground-windows.html").read_text())
        views = cells = 0
        for width in (1040, 320):
            page.set_viewport_size({"width": width, "height": 880})
            count, n = check(page)
            views += count
            cells += n
        page.locator("summary").click()
        for width in (360, 375, 390, 560, 640, 741, 768, 820, 900, 1024):
            page.set_viewport_size({"width": width, "height": 880})
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), (
                width
            )
        assert not errors, errors
        print(
            f"Matched {views} table views and {cells} data cells without errors or overflow."
        )
        browser.close()
