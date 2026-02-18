import os
import sys
from dotenv import load_dotenv

# --- PATH FIX: Ensures sibling modules and utils are findable ---
current_dir = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.dirname(current_dir)
if src_path not in sys.path:
    sys.path.insert(0, src_path)
# --------------------------------------------------------------------------

from utils.llm_client import get_llm
from campaigns.retriever import get_relevant_context
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# Load environment variables
load_dotenv()

def generate_personalized_pitch(user_id, prospect_profile, product_name):
    """
    Combines user-specific product data with a prospect's bio for a tailored pitch.
    """
    
    # 1. Fetch Product Context for this specific SaaS user
    print(f"🔍 [User: {user_id}] Tailoring pitch for product: {product_name}...")
    product_context = get_relevant_context(product_name, user_id=user_id)
    
    if not product_context:
        return f"⚠️ Error: No product data found for user '{user_id}'. Please upload data first."

    # 2. Initialize LLM
    llm = get_llm()
    
    # 3. Define the Personalized Sales Prompt
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a High-Ticket Sales Closer. 
        Your goal is to connect product value to a prospect's specific career needs.
        
        Strategy:
        - Identify a pain point in the prospect's profile.
        - Bridge that pain point to a feature in the product context.
        - Keep it conversational, not corporate."""),
        
        ("human", """
        PROSPECT BIO: {profile}
        PRODUCT CONTEXT: {context}
        
        Task: Write a personalized 1-on-1 pitch for {product}.
        Format:
        - SUBJECT: (Hook-driven)
        - THE OPENER: (Reference their profile)
        - THE VALUE: (Bridge context to their role)
        - THE CALL TO ACTION: (Low-friction request)
        """)
    ])

    # 4. Execute Chain
    chain = prompt | llm | StrOutputParser()

    try:
        return chain.invoke({
            "profile": prospect_profile,
            "context": product_context,
            "product": product_name
        })
    except Exception as e:
        return f"❌ Pitch generation failed: {str(e)}"

if __name__ == "__main__":
    # TEST: Generate a pitch for 'test_user_123'
    print("--- 🎯 Testing SaaS Sales Pitcher ---")
    
    user_id = "test_user_123"
    prospect_bio = "Head of Digital Transformation at a mid-sized retail chain. Struggling with high CAC."
    product = "iPhone 16 Pro"
    
    result = generate_personalized_pitch(user_id, prospect_bio, product)
    print(f"\nPersonalized Pitch for {user_id}:\n")
    print(result)