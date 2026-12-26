"""Scripted click-through of the web app in a real Chromium: issue #216 (Part A) and the #226 sitting (Part B).

Unlike the other e2e modules this one starts its own servers, so it needs no `make app`:

- an API on a free port with a temporary state dir and a temporary SQLite database (never the
  developer's `var/` database or attempts store), `LIBRARIAN_API_TOKEN` blank, no real provider key
  (dummy values only, so nothing can reach a paid API even by accident);
- the Vite dev server on a free port, proxying `/api` to that API.

Chat: the model is never called. `window.fetch` is wrapped for `/api/chat/stream` (a timed canned
SSE stream) and Playwright routes feed the error cases; this checks the frontend's handling of the
wire format, not the real model. The intake sitting leaves both free-text fields empty, so the
server makes no model call.

Screenshots go to `E2E_SHOTS` (default: `shots/` beside this file's scratch dir below).
Skips cleanly when `uv`, `npx` or `app/node_modules` is missing. Run:

    uv run pytest tests/e2e/test_click_through.py -v -s -m e2e
"""

from __future__ import annotations

import contextlib
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import tempfile
import time
import urllib.request
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest
from playwright.sync_api import Browser, Page, Route, expect, sync_playwright

pytestmark = pytest.mark.e2e

ROOT = Path(__file__).parents[2]
SHOTS = Path(os.environ.get("E2E_SHOTS", "/private/tmp/claude-501/s/970404035468/scratchpad/shots"))
QUIZ = "data-analytics/02-probability-and-statistics"
# An online lab (calls a provider) that has a Run command; Run is stopped as soon as the note shows.
ONLINE_LAB = "generative-ai/02-rag-retrieval/practice/ablation.py"
REPORT: dict[str, Any] = {}


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _wait(url: str, timeout: float) -> None:
    end = time.time() + timeout
    while time.time() < end:
        try:
            with urllib.request.urlopen(url, timeout=3) as r:
                if r.status == 200:
                    return
        except Exception:
            time.sleep(1)
    raise TimeoutError(url)


def _kill(proc: subprocess.Popen[bytes]) -> None:
    """Stop the process and its children (uv and npx spawn the real server)."""
    if proc.poll() is not None:
        return
    try:
        os.killpg(proc.pid, signal.SIGTERM)
        proc.wait(timeout=15)
    except Exception:
        with contextlib.suppress(Exception):
            os.killpg(proc.pid, signal.SIGKILL)


class Stack:
    """Isolated API + Vite. `restart_api(db)` swaps the database file for a fresh sitting."""

    def __init__(self, tmp: Path) -> None:
        self.tmp = tmp
        self.state = tmp / "state"
        self.state.mkdir()
        self.api_port = _free_port()
        self.ui_port = _free_port()
        self.api: subprocess.Popen[bytes] | None = None
        self.ui: subprocess.Popen[bytes] | None = None
        self.api_url = f"http://127.0.0.1:{self.api_port}"
        self.ui_url = f"http://127.0.0.1:{self.ui_port}"

    def start_api(self, db: str) -> None:
        env = {
            **os.environ,
            "LIBRARIAN_STATE_DIR": str(self.state),
            "DATABASE_URL": f"sqlite:///{self.tmp / db}.sqlite3",
            "LIBRARIAN_API_TOKEN": "",
            # Dummy keys: chat stays enabled (it refuses to start without one) but cannot authenticate.
            "ANTHROPIC_API_KEY": "sk-ant-dummy-not-real",
            "GEMINI_API_KEY": "dummy-not-real",
            "GOOGLE_API_KEY": "",
            "LIBRARIAN_SKIP_WARMUP": "1",
            "LIBRARIAN_DEV_RUN_LABS": "1",
        }
        log = open(self.tmp / f"api-{db}.log", "wb")  # noqa: SIM115 — the server process writes to it for its whole life
        self.api = subprocess.Popen(
            ["uv", "run", "--extra", "api", "librarian", "api", "--port", str(self.api_port)],
            cwd=ROOT,
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        _wait(f"{self.api_url}/api/intake", 240)
        # The first start builds the search index in the state dir; wait for the graph too.
        _wait(f"{self.api_url}/api/graph", 240)

    def stop_api(self) -> None:
        if self.api:
            _kill(self.api)
            self.api = None

    def start_ui(self) -> None:
        env = {**os.environ, "VITE_API_URL": self.api_url}
        log = open(self.tmp / "vite.log", "wb")  # noqa: SIM115 — the server process writes to it for its whole life
        self.ui = subprocess.Popen(
            [
                "npx",
                "vite",
                "--host",
                "127.0.0.1",
                "--port",
                str(self.ui_port),
                "--strictPort",
                "--bypass-lock",
            ],
            cwd=ROOT / "app",
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        _wait(self.ui_url, 60)

    def stop(self) -> None:
        self.stop_api()
        if self.ui:
            _kill(self.ui)

    def get(self, path: str) -> Any:  # noqa: ANN401 — JSON
        with urllib.request.urlopen(self.api_url + path, timeout=60) as r:
            return json.load(r)


@pytest.fixture(scope="module")
def stack() -> Iterator[Stack]:
    if (
        not shutil.which("uv")
        or not shutil.which("npx")
        or not (ROOT / "app/node_modules").exists()
    ):
        pytest.skip("needs uv, npx and app/node_modules (npm install in app)")
    SHOTS.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="librarian-click-"))
    s = Stack(tmp)
    try:
        s.start_api("partA")
        s.start_ui()
        yield s
    finally:
        s.stop()
        shutil.rmtree(tmp, ignore_errors=True)


