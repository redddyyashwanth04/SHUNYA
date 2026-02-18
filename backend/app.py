import os
import sys
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from fastapi.middleware.cors import CORSMiddleware

# --- ROBUST SAAS PATH FIX ---
current_file_path = os.path.abspath(__file__)
backend_dir = os.path.dirname(current_file_path)
src_path = os.path.join(backend_dir, "src")

if src_path not in sys.path:
    sys.path.insert(0, src_path)
# ----------------------------

# Modular Imports from your logic folders
from campaigns.generator import generate_smart_campaign
from campaigns.market_analysis import perform_saas_market_analysis
from scoring.lead_scoring import calculate_saas_lead_propensity
from insights.sql_insights import get_saas_business_insights
from campaigns.ingestion import build_user_knowledge_base

app = FastAPI(title="MarketMinds AI - Modular Feature Dashboard")

# Enable CORS for frontend connectivity
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- REQUEST MODELS ---
class FeatureRequest(BaseModel):
    user_id: str
    product_name: str
    url: Optional[str] = None

class InsightRequest(BaseModel):
    user_id: str
    question: str

# --- 0. DATA ONBOARDING (Run this first) ---
@app.post("/api/v1/onboard", tags=["System Setup"])
def onboard_user(request: FeatureRequest):
    """Crawl URL and build the private knowledge base."""
    if not request.url:
        raise HTTPException(status_code=400, detail="URL is required for onboarding")
    result = build_user_knowledge_base(request.user_id, [request.url])
    return {"status": "Onboarding Complete", "details": result}

# --- 1. CAMPAIGN GENERATION ---
@app.post("/api/v1/features/campaign", tags=["Creative Suite"])
def api_generate_campaign(request: FeatureRequest):
    """Generates AIDA-based marketing content."""
    prompt = f"Create a full AIDA marketing campaign for {request.product_name}."
    content = generate_smart_campaign(request.user_id, prompt)
    return {"feature": "Campaign Generation", "result": content}

# --- 2. SALES PITCH CREATION ---
@app.post("/api/v1/features/sales-pitch", tags=["Creative Suite"])
def api_sales_pitch(request: FeatureRequest):
    """Creates a 2-minute spoken sales script (Problem-Solution focus)."""
    # Specific instruction to ensure it doesn't just do general generation
    pitch_instruction = (
        f"Act as a Sales Closer. Write a high-energy spoken sales pitch for {request.product_name}. "
        "Include a hook, 3 key benefits, and a closing call-to-action."
    )
    pitch = generate_smart_campaign(request.user_id, pitch_instruction)
    return {"feature": "Sales Pitch Creation", "result": pitch}

# --- 3. MARKET ANALYSIS ---
@app.post("/api/v1/features/market-analysis", tags=["Strategy Suite"])
def api_market_swot(request: FeatureRequest):
    """Performs competitive SWOT analysis based on research."""
    swot = perform_saas_market_analysis(request.user_id, request.product_name)
    return {"feature": "Market Analysis", "result": swot}

# --- 4. LEAD SCORING ---
@app.get("/api/v1/features/lead-scoring/{user_id}", tags=["Analytics Suite"])
def api_lead_scoring(user_id: str):
    """Ranks prospects from Cold to Hot based on behavioral data."""
    leads_df = calculate_saas_lead_propensity(user_id)
    if isinstance(leads_df, str):
        raise HTTPException(status_code=404, detail=leads_df)
    return {"feature": "Lead Scoring", "data": leads_df.to_dict(orient="records")}

# --- 5. BUSINESS INSIGHTS ---
@app.post("/api/v1/features/business-insights", tags=["Analytics Suite"])
def api_sql_insights(request: InsightRequest):
    """Natural language interface for querying revenue/sales data."""
    answer = get_saas_business_insights(request.user_id, request.question)
    return {"feature": "Business Insights", "answer": answer}