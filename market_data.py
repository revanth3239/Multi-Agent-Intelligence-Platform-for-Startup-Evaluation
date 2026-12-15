"""
agents/market_data.py – Industry growth outlook lookup table.

Each entry:
  score        : 0-100 representing market attractiveness
  label        : human-readable label
  growth_pct   : estimated annual market growth rate (%)
  outlook      : short descriptor

Industries are matched case-insensitively. Unknown industries get the default.
"""

MARKET_DATA = {
    "artificial intelligence": {
        "score": 92,
        "label": "High Growth",
        "growth_pct": 38,
        "outlook": "AI adoption is accelerating across enterprises globally."
    },
    "machine learning": {
        "score": 90,
        "label": "High Growth",
        "growth_pct": 35,
        "outlook": "ML tooling and MLOps are expanding rapidly."
    },
    "fintech": {
        "score": 82,
        "label": "High Growth",
        "growth_pct": 25,
        "outlook": "Digital payments and embedded finance are driving strong growth."
    },
    "healthtech": {
        "score": 78,
        "label": "High Growth",
        "growth_pct": 20,
        "outlook": "Digital health and telemedicine adoption continues post-pandemic."
    },
    "edtech": {
        "score": 70,
        "label": "Stable",
        "growth_pct": 15,
        "outlook": "Online learning growing steadily; market is becoming crowded."
    },
    "saas": {
        "score": 80,
        "label": "High Growth",
        "growth_pct": 22,
        "outlook": "Cloud-first strategies are sustaining strong SaaS demand."
    },
    "ecommerce": {
        "score": 68,
        "label": "Stable",
        "growth_pct": 12,
        "outlook": "Mature market; growth tied to logistics and emerging regions."
    },
    "cleantech": {
        "score": 85,
        "label": "High Growth",
        "growth_pct": 30,
        "outlook": "ESG mandates and energy transition are creating large opportunities."
    },
    "cybersecurity": {
        "score": 88,
        "label": "High Growth",
        "growth_pct": 28,
        "outlook": "Rising threats make cybersecurity spending non-discretionary."
    },
    "biotech": {
        "score": 75,
        "label": "High Growth",
        "growth_pct": 18,
        "outlook": "Genomics and personalised medicine are expanding the addressable market."
    },
    "logistics": {
        "score": 65,
        "label": "Stable",
        "growth_pct": 10,
        "outlook": "Supply chain digitalisation offers moderate opportunity."
    },
    "real estate": {
        "score": 55,
        "label": "Stable",
        "growth_pct": 7,
        "outlook": "PropTech is growing but macro headwinds limit overall pace."
    },
    "gaming": {
        "score": 72,
        "label": "High Growth",
        "growth_pct": 16,
        "outlook": "Mobile and cloud gaming continue to expand the audience."
    },
    "social media": {
        "score": 50,
        "label": "Declining",
        "growth_pct": 4,
        "outlook": "Saturated market; growth concentrated in a few dominant players."
    },
    "blockchain": {
        "score": 60,
        "label": "Stable",
        "growth_pct": 14,
        "outlook": "Niche but growing use-cases in finance and supply chain."
    },
}

DEFAULT_MARKET = {
    "score": 60,
    "label": "Stable",
    "growth_pct": 10,
    "outlook": "Insufficient market data; using conservative default assumptions."
}


def get_market_data(industry: str) -> dict:
    """Return market data for the given industry (case-insensitive) or the default."""
    return MARKET_DATA.get((industry or "").strip().lower(), DEFAULT_MARKET)
