"""Optional headless tests for the interactive table. Requires Playwright."""

from math import prod
from pathlib import Path
from shutil import which

from playwright.sync_api import sync_playwright

from correlations import base_index, combine, contrast_index, pair_cost, units

with sync_playwright() as runner:
    browser = runner.chromium.launch(headless=True, executable_path=which("chromium"))
    tab = browser.new_page(viewport={"width": 1180, "height": 900})
    errors = []
    tab.on("pageerror", lambda error: errors.append(error))
    tab.set_content(Path(__file__).with_name("prime-correlations.html").read_text())
    count = 0
    for n, ms in enumerate([(3, 5), (5, 7), (9, 5), (3, 5, 7)]):
        tab.locator("#choices button").nth(n).click()
        m = prod(ms)
        main = base_index(m)
        change = contrast_index(
            m, () if m != 105 else [(3, 1, -1), (5, 1, -1), (7, 1, -1)]
        )
        for sl in [1, 2, 3, 4, 5, 6, 0] if n == 3 else [1]:
            if n == 3:
                tab.select_option("#slice", str(sl))
            for k in range(-2, 3):
                tab.locator("#copies button").nth(k + 2).click()
                for diff in (True, False):
                    tab.locator("#diff").set_checked(diff)
                    rows = tab.locator("#grid tr").evaluate_all(
                        "(rows)=>rows.map(row=>Array.from(row.cells).map(x=>x.textContent))"
                    )
                    for i, row in zip(units(ms[0]), rows[1:-1], strict=True):
                        for j, value in zip(units(ms[1]), row[1:-1], strict=True):
                            expected = sum(
                                (0 if diff else main[r]) + k * change[r]
                                for r in units(m)
                                if r % ms[0] == i
                                and r % ms[1] == j
                                and (n != 3 or not sl or r % 7 == sl)
                            )
                            assert expected == int(value.replace("−", "-")), (
                                m,
                                i,
                                j,
                                sl,
                                k,
                                diff,
                                value,
                                expected,
                            )
                            count += 1
                    if n != 3:
                        cost = pair_cost(m, combine((1, main), (k, change)))[2]
                        assert (
                            tab.locator("#measure")
                            .inner_text()
                            .endswith((str(cost) + " log 2") if cost else " 0")
                        )
                    else:
                        assert (
                            tab.locator("#measure")
                            .inner_text()
                            .endswith((str(8 * abs(k)) + " log 2717") if k else " 0")
                        )
                    for line in rows[1:-1]:
                        assert sum(int(z.replace("−", "-")) for z in line[1:-1]) == int(
                            line[-1].replace("−", "-")
                        )
                    for col in range(1, len(rows[-1])):
                        assert sum(
                            int(line[col].replace("−", "-")) for line in rows[1:-1]
                        ) == int(rows[-1][col].replace("−", "-"))
                    assert tab.evaluate(
                        "document.documentElement.scrollWidth<=innerWidth"
                    )
        if n == 3:
            tab.select_option("#slice", "6")
            tab.locator("#grid button").nth(2).click()
            tab.set_viewport_size({"width": 390, "height": 850})
        assert tab.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert not errors, errors
    print("All", count, "cells checked, no JS errors or overflow.")
    browser.close()