@pytest.fixture(scope="module")
def browser() -> Iterator[Browser]:
    with sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Exception:
            # The pinned Playwright wants a Chromium revision that may not be downloaded; any
            # installed revision in the cache speaks close enough protocol for this script.
            cache = Path.home() / "Library/Caches/ms-playwright"
            found = sorted(
                cache.glob(
                    "chromium_headless_shell-*/chrome-headless-shell-*/chrome-headless-shell"
                )
            )
            found += sorted(cache.glob("chromium-*/chrome-*/Chromium.app/Contents/MacOS/Chromium"))
            if not found:
                pytest.skip("no Chromium installed (playwright install chromium)")
            b = p.chromium.launch(executable_path=str(found[0]))
        yield b
        b.close()


class Console:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []


def _page(
    browser: Browser, stack: Stack, width: int = 1400, height: int = 900
) -> tuple[Page, Console]:
    pg = browser.new_context(viewport={"width": width, "height": height}).new_page()
    con = Console()
    pg.on("pageerror", lambda e: con.errors.append(f"pageerror: {e}"))
    pg.on(
        "console",
        lambda m: (
            (con.errors if m.type == "error" else con.warnings).append(m.text)
            if m.type in ("error", "warning")
            else None
        ),
    )
    return pg, con


def _shot(pg: Page, name: str) -> str:
    path = SHOTS / name
    pg.screenshot(path=str(path))
    return str(path)


def _open_atlas(pg: Page, stack: Stack) -> None:
    pg.goto(stack.ui_url, timeout=30_000)
    pg.wait_for_selector(".atlas-label", timeout=90_000)


def _public_ids(stack: Stack) -> list[str]:
    return [n["id"] for n in stack.get("/api/graph")["nodes"]]


# --------------------------------------------------------------------------- A1 graph


def test_a1_graph(browser: Browser, stack: Stack) -> None:
    pg, con = _page(browser, stack)
    _open_atlas(pg, stack)
    labels = pg.locator(".atlas-label")
    n_sectors = labels.count()
    assert n_sectors >= 3
    _shot(pg, "a1-graph-atlas.png")

    # Scope: sector level (one label link), then the cap widened with "Show N", then Browse by Wiki.
    sector_label = (labels.first.text_content() or "").strip()
    labels.first.click()
    # A label click selects the sector and fills the Reading card (it does not change the URL).
    expect(pg.locator("#app-reading .reading-title")).to_contain_text("pages", timeout=5_000)
    expect(pg.locator("#app-reading .reading-kicker")).to_contain_text(
        sector_label.rsplit(" ", 1)[0][:6]
    )
    _shot(pg, "a1-graph-sector-selected.png")
    first_best = pg.locator("#app-reading .reading-link").first
    first_best.click()
    pg.wait_for_timeout(800)
    REPORT.setdefault("a1_url_after_best_linked", pg.url)
    _shot(pg, "a1-graph-page-from-atlas.png")
    sector_id = _sector_ids(stack)[0]
    pg.goto(f"{stack.ui_url}/#/map/domain/{sector_id}")
    expect(pg).to_have_url(re.compile(r"#/map/domain/.+"), timeout=5_000)
    pg.wait_for_selector(".react-flow__node-wikiNode", timeout=90_000)
    nodes = pg.locator(".react-flow__node-wikiNode")
    before = nodes.count()
    assert before >= 5, f"sector level drew only {before} nodes"
    _shot(pg, "a1-graph-sector-scope.png")

    # Select a node: a single click opens the Reading card (title shown in the Reading section).
    node = pg.locator(".react-flow__node-wikiNode").first
    node.click()
    reading = pg.locator("#app-reading")
    expect(reading).to_be_visible()
    expect(pg.locator(".app-reading-name")).to_be_visible(timeout=10_000)
    title = pg.locator(".app-reading-name").inner_text().strip()
    assert title and title in reading.inner_text()
    assert len(reading.inner_text()) > 60, "the Reading card should carry the page summary"
    _shot(pg, "a1-graph-select.png")

    # Change scope: "Show N" raises the cap (a different count in the status line).
    show = pg.get_by_role("button", name=re.compile(r"^Show \d+"))
    scope_changed = False
    if show.count():
        show.first.click()
        expect.poll(nodes.count, timeout=15_000).to_be_greater_than(before)
        scope_changed = True
    _shot(pg, "a1-graph-scope-changed.png")

    # Navigate: double-click goes to the page level (URL has a page segment); Escape steps back twice.
    pg.locator(".react-flow__node-wikiNode").first.dispatch_event("dblclick")
    expect(pg).to_have_url(re.compile(r"#/map/domain/[^/]+/.+"), timeout=5_000)
    _shot(pg, "a1-graph-page-level.png")
    reading_text = pg.locator("#app-reading").inner_text()
    assert len(reading_text) > 40, "the Reading card should carry the page"
    pg.keyboard.press("Escape")
    expect(pg).to_have_url(re.compile(r"#/map/domain/[^/]+$"), timeout=5_000)
    # One press; time how long the level change takes (a big sector blocks the page while it lays out).
    t0 = time.monotonic()
    pg.keyboard.press("Escape")
    expect(pg).to_have_url(re.compile(r"#/map/domain$"), timeout=30_000)
    REPORT["a1_second_escape_seconds"] = round(time.monotonic() - t0, 1)
    print("A1 second escape seconds", REPORT["a1_second_escape_seconds"])
    pg.wait_for_selector(".atlas-label", timeout=30_000)

    # Scope by Browse: Wiki.
    pg.get_by_role("button", name="Browse & filter", exact=True).click()
    pg.get_by_role("group", name="Browse by").get_by_role("button", name="Wiki", exact=True).click()
    expect(pg).to_have_url(re.compile(r"#/map/wiki"), timeout=5_000)
    _shot(pg, "a1-graph-browse-wiki.png")
    REPORT["a1"] = {
        "sectors": n_sectors,
        "first_sector": sector_label,
        "scope_changed": scope_changed,
        "second_escape_presses": REPORT.get("a1_second_escape_presses"),
        "console_errors": con.errors,
    }
    print("A1", REPORT["a1"])
    assert not [e for e in con.errors if "pageerror" in e], con.errors


