"""
Quick test: directly call browser_manager.send_message() to verify response extraction works.
"""
import asyncio
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app.services.browser import browser_manager
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")

async def main():
    print("Testing BrowserManager.send_message()...")
    try:
        result = await browser_manager.send_message("Say exactly: 'TunnelAPI test successful!'")
        print("\n" + "="*60)
        print("RESPONSE FROM GEMINI:")
        print("="*60)
        print(result)
        print("="*60)
        if result and "Error" not in result:
            print("\n✅ SUCCESS! Response extraction is working correctly.")
        else:
            print("\n❌ ISSUE: Response may be empty or an error.")
    except Exception as e:
        print(f"\n❌ EXCEPTION: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if browser_manager.is_initialized:
            await browser_manager.close()

if __name__ == "__main__":
    asyncio.run(main())
