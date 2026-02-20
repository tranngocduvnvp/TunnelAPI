"""
Script to inspect Gemini's DOM after login.
Run this script to:
1. Open a browser with a GUI
2. Allow the user to log in manually
3. After login, dump important selectors

Usage: python scripts/inspect_gemini_dom.py
"""
import asyncio
import json
import os
import sys

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from playwright.async_api import async_playwright

AUTH_FILE = os.path.join(os.path.dirname(__file__), '..', 'auth.json')

async def main():
    async with async_playwright() as p:
        # Check if auth.json exists
        auth_path = AUTH_FILE if os.path.exists(AUTH_FILE) else None
        
        print("Launching browser...")
        browser = await p.chromium.launch(
            headless=False,
            args=["--no-sandbox", "--start-maximized"]
        )
        
        if auth_path:
            print(f"Found auth.json, loading session...")
            context = await browser.new_context(
                storage_state=auth_path,
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                viewport={"width": 1280, "height": 720}
            )
        else:
            print("No auth.json found, starting fresh session...")
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                viewport={"width": 1280, "height": 720}
            )
        
        page = await context.new_page()
        
        print("Navigating to Gemini...")
        await page.goto("https://gemini.google.com/app", wait_until="domcontentloaded")
        
        # Wait for login if needed
        print("\n" + "="*60)
        print("If you see a login page, please login manually.")
        print("Waiting up to 3 minutes for the chat interface to appear...")
        print("="*60 + "\n")
        
        try:
            # Wait for something that indicates we're logged in
            # Could be contenteditable input OR a specific element
            await page.wait_for_function(
                """() => {
                    return document.querySelector('rich-textarea') !== null 
                        || document.querySelector('[contenteditable="true"]') !== null
                        || document.querySelector('textarea') !== null;
                }""",
                timeout=180000  # 3 minutes
            )
            print("✅ Chat interface detected!")
        except Exception as e:
            print(f"❌ Timeout waiting for chat interface: {e}")
            print("Saving current DOM for inspection...")
        
        # Save session if logged in
        print("\nSaving session to auth.json...")
        await context.storage_state(path=AUTH_FILE)
        print(f"Session saved to {AUTH_FILE}")
        
        # Dump selector info
        print("\n" + "="*60)
        print("INSPECTING DOM SELECTORS:")
        print("="*60)
        
        selectors_to_test = [
            "rich-textarea",
            "rich-textarea div[contenteditable]",
            "textarea",
            "[data-testid='chat-input']",
            "div[contenteditable='true']",
            "input[type='text']",
            ".ql-editor",
            "p.placeholder",
            "[placeholder]",
            "model-response",
            ".model-response-text",
            ".response-container",
            ".message-content",
            "[data-message-author-role='user']",
            "[data-message-author-role='assistant']",
        ]
        
        results = {}
        for sel in selectors_to_test:
            try:
                count = await page.locator(sel).count()
                results[sel] = count
                if count > 0:
                    print(f"✅ FOUND [{count}]: {sel}")
                    # Get text content
                    try:
                        text = await page.locator(sel).first.text_content(timeout=1000)
                        if text:
                            print(f"   Text: {text[:100]}...")
                    except:
                        pass
                else:
                    print(f"❌ NOT FOUND: {sel}")
            except Exception as e:
                print(f"❌ ERROR [{sel}]: {e}")
        
        # Send a test message if possible
        print("\n" + "="*60)
        print("TRYING TO SEND A TEST MESSAGE:")
        print("="*60)
        
        # Try to find the input box
        input_candidates = [
            "rich-textarea div[contenteditable]",
            "div[contenteditable='true']",
            "textarea",
        ]
        
        input_found = None
        for sel in input_candidates:
            if await page.locator(sel).count() > 0:
                input_found = sel
                print(f"✅ Using input selector: {sel}")
                break
        
        if input_found:
            try:
                await page.locator(input_found).first.click()
                await page.keyboard.type("Hello, this is a test message. Please respond briefly.")
                print("✅ Typed message. Press Enter to send (or Ctrl+Enter)...")
                
                # Look for send button
                send_button_candidates = [
                    "button[data-testid='send-button']",
                    "button[aria-label='Send message']",
                    "button[mattooltip='Send message']",
                    "button.send-button",
                    "mat-icon:text('send')",
                ]
                
                send_btn = None
                for sel in send_button_candidates:
                    if await page.locator(sel).count() > 0:
                        send_btn = sel
                        print(f"✅ Found send button: {sel}")
                        break
                
                if send_btn:
                    await page.locator(send_btn).click()
                else:
                    print("⚠️  No send button found, pressing Enter...")
                    await page.keyboard.press("Enter")
                
                print("✅ Message sent! Waiting for response...")
                await asyncio.sleep(8)
                
                # Look for response
                response_candidates = [
                    "model-response",
                    ".model-response-text",
                    "[data-message-author-role='model']",
                    "message-content",
                    ".response-container-content",
                ]
                
                print("\nChecking for response selectors after sending:")
                for sel in response_candidates:
                    count = await page.locator(sel).count()
                    if count > 0:
                        print(f"✅ FOUND RESPONSE [{count}]: {sel}")
                        try:
                            text = await page.locator(sel).last.text_content(timeout=2000)
                            print(f"   Response text: {text[:200]}")
                        except:
                            pass
                    else:
                        print(f"❌ NOT FOUND: {sel}")
                        
            except Exception as e:
                print(f"❌ Error sending message: {e}")
        else:
            print("❌ Could not find input box!")
        
        # Save the full page HTML for manual inspection
        print("\nSaving page source...")
        html = await page.content()
        with open("/tmp/gemini_dom.html", "w") as f:
            f.write(html)
        print("Page source saved to /tmp/gemini_dom.html")
        
        print("\n" + "="*60)
        print("Keeping browser open for 30 seconds for manual inspection...")
        print("="*60)
        await asyncio.sleep(30)
        
        await browser.close()
        print("Done!")

if __name__ == "__main__":
    asyncio.run(main())
