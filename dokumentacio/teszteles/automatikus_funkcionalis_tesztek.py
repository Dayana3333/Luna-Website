from __future__ import annotations

import csv
import functools
import os
import re
import sys
import threading
import time
from contextlib import contextmanager
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Callable, Iterator
from urllib.parse import urlparse

from docx import Document
from playwright.sync_api import Browser, Error as PlaywrightError, Page, sync_playwright


ROOT = Path(__file__).resolve().parents[2]
DOCX_PATH = ROOT / "dokumentacio" / "Luna_webalkalmazas_dokumentacio.docx"
CSV_PATH = Path(__file__).with_name("funkcionalis_tesztesetek.csv")
FAILURE_DIR = Path(__file__).with_name("automatikus_hibakepek")
SITE_URL = "http://127.0.0.1"
SUPABASE_HOST = "borusbjllkypavkoujqk.supabase.co"
WORKER_HOST = "luna-token-exchange.nemethkovacsrichard.workers.dev"
TEST_IDS = [f"T{i:02}" for i in range(1, 21)]

CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "*",
}


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        pass


def number_from_text(text: str) -> int:
    return int(re.sub(r"\D", "", text) or "0")


def fulfill_json(route, data: object, status: int = 200) -> None:
    route.fulfill(
        status=status,
        json=data,
        headers={**CORS_HEADERS, "Content-Type": "application/json"},
    )


def handle_request(route, state: dict, rc: int, rp: int) -> None:
    request = route.request
    parsed = urlparse(request.url)

    if parsed.hostname == SUPABASE_HOST:
        if request.method == "OPTIONS":
            route.fulfill(status=204, headers=CORS_HEADERS)
        elif parsed.path == "/rest/v1/pet_data" and request.method == "GET":
            state["pet_reads"] += 1
            fulfill_json(route, state["pet"])
        else:
            fulfill_json(route, {"message": "Unexpected mocked Supabase request"}, 404)
        return

    if parsed.hostname == WORKER_HOST:
        if request.method == "OPTIONS":
            route.fulfill(status=204, headers=CORS_HEADERS)
        elif parsed.path in ("/api/save", "/api/action") and request.method == "POST":
            body = request.post_data_json
            state["worker_calls"].append({"path": parsed.path, "body": body})
            if parsed.path == "/api/save":
                state["pet"].update({
                    key: body[key]
                    for key in ("name", "raccooin", "relationship_points")
                    if key in body
                })
            fulfill_json(route, {"success": True})
        else:
            fulfill_json(route, {"message": "Unexpected mocked Worker request"}, 404)
        return

    if parsed.hostname in ("127.0.0.1", "localhost"):
        route.continue_()
    else:
        route.abort()


@contextmanager
def app_page(
    browser: Browser,
    rc: int = 1000,
    rp: int = 1000,
    viewport: dict[str, int] | None = None,
) -> Iterator[tuple[Page, dict]]:
    context = browser.new_context(viewport=viewport or {"width": 1440, "height": 900})
    state = {
        "pet": {
            "guild_id": "default_local_testing",
            "name": "LunaTest",
            "raccooin": rc,
            "relationship_points": rp,
            "relationship_level_num": 1,
            "relationship_level_name": "Strangers",
        },
        "pet_reads": 0,
        "worker_calls": [],
        "dialogs": [],
    }
    context.route("**/*", lambda route: handle_request(route, state, rc, rp))
    page = context.new_page()
    page.on("dialog", lambda dialog: (state["dialogs"].append(dialog.message), dialog.accept()))
    page.goto(f"{SITE_URL}/index.html", wait_until="domcontentloaded")
    page.wait_for_function(
        """({rc, rp}) => {
            const coin = document.querySelector('.CoinTextContainer')?.textContent || '';
            const points = document.querySelector('#RelationshipDisplay')?.textContent || '';
            const name = document.querySelector('#PetName')?.textContent || '';
            return name === 'LunaTest'
                && coin.replace(/\\D/g, '') === String(rc)
                && points.replace(/\\D/g, '') === String(rp);
        }""",
        arg={"rc": rc, "rp": rp},
        timeout=15000,
    )
    try:
        yield page, state
    finally:
        context.close()


def wait_for_displayed_number(page: Page, selector: str, expected: int) -> None:
    page.wait_for_function(
        """({selector, expected}) => {
            const text = document.querySelector(selector)?.textContent || '';
            return text.replace(/\\D/g, '') === String(expected);
        }""",
        arg={"selector": selector, "expected": expected},
        timeout=5000,
    )


