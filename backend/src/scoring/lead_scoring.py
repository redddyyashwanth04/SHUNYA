import os
import sys
import pandas as pd
import numpy as np

# --- METHOD 1: Path Fix ---
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)
# ------------------------------------------

def calculate_lead_propensity(csv_name="leads.csv"):
    """
    Analyzes lead data to predict conversion probability.
    """
    csv_path = os.path.join(parent_dir, "..", "data", csv_name)
    
    if not os.path.exists(csv_path):
        return f"⚠️ Error: No {csv_name} found in data folder."

    df = pd.read_csv(csv_path)
    
    # Weighted Scoring Logic
    # Ensure columns exist or generate dummy data for demo
    if 'engagement_score' not in df.columns:
        df['engagement_score'] = np.random.randint(1, 100, size=len(df))
    
    df['propensity_score'] = df['engagement_score'] * 1.0 # Simple 1:1 for demo
    
    df['status'] = pd.cut(df['propensity_score'], 
                          bins=[0, 40, 75, 100], 
                          labels=['Cold', 'Warm', 'Hot'])

    return df.sort_values(by='propensity_score', ascending=False)

if __name__ == "__main__":
    print("--- 🎯 Predictive Lead Scoring ---")
    results = calculate_lead_propensity()
    if isinstance(results, str):
        print(results)
    else:
        print(results[['name', 'propensity_score', 'status']].head())