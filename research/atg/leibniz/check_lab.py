"""Compare the standalone explorer against the Python implementation."""

from pathlib import Path
from shutil import which

from playwright.sync_api import sync_playwright

from leibniz import add, cases, embed_unit, index, pair_cost, units


def numbers(row):
    return [int(cell.replace("−", "-")) for cell in row]


def check(tab):
    tables = cells = 0
    for i, mode in enumerate(("five", "thirteen", "ordinary")):
        p = 13 if mode == "thirteen" else 5
        other = [3, 17, 51, 5] if p == 13 else [3, 7, 11, 21]
        updater = cases(mode)[int(mode == "ordinary")][p](p)
        tab.locator("#cases button").nth(i).click()
        for k in range(-2, 3):
            tab.locator("#copies button").nth(k + 2).click()
            for j, R in enumerate(other):
                m = R * p
                tab.locator("#partners button").nth(j).click()
                base = index(m)
                mu = index(m, mode, k)
                change = add((1, mu), (-1, base))
                assert (
                    tab.locator("#index").inner_text().replace("−", "-")
                    == f"{base[1]} → {mu[1]}"
                )
                assert tab.locator(
                    "#partners button[aria-pressed=true] .count"
                ).inner_text() == (
                    f"{len(change)} of {len(units(m))} cells change"
                    if change
                    else f"All {len(units(m))} cells agree"
                )
                rows = tab.locator("#rows tr").evaluate_all(
                    "(rows)=>rows.map(r=>Array.from(r.cells).map(c=>c.textContent))"
                )
                for r, row in zip(units(p), rows, strict=True):
                    u = embed_unit(m, p, r)
                    assert numbers(row) == [
                        r,
                        k * updater[r],
                        index(p)[r],
                        base[u],
                        mu[u],
                        change[u],
                    ], (mode, k, R, r, row)
                    cells += len(row)
                if j != (2 if p == 13 else 3):
                    expected = (
                        " + ".join(
                            f"{w} log {h}" for h, w in sorted(pair_cost(m, mu).items())
                        )
                        or "0"
                    )
                    assert (
                        tab.locator("#measure").inner_text().split(" = ")[1] == expected
                    )
                assert tab.evaluate("document.documentElement.scrollWidth<=innerWidth")
                tables += 1
    return tables, cells


if __name__ == "__main__":
    with sync_playwright() as runner:
        browser = runner.chromium.launch(
            headless=True, executable_path=which("chromium")
        )
        tab = browser.new_page(viewport={"width": 1120, "height": 920})
        errors = []
        tab.on("pageerror", lambda error: errors.append(error))
        tab.set_content(Path(__file__).with_name("winding-lab.html").read_text())
        count = cells = 0
        for width in (1120, 320):
            tab.set_viewport_size({"width": width, "height": 870})
            n, m = check(tab)
            count += n
            cells += m
        tab.locator("summary").click()
        for width in (360, 375, 390, 640, 768, 1024):
            tab.set_viewport_size({"width": width, "height": 890})
            assert tab.evaluate("document.documentElement.scrollWidth<=innerWidth")
        assert not errors, errors
        print(
            f"Matched {count} table views and {cells} cells, with no JS errors or page overflow."
        )
        browser.close()
