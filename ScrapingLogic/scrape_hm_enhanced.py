import requests
import json
import os
import time
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

API_KEY = os.getenv("CRAWL4AI_API_KEY")
ENDPOINT = os.getenv("CRAWL4AI_ENDPOINT")

url = "https://www2.hm.com/en_us/women/new-arrivals/view-all.html"

# Scroll and wait for React hydration
js_code = """
(async () => {
  for (let i = 0; i < 6; i++) {
    window.scrollTo(0, document.body.scrollHeight);
    await new Promise(r => setTimeout(r, 1500));
  }
  await new Promise(r => setTimeout(r, 4000));
})();
"""

print("🛍️  H&M PRODUCT SCRAPER - ADVANCED RENDER MODE")
print("=" * 60)
print(f"Scraping: {url}\n")

try:
    # Step 1: Fetch product URLs from the listing page
    print("Step 1: Fetching product URLs...")
    response = requests.post(
        ENDPOINT,
        json={
            "url": url,
            "apikey": API_KEY,
            "js_code": js_code,
            "cache_mode": "bypass",
            "render_js": True,
            "wait_for_selector": "a[href*='/productpage.']",
            "page_timeout": 90000
        },
        timeout=120
    )

    if response.status_code != 200:
        print(f"❌ Error: HTTP {response.status_code}")
        exit(1)

    result = response.json()
    links = result.get("links", [])

    product_urls = []
    seen = set()
    for link in links:
        href = link.get("href", "")
        if "/productpage." in href and ".html" in href:
            full_url = href if href.startswith("http") else "https://www2.hm.com" + href
            if full_url not in seen:
                seen.add(full_url)
                product_urls.append(full_url)
                if len(product_urls) >= 20:
                    break

    print(f"✓ Found {len(product_urls)} product URLs\n")

    # Step 2: Fetch product details from each page
    print("Step 2: Fetching product details...")
    products = []

    for idx, product_url in enumerate(product_urls, 1):
        print(f"  Scraping product {idx}/20...", end="\r")

        try:
            prod_response = requests.post(
                ENDPOINT,
                json={
                    "url": product_url,
                    "apikey": API_KEY,
                    "render_js": True,
                    "cache_mode": "bypass",
                    "wait_for_selector": "h1, span[class*='price']",
                    "js_code": "await new Promise(r => setTimeout(r, 3000));",
                    "page_timeout": 60000,
                    "json_css_schema": {
                        "name": "Product Details",
                        "baseSelector": "body",
                        "fields": [
                            {
                                "name": "title",
                                "selector": "h1[class*='product-item-headline'], h1.pdp-name",
                                "type": "text"
                            },
                            {
                                "name": "price",
                                "selector": "span[class*='price'], span.pdp-price-value, .price",
                                "type": "text"
                            },
                            {
                                "name": "image",
                                "selector": "img[src*='product'], img[src*='hm.com']",
                                "type": "attribute",
                                "attribute": "src"
                            }
                        ]
                    }
                },
                timeout=90
            )

            if prod_response.status_code != 200:
                raise Exception(f"HTTP {prod_response.status_code}")

            prod_data = prod_response.json()
            extraction = {}
            if prod_data.get("extractions"):
                extraction = prod_data["extractions"][0]

            name = extraction.get("title", f"H&M Product {idx}")
            price = extraction.get("price", "")
            image = extraction.get("image", "")

            # Fallback for image if missing
            if not image and prod_data.get("images"):
                imgs = [img["src"] for img in prod_data["images"] if "hm.com" in img.get("src", "")]
                image = imgs[0] if imgs else ""

            if image and image.startswith("//"):
                image = "https:" + image
            if "?imwidth=" in image:
                image = image.split("?")[0] + "?imwidth=1536"

            products.append({
                "id": idx,
                "name": name.strip(),
                "price": price.strip(),
                "image": image.strip(),
                "url": product_url
            })

            time.sleep(0.6)

        except Exception as e:
            print(f"\n⚠️ Error fetching product {idx}: {e}")
            products.append({
                "id": idx,
                "name": f"H&M Product {idx}",
                "price": "",
                "image": "",
                "url": product_url
            })

    print(f"\n✅ Scraped {len(products)} products successfully\n")

    # Step 3: Save to JSON
    output_file = "hm_products.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(products, f, indent=2, ensure_ascii=False)

    print(f"💾 Saved to {output_file}")
    print("=" * 60)
    print(json.dumps(products, indent=2, ensure_ascii=False))

except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
