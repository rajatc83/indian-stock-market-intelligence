import os
import json
import requests
from datetime import datetime

API_KEY = os.environ.get("NEWSAPI_KEY")

QUERY = (
    '"NSE" OR '
    '"BSE" OR '
    '"Sensex" OR '
    '"Nifty" OR '
    '"stock market" OR '
    '"earnings" OR '
    '"IPO" OR '
    '"capex" OR '
    '"order" OR '
    '"investment"'
)

DOMAINS = (
    "economictimes.indiatimes.com,"
    "moneycontrol.com,"
    "livemint.com,"
    "business-standard.com,"
    "thehindubusinessline.com,"
    "cnbctv18.com,"
    "zeebiz.com"
)

URL = (
    f"https://newsapi.org/v2/everything?"
    f"q={QUERY}"
    f"&domains={DOMAINS}"
    f"&language=en"
    f"&sortBy=publishedAt"
    f"&pageSize=100"
    f"&apiKey={API_KEY}"
)

SECTOR_KEYWORDS = {

    "Railways": [
        "railway", "railways", "railtel",
        "rvnl", "irctc", "rail"
    ],

    "Defence": [
        "defence", "defense",
        "hal", "bel",
        "bharat electronics"
    ],

    "Banking": [
        "bank", "banking",
        "hdfc", "sbi",
        "icici", "axis bank"
    ],

    "NBFC": [
        "nbfc",
        "finance company",
        "finance"
    ],

    "Insurance": [
        "insurance",
        "lic",
        "sbi life",
        "hdfc life"
    ],

    "Auto": [
        "auto",
        "automobile",
        "vehicle",
        "motors",
        "ev",
        "electric vehicle"
    ],

    "Power": [
        "power",
        "electricity",
        "powergrid",
        "ntpc"
    ],

    "Renewables": [
        "renewable",
        "solar",
        "wind",
        "green energy"
    ],

    "IT": [
        "infosys",
        "tcs",
        "wipro",
        "hcltech",
        "software",
        "technology"
    ],

    "Pharma": [
        "pharma",
        "drug",
        "healthcare",
        "hospital",
        "zydus"
    ],

    "Healthcare": [
        "healthcare",
        "hospital",
        "apollo",
        "max healthcare"
    ],

    "Infrastructure": [
        "infrastructure",
        "construction",
        "road",
        "highway",
        "ncc"
    ],

    "Telecom": [
        "telecom",
        "airtel",
        "jio",
        "vodafone",
        "5g"
    ],

    "Metal": [
        "steel",
        "metal",
        "tatasteel",
        "tata steel",
        "jsw steel",
        "hindalco"
    ],

    "Oil & Gas": [
        "oil",
        "gas",
        "ongc",
        "ioc",
        "bpcl"
    ],

    "Sugar": [
        "sugar",
        "ethanol"
    ],

    "Chemicals": [
        "chemical",
        "chemicals",
        "speciality chemicals"
    ],

    "FMCG": [
        "fmcg",
        "consumer goods",
        "britannia",
        "hul"
    ],

    "PSU": [
        "psu",
        "government company"
    ],

    "Capital Goods": [
        "capital goods",
        "engineering",
        "manufacturing"
    ]
}

POSITIVE_WORDS = [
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
    "deal",
    "rally",
    "surges",
    "gains",
    "strong",
    "upgrade",
    "capex",
    "bags"
]

NEGATIVE_WORDS = [
    "loss",
    "decline",
    "fall",
    "warning",
    "debt",
    "penalty",
    "investigation",
    "downgrade",
    "weakness",
    "slowdown",
    "crash",
    "drop",
    "strike",
    "protest",
    "resigns"
]

BLOCKED_WORDS = [
    "movie",
    "film",
    "cinema",
    "actor",
    "actress",
    "celebrity",
    "restaurant",
    "recipe",
    "music",
    "football",
    "cricket",
    "travel",
    "festival",
    "quote of the day",
    "today's news in a nutshell"
]

try:

    response = requests.get(URL, timeout=30)
    response.raise_for_status()

    data = response.json()
    articles = data.get("articles", [])

    processed_news = []
    opportunities = []
    risks = []

    bullish_count = {}
    risk_count = {}

    for article in articles:

        title = article.get("title", "")

        if not title:
            continue

        lower = title.lower()

        if any(word in lower for word in BLOCKED_WORDS):
            continue

        sector = "General"

        for sec, words in SECTOR_KEYWORDS.items():
            if any(word in lower for word in words):
                sector = sec
                break

        sentiment = "Neutral"

        if any(word in lower for word in POSITIVE_WORDS):

            sentiment = "Positive"

            if sector != "General":
                bullish_count[sector] = bullish_count.get(sector, 0) + 1

            opportunities.append({
                "headline": title,
                "sector": sector,
                "source": article.get("source", {}).get(
                    "name",
                    "Unknown"
                )
            })

        elif any(word in lower for word in NEGATIVE_WORDS):

            sentiment = "Negative"

            if sector != "General":
                risk_count[sector] = risk_count.get(sector, 0) + 1

            risks.append({
                "headline": title,
                "sector": sector,
                "source": article.get("source", {}).get(
                    "name",
                    "Unknown"
                )
            })

        processed_news.append({
            "headline": title,
            "source": article.get(
                "source", {}
            ).get("name", "Unknown"),
            "published": article.get(
                "publishedAt", ""
            ),
            "sector": sector,
            "sentiment": sentiment
        })

    bullish_sector = (
        max(
            bullish_count,
            key=bullish_count.get
        )
        if bullish_count
        else "Under Analysis"
    )

    risk_sector = (
        max(
            risk_count,
            key=risk_count.get
        )
        if risk_count
        else "Under Analysis"
    )

    market_data = {
        "lastUpdated":
            datetime.utcnow().strftime(
                "%Y-%m-%d %H:%M UTC"
            ),
        "bullishSector": bullish_sector,
        "riskSector": risk_sector,
        "emergingTheme": bullish_sector,
        "opportunities": opportunities[:10],
        "risks": risks[:10],
        "news": processed_news[:50]
    }

except Exception as e:

    market_data = {
        "lastUpdated":
            datetime.utcnow().strftime(
                "%Y-%m-%d %H:%M UTC"
            ),
        "bullishSector": "Error",
        "riskSector": "Error",
        "emergingTheme": "Error",
        "opportunities": [],
        "risks": [],
        "news": [],
        "error": str(e)
    }

with open(
    "news-data.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump(
        market_data,
        f,
        indent=2
    )

print("Generated news-data.json")

