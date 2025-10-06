import os
from typing import Dict, List

import requests


def _reddit_overview(product_name: str) -> Dict:
    try:
        url = "https://www.reddit.com/search.json"
        resp = requests.get(
            url,
            params={"q": product_name, "sort": "relevance", "t": "year", "limit": 20},
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
        posts: List[dict] = [i.get("data", {}) for i in data.get("data", {}).get("children", [])]
        total_posts = len(posts)
        total_score = sum(int(p.get("score", 0)) for p in posts)
        subreddits: Dict[str, int] = {}
        for p in posts:
            sr = p.get("subreddit") or "unknown"
            subreddits[sr] = subreddits.get(sr, 0) + 1
        top_subs = sorted(subreddits.items(), key=lambda x: x[1], reverse=True)[:5]
        top_post = None
        if posts:
            top_post = max(posts, key=lambda p: int(p.get("score", 0)))
        return {
            "total_posts": total_posts,
            "total_upvotes": total_score,
            "top_subreddits": top_subs,
            "top_post": {
                "title": (top_post or {}).get("title"),
                "score": (top_post or {}).get("score"),
                "permalink": f"https://reddit.com{(top_post or {}).get('permalink', '')}",
            }
            if top_post
            else None,
        }
    except Exception:
        return {"total_posts": 0, "total_upvotes": 0, "top_subreddits": [], "top_post": None}


def _youtube_overview(product_name: str) -> Dict:
    api_key = os.getenv("YOUTUBE_API_KEY")
    if not api_key:
        return {"note": "YOUTUBE_API_KEY not set; using placeholder", "subscribers": None, "top_video": None}
    try:
        # Search videos by keyword
        search = requests.get(
            "https://www.googleapis.com/youtube/v3/search",
            params={
                "part": "snippet",
                "q": product_name,
                "type": "video",
                "maxResults": 5,
                "key": api_key,
            },
            timeout=20,
        )
        search.raise_for_status()
        items = search.json().get("items", [])
        video_ids = [it["id"]["videoId"] for it in items if it.get("id", {}).get("videoId")]
        if not video_ids:
            return {"videos": [], "top_video": None}
        # Fetch statistics for found videos
        stats = requests.get(
            "https://www.googleapis.com/youtube/v3/videos",
            params={
                "part": "statistics,snippet",
                "id": ",".join(video_ids),
                "key": api_key,
            },
            timeout=20,
        )
        stats.raise_for_status()
        sitems = stats.json().get("items", [])
        enriched: List[Dict] = []
        for it in sitems:
            enriched.append(
                {
                    "title": it.get("snippet", {}).get("title"),
                    "videoId": it.get("id"),
                    "views": int(it.get("statistics", {}).get("viewCount", 0)),
                    "url": f"https://www.youtube.com/watch?v={it.get('id')}",
                }
            )
        top_video = max(enriched, key=lambda v: v.get("views", 0)) if enriched else None
        return {"videos": enriched, "top_video": top_video}
    except Exception:
        return {"videos": [], "top_video": None}


def get_social_overview(product_name: str) -> Dict:
    return {
        "linkedin": {"followers": None, "engagement": None, "note": "Placeholder"},
        "instagram": {"followers": None, "engagement": None, "note": "Placeholder"},
        "youtube": _youtube_overview(product_name),
        "reddit": _reddit_overview(product_name),
    }