def test_01(page: Page, state: dict) -> str:
    assert page.locator("#PetName").inner_text() == "LunaTest"
    assert page.locator("#Raccoon").is_visible()
    assert page.locator(".ItemCard").count() == 10
    assert state["pet_reads"] >= 1
    return "A karakter, a bolt 10 termékkártyája és a tesztállapot betöltődött."


def test_02(page: Page, state: dict) -> str:
    name = page.locator("#PetName")
    name.evaluate(
        """el => {
            el.textContent = 'Kata_Árvíz123456789';
            el.dispatchEvent(new Event('input', { bubbles: true }));
        }"""
    )
    value = name.inner_text()
    assert re.fullmatch(r"[A-Za-z0-9]{1,16}", value), f"Váratlan név: {value!r}"
    return f"A név tisztult és legfeljebb 16 karakter maradt: {value!r}."


def test_03(page: Page, state: dict) -> str:
    name = page.locator("#PetName")
    name.evaluate(
        "el => { el.textContent = ''; el.dispatchEvent(new Event('input', { bubbles: true })); }"
    )
    name.evaluate("el => el.blur()")
    page.wait_for_function("document.querySelector('#PetName')?.textContent === 'LunaTest'")
    return "Üres név után visszaállt az utoljára betöltött név."


def test_04(page: Page, state: dict) -> str:
    page.locator("#FeedButton").click()
    wait_for_displayed_number(page, "#RelationshipDisplay", 250)
    assert page.locator("#FeedButton").is_disabled()
    return "Etetés után 250 RP jelent meg, a Feed gomb cooldownra váltott."


def test_05(page: Page, state: dict) -> str:
    page.locator("#WaterButton").click()
    wait_for_displayed_number(page, "#RelationshipDisplay", 150)
    assert page.locator("#WaterButton").is_disabled()
    return "Itatás után 150 RP jelent meg, a Water gomb cooldownra váltott."


def test_06(page: Page, state: dict) -> str:
    page.locator('button[data-activity="Pet"]').click()
    wait_for_displayed_number(page, "#RelationshipDisplay", 1)
    return "Simogatás után 1 RP hozzáadódott."


def test_07(page: Page, state: dict) -> str:
    page.locator("#shop-search-input").fill("ra")
    names = page.locator(".ItemName").all_inner_texts()
    assert "Ramen" in names, f"A Ramen nem került a találatok közé: {names}"
    assert len(names) < 10, f"A keresés nem szűkítette a listát: {names}"
    return f"A részleges „ra” keresés találatai: {', '.join(names)}."


def test_08(page: Page, state: dict) -> str:
    page.locator("#shop-sort-dropdown").select_option("price-asc")
    names = page.locator(".ItemName").all_inner_texts()
    assert names[:3] == ["Matcha Tea", "Mochi", "Dango"], names[:3]
    return f"Ár szerint növekvő sorrend első három eleme: {', '.join(names[:3])}."


def test_09(page: Page, state: dict) -> str:
    page.locator("#shop-outfits-tab").click()
    assert page.locator("#shop-outfits-tab").get_attribute("aria-selected") == "true"
    names = page.locator(".ItemName").all_inner_texts()
    assert any("Cyberpunk" in name for name in names), names
    page.locator("#shop-search-input").fill("cyber")
    filtered = page.locator(".ItemName").all_inner_texts()
    assert len(filtered) == 1 and "Cyberpunk" in filtered[0], filtered
    return "Az outfit kategória és a kategórián belüli keresés működött."


def test_10(page: Page, state: dict) -> str:
    page.locator(".ItemCard").filter(has_text="Matcha Tea").locator("button").click()
    wait_for_displayed_number(page, ".CoinTextContainer", 950)
    wait_for_displayed_number(page, "#RelationshipDisplay", 1075)
    return "Az 50 RC-s Matcha Tea vásárlása után 950 RC és 1075 RP látszott."


def test_11(page: Page, state: dict) -> str:
    page.locator(".ItemCard").filter(has_text="Ramen").locator("button").click()
    wait_for_displayed_number(page, ".CoinTextContainer", 20)
    assert any("don't have enough" in call.lower() for call in state["dialogs"])
    return "Elégtelen egyenlegnél figyelmeztetés jelent meg, az RC nem változott."


