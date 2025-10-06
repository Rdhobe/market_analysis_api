import os
from typing import Any, Dict, List, Tuple

from .utils import try_parse_json

try:
    from openai import OpenAI  # type: ignore
except Exception:  # pragma: no cover - lib not installed at import time
    OpenAI = None  # type: ignore


def _build_prompt(product_name: str, seo_data: Dict[str, Any], smo_data: Dict[str, Any]) -> str:
    return (
        "You are a marketing strategist.\n"
        f"Product: {product_name}\n"
        f"Competitors: {seo_data.get('competitors', [])}\n"
        f"Social Summary: {smo_data}\n"
        "Generate strictly JSON with keys: personas (3 items) and recommendations (5 items).\n"
        "Each persona must include name, age_range, occupation, goals, pain_points, preferred_channels.\n"
    )


def generate_insights(product_name: str, seo_data: Dict[str, Any], smo_data: Dict[str, Any]) -> Tuple[List[Dict[str, Any]], List[str]]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or OpenAI is None:
        # Fallback deterministic mock content for local dev without API key
        personas = [
            {
                "name": "Asha, the Ambitious Grad",
                "age_range": "21-25",
                "occupation": "Recent graduate",
                "goals": ["Land first job", "Improve interview skills"],
                "pain_points": ["Anxiety in interviews", "Limited feedback"],
                "preferred_channels": ["YouTube", "Instagram"],
            },
            {
                "name": "Ravi, the Career Switcher",
                "age_range": "26-35",
                "occupation": "Non-tech professional",
                "goals": ["Transition to tech", "Build portfolio"],
                "pain_points": ["Time constraints", "Skill gaps"],
                "preferred_channels": ["LinkedIn", "Reddit"],
            },
            {
                "name": "Meera, the Mid-level Engineer",
                "age_range": "28-40",
                "occupation": "Software engineer",
                "goals": ["Crack FAANG", "Optimize resume"],
                "pain_points": ["System design gaps", "Low mock availability"],
                "preferred_channels": ["YouTube", "Twitter"],
            },
        ]
        recommendations = [
            "Publish weekly interview prep videos with SEO keywords",
            "Run LinkedIn carousel ads targeting recent grads",
            "Offer AI-personalized feedback email sequences",
            "Partner with bootcamps for referral leads",
            "Create SEO pillar pages for 'mock interview' topics",
        ]
        return personas, recommendations

    client = OpenAI(api_key=api_key)
    prompt = _build_prompt(product_name, seo_data, smo_data)

    try:
        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0.2,
        )
        content = completion.choices[0].message.content or "{}"
        ok, data = try_parse_json(content)
        if not ok:
            return [], ["Failed to parse AI output"]
        personas = data.get("personas", [])
        recommendations = data.get("recommendations", [])
        return personas, recommendations
    except Exception:
        return [], ["LLM call failed"]


