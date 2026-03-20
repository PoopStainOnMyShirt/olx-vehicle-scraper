import asyncio
import json
import pandas as pd
from playwright.async_api import async_playwright
from url_generator import generate_start_url
from db_manager import init_db, save_listings

async def scrape_all_olx_pages(initial_url):
    all_listings = []
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False, # The "Secret Sauce" for stability
            args=[
                "--window-size=200,200", 
                "--window-position=0,0",
                "--mute-audio"
            ]
        )
        # Make the viewport match the small window
        context = await browser.new_context(
            viewport={'width': 200, 'height': 200}
        )

        page = await context.new_page()

        await page.set_extra_http_headers({
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "en-US,en;q=0.9",
            "Sec-Fetch-Site": "same-site",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Dest": "empty",
        })
        
        current_url = initial_url
        
        while current_url:
            print(f"Navigating to: {current_url[:100]}...")
            await page.goto(current_url, wait_until="networkidle")
            
            # Extract JSON from the browser body
            json_text = await page.inner_text("body")
            
            try:
                data = json.loads(json_text)
                listings = data.get("data", [])
                all_listings.extend(listings)
                print(f"Fetched {len(listings)} items. Total so far: {len(all_listings)}")
                
                # Update URL for next iteration
                metadata = data.get("metadata", {})
                current_url = metadata.get("next_page_url")
                
                #await asyncio.sleep(1) # Be respectful to the API
                
            except json.JSONDecodeError:
                print("End of data reached or request blocked.")
                break
        
        await browser.close()

    if all_listings:
        print(f"Scraped {len(all_listings)} listings total.")
    else:
        print("No data collected.")

    return all_listings

def normalize_filename(term):
    clean = ''.join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in term)
    return '_'.join(clean.strip().split())


if __name__ == "__main__":
    init_db()
    search_term = input("Enter search term: ").strip()
    if not search_term:
        print("Search term is required")
        raise SystemExit(1)

    start_url = generate_start_url(search_term)
    print(f"Using start URL: {start_url}")
    listings = asyncio.run(scrape_all_olx_pages(start_url))
    if listings:
        search_id = save_listings(search_term, listings)
        print(f"Saved to database with search_id: {search_id}")


def run_scrape_for_term(search_term, location='1000001'):
    init_db()
    start_url = generate_start_url(search_term, location)
    print(f"Scraping {search_term}...")
    listings = asyncio.run(scrape_all_olx_pages(start_url))
    search_id = None
    if listings:
        search_id = save_listings(search_term, listings)
    return {
        'search_term': search_term,
        'url': start_url,
        'search_id': search_id,
        'count': len(listings),
    }