def test_12(page: Page, state: dict) -> str:
    page.locator("#shop-outfits-tab").click()
    outfit = page.locator(".ItemCard").filter(has_text="Cyberpunk Techwear")
    outfit.locator("button").click()
    page.wait_for_function(
        "() => Object.keys(localStorage).some(key => key.startsWith('luna-wardrobe-v1:'))"
    )
    stored = page.evaluate(
        "() => Object.entries(localStorage).find(([key]) => key.startsWith('luna-wardrobe-v1:'))?.[1] || ''"
    )
    assert "cyberpunk" in stored, stored
    page.reload(wait_until="domcontentloaded")
    page.wait_for_function(
        "document.querySelector('#PetName')?.textContent === 'LunaTest'",
        timeout=15000,
    )
    page.locator("#shop-outfits-tab").click()
    button_text = page.locator(".ItemCard").filter(
        has_text="Cyberpunk Techwear"
    ).locator("button").inner_text()
    assert button_text == "Equipped", button_text
    return "A Cyberpunk outfit tulajdonlása és felszerelése újratöltés után is megmaradt."


def test_13(page: Page, state: dict) -> str:
    assert page.locator("#btn-toggle-minigame").is_visible()
    page.locator("#btn-toggle-minigame").click()
    assert "mobile-open" in page.locator("#minigame-box").get_attribute("class")
    page.locator("#btn-close-minigame").click()
    assert "mobile-open" not in page.locator("#minigame-box").get_attribute("class")
    page.locator("#btn-toggle-shop").click()
    assert "mobile-open" in page.locator("#shop-box").get_attribute("class")
    assert "mobile-open" not in page.locator("#minigame-box").get_attribute("class")
    return "Mobilnézetben a Games panel bezárult, a Shop panel ezután megnyílt."


def test_14(page: Page, state: dict) -> str:
    overlay = page.locator("#minigame-overlay")
    assert overlay.is_visible()
    assert "100 RP" in page.locator("#lock-requirement").inner_text()
    page.locator("#FeedButton").click()
    page.wait_for_function("document.querySelector('#minigame-overlay').style.display === 'none'")
    return "A játék 0 RP-nél zárt volt, 250 RP után feloldódott."


def test_15(page: Page, state: dict) -> str:
    page.locator("#nav-game-prev").click()
    assert page.locator("#menu-title").inner_text() == "6 / 6"
    page.locator("#nav-game-next").click()
    assert page.locator("#menu-title").inner_text() == "1 / 6"
    return "A játékpanel körkörösen lépett 1/6-ról 6/6-ra, majd vissza."


def test_16(page: Page, state: dict) -> str:
    cell = page.locator(".ttt-cell[data-index='0']")
    cell.click()
    assert cell.inner_text() == "X"
    page.wait_for_timeout(550)
    page.locator("#ttt-reset-btn").click()
    assert all(not value for value in page.locator(".ttt-cell").all_inner_texts())
    return "A Tic-Tac-Toe mező foglalható volt, a reset kiürítette a táblát."


def test_17(page: Page, state: dict) -> str:
    page.locator("#nav-game-next").click()
    cards = page.locator(".memory-card")
    assert cards.count() == 16
    values = cards.evaluate_all("(els) => els.map(el => el.dataset.value)")
    first = 0
    second = next(i for i, value in enumerate(values) if value != values[first])
    cards.nth(first).click()
    cards.nth(second).click()
    page.wait_for_timeout(800)
    assert "flipped" not in cards.nth(first).get_attribute("class")
    assert "flipped" not in cards.nth(second).get_attribute("class")
    page.locator("#memory-restart-btn").click()
    assert cards.count() == 16
    assert all("flipped" not in value for value in cards.evaluate_all("(els) => els.map(el => el.className)"))
    return "A memóriajáték 16 lapot mutatott; a hibás pár visszafordult, újraindítás működött."


