import os
import json
import requests
from datetime import datetime

API_KEY = os.environ.get("NEWSAPI_KEY")

QUERY = (
    '"NSE" OR '
    '"BSE" OR '
    '"Nifty" OR '
    '"Sensex" OR '
    '"stock market" OR '
    '"earnings" OR '
    '"order win" OR '
    '"capex"'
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
    "Defence": [
        "defence", "defense", "hal", "bel"
    ],

    "Banking": [
        "bank", "banking", "hdfc",
        "sbi", "icici", "axis bank"
    ],

    "Auto": [
        "auto", "automobile",
        "vehicle", "motors",
        "ev", "electric vehicle"
    ],

    "Power": [
        "power", "electricity",
        "ntpc", "powergrid"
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
        "healthcare"
    ],

    "Infrastructure": [
        "infrastructure",
        "road",
        "highway",
        "construction"
    ],

    "Oil & Gas": [
        "oil",
        "gas",
        "ongc",
        "bpcl",
        "ioc"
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
    "surge",
    "strong",
    "upgrade",
    "capex"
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
    "drop"
]

BLOCKED_WORDS = [
    "movie",
    "film",
    "cinema",
    "actor",
    "actress",
    "celebrity",
    "entertainment",
    "restaurant",
    "recipe",
    "music",
    "sports",
    "football",
    "cricket",
    "travel",
    "festival",
    "quote of the day",
    "today's news in a nutshell"
]

try:

    response = requests.get(URL, timeout=30)

    if response.status_code != 200:
        raise Exception(
            f"NewsAPI Error {response.status_code}"
        )

    data = response.json()

    articles = data.get("articles", [])

    processed_news = []
    opportunities = []
    risks = []
    sector_count = {}

    for article in articles:

        title = article.get("title", "")

        if not title:
            continue

        title_lower = title.lower()

        if any(
            word in title_lower
            for word in BLOCKED_WORDS
        ):
            continue

        sector = "General"

        for sec, words in SECTOR_KEYWORDS.items():

            if any(
                word in title_lower
                for word in words
            ):
                sector = sec
                break

        sector_count[sector] = (
            sector_count.get(sector, 0) + 1
        )

        sentiment = "Neutral"

        if any(
            word in title_lower
            for word in POSITIVE_WORDS
        ):

            sentiment = "Positive"

            opportunities.append({
                "headline": title,
                "sector": sector,
                "source": article.get(
                    "source", {}
                ).get("name", "Unknown")
            })

        elif any(
            word in title_lower
            for word in NEGATIVE_WORDS
        ):

            sentiment = "Negative"

            risks.append({
                "headline": title,
                "sector": sector,
                "source": article.get(
                    "source", {}
                ).get("name", "Unknown")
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
            sector_count,
            key=sector_count.get
        )
        if sector_count
        else "Under Analysis"
    )

    risk_sector = (
        risks[0]["sector"]
        if risks
        else "Under Analysis"
    )

    market_data = {
        "lastUpdated":
            datetime.utcnow().strftime(
                "%Y-%m-%d %H:%M UTC"
            ),

        "bullishSector":
            bullish_sector,

        "riskSector":
            risk_sector,

        "emergingTheme":
            bullish_sector,

        "opportunities":
            opportunities[:10],

        "risks":
            risks[:10],

        "news":
            processed_news[:50]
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
