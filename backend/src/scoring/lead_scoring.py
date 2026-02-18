import os
import sys
import pandas as pd
import numpy as np

# --- PATH FIX ---
current_dir = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.dirname(current_dir)
if src_path not in sys.path:
    sys.path.insert(0, src_path)

def calculate_saas_lead_propensity(user_id):
    """
    Analyzes a specific tenant's lead data for conversion probability.
    """
    # Dynamic path based on SaaS user_id
    base_dir = os.path.dirname(src_path)
    csv_path = os.path.join(base_dir, "data", user_id, "leads.csv")
    
    if not os.path.exists(csv_path):
        return f"⚠️ Error: No lead data found for user '{user_id}'. Please upload a CSV first."

    df = pd.read_csv(csv_path)
    
    # Core scoring logic
    required_cols = ['engagement_score', 'company_size_score']
    for col in required_cols:
        if col not in df.columns:
            df[col] = np.random.randint(1, 100, size=len(df))

    df['propensity_score'] = (df['engagement_score'] * 0.7) + (df['company_size_score'] * 0.3)
    
    df['status'] = pd.cut(df['propensity_score'], 
                          bins=[0, 40, 75, 100], 
                          labels=['Cold', 'Warm', 'Hot'])

    return df.sort_values(by='propensity_score', ascending=False)

if __name__ == "__main__":
    print("--- 🎯 Testing SaaS Lead Scoring ---")
    results = calculate_saas_lead_propensity(user_id="test_user_123")
    if isinstance(results, pd.DataFrame):
        print(results[['name', 'propensity_score', 'status']].head())
    else:
        print(results)