def test_18(page: Page, state: dict, browser: Browser) -> str:
    page.locator("#nav-game-next").click()
    page.locator("#nav-game-next").click()
    page.locator("#sushi-start-btn").click()
    for _ in range(3):
        page.locator("#sushi-target").click()
    page.wait_for_function(
        "document.querySelector('#sushi-status')?.textContent.startsWith('Finished!')",
        timeout=20000,
    )
    sushi_result = page.locator("#sushi-status").inner_text()
    sushi_reward = re.search(r"Gained \+(\d+)RC", sushi_result)
    assert sushi_reward and int(sushi_reward.group(1)) >= 15, sushi_result

    with app_page(browser, rc=1000, rp=1000) as (catcher_page, catcher_state):
        for _ in range(4):
            catcher_page.locator("#nav-game-next").click()
        catcher_page.locator("#catcher-start-btn").click()
        catcher_page.wait_for_function(
            "document.querySelector('#catcher-status')?.textContent.startsWith('Game Over!')",
            timeout=26000,
        )
        catcher_result = catcher_page.locator("#catcher-status").inner_text()
        match = re.search(r"Score: (\d+) \(\+(\d+)RC, \+(\d+)RP\)", catcher_result)
        assert match, catcher_result
        score, rc_reward, rp_reward = map(int, match.groups())
        assert rc_reward == score * 5 and rp_reward == score * 2, catcher_result
    return f"Sushi Tap lezárult ({sushi_result}); Cookie Catcher lezárult ({catcher_result})."


def test_19(page: Page, state: dict) -> str:
    for _ in range(5):
        page.locator("#nav-game-next").click()
    for _ in range(10):
        page.locator("#fortune-cookie-target").click()
    page.wait_for_function(
        "document.querySelector('#cookie-reset-btn').style.display !== 'none'"
    )
    message = page.locator("#cookie-fortune-text").inner_text()
    assert message.strip(), "Nem jelent meg szerencseüzenet."
    rc_reward = number_from_text(page.locator(".CoinTextContainer").inner_text()) - 1000
    rp_reward = number_from_text(page.locator("#RelationshipDisplay").inner_text()) - 1000
    assert 30 <= rc_reward <= 80, f"Váratlan RC-jutalom: {rc_reward}"
    assert 20 <= rp_reward <= 50, f"Váratlan RP-jutalom: {rp_reward}"
    page.locator("#cookie-reset-btn").click()
    assert page.locator("#fortune-cookie-target").inner_text() == "🥠"
    assert not page.locator("#cookie-fortune-text").inner_text()
    assert page.locator("#cookie-reset-btn").is_disabled()
    return (
        "Tíz kattintás után megjelent az üzenet és a megengedett jutalom "
        f"({rc_reward} RC, {rp_reward} RP); a reset visszaállította a sütit és elindította a cooldown-t."
    )


def test_20(page: Page, state: dict) -> str:
    page.locator('button[data-activity="Pet"]').click()
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
        paths = {call["path"] for call in state["worker_calls"]}
        if paths.issuperset({"/api/save", "/api/action"}):
            break
        page.wait_for_timeout(50)
    calls = {call["path"]: call["body"] for call in state["worker_calls"]}
    assert "/api/save" in calls and "/api/action" in calls, calls
    assert calls["/api/save"]["guild_id"] == "default_local_testing"
    assert calls["/api/action"]["action_type"] == "Pet"
    return "A kliens lokális mockon elküldte a mentést és a Pet eseményt. Az éles API-validációt ez nem teszteli."


TEST_FUNCTIONS: dict[str, Callable] = {
    f"T{i:02}": function
    for i, function in enumerate(
        [
            test_01, test_02, test_03, test_04, test_05, test_06, test_07, test_08,
            test_09, test_10, test_11, test_12, test_13, test_14, test_15, test_16,
            test_17, test_18, test_19, test_20,
        ],
        start=1,
    )
}


def run_test(browser: Browser, test_id: str) -> tuple[str, str]:
    function = TEST_FUNCTIONS[test_id]
    initial_rc, initial_rp = 1000, 1000
    viewport = {"width": 1440, "height": 900}
    if test_id in {"T02", "T03", "T04", "T05", "T06", "T14"}:
        initial_rp = 0
    if test_id == "T10":
        initial_rp = 1000
    if test_id == "T11":
        initial_rc = 20
    if test_id == "T12":
        initial_rc, initial_rp = 100, 0
    if test_id == "T13":
        viewport = {"width": 390, "height": 844}
    screenshot: Path | None = None
    try:
        with app_page(browser, rc=initial_rc, rp=initial_rp, viewport=viewport) as (page, state):
            try:
                if test_id == "T18":
                    actual = function(page, state, browser)
                else:
                    actual = function(page, state)
            except Exception:
                FAILURE_DIR.mkdir(parents=True, exist_ok=True)
                screenshot = FAILURE_DIR / f"{test_id}.png"
                page.screenshot(path=str(screenshot), full_page=True)
                raise
        status = "Részben tesztelt" if test_id == "T20" else "Megfelelt"
        return status, f"Automatikus, helyi mock API: {actual}"
    except Exception as error:
        screenshot_note = f" Képernyőkép: {screenshot.relative_to(ROOT)}." if screenshot else ""
        return "Nem felelt meg", f"{type(error).__name__}: {error}.{screenshot_note}"


