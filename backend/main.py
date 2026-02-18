import os
import sys

# --- PATH FIX: Point to the 'src' directory ---
# This looks at the current file (main.py), find its folder, then goes into 'src'
current_dir = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.join(current_dir, "src")

if src_path not in sys.path:
    sys.path.insert(0, src_path)
# ----------------------------------------------

from campaigns.generator import generate_smart_campaign
from campaigns.sales_pitch import generate_personalized_pitch
from campaigns.market_analysis import perform_market_analysis
from scoring.lead_scoring import calculate_lead_propensity
from insights.sql_insights import get_automated_insights

def run_pipeline():
    print("--- 🚀 MARKETMINDS AI BACKEND ACTIVE ---")
    
    # 1. Feature: Campaign Generation (RAG)
    print("\n[Action: Generating Campaign]")
    # Using a query that matches your seeded data
    print(generate_smart_campaign("iPhone 16 Pro Camera"))

    # 2. Feature: Sales Pitch (Personalized)
    print("\n[Action: Generating Sales Pitch]")
    prospect = "Marketing Lead at a tech firm."
    print(generate_personalized_pitch(prospect, "iPhone 16 Pro"))

    # 3. Feature: Lead Scoring (Predictive Analytics)
    print("\n[Action: Ranking Leads]")
    leads = calculate_lead_propensity()
    if not isinstance(leads, str):
        print(leads[['name', 'propensity_score', 'status']].head())

    # 4. Feature: Business Insights (SQL Agent)
    print("\n[Action: Querying Business Data]")
    print(get_automated_insights("What was the total revenue from the Technology industry?"))

if __name__ == "__main__":
    run_pipeline()