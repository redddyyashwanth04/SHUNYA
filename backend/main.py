from dotenv import load_dotenv
import sys
import os

# --- SAAS PATH FIX: Directs Python to the 'src' folder ---
current_dir = os.path.dirname(os.path.abspath(__file__))
# Points to C:\Users\yashw\OneDrive\Desktop\market_minds\backend\src
src_path = os.path.join(current_dir, "src") 

if src_path not in sys.path:
    sys.path.insert(0, src_path)
# ------------------------------------------------------------------

# Now these imports will work because Python is looking inside 'src'
from campaigns.ingestion import build_user_knowledge_base
from campaigns.generator import generate_smart_campaign
from campaigns.market_analysis import perform_saas_market_analysis
from scoring.lead_scoring import calculate_saas_lead_propensity
from insights.sql_insights import get_saas_business_insights

# Load API Keys
load_dotenv()

def run_full_saas_pipeline(user_id, target_url, product_name):
    """
    Executes the end-to-end AI marketing workflow for a single tenant.
    """
    results = {}
    print(f"\n{'='*50}\n🚀 STARTING PIPELINE FOR: {user_id}\n{'='*50}")

    # STEP 1: Ingestion (Build the Brain)
    print("\nStep 1: Ingesting product data...")
    ingest_status = build_user_knowledge_base(user_id, [target_url])
    results['ingestion'] = ingest_status
    print(ingest_status)

    # STEP 2: Lead Scoring (Rank the Audience)
    print("\nStep 2: Ranking prospect leads...")
    leads_df = calculate_saas_lead_propensity(user_id)
    if not isinstance(leads_df, str): # Check if it returned a DataFrame
        results['top_leads'] = leads_df.head(3).to_dict(orient='records')
        print(f"✅ Found {len(leads_df)} leads. Top prospect: {results['top_leads'][0]['name']}")
    else:
        print(leads_df)

    # STEP 3: Market Analysis (SWOT)
    print("\nStep 3: Performing competitive SWOT analysis...")
    swot = perform_saas_market_analysis(user_id, product_name)
    results['market_analysis'] = swot
    print("✅ SWOT Analysis Complete.")

    # STEP 4: Campaign Generation (Content Creation)
    print("\nStep 4: Generating AIDA marketing campaign...")
    campaign = generate_smart_campaign(user_id, f"Create a campaign for {product_name}")
    results['campaign'] = campaign
    print("✅ Campaign Generated.")

    # STEP 5: SQL Insights (Financial Query)
    print("\nStep 5: Querying business intelligence...")
    query = "What was the total revenue for our top product this month?"
    insights = get_saas_business_insights(user_id, query)
    results['business_insights'] = insights
    print(f"✅ Insight: {insights}")

    print(f"\n{'='*50}\n🏁 PIPELINE COMPLETE FOR: {user_id}\n{'='*50}")
    return results

if __name__ == "__main__":
    # CONFIGURATION FOR THE TEST RUN
    USER = "test_user_123"
    URL = "https://www.apple.com/iphone-16-pro/"
    PRODUCT = "iPhone 16 Pro"

    # Run the orchestrator
    final_output = run_full_saas_pipeline(USER, URL, PRODUCT)