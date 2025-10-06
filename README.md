Market Analysis API

A FastAPI service that takes a product name/URL/keywords and returns a structured market analysis: competitors, SEO/SMO summaries, AI personas, and recommendations.

Features
- Async background job to compute analysis
- Competitor + keyword discovery via SerpAPI (with HTML fallback)
- Mock social media overview
- LLM-generated personas and recommendations (with local mock fallback)

Quickstart

1) Create virtual environment and install dependencies

```bash
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2) Set environment variables (optional for live calls)

```bash
$env:OPENAI_API_KEY = "sk-..."
$env:SERPAPI_API_KEY = "..."
```

3) Run the API server

```bash
uvicorn app.main:app --reload --port 8000
```

4) Test the endpoint

```bash
curl -X POST "http://127.0.0.1:8000/analyze" -H "Content-Type: application/json" -d '{"product_name":"Mockingle","keywords":["mock interview","AI interview prep"]}'
```

Check job status and report:

```bash
curl http://127.0.0.1:8000/status/<job_id>
curl http://127.0.0.1:8000/report/<job_id>
```

Project Structure

```
market_analysis_api/
  app/
    main.py
    models.py
    services/
      seo_service.py
      smo_service.py
      ai_service.py
      utils.py
    workers/
      analysis_worker.py
  requirements.txt
  README.md
```

Notes
- Without OPENAI_API_KEY, the AI service returns deterministic mock personas and recommendations.
- Without SERPAPI_API_KEY, the SEO service falls back to DuckDuckGo HTML scraping.
- For production, add persistence (e.g., Postgres), caching (Redis), and a real worker (Celery/RQ).


