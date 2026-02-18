import os
import sys
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from fastapi.middleware.cors import CORSMiddleware

# --- SAAS PATH CONFIGURATION ---
current_dir = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.join(current_dir, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from campaigns.ingestion import build_user_knowledge_base
from campaigns.generator import generate_smart_campaign
from campaigns.market_analysis import perform_saas_market_analysis
from scoring.lead_scoring import calculate_saas_lead_propensity
from insights.sql_insights import get_saas_business_insights

app = FastAPI(title="MarketMinds SaaS Engine")

# Enable Frontend to Backend Communication
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class UserSession(BaseModel):
    user_id: str
    url: Optional[str] = None
    product_name: Optional[str] = None

# --- STAGE 1: THE ONBOARDING (Building the Vector DB) ---
@app.post("/api/v1/onboard")
def onboard_user_data(data: UserSession):
    """Crawl the website and create an isolated Vector DB for the tenant."""
    if not data.url:
        raise HTTPException(status_code=400, detail="URL required")
    # This logic builds the ChromaDB in backend/data/{user_id}/
    result = build_user_knowledge_base(data.user_id, [data.url])
    return {"message": "Knowledge Base Synchronized", "details": result}

# --- STAGE 2: THE FEATURES (Grounded Generation) ---
@app.post("/api/v1/generate/pitch")
def create_sales_pitch(data: UserSession):
    """Retrieves data from Vector DB to create a tailored pitch."""
    prompt = f"Write a professional sales pitch for {data.product_name} based on the indexed data."
    result = generate_smart_campaign(data.user_id, prompt)
    return {"result": result}

@app.post("/api/v1/generate/campaign")
def create_campaign(data: UserSession):
    """Generates a full AIDA marketing campaign."""
    prompt = f"Generate an AIDA marketing campaign for {data.product_name}."
    result = generate_smart_campaign(data.user_id, prompt)
    return {"result": result}

@app.get("/api/v1/analyze/leads/{user_id}")
def get_lead_scores(user_id: str):
    """Scores leads based on the user's specific dataset."""
    leads_df = calculate_saas_lead_propensity(user_id)
    return {"data": leads_df.to_dict(orient="records")}