import re
import asyncio
from playwright.async_api import async_playwright, expect

async def run():
    async with async_playwright() as p:
        browser = await p.firefox.launch(headless=False)
        page = await browser.new_page()

        await page.goto("https://playwright.dev/")
        await page.wait_for_timeout(2000)  # milliseconds
        await expect(page).to_have_title(re.compile("Playwright"))
        await page.wait_for_timeout(2000) 

        await page.get_by_role("link", name="Get started").click()
        await page.wait_for_timeout(2000) 
        await expect(
            page.get_by_role("heading", name="Installation")
        ).to_be_visible()

        await page.wait_for_timeout(2000) 

        await browser.close()

if __name__ == "__main__":
    asyncio.run(run())
