Crawl4AI + H&M Scraper

This is a small Python scaffold to scrape H&M product data (jeans and other categories). It prefers to use a Crawl4AI API (if you have one) and falls back to local requests + BeautifulSoup.

What it extracts
- title
- price (and currency if available)
- description
- available sizes (best-effort)
- image URLs
- product URL

Files
- `hm_scraper.py` — core scraper class. Uses Crawl4AI if `CRAWL4AI_API_KEY` and `CRAWL4AI_ENDPOINT` are present in the environment; otherwise uses local HTTP requests and BeautifulSoup.
- `run_scrape.py` — simple CLI that accepts one or more category URLs, scrapes product links, visits product pages, and writes a CSV.
- `requirements.txt` — Python deps.

Usage (PowerShell)

1) Create and activate venv (optional but recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2) Optional: set Crawl4AI environment variables (if you have a Crawl4AI API):

```powershell
$env:CRAWL4AI_API_KEY = "your_api_key_here"
$env:CRAWL4AI_ENDPOINT = "https://your.crawl4ai.endpoint/scrape"
```

3) Run scraping on an H&M category page (example):

```powershell
python run_scrape.py --category "https://www2.hm.com/en_us/men/products/jeans.html" --output hm_jeans.csv
```

Notes & next steps
- This is a best-effort scraper. H&M may change HTML structure; JSON-LD parsing is used where possible for stability.
- For reliability at scale use Crawl4AI, Playwright, or a headless-browser service and obey robots.txt and rate limits.
- If you want, tell me a target category URL(s) (jeans / women's / men's / kids) and I can run a quick test or refine the parser for that page.

Environment file (.env)

- You can store your Crawl4AI credentials in a file named `.env` in the project root. Example:

```text
# .env (DO NOT commit this file)
CRAWL4AI_API_KEY=your_api_key_here
CRAWL4AI_ENDPOINT=https://your.crawl4ai.endpoint/query
```

- The project scripts will automatically load `.env` (python-dotenv). Important: do not commit `.env` to git or share it publicly. If a key is ever exposed, revoke/regenerate it in your provider dashboard.
