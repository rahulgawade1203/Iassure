import requests
import json
import os
import time
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

API_KEY = os.getenv('CRAWL4AI_API_KEY')
ENDPOINT = os.getenv('CRAWL4AI_ENDPOINT')

url = 'https://www.pngjewellers.com/collections/jewellery'

js_code = """
(async () => {
    for(let i = 0; i < 5; i++) {
        window.scrollTo(0, document.body.scrollHeight);
        await new Promise(r => setTimeout(r, 1500));
    }
    await new Promise(r => setTimeout(r, 3000));
})();
"""

print("💍 PNG JEWELLERS PRODUCT SCRAPER")
print("="*60)
print(f"Scraping: {url}\n")

try:
    # Step 1: Get product URLs from collection page
    print("Step 1: Fetching product URLs...")
    response = requests.post(
        ENDPOINT,
        json={
            'url': url,
            'apikey': API_KEY,
            'js_code': js_code,
            'cache_mode': 'bypass',
            'page_timeout': 60000
        },
        timeout=90
    )
    
    if response.status_code != 200:
        print(f"❌ Error: HTTP {response.status_code}")
        exit(1)
    
    result = response.json()
    links = result.get('links', [])
    images = result.get('images', [])
    
    # Debug: print some links
    print(f"Total links found: {len(links)}")
    if links:
        print("Sample links:")
        for i, link in enumerate(links[:10]):
            print(f"  {i+1}: {link.get('href', '')}")
    
    # Extract unique product URLs
    product_urls = []
    seen_urls = set()
    for link in links:
        href = link.get('href', '')
        if '/products/' in href:  # Adjusted for Shopify-style URLs
            full_url = href if href.startswith('http') else 'https://www.pngjewellers.com' + href
            if full_url not in seen_urls:
                product_urls.append(full_url)
                seen_urls.add(full_url)
                if len(product_urls) >= 20:
                    break
    
    print(f"✓ Found {len(product_urls)} product URLs\n")
    
    # Step 2: Scrape each product page for details
    print("Step 2: Fetching product details...")
    products = []
    
    # Define schema for product pages
    product_schema = {
        "name": "Product Details",
        "baseSelector": "body",
        "fields": [
            {
                "name": "title",
                "selector": "h1.product-title",
                "type": "text"
            },
            {
                "name": "price",
                "selector": ".product-price .price",
                "type": "text"
            },
            {
                "name": "image",
                "selector": "img.product-image",
                "type": "attribute",
                "attribute": "src"
            }
        ]
    }
    
    for idx, product_url in enumerate(product_urls[:20], 1):
        print(f"  Scraping product {idx}/20...", end='\r')
        
        try:
            prod_response = requests.post(
                ENDPOINT,
                json={
                    'url': product_url,
                    'apikey': API_KEY,
                    'json_css_schema': product_schema,
                    'cache_mode': 'bypass',
                    'page_timeout': 30000
                },
                timeout=45
            )
            
            if prod_response.status_code == 200:
                prod_result = prod_response.json()
                
                # Try to get data from extractions
                if prod_result.get('extractions') and len(prod_result['extractions']) > 0:
                    details = prod_result['extractions'][0]
                    name = details.get('title', f'PNG Jewellery Product {idx}')
                    image = details.get('image', '')
                    price = details.get('price', '')
                else:
                    # Fallback to images from the product page
                    prod_images = prod_result.get('images', [])
                    name = f'PNG Jewellery Product {idx}'
                    image = ''
                    price = ''
                    
                    # Try to get the main product image
                    for img in prod_images:
                        if 'product' in img.get('src', '').lower():
                            image = img.get('src', '')
                            break
                    
                    if not image and prod_images:
                        image = prod_images[0].get('src', '')
                
                # Ensure image URL is absolute
                if image and not image.startswith('http'):
                    image = 'https:' + image if image.startswith('//') else 'https://www.pngjewellers.com' + image
                
                products.append({
                    "id": idx,
                    "name": name.strip() if name else f'PNG Jewellery Product {idx}',
                    "image": image,
                    "url": product_url,
                    "price": price.strip() if price else ""
                })
            else:
                # If request fails, add with basic info
                products.append({
                    "id": idx,
                    "name": f'PNG Jewellery Product {idx}',
                    "image": '',
                    "url": product_url,
                    "price": ""
                })
            
            # Small delay to avoid rate limiting
            time.sleep(0.5)
            
        except Exception as e:
            print(f"\n⚠️  Error fetching product {idx}: {e}")
            products.append({
                "id": idx,
                "name": f'PNG Jewellery Product {idx}',
                "image": '',
                "url": product_url,
                "price": ""
            })
    
    print(f"\n\n✅ Successfully scraped {len(products)} products\n")
    
    # Save to JSON
    output_file = 'png_products.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(products, f, indent=2, ensure_ascii=False)
    
    print(f"💾 Saved to: {output_file}")
    print("="*60)
    print("\n📦 PRODUCT DATA (JSON FORMAT):\n")
    print(json.dumps(products, indent=2, ensure_ascii=False))
    print("\n" + "="*60)
    print(f"✨ Total: {len(products)} products")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()