# --------------------------------------------------------------------------- A2 atlas


def test_a2_atlas(browser: Browser, stack: Stack) -> None:
    pg, con = _page(browser, stack)
    _open_atlas(pg, stack)
    world = pg.locator(".atlas-world")
    transform0 = world.evaluate("e => e.style.transform")

    # Zoom: wheel over the canvas, and the + button.
    box = pg.locator(".atlas-canvas--hot").bounding_box()
    assert box
    cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    pg.mouse.move(cx, cy)
    pg.mouse.wheel(0, -400)
    pg.wait_for_timeout(500)
    t_zoom = world.evaluate("e => e.style.transform")
    assert t_zoom != transform0, f"wheel did not change the view: {t_zoom}"
    expect(pg.locator(".atlas.is-zoomed")).to_have_count(1)
    pg.get_by_role("button", name="Zoom in").click()
    pg.wait_for_timeout(300)
    t_zoom2 = world.evaluate("e => e.style.transform")
    assert t_zoom2 != t_zoom
    _shot(pg, "a2-atlas-zoomed.png")

    # Pan: drag on the canvas moves the translate part of the transform.
    pg.mouse.move(cx, cy)
    pg.mouse.down()
    pg.mouse.move(cx + 120, cy + 60, steps=8)
    pg.mouse.up()
    pg.wait_for_timeout(300)
    t_pan = world.evaluate("e => e.style.transform")
    panned = t_pan != t_zoom2
    _shot(pg, "a2-atlas-panned.png")

    # Reset
    pg.get_by_role("button", name="Reset").click()
    pg.wait_for_timeout(300)
    assert world.evaluate("e => e.style.transform") == "translate(0px, 0px) scale(1)"
    expect(pg.locator(".atlas.is-zoomed")).to_have_count(0)

    # Keyboard: focus the canvas, arrows step through pages / sectors, Escape clears.
    canvas = pg.locator(".atlas-canvas--hot")
    canvas.focus()
    live = pg.locator(".atlas .sr-only[aria-live]")
    pg.keyboard.press("ArrowDown")
    pg.keyboard.press("ArrowRight")
    pg.wait_for_timeout(300)
    announced = live.inner_text()
    reading = pg.locator("#app-reading").inner_text()
    _shot(pg, "a2-atlas-keyboard.png")
    kb_ok = bool(announced.strip()) or "pages" in reading or len(reading) > 120
    pg.keyboard.press("Escape")

    # Browse as a list: the summary opens a list with the same pages as links.
    summary = pg.get_by_text("Browse as a list", exact=True)
    summary.click()
    body = pg.locator(".atlas-browse-body")
    expect(body).to_be_visible()
    sectors = body.locator("details.atlas-list-sector")
    n_sectors_listed = sectors.count()
    assert n_sectors_listed >= 3
    sectors.first.locator("summary").click()
    links = sectors.first.locator("a")
    expect(links.first).to_be_visible(timeout=5_000)
    n_links = links.count()
    _shot(pg, "a2-atlas-browse-list.png")
    REPORT["a2"] = {
        "panned": panned,
        "keyboard_announcement": announced[:120],
        "list_sectors": n_sectors_listed,
        "list_links_in_first_sector": n_links,
        "console_errors": con.errors,
    }
    print("A2", REPORT["a2"])
    assert n_links >= 1, "the opened sector lists no pages"
    assert kb_ok, f"keyboard step announced nothing: {announced!r} / {reading[:80]!r}"
    assert panned, f"drag did not pan: {t_zoom2} -> {t_pan}"


