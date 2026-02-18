import os
import sys
from dotenv import load_dotenv

# --- PATH FIX: Ensures sibling modules and utils are findable ---
current_dir = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.dirname(current_dir)
if src_path not in sys.path:
    sys.path.insert(0, src_path)
# --------------------------------------------------------------

from utils.llm_client import get_llm
from campaigns.retriever import get_relevant_context
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# Load environment variables (API Keys)
load_dotenv()

def perform_saas_market_analysis(user_id, product_query):
    """
    Analyzes market positioning and SWOT using a user's isolated context.
    """
    # 1. RETRIEVE: Fetch facts ONLY from this user's data silo
    print(f"📊 [User: {user_id}] Analyzing market data for: {product_query}...")
    context = get_relevant_context(product_query, user_id=user_id)
    
    if not context or len(context.strip()) < 10:
        return f"⚠️ Error: No data found for user '{user_id}'. Please upload documents or URLs first."

    # 2. LLM SETUP: Gemini 3 Flash
    llm = get_llm()
    if not llm:
        return "❌ Error: Could not initialize LLM."
    
    # 3. STRATEGIC PROMPT: Multi-tenant Persona
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a Senior SaaS Market Research Analyst. 
        Provide a deep Market Analysis based ONLY on the provided context.
        
        Guidelines:
        - Maintain a professional, data-driven tone.
        - Strictly avoid hallucinations; if a point isn't in the context, don't include it.
        - Focus on actionable strategic insights."""),
        
        ("human", """
        USER_ID: {user_id}
        PRODUCT/TOPIC: {query}
        RELEVANT CONTEXT: {context}
        
        Please provide the output in this format:
        
        # MARKET ANALYSIS SUMMARY
        
        ## 1. SWOT ANALYSIS
        - **Strengths**: (Internal advantages)
        - **Weaknesses**: (Internal limitations)
        - **Opportunities**: (External growth factors)
        - **Threats**: (External risks)
        
        ## 2. UNIQUE SELLING PROPOSITIONS (USPs)
        (List the specific differentiators found in the context)
        
        ## 3. STRATEGIC RECOMMENDATION
        (One clear, executive-level recommendation for the user)
        """)
    ])

    # 4. EXECUTE CHAIN
    chain = prompt | llm | StrOutputParser()

    try:
        return chain.invoke({
            "user_id": user_id,
            "query": product_query,
            "context": context
        })
    except Exception as e:
        return f"❌ Market Analysis failed for user {user_id}: {str(e)}"

if __name__ == "__main__":
    # TEST: Generate analysis for 'test_user_123'
    print("--- 📊 Testing SaaS Market Analysis ---")
    
    # Ensure ingestion was run for this user_id first!
    user_id = "test_user_123"
    product_topic = "iPhone 16 Pro competitive landscape" 
    
    result = perform_saas_market_analysis(user_id, product_topic)
    print(f"\nAnalysis Results:\n")
    print(result)