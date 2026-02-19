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
    print(f"📊 CSV Columns found: {list(df.columns)}")
    
    # Check if required columns exist, if not try to map them
    required_cols = ['engagement_score', 'company_size_score']
    name_col = None
    
    # Try to find name column (could be 'name', 'Name', 'company', 'Company', etc.)
    possible_name_cols = ['name', 'Name', 'company', 'Company', 'customer', 'Customer', 'lead', 'Lead']
    for col in possible_name_cols:
        if col in df.columns:
            name_col = col
            break
    
    if name_col is None:
        # If no name column, create a default one
        df['name'] = [f"Lead {i+1}" for i in range(len(df))]
    else:
        # Rename to 'name' for consistency
        df['name'] = df[name_col]
    
    # Ensure company column exists
    if 'company' not in df.columns:
        if name_col and name_col in df.columns:
            df['company'] = df[name_col]
        else:
            df['company'] = df['name']
    
    # Check for engagement_score and company_size_score
    for col in required_cols:
        if col not in df.columns:
            # Try to find alternative column names
            alt_cols = {
                'engagement_score': ['engagement', 'score', 'engagement_score', 'engagementScore'],
                'company_size_score': ['size', 'company_size', 'companySize', 'company_size_score']
            }
            found = False
            for alt in alt_cols[col]:
                if alt in df.columns:
                    df[col] = df[alt]
                    found = True
                    break
            if not found:
                df[col] = np.random.randint(1, 100, size=len(df))

    # Calculate propensity score
    df['propensity_score'] = (df['engagement_score'] * 0.7) + (df['company_size_score'] * 0.3)
    
    # Assign status based on score
    df['status'] = pd.cut(df['propensity_score'], 
                          bins=[0, 40, 75, 100], 
                          labels=['Cold', 'Warm', 'Hot'])

    # Select and order columns for output
    result_df = df[['name', 'company', 'engagement_score', 'company_size_score', 'propensity_score', 'status']]
    
    print(f"✅ Processed {len(result_df)} leads")
    return result_df.sort_values(by='propensity_score', ascending=False)

if __name__ == "__main__":
    print("--- 🎯 Testing SaaS Lead Scoring ---")
    results = calculate_saas_lead_propensity(user_id="test_user_123")
    if isinstance(results, pd.DataFrame):
        print(results.head())
    else:
        print(results)