# --------------------------------------------------------------------------- A3 chat

# A canned SSE stream with timed chunks, in the wire format sseTransport.ts reads: `data: {json}` frames
# of type token / grounding / highlight / done. Installed before the app loads; `window.__chat` picks the mode.
_FETCH_STUB = """
(() => {
  const real = window.fetch.bind(window);
  window.__chat = { mode: "off", sent: 0 };
  window.fetch = (input, init) => {
    const url = typeof input === "string" ? input : input.url;
    if (!url.endsWith("/api/chat/stream") || window.__chat.mode === "off") return real(input, init);
    window.__chat.sent += 1;
    const ids = window.__chat.ids;
    const frames = [
      {type: "highlight", pages: [ids[0]]},
      {type: "token", content: "The atlas groups pages by domain "},
      {type: "token", content: "[page:" + ids[0] + "] and the graph links them "},
      {type: "token", content: "[page:" + ids[1] + "]. "},
      {type: "token", content: "Second sentence arrives last."},
      {type: "grounding", cited: [ids[0], ids[1]], pages_read: [ids[0]], ungrounded: [ids[1]], unsupported: [], sources: []},
      {type: "done", answer_id: null},
    ];
    const hold = window.__chat.mode === "slow";
    const signal = init && init.signal;
    const enc = new TextEncoder();
    const body = new ReadableStream({
      async start(ctrl) {
        const abort = () => { try { ctrl.error(new DOMException("aborted", "AbortError")); } catch (e) {} };
        if (signal) signal.addEventListener("abort", abort);
        for (let i = 0; i < frames.length; i++) {
          if (signal && signal.aborted) return;
          ctrl.enqueue(enc.encode("data: " + JSON.stringify(frames[i]) + "\\n\\n"));
          // slow: stall for a long time after the second token so the test can press Stop mid-reply
          await new Promise((r) => setTimeout(r, hold && i === 2 ? 60000 : 350));
        }
        ctrl.close();
      },
    });
    return Promise.resolve(new Response(body, {status: 200, headers: {"Content-Type": "text/event-stream"}}));
  };
})();
"""


def _chat_page(browser: Browser, stack: Stack) -> tuple[Page, Console, list[str]]:
    pg, con = _page(browser, stack)
    ids = _public_ids(stack)
    pg.add_init_script(_FETCH_STUB)
    _open_atlas(pg, stack)
    pg.evaluate("ids => { window.__chat.ids = ids }", ids[:2])
    return pg, con, ids[:2]


def _ask(pg: Page, text: str) -> None:
    box = pg.get_by_role("textbox", name="Ask the librarian")
    box.fill(text)
    box.press("Enter")


def test_a3_chat_stream_and_citations(browser: Browser, stack: Stack) -> None:
    pg, con, ids = _chat_page(browser, stack)
    pg.evaluate("window.__chat.mode = 'fast'")
    log = pg.get_by_role("log", name="Conversation")
    _ask(pg, "How is the atlas laid out?")
    expect(log).to_contain_text("How is the atlas laid out?")
    # Streaming: the first token shows while the reply is still going (stop button up, cursor present).
    expect(log).to_contain_text("The atlas groups pages", timeout=5_000)
    streaming_seen = pg.get_by_role("button", name="Stop generating").count() > 0
    _shot(pg, "a3-chat-streaming.png")
    expect(log).to_contain_text("Second sentence arrives last.", timeout=10_000)
    expect(pg.get_by_role("button", name="Stop generating")).to_have_count(0)
    # Citations: inline chips and the grounding line (one read, one cited-but-not-read).
    chips = log.locator(".citation-chip")
    assert chips.count() >= 3, chips.count()
    expect(log.locator(".grounding")).to_be_visible()
    ungrounded = log.locator(".citation-chip[data-ungrounded]")
    assert ungrounded.count() >= 1
    # The stream also highlighted a page on the map ("1 highlighted" pill).
    expect(pg.get_by_role("button", name=re.compile(r"1 highlighted"))).to_have_count(1)
    _shot(pg, "a3-chat-citations.png")
    # A citation chip opens the page on the graph.
    log.get_by_role("button", name=f"Open page {ids[0]}").first.click()
    expect(pg).to_have_title("Graph · Librarian", timeout=10_000)
    expect(pg.locator("#app-reading")).not_to_be_empty()
    _shot(pg, "a3-chat-chip-opens-page.png")
    REPORT["a3_stream"] = {
        "stop_button_seen_while_streaming": streaming_seen,
        "chips": chips.count(),
        "console_errors": con.errors,
    }
    print("A3 stream", REPORT["a3_stream"])
    assert streaming_seen


