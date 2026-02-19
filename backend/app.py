import os
import sys
from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import Optional
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import logging
import shutil

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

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
app.add_middleware(
    CORSMiddleware, 
    allow_origins=["*"], 
    allow_methods=["*"], 
    allow_headers=["*"],
    allow_credentials=True,
)

class UserSession(BaseModel):
    user_id: str
    url: Optional[str] = None
    product_name: Optional[str] = None

# ==================== HELPER FUNCTIONS ====================
def ensure_user_directory(user_id: str):
    """Ensure user's data directory exists"""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    user_dir = os.path.join(base_dir, "data", user_id)
    os.makedirs(user_dir, exist_ok=True)
    return user_dir

# ==================== STAGE 1: ONBOARDING ====================
@app.post("/api/v1/onboard")
def onboard_user_data(data: UserSession):
    """Crawl the website and create an isolated Vector DB for the tenant."""
    if not data.url:
        raise HTTPException(status_code=400, detail="URL required")
    
    logger.info(f"🌐 [User: {data.user_id}] Crawling: {data.url}")
    
    # Ensure user directory exists
    ensure_user_directory(data.user_id)
    
    # This logic builds the ChromaDB in backend/data/{user_id}/
    result = build_user_knowledge_base(data.user_id, [data.url])
    return {"message": "Knowledge Base Synchronized", "details": result}

# ==================== STAGE 2: LEAD DATA UPLOAD (NEW!) ====================
@app.post("/api/v1/upload/leads/{user_id}")
async def upload_leads(user_id: str, file: UploadFile = File(...)):
    """
    Upload CSV file with lead data for a specific user
    Expected columns: name, company, engagement_score, company_size_score (industry optional)
    """
    logger.info(f"📤 [User: {user_id}] Uploading leads file: {file.filename}")
    
    # Validate file type
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")
    
    try:
        # Ensure user directory exists
        user_dir = ensure_user_directory(user_id)
        
        # Save uploaded file
        file_path = os.path.join(user_dir, "leads.csv")
        
        # Save the file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Validate CSV structure
        df = pd.read_csv(file_path)
        required_cols = ['name', 'company', 'engagement_score', 'company_size_score']
        missing_cols = [col for col in required_cols if col not in df.columns]
        
        if missing_cols:
            os.remove(file_path)  # Delete invalid file
            raise HTTPException(
                status_code=400, 
                detail=f"CSV missing required columns: {missing_cols}. Required: name, company, engagement_score, company_size_score"
            )
        
        logger.info(f"✅ Successfully uploaded {len(df)} leads for user {user_id}")
        
        return {
            "message": "Leads uploaded successfully",
            "user_id": user_id,
            "leads_count": len(df)
        }
        
    except Exception as e:
        logger.error(f"❌ Upload failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# ==================== STAGE 3: LEAD SCORING ====================
@app.get("/api/v1/analyze/leads/{user_id}")
def get_lead_scores(user_id: str):
    """Scores leads based on the user's specific dataset."""
    logger.info(f"📊 [User: {user_id}] Calculating lead scores")
    
    try:
        leads_df = calculate_saas_lead_propensity(user_id)
        
        # Check if result is DataFrame or error string
        if isinstance(leads_df, str):
            # Return empty array with message
            return {
                "data": [],
                "message": leads_df,
                "user_id": user_id
            }
        else:
            # Return the scored data
            return {
                "data": leads_df.to_dict(orient="records"),
                "count": len(leads_df),
                "user_id": user_id
            }
    except Exception as e:
        logger.error(f"❌ Lead scoring failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# ==================== STAGE 4: GENERATION FEATURES ====================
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

@app.post("/api/v1/analyze/market")
def analyze_market(data: UserSession):
    """Performs market analysis for the product."""
    result = perform_saas_market_analysis(data.user_id, data.product_name)
    return {"result": result}

# ==================== STAGE 5: BUSINESS INSIGHTS ====================
@app.post("/api/v1/insights/sql")
def get_insights(data: UserSession, query: Optional[str] = None):
    """Natural language to SQL insights."""
    if not query:
        query = "Which region has the most sales?"
    
    result = get_saas_business_insights(data.user_id, query)
    return {"query": query, "result": result}

# ==================== HEALTH CHECK ====================
@app.get("/api/v1/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "message": "MarketMinds backend is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)