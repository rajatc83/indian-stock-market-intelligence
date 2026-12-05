import os
import json
import requests
from datetime import datetime

API_KEY = os.environ.get("NEWSAPI_KEY")

# Focus on Indian market related news
query = (
    '"NSE" OR '
    '"BSE" OR '
    '"Nifty" OR '
    '"Sensex" OR '
    '"Indian stock market" OR '
    '"earnings" OR '
    '"order win" OR '
    '"capex" OR '
    '"banking sector" OR '
    '"defence sector" OR '
    '"renewable energy"'
)

url = (
    f"https://newsapi.org/v2/everything?"
    f"q={query}"
    f"&language=en"
    f"&sortBy=publishedAt"
    f"&pageSize=50"
    f"&apiKey={API_KEY}"
)

response = requests.get(url, timeout=30)
data = response.json()

articles = data.get("articles", [])

sector_keywords = {
    "Defence": ["defence", "defense", "military", "hal", "bel"],
    "Banking": ["bank", "banking", "hdfc", "sbi", "icici"],
    "Power": ["power", "electricity", "ntpc"],
    "Renewables": ["renewable", "solar", "wind", "green energy"],
    "IT": ["software", "technology", "it services", "infosys", "tcs", "wipro"],
    "Pharma": ["pharma", "drug", "healthcare", "hospital"],
    "Infrastructure": ["infrastructure", "construction", "roads", "highway"],
    "Auto": ["auto", "vehicle", "ev", "automobile"],
    "PSU": ["psu", "government company"],
    "Oil & Gas": ["oil", "gas", "ongc", "ioc"],
    "Capital Goods": ["capital goods", "engineering", "manufacturing"]
}

positive_words = [
    "order",
    "contract",
    "approval",
    "expansion",
    "growth",
    "profit",
    "investment",
    "record",
    "wins",
    "agreement",
    "deal"
]

negative_words = [
    "loss",
    "decline",
    "fall",
    "warning",
    "debt",
    "penalty",
    "investigation",
    "downgrade",
    "weakness",
    "slowdown"
]

blocked_words = [
    "movie",
    "film",
    "cinema",
    "actor",
    "actress",
    "football",
    "sports",
    "entertainment",
    "music"
]

sector_count = {}
processed_news = []
opportunities = []
risks = []

for article in articles:

    title = article.get("title", "")

    if not title:
        continue

    title_lower = title.lower()

    if any(word in title_lower for word in blocked_words):
        continue

    sector = "General"

    for sec, keywords in sector_keywords.items():

        if any(keyword in title_lower for keyword in keywords):
            sector = sec
            break

    sector_count[sector] = sector_count.get(sector, 0) + 1

    sentiment = "Neutral"

    if any(word in title_lower for word in positive_words):
        sentiment = "Positive"

        opportunities.append({
            "headline": title,
            "sector": sector
        })

    elif any(word in title_lower for word in negative_words):
        sentiment = "Negative"

        risks.append({
            "headline": title,
            "sector": sector
        })

    processed_news.append({
        "headline": title,
        "source": article.get("source", {}).get("name", "Unknown"),
        "published": article.get("publishedAt", ""),
        "sector": sector,
        "sentiment": sentiment
    })

bullish_sector = (
    max(sector_count, key=sector_count.get)
    if sector_count
    else "Under Analysis"
)

market_data = {
    "lastUpdated": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
    "bullishSector": bullish_sector,
    "riskSector": "Under Analysis",
    "emergingTheme": bullish_sector,

    "opportunities": opportunities[:10],
    "risks": risks[:10],

    "news": processed_news[:50]
}

with open("news-data.json", "w", encoding="utf-8") as f:
    json.dump(market_data, f, indent=2)

print("Generated news-data.json")