def test_a3_chat_stop(browser: Browser, stack: Stack) -> None:
    pg, con, _ids = _chat_page(browser, stack)
    pg.evaluate("window.__chat.mode = 'slow'")
    log = pg.get_by_role("log", name="Conversation")
    _ask(pg, "Tell me a long story")
    expect(log).to_contain_text("and the graph links them", timeout=5_000)
    stop = pg.get_by_role("button", name="Stop generating")
    expect(stop).to_be_visible()
    stop.click()
    expect(log.locator(".chat-note--stopped")).to_have_text("stopped", timeout=5_000)
    expect(log).to_contain_text("The atlas groups pages")  # partial text kept
    expect(pg.get_by_role("button", name="Stop generating")).to_have_count(0)
    box = pg.get_by_role("textbox", name="Ask the librarian")
    expect(box).to_be_enabled()
    _shot(pg, "a3-chat-stopped.png")
    # A new question works after a stop.
    pg.evaluate("window.__chat.mode = 'fast'")
    _ask(pg, "Again please")
    expect(log).to_contain_text("Second sentence arrives last.", timeout=10_000)
    REPORT["a3_stop"] = {"console_errors": con.errors}


def test_a3_chat_errors(browser: Browser, stack: Stack) -> None:
    pg, con, _ = _chat_page(browser, stack)  # mode stays "off": requests reach Playwright routes
    log = pg.get_by_role("log", name="Conversation")
    cases: list[tuple[str, Callable[[Route], None], str]] = [
        (
            "server 500",
            lambda r: r.fulfill(status=500, json={"detail": "boom"}),
            "Server error (HTTP 500)",
        ),
        (
            "budget 429",
            lambda r: r.fulfill(status=429, json={"detail": "Daily chat budget spent"}),
            "Daily chat budget spent",
        ),
        ("network down", lambda r: r.abort("connectionrefused"), "Could not reach the API"),
        (
            "cut off mid-reply",
            lambda r: r.fulfill(
                status=200,
                content_type="text/event-stream",
                body='data: {"type":"token","content":"Half an answ"}\n\n',
            ),
            "The response ended early",
        ),
    ]
    seen: dict[str, str] = {}
    for i, (name, handler, message) in enumerate(cases):
        pg.route("**/api/chat/stream", handler)
        _ask(pg, f"question {i}")
        alert = log.locator(".chat-note--error").nth(i)
        expect(alert).to_have_text(message, timeout=5_000)
        seen[name] = alert.inner_text()
        # The reply box recovers after an error.
        expect(pg.get_by_role("textbox", name="Ask the librarian")).to_be_enabled()
        pg.unroute("**/api/chat/stream")
    expect(log).to_contain_text("Half an answ")
    _shot(pg, "a3-chat-errors.png")
    REPORT["a3_errors"] = {"messages": seen, "console_errors": con.errors}
    print("A3 errors", REPORT["a3_errors"])


# --------------------------------------------------------------------------- A4 narrow


