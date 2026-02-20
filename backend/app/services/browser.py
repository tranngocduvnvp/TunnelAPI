from playwright.async_api import async_playwright, Browser, BrowserContext, Page
import asyncio
import logging
import os
import re

logger = logging.getLogger(__name__)

AUTH_FILE = os.getenv("AUTH_FILE", os.path.join(os.path.dirname(__file__), '..', '..', '..', 'auth.json'))

# Force headless when PLAYWRIGHT_HEADLESS=true or when no display is available (Docker)
_force_headless = os.getenv("PLAYWRIGHT_HEADLESS", "").lower() in ("true", "1") or not os.getenv("DISPLAY", "")

# Confirmed selectors from DOM inspection
INPUT_SELECTOR = "rich-textarea div[contenteditable]"
SEND_BUTTON_SELECTOR = "button[aria-label='Send message']"
RESPONSE_SELECTOR = ".model-response-text"
STOP_BUTTON_SELECTOR = "button[aria-label='Stop response']"


class BrowserManager:
    def __init__(self):
        self.playwright = None
        self.browser: Browser = None
        self.context: BrowserContext = None
        self.page: Page = None
        self.is_initialized = False
        self._lock = asyncio.Lock()

    async def initialize(self, headless: bool = True):
        """Initialize Playwright and launch browser"""
        if self.is_initialized:
            return

        logger.info(f"Initializing BrowserManager (headless={headless})...")
        self.playwright = await async_playwright().start()

        # Use persistent context if auth.json exists
        auth_path = AUTH_FILE if os.path.exists(AUTH_FILE) else None
        if auth_path:
            logger.info(f"Loading session from {auth_path}")

        self.browser = await self.playwright.chromium.launch(
            headless=headless,
            args=["--no-sandbox", "--disable-setuid-sandbox", "--disable-blink-features=AutomationControlled"]
        )

        context_options = {
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "viewport": {"width": 1280, "height": 720},
        }
        if auth_path:
            context_options["storage_state"] = auth_path

        self.context = await self.browser.new_context(**context_options)
        self.page = await self.context.new_page()

        # Anti-detection: hide webdriver flag
        await self.page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
        """)

        self.is_initialized = True
        logger.info("BrowserManager initialized successfully.")

    async def close(self):
        """Close browser resources"""
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        self.is_initialized = False
        self.page = None
        self.context = None
        self.browser = None
        logger.info("BrowserManager closed.")

    async def login(self):
        """
        Interactive login flow.
        Launches a visible browser window and waits for user to log in.
        In headless environments (Docker), runs headless automatically.
        """
        if self.is_initialized:
            await self.close()

        # Re-initialize in HEADED mode (unless running headless-only env)
        headed = not _force_headless
        if not headed:
            logger.warning("No display available – launching browser in headless mode for login.")
        await self.initialize(headless=not headed)

        try:
            await self.page.goto("https://gemini.google.com/app")
            logger.info("Opened Gemini. Please log in manually in the browser window.")

            try:
                await self.page.wait_for_function(
                    """() => {
                        return document.querySelector('rich-textarea') !== null
                            || document.querySelector('[contenteditable="true"]') !== null;
                    }""",
                    timeout=300000  # 5 minutes
                )
                logger.info("Login detected!")

                # Save storage state (cookies, etc)
                await self.context.storage_state(path=AUTH_FILE)
                logger.info(f"Session saved to {AUTH_FILE}")

            except Exception as e:
                logger.error(f"Login timed out or failed: {e}")

        except Exception as e:
            logger.error(f"Error during login: {e}")

    async def ensure_on_gemini(self):
        """Make sure we are on the Gemini chat page and logged in."""
        if not self.is_initialized:
            # Check if we have a session
            if os.path.exists(AUTH_FILE):
                await self.initialize(headless=True)
            else:
                # Need to login first
                logger.info("No session found. Starting interactive login...")
                await self.login()
                # Re-initialize headless after login
                await self.close()
                await self.initialize(headless=True)

        if "gemini.google.com" not in self.page.url:
            logger.info("Navigating to Gemini...")
            await self.page.goto("https://gemini.google.com/app", wait_until="domcontentloaded")

        # Wait for chat input to be available
        try:
            await self.page.wait_for_selector(INPUT_SELECTOR, timeout=15000)
        except Exception:
            logger.warning("Chat input not found. Session might be expired. Re-logging in...")
            await self.close()
            await self.login()
            await self.initialize(headless=True)
            await self.page.goto("https://gemini.google.com/app", wait_until="domcontentloaded")
            await self.page.wait_for_selector(INPUT_SELECTOR, timeout=15000)

    async def send_message(self, message: str, model: str = "gemini-3-pro") -> str:
        """
        Send a message to Gemini and return the response text.
        Uses confirmed DOM selectors from inspection.
        """
        async with self._lock:  # Prevent concurrent requests
            try:
                await self.ensure_on_gemini()

                # Clear input and type message
                input_el = self.page.locator(INPUT_SELECTOR).first
                await input_el.click()
                # Select all and delete any existing text
                await self.page.keyboard.press("Control+a")
                await self.page.keyboard.press("Delete")
                await input_el.fill(message)

                logger.info(f"Sending message: {message[:80]}...")

                # Count existing responses before sending
                existing_responses = await self.page.locator(RESPONSE_SELECTOR).count()

                # Click the send button
                send_btn = self.page.locator(SEND_BUTTON_SELECTOR)
                await send_btn.wait_for(state="visible", timeout=5000)
                await send_btn.click()

                # Wait for new response to appear
                logger.info("Waiting for response generation to start...")
                await self.page.wait_for_function(
                    f"""() => document.querySelectorAll('.model-response-text').length > {existing_responses}""",
                    timeout=30000
                )

                # Wait for generation to finish:
                # The stop button appears during generation and disappears when done
                logger.info("Waiting for response generation to complete...")
                try:
                    # Wait for stop button to appear
                    await self.page.wait_for_selector(STOP_BUTTON_SELECTOR, timeout=5000)
                    # Then wait for it to disappear (generation complete)
                    await self.page.wait_for_selector(
                        STOP_BUTTON_SELECTOR, state="hidden", timeout=120000
                    )
                except Exception:
                    # If stop button never appeared, generation was very fast
                    # or it already finished. Wait a short time.
                    await asyncio.sleep(3)

                # Extract the last (most recent) response
                responses = self.page.locator(RESPONSE_SELECTOR)
                count = await responses.count()
                if count == 0:
                    logger.warning("No response elements found!")
                    return "Error: No response received from Gemini."

                response_text = await responses.last.inner_text()
                # Cleanup: strip leading/trailing whitespace
                response_text = response_text.strip()
                logger.info(f"Got response ({len(response_text)} chars): {response_text[:100]}...")
                return response_text

            except Exception as e:
                logger.error(f"Error in send_message: {e}", exc_info=True)
                return f"Error communicating with Gemini: {str(e)}"


browser_manager = BrowserManager()