def read_cases() -> list[dict[str, str]]:
    with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file, delimiter=";"))


def write_results(cases: list[dict[str, str]], outcomes: dict[str, tuple[str, str]]) -> None:
    for case in cases:
        if case["Azonosító"] in outcomes:
            status, actual = outcomes[case["Azonosító"]]
            case["Státusz"] = status
            case["Tényleges eredmény"] = actual
    with CSV_PATH.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=cases[0].keys(), delimiter=";")
        writer.writeheader()
        writer.writerows(cases)


def update_document(cases: list[dict[str, str]], browser_name: str) -> None:
    doc = Document(DOCX_PATH)
    statuses = {case["Azonosító"]: case["Státusz"] for case in cases}
    updated = set()
    for table in doc.tables:
        headers = [cell.text.strip() for cell in table.rows[0].cells]
        if headers[:1] != ["ID / funkció"]:
            continue
        for row in table.rows[1:]:
            test_id = row.cells[0].text.strip().split()[0]
            if test_id in statuses:
                row.cells[-1].text = statuses[test_id]
                updated.add(test_id)
    if updated != set(TEST_IDS):
        missing = sorted(set(TEST_IDS) - updated)
        raise RuntimeError(f"A DOCX teszttáblájából hiányzik: {', '.join(missing)}")

    counts: dict[str, int] = {}
    for status in statuses.values():
        counts[status] = counts.get(status, 0) + 1
    summary = (
        f"Automatikus böngészőteszt ({browser_name}, helyi mock API): "
        f"{counts.get('Megfelelt', 0)} megfelelt, "
        f"{counts.get('Részben tesztelt', 0)} részben tesztelt, "
        f"{counts.get('Nem felelt meg', 0)} nem felelt meg. "
        "Az éles Worker/Supabase integrációt nem igazolja."
    )
    marker = next(
        (paragraph for paragraph in doc.paragraphs if paragraph.text.startswith("Automatikus böngészőteszt")),
        None,
    )
    if marker is None:
        raise RuntimeError("A DOCX-ben nem található az automatikus teszt összefoglaló helye.")
    marker.text = summary
    doc.save(DOCX_PATH)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    cases = read_cases()
    if {case["Azonosító"] for case in cases} != set(TEST_IDS):
        raise RuntimeError("A teszt-CSV azonosítói eltérnek a futtató által várt T01–T20 listától.")

    server = ThreadingHTTPServer(
        ("127.0.0.1", 0),
        functools.partial(QuietHandler, directory=str(ROOT)),
    )
    server.daemon_threads = True
    host, port = server.server_address
    threading.Thread(target=server.serve_forever, daemon=True).start()
    global SITE_URL
    SITE_URL = f"http://{host}:{port}"

    browser_name = os.environ.get("LUNA_BROWSER", "msedge")
    outcomes: dict[str, tuple[str, str]] = {}
    try:
        with sync_playwright() as playwright:
            if browser_name.lower() == "chromium":
                browser = playwright.chromium.launch(headless=True)
                browser_label = "Chromium"
            else:
                browser = playwright.chromium.launch(channel=browser_name, headless=True)
                browser_label = browser_name
            try:
                for test_id in TEST_IDS:
                    status, actual = run_test(browser, test_id)
                    outcomes[test_id] = (status, actual)
                    print(f"{test_id}: {status} — {actual}")
            finally:
                browser.close()
    except PlaywrightError as error:
        raise RuntimeError(
            f"Nem sikerült elindítani a(z) {browser_name} böngészőt: {error}. "
            "Windows alatt legyen telepítve a Microsoft Edge; más böngészőhöz "
            "állítsátok a LUNA_BROWSER=chromium változót és telepítsétek a Playwright Chromiumot."
        ) from error
    finally:
        server.shutdown()
        server.server_close()

    write_results(cases, outcomes)
    update_document(cases, browser_label)
    print(f"\nEredmény CSV: {CSV_PATH}")
    print(f"Frissített DOCX: {DOCX_PATH}")
    print("A tesztek kizárólag helyi mock API-val futottak; éles Supabase/Worker adatot nem módosítottak.")
    return 0 if all(status != "Nem felelt meg" for status, _ in outcomes.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