def test_a4_narrow(browser: Browser, stack: Stack) -> None:
    pg, con = _page(browser, stack, 390, 800)
    pg.goto(stack.ui_url, timeout=30_000)
    pg.wait_for_selector(".atlas-label", timeout=90_000)
    toggle = pg.locator("button[aria-controls='app-sidenav']")
    expect(toggle).to_be_visible()
    # No horizontal scroll at 390 px.
    overflow = pg.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    # The chat is closed on load on a narrow screen.
    expect(pg.locator("#chat-panel")).to_have_count(0)
    _shot(pg, "a4-narrow-load.png")

    # Drawer: opens, takes focus on its first link, backdrop shows, page behind is inert; Escape closes
    # it and focus goes back to the menu button.
    toggle.click()
    expect(pg.locator(".app-sidenav.is-open")).to_have_count(1)
    expect(pg.locator(".app-sidenav-backdrop")).to_be_visible()
    assert pg.evaluate("document.querySelector('.app-main').inert") is True
    pg.wait_for_timeout(600)
    focused_in_drawer = pg.evaluate("!!document.activeElement.closest('#app-sidenav')")
    _shot(pg, "a4-narrow-drawer.png")
    pg.keyboard.press("Escape")
    expect(pg.locator(".app-sidenav.is-open")).to_have_count(0)
    expect(toggle).to_be_focused()
    assert pg.evaluate("document.querySelector('.app-main').inert") is False
    # Picking a link closes the drawer.
    toggle.click()
    pg.locator("#app-sidenav").get_by_role("link", name="My syllabus").click()
    expect(pg).to_have_url(re.compile(r"#/syllabus"))
    expect(pg.locator(".app-sidenav.is-open")).to_have_count(0)
    # Backdrop click closes it too.
    toggle.click()
    pg.locator(".app-sidenav-backdrop").click(position={"x": 370, "y": 400})
    expect(pg.locator(".app-sidenav.is-open")).to_have_count(0)

    # Chat focus: opening takes focus in the textarea; Escape closes it and returns focus to the toggle.
    chat_btn = pg.get_by_role("button", name="Agent Chat ↗")
    chat_btn.click()
    expect(pg.locator("#chat-panel")).to_have_count(1)
    expect(pg.get_by_role("textbox", name="Ask the librarian")).to_be_focused()
    _shot(pg, "a4-narrow-chat.png")
    chat_w = pg.locator("#chat-panel").bounding_box()
    pg.keyboard.press("Escape")
    expect(pg.locator("#chat-panel")).to_have_count(0)
    expect(pg.get_by_role("button", name="Agent Chat ↗")).to_be_focused()

    # Both open: one Escape closes the drawer only, a second the chat.
    chat_btn.click()
    toggle.click()
    expect(pg.locator(".app-sidenav.is-open")).to_have_count(1)
    pg.keyboard.press("Escape")
    expect(pg.locator(".app-sidenav.is-open")).to_have_count(0)
    expect(pg.locator("#chat-panel")).to_have_count(1)
    pg.keyboard.press("Escape")
    expect(pg.locator("#chat-panel")).to_have_count(0)
    _shot(pg, "a4-narrow-after-escape.png")
    REPORT["a4"] = {
        "h_overflow_px": overflow,
        "drawer_focus_inside": focused_in_drawer,
        "chat_box": chat_w,
        "console_errors": con.errors,
    }
    print("A4", REPORT["a4"])
    assert overflow <= 1, f"page scrolls sideways by {overflow}px at 390px"


# --------------------------------------------------------------------------- A5 sidebar memory


def test_a5_sidebar_remembered(browser: Browser, stack: Stack) -> None:
    pg, con = _page(browser, stack)
    pg.goto(stack.ui_url, timeout=30_000)
    nav = pg.locator("#app-sidenav")
    toggle = pg.locator("button[aria-controls='app-sidenav']")
    pg.wait_for_selector(".atlas-label", timeout=90_000)
    expect(nav).not_to_have_class(re.compile("is-hidden"))
    toggle.click()
    expect(nav).to_have_class(re.compile("is-hidden"))
    stored = pg.evaluate("localStorage.getItem('librarian:nav-hidden')")
    _shot(pg, "a5-sidebar-hidden.png")
    pg.reload()
    pg.wait_for_selector(".atlas-label", timeout=90_000)
    hidden_after_reload = "is-hidden" in (nav.get_attribute("class") or "")
    _shot(pg, "a5-sidebar-hidden-after-reload.png")
    toggle.click()
    expect(nav).not_to_have_class(re.compile("is-hidden"))
    pg.reload()
    pg.wait_for_selector(".atlas-label", timeout=90_000)
    shown_after_reload = "is-hidden" not in (nav.get_attribute("class") or "")
    # A pillar opened by hand is not stored (AppNav keeps it in component state): record, not assert.
    chevron = nav.get_by_role("button", name=re.compile(r"^Expand ")).first
    chevron.click()
    expanded_label = chevron.get_attribute("aria-label")
    pg.reload()
    pg.wait_for_selector(".atlas-label", timeout=90_000)
    pillar_open_after_reload = nav.get_by_role("button", name=re.compile(r"^Collapse ")).count() > 0
    _shot(pg, "a5-sidebar-visible-after-reload.png")
    REPORT["a5"] = {
        "stored": stored,
        "hidden_after_reload": hidden_after_reload,
        "visible_after_reload": shown_after_reload,
        "hand_opened_pillar_survives_reload": pillar_open_after_reload,
        "console_errors": con.errors,
    }
    print("A5", REPORT["a5"], expanded_label)
    assert stored == "1"
    assert hidden_after_reload
    assert shown_after_reload


# --------------------------------------------------------------------------- A6 lab note + 429


def test_a6_lab_provider_note(browser: Browser, stack: Stack) -> None:
    pg, con = _page(browser, stack)
    pg.goto(f"{stack.ui_url}/#/labs/{ONLINE_LAB}", timeout=30_000)
    run_btn = pg.get_by_role("button", name=re.compile(r"Run"))
    expect(run_btn.first).to_be_visible(timeout=30_000)
    run_btn.first.click()
    out = pg.locator(".lab-output")
    expect(out).to_contain_text("this lab calls a model provider", timeout=30_000)
    expect(out).to_contain_text("provider keys are not passed to labs")
    _shot(pg, "a6-lab-provider-note.png")
    stop = pg.get_by_role("button", name=re.compile("Stop"))
    if stop.count():
        stop.first.click()
    REPORT["a6_lab"] = {"console_errors": con.errors}


