"""Optional headless tests comparing the offline experiment with the calculator."""

from pathlib import Path
from shutil import which

from playwright.sync_api import sync_playwright

from profiles import MODELS, copies, table


def number(value):
    return int(value.replace("−", "-").replace(",", ""))


def copy_text(n):
    if n is None:
        return "Impossible"
    return f"{n:,} " + ("copy" if n == 1 else "copies")


def check(page):
    views = cells = 0
    for j, B in enumerate(map(int, page.locator("#moduli button").all_text_contents())):
        page.locator("#moduli button").nth(j).click()
        base = table(B, "diagonal")
        r = sum(p + q for p, q, _ in base.values())
        for i, mode in enumerate(MODELS):
            page.locator("#models button").nth(i).click()
            data = table(B, mode)
            N = sum(p + q for p, q, _ in data.values())
            a, b, w = data.get(1, (0, 0, 0))
            selected = page.locator('#models button[aria-pressed="true"]')
            assert selected.locator("strong").inner_text().lower() == mode
            stats = list(map(number, selected.locator("span").all_text_contents()))
            assert stats == [N, a - b, w], (mode, B, stats)
            expected = []
            for u in sorted(base.keys() | data.keys() | {1}):
                x, y, _ = base.get(u, (0, 0, 0))
                a, b, w = data.get(u, (0, 0, 0))
                if x + y + a + b or w or u == 1:
                    expected.append([u, x + y, a + b, a, b, a - b, w])
            raw = page.locator("#rows tr").evaluate_all(
                "(rows)=>rows.map(row=>Array.from(row.cells).map(cell=>cell.textContent))"
            )
            assert [list(map(number, row)) for row in raw] == expected, (B, mode)
            outputs = page.evaluate("""()=>{
              const slider=document.getElementById('power'), rows=[];
              for(let j=1;j<=10;j++){
                slider.value=j;
                slider.dispatchEvent(new Event('input'));
                rows.push(['powerText','forward','reverse'].map(id=>document.getElementById(id).textContent));
              }
              return rows;
            }""")
            assert outputs == [
                [str(n), copy_text(copies(N, r, n)), copy_text(copies(r, N, n))]
                for n in range(1, 11)
            ]
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            cells += len(raw) * 7
            views += 1
    return views, cells


if __name__ == "__main__":
    with sync_playwright() as runner:
        browser = runner.chromium.launch(
            headless=True, executable_path=which("chromium")
        )
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(error))
        page.set_content(Path(__file__).with_name("profile-lab.html").read_text())
        views = cells = 0
        for width in (1100, 320):
            page.set_viewport_size({"width": width, "height": 860})
            v, n = check(page)
            views += v
            cells += n
        page.locator("summary").click()
        for width in (320, 360, 390, 480, 640, 768, 801, 824, 890, 960, 1024):
            page.set_viewport_size({"width": width, "height": 880})
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), (
                width
            )
            assert page.evaluate(
                "Array.from(document.querySelectorAll('th')).every(x=>x.scrollWidth<=x.clientWidth+1)"
            ), width
        assert not errors, errors
        print(
            f"Matched {views} desktop/mobile views, {cells} cells and {views * 20} tensor copy counts."
        )
        browser.close()
