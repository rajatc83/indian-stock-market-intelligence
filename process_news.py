import os
import json
import requests
from datetime import datetime

API_KEY = os.environ.get("NEWSAPI_KEY")

query = (
    '"NSE" OR "BSE" OR '
    '"Indian stock market" OR '
    '"Sensex" OR '
    '"Nifty" OR '
    '"stock market" OR '
    '"earnings" OR '
    '"order win" OR '
    '"capex" OR '
    '"banking sector" OR '
    '"defence sector" OR '
    '"renewable energy India"'
)

url = (
    f"https://newsapi.org/v2/everything?"
    f"q={query}"
    f"&language=en"
    f"&sortBy=publishedAt"
    f"&pageSize=25"
    f"&apiKey={API_KEY}"
)

response = requests.get(url, timeout=30)
data = response.json()

articles = data.get("articles", [])

sector_keywords = {
    "Defence": ["defence", "defense", "military"],
    "Banking": ["bank", "banking"],
    "Power": ["power", "electricity"],
    "Renewables": ["renewable", "solar", "wind"],
    "IT": ["it", "software", "technology"],
    "Pharma": ["pharma", "drug", "healthcare"],
    "Infrastructure": ["infrastructure", "construction"],
    "Auto": ["auto", "vehicle", "ev"]
}

sector_count = {}

processed_news = []

for article in articles:

    title = article.get("title", "")

    sector = "General"

    lower = title.lower()

    for sec, words in sector_keywords.items():
        if any(word in lower for word in words):
            sector = sec
            break

    sector_count[sector] = sector_count.get(sector, 0) + 1

    processed_news.append({
        "headline": title,
        "source": article.get("source", {}).get("name"),
        "published": article.get("publishedAt"),
        "sector": sector
    })

bullish_sector = (
    max(sector_count, key=sector_count.get)
    if sector_count
    else "Unknown"
)

market_data = {
    "lastUpdated": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
    "bullishSector": bullish_sector,
    "riskSector": "Under Analysis",
    "emergingTheme": bullish_sector,
    "opportunities": [],
    "risks": [],
    "news": processed_news
}

with open("news-data.json", "w", encoding="utf-8") as f:
    json.dump(market_data, f, indent=2)

print("Generated news-data.json")
