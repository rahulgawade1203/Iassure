import os
import re
import time
import json
import requests
from dotenv import load_dotenv

# Load env
load_dotenv()
API_KEY = os.getenv('CRAWL4AI_API_KEY')
ENDPOINT = os.getenv('CRAWL4AI_ENDPOINT')

LISTING_URL = 'https://99bookstores.com/collections/all'

# JS to ensure dynamic loading (scroll)
js_code = """
(async () => {
  for (let i=0;i<4;i++){
    window.scrollTo(0, document.body.scrollHeight);
    await new Promise(r=>setTimeout(r,1500));
  }
  await new Promise(r=>setTimeout(r,2000));
})();
"""

CURRENCY_RE = re.compile(r'(?:\$|USD|Rs\.?|₹)\s?\d{1,3}(?:[\,\.]\d{3})*(?:[\.,]\d{1,2})?')

print("Starting 99bookstores scraper...")
print(f"Listing page: {LISTING_URL}")

if not API_KEY or not ENDPOINT:
    raise SystemExit("Missing CRAWL4AI_API_KEY or CRAWL4AI_ENDPOINT in .env")

# Step 1: fetch listing page via Crawl4AI
resp = requests.post(
    ENDPOINT,
    json={
        'url': LISTING_URL,
        'apikey': API_KEY,
        'js_code': js_code,
        'cache_mode': 'bypass',
        'page_timeout': 60000
    },
    timeout=90
)
resp.raise_for_status()
result = resp.json()

links = result.get('links', [])

print(f"Found {len(links)} links on listing page")

# Gather candidate product URLs: keep only product detail pages
candidate_urls = []
seen = set()
for link in links:
    href = (link.get('href') or '').strip()
    if not href:
        continue
    full = href if href.startswith('http') else 'https://99bookstores.com' + href
    full = full.split('#')[0].split('?')[0]
    if '/products/' not in full:
        continue
    if full in seen:
        continue
    seen.add(full)
    candidate_urls.append(full)
    if len(candidate_urls) >= 80:
        break

print(f"Collected {len(candidate_urls)} candidate product URLs")

# Step 2: visit candidate URLs until we have 20 books with image,url,price
books = []

def pick_image(primary, images_list):
    candidates = []
    if primary:
        candidates.append(primary)
    for item in images_list or []:
        src = item.get('src') or ''
        if not src:
            continue
        if src.startswith('//'):
            src = 'https:' + src
        elif src.startswith('/'):
            src = 'https://99bookstores.com' + src
        # prefer product assets, skip generic icons
        if 'fastrr' in src.lower():
            continue
        if 'cdn.shopify.com' in src or '/products/' in src:
            candidates.append(src)
        elif src.startswith('http'):
            candidates.append(src)
    # keep order, return first distinct
    for src in candidates:
        if src:
            return src
    return ''

def normalize_text(value: str) -> str:
    if not value:
        return ''
    text = value.strip()
    return re.sub(r'\s+', ' ', text)

# Schema we will try for product pages (via Crawl4AI extraction)
product_schema = {
    "name": "BookDetails",
    "baseSelector": "body",
    "fields": [
        {"name": "title", "selector": "h1", "type": "text"},
        {"name": "price_raw", "selector": "[class*=price]", "type": "text"},
        {"name": "image_meta", "selector": "meta[property=\"og:image\"]", "type": "attribute", "attribute": "content"},
        {"name": "price_meta", "selector": "meta[property=\"product:price:amount\"]", "type": "attribute", "attribute": "content"},
        {"name": "title_meta", "selector": "meta[property=\"og:title\"]", "type": "attribute", "attribute": "content"}
    ]
}

for idx, purl in enumerate(candidate_urls):
    if len(books) >= 20:
        break
    try:
        print(f"Fetching product page {idx+1}: {purl}")
        p_resp = requests.post(
            ENDPOINT,
            json={
                'url': purl,
                'apikey': API_KEY,
                'json_css_schema': product_schema,
                'cache_mode': 'bypass',
                'page_timeout': 45000
            },
            timeout=60
        )
        p_resp.raise_for_status()
        p_res = p_resp.json()

        # Try structured extraction first
        extr = p_res.get('extractions') or []
        data = extr[0] if extr else {}

        meta = p_res.get('metadata', {}) or {}

        title = normalize_text(data.get('title') or data.get('title_meta') or meta.get('og:title') or '')
        price = normalize_text(data.get('price_meta') or data.get('price_raw') or meta.get('product:price:amount') or '')

        if not price:
            combined_text = ''
            for key in ['markdown', 'text']:
                value = p_res.get(key)
                if isinstance(value, str):
                    combined_text += '\n' + value
            combined_text += '\n' + json.dumps(p_res)
            match = CURRENCY_RE.search(combined_text)
            if match:
                price = match.group(0)

        primary_image = normalize_text(data.get('image_meta') or meta.get('og:image') or '')
        image = pick_image(primary_image, p_res.get('images'))

        if image.startswith('//'):
            image = 'https:' + image
        if image.startswith('/'):
            image = 'https://99bookstores.com' + image

        if not title:
            # derive from URL if nothing else
            slug = purl.rstrip('/').split('/')[-1]
            title = normalize_text(slug.replace('-', ' '))

        if not image:
            print("  -> Skipped (no suitable image found)")
            continue

        books.append({
            'id': len(books) + 1,
            'name': title,
            'image': image,
            'url': purl,
            'price': price
        })
        print(f"  -> Added (total {len(books)})")

        # polite delay
        time.sleep(0.6)

    except Exception as e:
        print(f"  Error fetching {purl}: {e}")
        time.sleep(0.5)

books = books[:20]

out_path = os.path.join(os.path.dirname(__file__), 'books.json')
with open(out_path, 'w', encoding='utf-8') as f:
    json.dump(books, f, indent=2, ensure_ascii=False)

print(f"Done. Saved {len(books)} books to {out_path}")
