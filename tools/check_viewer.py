"""Clicks through the finished viewer like a person and compares it with the command line.

    pip install playwright            # and a Chromium: playwright install chromium
    python tools/check_viewer.py VIEWER.html [HOW_MANY]    # 60 regions unless you say another number, under a minute

It opens the file without internet, moves the slider, clicks on a place of a region on the map and reads what stands on the page.
The numbers must be those of `people` and `counts`. It also looks at the four views, at China, and that nothing is loaded.
"""
import random
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hidden_census import openmap as om  # noqa: E402

SHOW = "async ([lon, lat, k]) => { await new Promise(f => requestAnimationFrame(() => requestAnimationFrame(f))); M.lon = lon; M.lat = lat; M.k = k; M.area = null; paint(); const b = canvas.getBoundingClientRect(), [x, y] = pixel(lon, lat); return [b.left + x, b.top + y]; }"
SLIDE = "y => { const s = document.getElementById('slider'); s.value = Y.indexOf(y); s.dispatchEvent(new Event('input')); }"


def spot(rid: str) -> tuple[float, float]:
    """Longitude and latitude of the middle of a cell of the region."""
    c = om.table("cells")
    c = c[c.region_id == rid]
    r = c.iloc[(c.last_col - c.first_col).argmax()]
    return ((r.first_col + r.last_col) // 2 + .5) / 12 - 180, 90 - (r.row + .5) / 12


def ask(*a) -> str:
    return subprocess.run([sys.executable, "-m", "hidden_census", *map(str, a)], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout


def wrong(page, rid: str, year: int, command_line: bool = False) -> list[str]:
    """What the page says about a region after a click, and where it differs."""
    p, c, n = om.people(rid, year), om.counts(rid, later=False), lambda v: f"{v:,}"
    t = lambda s: page.locator(s).inner_text() if page.locator(s).count() else ""
    want = {"#name": p["region"], "#people": f"about {n(p['people'])} people", "#range": f"in {year}, range {n(p['low'])} to {n(p['high'])}", "#year": str(year)}
    out = [f"{rid} {year}: {k} says {t(k)!r}, not {v!r}" for k, v in want.items() if t(k) != v]
    if not t("#hyde").startswith(f"HYDE: {n(p['hyde_people'])} ("):
        out.append(f"{rid} {year}: {t('#hyde')!r}, not {n(p['hyde_people'])}")
    e = t("#evidence")
    if not {"count within 60 years": e == "count within 60 years", "between counts": e == "between counts", "before the first count": "before the first count" in e, "no old count": "no old count" in e}[p["evidence"]]:
        out.append(f"{rid} {year}: {e!r}, not {p['evidence']!r}")
    if p.get("closest_count") and not t("#closest").startswith(f"Closest count: {p['closest_count']}"):
        out.append(f"{rid} {year}: {t('#closest')!r}, not {p['closest_count']}")
    src = page.locator("#sources li").evaluate_all("r => r.map(x => [x.textContent, x.querySelector('a')?.getAttribute('href') ?? null])")
    source = lambda x: [f"{x.source} ({x.licence})", x.link if isinstance(x.link, str) else None]
    if sorted(map(str, src)) != sorted({str(source(x)) for x in c.itertuples()}):
        out.append(f"{rid}: the sources are {src}")
    part = lambda x: "" if x.part != x.part or round(100 * x.part) == 100 else f" ({round(100 * x.part)} % of the region lies in it)"
    for box, d in (("#counts", c[c.unit != "rest"]), ("#rest", c[c.unit == "rest"])):
        rows = page.locator(f"{box} tbody tr").evaluate_all("r => r.map(x => [...x.cells].map(c => c.textContent))")
        real = [[str(x.year), ("rest of the country" if x.unit == "rest" else x.unit) + part(x), f"{x.number:,.0f}", f"{x.counted} [{x.kind}] ({src.index(source(x)) + 1 if source(x) in src else 'missing'})"] for x in d.itertuples()]
        out += [f"{rid}: an old count is {a}, not {b}" for a, b in zip(rows, real) if a != b] + ([f"{rid}: {len(rows)} old counts, not {len(real)}"] if len(rows) != len(real) else [])
    if command_line:   # the same words as in the terminal
        a = ask("people", rid, year)
        out += [f"{rid} {year}: the command line does not say {x!r}" for x in (f"about {n(p['people'])} people, range {n(p['low'])} to {n(p['high'])}. HYDE: {n(p['hyde_people'])}.",) if x not in a]
    return out


def main(file: Path, many: int) -> int:
    from playwright.sync_api import sync_playwright
    bad, asked = [], []
    with sync_playwright() as play:
        browser = play.chromium.launch()
        page = browser.new_context(offline=True, viewport=dict(width=1300, height=850)).new_page()
        page.on("pageerror", lambda e: bad.append(f"error on the page: {e}"))
        page.on("console", lambda m: bad.append(f"the page says: {m.text}"))
        page.on("request", lambda r: asked.append(r.url))
        page.goto(file.resolve().as_uri())
        page.wait_for_function("W > 0")

        ids = random.sample(sorted(om.table("cells").region_id.unique()), many)
        for i, rid in enumerate(ids):
            lon, lat = spot(rid)
            year = random.choice(range(om.CENTURIES[0], om.CENTURIES[-1] + 1, 100 if i % 3 == 0 else 10))
            page.evaluate(SLIDE, year)
            page.mouse.click(*page.evaluate(SHOW, [lon, lat, 90]))
            bad += wrong(page, rid, year, command_line=i < 5)

        seen = {}
        page.click("[data-area=europe]")
        for v in ("ours", "hyde", "difference", "sure"):
            page.click(f"[data-view={v}]")
            page.wait_for_timeout(100)
            seen[v] = page.evaluate("() => { const c = document.createElement('canvas'); c.width = canvas.width; c.height = canvas.height; const x = c.getContext('2d', {willReadFrequently: true}); x.drawImage(canvas, 0, 0); const d = x.getImageData(0, 0, c.width, c.height).data, n = new Set(); for (let i = 0; i < d.length; i += 4) n.add(d[i] << 16 | d[i + 1] << 8 | d[i + 2]); return [canvas.toDataURL().length, n.size]; }")
            title = page.locator("#legend b").inner_text()
            print(f"{v}: {title} {seen[v][1]} colours")
        if len({s for s, _ in seen.values()}) != 4 or min(n for _, n in seen.values()) < 8:
            bad.append(f"the views look alike or empty: {seen}")

        page.mouse.click(*page.evaluate(SHOW, [110, 32, 20]))   # in the middle of China
        text = page.locator("#panel").inner_text()
        if "China is left empty" not in text or "may not be passed on" not in text or "about " in text.split("About")[0].lower():
            bad.append(f"China: {text[:200]!r}")
        for name in ("Guangzhou", "Yunnan", "Vienna", "Seoul"):   # the find field leads where the command line leads
            page.fill("#find", name)
            page.press("#find", "Enter")
            where = om.find(name).iloc[0]
            if page.locator("#panel h2").first.inner_text() != ("China is left empty" if where.country == "China" else where.region):
                bad.append(f"find {name}: {page.locator('#panel').inner_text()[:80]!r}, not {where.region}")
        if page.evaluate("R.some(r => r.id.startsWith('CHN') || r.country === 'China')"):
            bad.append("a region of China is in the file")
        print("China:", re.sub(r"\s+", " ", text[:260]))
        browser.close()
    bad += [f"the page asked for {u}" for u in asked if not u.startswith(("file:", "data:"))]
    print("\n".join(bad) or f"{many} regions clicked: number, range, HYDE's number, old counts and sources are those of the command line. Colours, hover texts, the curve and the disasters are not compared. Nothing was loaded from the internet. All good.")
    return bool(bad)


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit(__doc__)
    sys.exit(main(Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) == 3 else 60))