def test_a6_study_write_429(browser: Browser, stack: Stack) -> None:
    pg, con = _page(browser, stack)
    calls: list[str] = []

    def too_many(route: Route) -> None:
        calls.append(route.request.url)
        route.fulfill(
            status=429, json={"detail": "Too many requests"}, headers={"Retry-After": "30"}
        )

    pg.route("**/api/courses/quiz-results", too_many)
    pg.route("**/api/courses/flashcard-results", too_many)
    pg.goto(f"{stack.ui_url}/#/quiz/{QUIZ}", timeout=30_000)
    group = pg.get_by_role("group", name="Answers")
    expect(group).to_be_visible(timeout=30_000)
    group.get_by_role("button").first.click()
    expect(pg.get_by_role("alert").filter(has_text="That answer was not saved.")).to_be_visible(
        timeout=5_000
    )
    # The question is still answerable (nothing locked, no crash).
    expect(group.get_by_role("button").first).to_be_enabled()
    _shot(pg, "a6-quiz-429.png")
    quiz_calls = len(calls)

    # Flashcards swallow a failed write silently: record what the learner sees.
    pg.goto(f"{stack.ui_url}/#/flashcards/{QUIZ}", timeout=30_000)
    card = pg.locator(".flashcard")
    expect(card).to_be_visible(timeout=30_000)
    count_before = pg.locator(".flashcard-count").inner_text()
    card.click()
    pg.get_by_role("button", name="Knew it").click()
    expect(pg.get_by_role("alert")).to_contain_text("That grade was not saved.")
    count_after = pg.locator(".flashcard-count").inner_text()
    alerts = pg.get_by_role("alert").count()
    _shot(pg, "a6-flashcard-429.png")
    REPORT["a6_429"] = {
        "quiz_calls": quiz_calls,
        "flashcard_calls": len(calls) - quiz_calls,
        "flashcard_advanced": count_before != count_after,
        "flashcard_alerts": alerts,
        "console_errors": con.errors,
    }
    print("A6 429", REPORT["a6_429"])
    assert len(calls) - quiz_calls == 1


# --------------------------------------------------------------------------- Part B


def _sit(
    pg: Page, stack: Stack, subject_title: str, shot: str, experience: str | None = None
) -> dict[str, Any]:
    """One intake sitting, free text empty (so the server makes no model call)."""
    pg.goto(f"{stack.ui_url}/#/intake", timeout=30_000)
    expect(pg.get_by_role("heading", name="Find your starting point", level=1)).to_be_visible(
        timeout=30_000
    )
    pg.get_by_label("Analyst").check()
    pg.get_by_label("Be able to do the work").check()
    pg.locator("main").get_by_role("checkbox", name=re.compile(subject_title)).first.check()
    if experience:
        pg.get_by_label(f"Experience with {subject_title}").select_option(value=experience)
    _shot(pg, f"{shot}-intake-profile.png")
    start = pg.get_by_role("button", name="Start")
    expect(start).to_be_enabled()
    # Free-text fields stay empty on purpose.
    assert pg.locator("textarea").first.input_value() == ""
    start.click()
    answered = 0
    parts_seen = 0
    for part in (1, 2):
        part_h = pg.get_by_role("heading", name=f"{subject_title}: part {part} of 2")
        # Part 2 only appears when part 1 leaves the tier open: wait for it or for the results.
        pg.wait_for_selector(
            f"h2:has-text('part {part} of 2'), h2:has-text('{subject_title}: ')", timeout=30_000
        )
        if not part_h.count():
            break
        parts_seen += 1
        fieldsets = pg.locator("form.intake-form fieldset")
        n = fieldsets.count()
        for i in range(n):
            # The first real option for every question, except every third: "I don't know".
            radios = fieldsets.nth(i).locator("input[type=radio]")
            (radios.last if i % 3 == 2 else radios.first).check()
            answered += 1
        if part == 1:
            _shot(pg, f"{shot}-intake-questions.png")
        pg.get_by_role("button", name="Continue").click()
        # Wait for this part to leave: its heading also matches the results selector above, so
        # a fixed pause let a slow answer look like "no part 2" and the block went unanswered.
        expect(part_h).to_be_hidden(timeout=30_000)
    h2 = pg.locator(".intake-card h2").first
    expect(h2).to_be_visible(timeout=30_000)
    tier_heading = h2.inner_text()
    _shot(pg, f"{shot}-intake-results.png")
    pg.get_by_role("button", name="Build my syllabus").click()
    expect(pg).to_have_url(re.compile(r"#/syllabus"))
    expect(pg.get_by_role("heading", name="My syllabus", level=1)).to_be_visible()
    pg.wait_for_selector(".syllabus-module", timeout=30_000)
    _shot(pg, f"{shot}-syllabus.png")
    # Count what the page shows: assigned units (the list shown first) and the folded "Go deeper" ones.
    units = pg.locator(".syllabus-units li")
    total = units.count()
    assigned = pg.locator(".syllabus-module > ul.syllabus-units > li").count()
    labelled = 0
    unlabelled: list[str] = []
    for i in range(total):
        li = units.nth(i)
        if li.locator("span.intake-hint").count():
            labelled += 1
        else:
            unlabelled.append(li.inner_text().strip()[:70])
    return {
        "answered": answered,
        "question_blocks_shown": parts_seen,
        "tier_heading": tier_heading,
        "units_in_dom": total,
        "assigned_visible": assigned,
        "with_tier_or_depth_label": labelled,
        "without_label": unlabelled[:8],
        "modules": pg.locator(".syllabus-module").count(),
        "summary_line": pg.locator(".intake-card > p.intake-hint").first.inner_text(),
        "gaps": pg.locator(".syllabus-module > p.intake-hint").all_inner_texts()[:6],
    }


