import os
import urllib.parse
from typing import Dict, List, Optional

import requests
from bs4 import BeautifulSoup


def _search_with_serpapi(query: str) -> List[dict]:
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        return []

    try:
        resp = requests.get(
            "https://serpapi.com/search.json",
            params={"q": query, "api_key": api_key},
            timeout=20,
        )
        resp.raise_for_status()
        data = resp.json()
        return data.get("organic_results", [])
    except Exception:
        return []


def _search_with_duckduckgo(query: str) -> List[dict]:
    encoded = urllib.parse.urlencode({"q": query})
    url = f"https://duckduckgo.com/html/?{encoded}"
    try:
        resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        results = []
        for a in soup.select("a.result__a")[:10]:
            title = a.get_text(strip=True)
            link = a.get("href") or ""
            results.append({"title": title, "link": _normalize_duckduckgo_link(link)})
        return results
    except Exception:
        return []


def _normalize_duckduckgo_link(link: str) -> str:
    # DuckDuckGo often returns redirect links like
    # //duckduckgo.com/l/?uddg=<encoded_url>&rut=...
    try:
        if "duckduckgo.com/l/?" in link:
            parsed = urllib.parse.urlparse("https:" + link if link.startswith("//") else link)
            qs = urllib.parse.parse_qs(parsed.query)
            uddg = qs.get("uddg", [])
            if uddg:
                return urllib.parse.unquote(uddg[0])
        if link.startswith("//"):
            return "https:" + link
        return link
    except Exception:
        return link


def get_competitors_and_keywords(product_name: str, url: Optional[str] = None, keywords: Optional[List[str]] = None) -> Dict:
    query = f"{product_name} alternatives"
    # Prefer SerpAPI (original results). Fallback to DuckDuckGo if key missing or request fails
    results = _search_with_serpapi(query)
    if not results:
        results = _search_with_duckduckgo(query)

    competitors: List[dict] = []
    for r in results[:5]:
        title = r.get("title") or r.get("link") or "Unknown"
        link = r.get("link") or ""
        competitors.append(
            {
                "name": title,
                "url": link,
                "strengths": [
                    "Strong SEO presence",
                ],
                "weaknesses": [
                    "Limited AI personalization (inferred)",
                ],
            }
        )

    seed_keywords = keywords or []
    top_keywords = list({
        *seed_keywords,
        f"{product_name} reviews",
        f"{product_name} competitors",
        "best alternatives",
        "pricing",
    })[:10]

    summary = {
        "top_keywords": top_keywords,
        "opportunity_score": 80 if len(competitors) < 5 else 65,
    }

    return {"competitors": competitors, "summary": summary}


