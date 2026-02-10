"""Screenshot walkthrough of ScootShare E2E flows using async Playwright + CDP."""

import asyncio
import os
import base64
from playwright.async_api import async_playwright, Page

BASE_URL = "http://localhost:8000"
SCREENSHOT_DIR = "/home/user/Turo-Scooters/screenshots"
CHROMIUM_PATH = "/root/.cache/ms-playwright/chromium-1194/chrome-linux/chrome"

os.makedirs(SCREENSHOT_DIR, exist_ok=True)

step = 0


async def screenshot(page: Page, name: str):
    """Take a screenshot using CDP to bypass font-loading hang."""
    global step
    step += 1
    path = os.path.join(SCREENSHOT_DIR, f"{step:02d}_{name}.png")
    cdp = await page.context.new_cdp_session(page)
    result = await cdp.send("Page.captureScreenshot", {"format": "png"})
    img_data = base64.b64decode(result["data"])
    with open(path, "wb") as f:
        f.write(img_data)
    await cdp.detach()
    print(f"  [{step:02d}] {name} ({len(img_data)} bytes)", flush=True)
    return path


async def wait_for_thinking(page: Page, buffer_ms=2000):
    try:
        await page.wait_for_selector(
            '[data-testid="thinking-indicator"]', timeout=5000
        )
    except Exception:
        pass
    await page.wait_for_selector(
        '[data-testid="thinking-indicator"]', state="hidden", timeout=30000
    )
    await page.wait_for_timeout(buffer_ms)


async def run():
    global step
    step = 0

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            executable_path=CHROMIUM_PATH,
            args=["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"],
        )

        # ── 1. WELCOME SCREEN ──
        print("\n== 1. Welcome Screen ==", flush=True)
        page = await browser.new_page(viewport={"width": 390, "height": 844})
        await page.goto(BASE_URL, wait_until="domcontentloaded", timeout=10000)
        await page.wait_for_selector("text=help you find", timeout=15000)
        await page.wait_for_timeout(1000)
        await screenshot(page, "welcome_screen")

        # ── 2. FIND SCOOTERS (quick reply) ──
        print("\n== 2. Find Scooters ==", flush=True)
        await page.locator("text=Find scooters nearby").click()
        await page.wait_for_timeout(500)
        await screenshot(page, "finding_scooters_thinking")

        await wait_for_thinking(page)
        await screenshot(page, "scooters_found")

        await page.evaluate(
            "document.querySelector('.chat-container')?.scrollTo(0, 99999)"
        )
        await page.wait_for_timeout(500)
        await screenshot(page, "scooters_found_scrolled")

        # ── 3. CHEAPEST SCOOTER ──
        print("\n== 3. Cheapest Scooter ==", flush=True)
        input_field = page.locator('input[placeholder="Ask about scooters..."]')
        await input_field.fill("What's the cheapest scooter?")
        await screenshot(page, "typing_cheapest")

        await page.locator('button:has-text("→")').click()
        await page.wait_for_timeout(300)
        await screenshot(page, "cheapest_thinking")

        await wait_for_thinking(page)
        await page.evaluate(
            "document.querySelector('.chat-container')?.scrollTo(0, 99999)"
        )
        await page.wait_for_timeout(500)
        await screenshot(page, "cheapest_response")

        # ── 4. BOOKING FLOW ──
        print("\n== 4. Booking Flow ==", flush=True)
        await input_field.fill("Book a scooter for 2 hours")
        await page.locator('button:has-text("→")').click()
        await page.wait_for_timeout(300)
        await screenshot(page, "booking_request")

        await wait_for_thinking(page)
        await page.evaluate(
            "document.querySelector('.chat-container')?.scrollTo(0, 99999)"
        )
        await page.wait_for_timeout(500)
        await screenshot(page, "booking_options")

        # Click book button if visible
        try:
            book_btn = page.locator(
                "text=/Book for|Book Now|Confirm Booking|Book 2/i"
            ).first
            if await book_btn.is_visible(timeout=3000):
                await book_btn.click()
                await page.wait_for_timeout(1500)
                await screenshot(page, "after_book_click")
                try:
                    await page.wait_for_selector(
                        "text=/all set|Confirmed|Booked|Success/i", timeout=10000
                    )
                except Exception:
                    pass
                await page.evaluate(
                    "document.querySelector('.chat-container')?.scrollTo(0, 99999)"
                )
                await page.wait_for_timeout(500)
                await screenshot(page, "booking_confirmed")
        except Exception as e:
            print(f"  (No book button: {e})", flush=True)

        # ── 5. VIEW BOOKING ──
        print("\n== 5. View Booking ==", flush=True)
        await input_field.fill("Show my booking")
        await page.locator('button:has-text("→")').click()
        await wait_for_thinking(page)
        await page.evaluate(
            "document.querySelector('.chat-container')?.scrollTo(0, 99999)"
        )
        await page.wait_for_timeout(500)
        await screenshot(page, "view_booking")

        await page.close()

        # ── 6. GENERAL CHAT ──
        print("\n== 6. General Chat ==", flush=True)
        page2 = await browser.new_page(viewport={"width": 390, "height": 844})
        await page2.goto(BASE_URL, wait_until="domcontentloaded", timeout=10000)
        await page2.wait_for_selector("text=help you find", timeout=15000)

        input2 = page2.locator('input[placeholder="Ask about scooters..."]')
        await input2.fill("Hello! What can you do?")
        await screenshot(page2, "chat_typing")

        await page2.locator('button:has-text("→")').click()
        await wait_for_thinking(page2)
        await page2.evaluate(
            "document.querySelector('.chat-container')?.scrollTo(0, 99999)"
        )
        await page2.wait_for_timeout(500)
        await screenshot(page2, "chat_response")

        await page2.close()

        # ── 7. TOP RATED ──
        print("\n== 7. Top Rated ==", flush=True)
        page3 = await browser.new_page(viewport={"width": 390, "height": 844})
        await page3.goto(BASE_URL, wait_until="domcontentloaded", timeout=10000)
        await page3.wait_for_selector("text=Top rated", timeout=15000)

        await page3.locator("text=Top rated").click()
        await page3.wait_for_timeout(300)
        await screenshot(page3, "top_rated_thinking")

        await wait_for_thinking(page3)
        await page3.evaluate(
            "document.querySelector('.chat-container')?.scrollTo(0, 99999)"
        )
        await page3.wait_for_timeout(500)
        await screenshot(page3, "top_rated_response")

        await page3.close()
        await browser.close()

    print(f"\nDone! {step} screenshots saved to {SCREENSHOT_DIR}/", flush=True)


if __name__ == "__main__":
    asyncio.run(run())
