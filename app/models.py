from pydantic import BaseModel, Field
from typing import List, Optional, Dict


class AnalyzeRequest(BaseModel):
    product_name: str = Field(..., description="Human-readable product name")
    product_url: Optional[str] = Field(default=None, description="Landing page URL for the product")
    keywords: Optional[List[str]] = Field(default_factory=list, description="Optional seed keywords for SEO analysis")


class Competitor(BaseModel):
    name: str
    url: str
    strengths: List[str]
    weaknesses: List[str]


class Persona(BaseModel):
    name: str
    age_range: str
    occupation: str
    goals: List[str]
    pain_points: List[str]
    preferred_channels: List[str]


class AnalysisReport(BaseModel):
    product_name: str
    competitors: List[Competitor]
    personas: List[Persona]
    seo_summary: Dict
    smo_summary: Dict
    recommendations: List[str]


