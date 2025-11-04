import json
from pathlib import Path

import requests

url = 'https://www.kidocode.com/degrees/technology'

# JavaScript to execute before extraction
js_code = """
(async () => {
    const tabs = document.querySelectorAll("section.charge-methodology .tabs-menu-3 > div");

    for(let tab of tabs) {
        // scroll to the tab
        tab.scrollIntoView();
        tab.click();
        // Wait for content to load and animations to complete
        await new Promise(r => setTimeout(r, 500));
    }
})();
"""

# Define extraction schema using CSS selectors
json_css_schema = {
    "name": "KidoCode Courses",
    "baseSelector": "section.charge-methodology .div-block-214.p-extraxx",
    "fields": [
        {
            "name": "section_title",
            "selector": "h3.heading-50",
            "type": "text",
        },
        {
            "name": "section_description",
            "selector": ".charge-content",
            "type": "text",
        },
        {
            "name": "course_name",
            "selector": ".text-block-93",
            "type": "text",
        },
        {
            "name": "course_description",
            "selector": ".course-content-text",
            "type": "text",
        },
        {
            "name": "course_icon",
            "selector": ".image-92",
            "type": "attribute",
            "attribute": "src"
        }
    ]
}

# Make API request
def clean_text(value: str) -> str:
    """Trim whitespace and collapse internal spacing for readable cards."""
    return " ".join(value.split()) if isinstance(value, str) else value


def format_for_cards(records):
    """Shape the extracted records for use in the frontend cards."""
    formatted = []

    for idx, record in enumerate(records, start=1):
        formatted.append(
            {
                "id": idx,
                "section_title": clean_text(record.get("section_title", "")),
                "section_description": clean_text(
                    record.get("section_description", "")
                ),
                "name": clean_text(record.get("course_name", "")),
                "description": clean_text(record.get("course_description", "")),
                "icon": record.get("course_icon", ""),
            }
        )

    return formatted


def main():
    response = requests.post(
        'https://www.crawl4ai-cloud.com/query',
        json={
            'url': url,
            'apikey': 'b90ff9782e14b4538732',
            'js_code': js_code,
            'json_css_schema': json_css_schema,
            'cache_mode': 'bypass'
        },
        timeout=30,
    )

    response.raise_for_status()

    payload = response.json()
    records = payload.get('extractions', []) if isinstance(payload, dict) else []

    if not isinstance(records, list) or not records:
        raise ValueError('No extraction results returned from Crawl4AI')

    data = format_for_cards(records)

    output_path = Path(__file__).with_name('kidocode_electronics.json')
    output_path.write_text(json.dumps(data, indent=2), encoding='utf-8')

    print(f"Saved {len(data)} records to {output_path}")


if __name__ == '__main__':
    main()