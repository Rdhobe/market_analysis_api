import uuid
from typing import Dict

from fastapi import FastAPI, BackgroundTasks
from dotenv import load_dotenv, find_dotenv
from .models import AnalyzeRequest
from .services import seo_service, smo_service, ai_service


load_dotenv(find_dotenv(usecwd=True), override=False)

app = FastAPI(title="Market Analysis API", version="1.0")

jobs: Dict[str, Dict] = {}


@app.post("/analyze")
async def analyze_product(req: AnalyzeRequest, background_tasks: BackgroundTasks):
    job_id = str(uuid.uuid4())
    jobs[job_id] = {"status": "running"}

    background_tasks.add_task(run_full_analysis, job_id, req.dict())
    return {"job_id": job_id, "status": "started"}


@app.get("/status/{job_id}")
async def job_status(job_id: str):
    return jobs.get(job_id, {"error": "Job not found"})


@app.get("/report/{job_id}")
async def get_report(job_id: str):
    return jobs.get(job_id, {"error": "No report available"})


def run_full_analysis(job_id: str, req: dict):
    product_name = req.get("product_name")
    url = req.get("product_url")
    keywords = req.get("keywords") or []

    seo_data = seo_service.get_competitors_and_keywords(product_name, url, keywords)
    smo_data = smo_service.get_social_overview(product_name)
    personas, recommendations = ai_service.generate_insights(product_name, seo_data, smo_data)

    report = {
        "product_name": product_name,
        "competitors": seo_data.get("competitors", []),
        "personas": personas,
        "seo_summary": seo_data.get("summary", {}),
        "smo_summary": smo_data,
        "recommendations": recommendations,
    }

    jobs[job_id] = {"status": "completed", "report": report}