@pytest.mark.parametrize(
    ("db", "subject", "shot"),
    [
        ("sitB1", "Data Analytics", "b-da"),
        ("sitB2", "Generative AI", "b-genai"),
        # Experience "use at work" starts on core questions, so block 2 can appear (never-used ends after one).
        ("sitB3", "Data Analytics", "b-da-experienced"),
        # The three subjects whose question pool was written on 2026-12-25 (#226).
        ("sitB4", "Programming", "b-prog"),
        ("sitB5", "Data Engineering", "b-de"),
        ("sitB6", "AI Engineering", "b-aie"),
    ],
)
def test_b_intake_sitting(browser: Browser, stack: Stack, db: str, subject: str, shot: str) -> None:
    # Close every page an earlier test left open. On reconnect they would all refetch the glossary
    # and semantic edges, which take 25-40 s each on the cold API, and the new page's one
    # GET /api/intake would wait behind them: the profile form then never left "Loading...".
    for ctx in browser.contexts:
        ctx.close()
    # A fresh temporary database per sitting: a finished intake locks a retake for a while.
    stack.stop_api()
    stack.start_api(db)
    pg, con = _page(browser, stack)
    result = _sit(pg, stack, subject, shot, None if db in ("sitB1", "sitB2") else "use-at-work")
    api = stack.get("/api/syllabus")
    result["api_subjects"] = [
        (
            s["subject"],
            s["tier"],
            s["assigned"],
            s["done"],
            s["open"],
            len(s["modules"]),
            sum(len(m["units"]) for m in s["modules"]),
        )
        for s in api["subjects"]
    ]
    result["api_unit_status"] = {}
    for s in api["subjects"]:
        for m in s["modules"]:
            for u in m["units"]:
                result["api_unit_status"][u["status"]] = (
                    result["api_unit_status"].get(u["status"], 0) + 1
                )
    # Navigation: "My syllabus" in the side navigation reaches the same page.
    pg.goto(stack.ui_url, timeout=30_000)
    pg.locator("#app-sidenav").get_by_role("link", name="My syllabus").click()
    expect(pg.get_by_role("heading", name="My syllabus", level=1)).to_be_visible()
    result["console_errors"] = list(con.errors)
    REPORT[f"b_{shot}"] = result
    print("B", shot, json.dumps(result, indent=1, default=str))
    assert re.search(r"(Foundations|Practitioner|Specialist)$", result["tier_heading"])
    assert result["units_in_dom"] > 0


def _sector_ids(stack: Stack) -> list[str]:
    """Largest-first domain sector ids, derived as the atlas does (area of the first domain)."""
    graph = stack.get("/api/graph")
    area_of = {d: a["id"] for a in graph["areas"] for d in a["domains"]}
    counts: dict[str, int] = {}
    for n in graph["nodes"]:
        if n["data"].get("domain"):
            sid = area_of.get(n["data"]["domain"][0], n["data"]["domain"][0])
            counts[sid] = counts.get(sid, 0) + 1
    return sorted(counts, key=lambda k: -counts[k])


def test_a4_drawer_takes_focus(browser: Browser, stack: Stack) -> None:
    pg, _con = _page(browser, stack, 390, 800)
    pg.goto(stack.ui_url, timeout=30_000)
    pg.wait_for_selector(".atlas-label", timeout=90_000)
    pg.locator("button[aria-controls='app-sidenav']").click()
    expect(pg.locator(".app-sidenav.is-open")).to_have_count(1)
    pg.wait_for_timeout(600)
    assert pg.evaluate("!!document.activeElement.closest('#app-sidenav')"), (
        "focus after opening: " + pg.evaluate("document.activeElement.outerHTML.slice(0,100)")
    )
