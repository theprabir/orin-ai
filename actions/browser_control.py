import asyncio
import subprocess
import requests
from playwright.async_api import async_playwright

_playwright = None
_browser    = None
_page       = None

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
DEBUG_PORT  = 9222

async def _launch_chrome():
    """Launch Chrome with remote debugging if not already open."""
    try:
        requests.get(f"http://localhost:{DEBUG_PORT}/json", timeout=2)
        return  # already running
    except Exception:
        pass

    subprocess.Popen(
        [
            CHROME_PATH,
            f"--remote-debugging-port={DEBUG_PORT}",
            "--restore-last-session",
            "--no-first-run",
            "--no-default-browser-check",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    print("[Orin] Launching Chrome...")
    for _ in range(20):
        await asyncio.sleep(0.5)
        try:
            requests.get(f"http://localhost:{DEBUG_PORT}/json", timeout=1)
            print("[Orin] Chrome ready!")
            return
        except Exception:
            pass

    print("[Orin] Chrome launch timeout.")

async def _get_page():
    """Connect to existing Chrome or launch it first."""
    global _playwright, _browser, _page

    # reuse existing page if still open
    if _page:
        try:
            if not _page.is_closed():
                return _page
        except Exception:
            pass

    # launch Chrome if not running
    await _launch_chrome()
    await asyncio.sleep(2)

    if not _playwright:
        _playwright = await async_playwright().start()

    try:
        # reconnect every time — avoids stale connection issues
        try:
            if _browser:
                await _browser.close()
        except Exception:
            pass

        _browser_ref = await _playwright.chromium.connect_over_cdp(
            f"http://localhost:{DEBUG_PORT}"
        )

        # store in global
        globals()['_browser'] = _browser_ref

        # wait for context
        for _ in range(10):
            contexts = _browser_ref.contexts
            if contexts:
                break
            await asyncio.sleep(0.5)

        contexts = _browser_ref.contexts
        if not contexts:
            print("[Orin] No browser context found.")
            return None

        pages = contexts[0].pages
        if pages:
            page = pages[-1]
        else:
            page = await contexts[0].new_page()

        globals()['_page'] = page
        await asyncio.sleep(0.5)
        return page

    except Exception as e:
        print(f"[Orin] Browser connect error: {e}")
        return None

async def browser_control(parameters: dict) -> str:
    action    = parameters.get("action", "").strip().lower()
    url       = parameters.get("url", "").strip()
    query     = parameters.get("query", "").strip()
    text      = parameters.get("text", "").strip()

    try:
        page = await _get_page()

        if not page:
            return "Couldn't connect to Chrome. Make sure Chrome is installed, Boss."

        # ── go to url ─────────────────────────────────────
        if action == "go_to":
            if not url:
                return "No URL provided."
            if not url.startswith("http"):
                url = "https://" + url
            await page.goto(url, wait_until="domcontentloaded", timeout=20000)
            return f"Opened {url}, Boss."

        # ── search on google ──────────────────────────────
        elif action == "search":
            if not query:
                return "No search query provided."
            search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            await page.goto(search_url, wait_until="domcontentloaded", timeout=20000)
            return f"Searched for '{query}' on Google, Boss."

        # ── click element ─────────────────────────────────
        elif action == "click":
            if not text:
                return "No element text provided to click."
            await page.get_by_text(text, exact=False).first.click()
            return f"Clicked '{text}', Boss."

        # ── type text ─────────────────────────────────────
        elif action == "type":
            if not text:
                return "No text provided to type."
            await page.keyboard.type(text)
            return f"Typed '{text}', Boss."

        # ── scroll ────────────────────────────────────────
        elif action == "scroll":
            direction = parameters.get("direction", "down")
            amount    = int(parameters.get("amount", 500))
            if direction == "down":
                await page.mouse.wheel(0, amount)
            else:
                await page.mouse.wheel(0, -amount)
            return f"Scrolled {direction}, Boss."

        # ── navigation ────────────────────────────────────
        elif action == "back":
            await page.go_back()
            return "Went back, Boss."

        elif action == "forward":
            await page.go_forward()
            return "Went forward, Boss."

        elif action == "reload":
            await page.reload()
            return "Page reloaded, Boss."

        # ── new tab ───────────────────────────────────────
        elif action == "new_tab":
            browser = globals().get('_browser')
            if not browser:
                return "Browser not connected."
            context = browser.contexts[0]
            new_page = await context.new_page()
            globals()['_page'] = new_page
            if url:
                if not url.startswith("http"):
                    url = "https://" + url
                await new_page.goto(url, wait_until="domcontentloaded", timeout=20000)
                return f"Opened {url} in new tab, Boss."
            return "Opened new tab, Boss."

        # ── close tab ─────────────────────────────────────
        elif action == "close":
            await page.close()
            globals()['_page'] = None
            return "Closed the tab, Boss."

        # ── get current url ───────────────────────────────
        elif action == "get_url":
            return f"Current page is {page.url}"

        # ── get page text ─────────────────────────────────
        elif action == "get_text":
            content = await page.inner_text("body")
            return content[:500].strip()

        # ── press key ─────────────────────────────────────
        elif action == "press":
            key = parameters.get("key", "Enter")
            await page.keyboard.press(key)
            return f"Pressed {key}, Boss."

        # ── screenshot ────────────────────────────────────
        elif action == "screenshot":
            path = parameters.get("path", "screenshot.png")
            await page.screenshot(path=path)
            return f"Screenshot saved, Boss."

        else:
            return f"Unknown action: {action}"

    except Exception as e:
        return f"Browser control failed: {str(e)}"