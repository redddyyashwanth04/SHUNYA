import os
import sys
from dotenv import load_dotenv

# --- PATH FIX: Ensures sibling modules are findable ---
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

def generate_smart_campaign(user_id, product_query):
    """
    Retrieves user-specific context and generates a grounded marketing campaign.
    """
    
    # 1. FETCH CONTEXT: Pull data only from this specific user's database
    print(f"🔍 [User: {user_id}] Searching knowledge base for: {product_query}...")
    context = get_relevant_context(product_query, user_id=user_id)
    
    if not context or len(context.strip()) < 10:
        return f"⚠️ Error: No relevant information found for user '{user_id}'. Please run ingestion first."

    # 2. INITIALIZE LLM (Gemini 3 Flash)
    llm = get_llm()
    if not llm:
        return "❌ Error: Could not initialize LLM."

    # 3. DEFINE SAAS PROMPT: Context-Grounded Persona
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an elite B2B Copywriter. 
        Create a campaign using the provided context. 
        Strictly follow the AIDA framework.
        Constraint: Use ONLY the facts provided. Do not invent features."""),
        
        ("human", """
        USER QUERY: {query}
        RETRIVED CONTEXT: {context}
        
        Format your response as:
        1. EMAIL SUBJECT
        2. COLD EMAIL (AIDA)
        3. LINKEDIN POST (3 hashtags)
        """)
    ])

    # 4. EXECUTE CHAIN
    chain = prompt | llm | StrOutputParser()

    try:
        response = chain.invoke({
            "query": product_query,
            "context": context
        })
        return response
    except Exception as e:
        return f"❌ Campaign generation failed: {str(e)}"

if __name__ == "__main__":
    # TEST: Generate a campaign for 'test_user_123'
    print("--- 🚀 Testing SaaS Campaign Generator ---")
    
    # This matches the user_id we used in ingestion.py
    user_id = "test_user_123"
    product_topic = "iPhone 16 Pro Camera features" 
    
    result = generate_smart_campaign(user_id, product_topic)
    print(f"\nGenerated Campaign for {user_id}:\n")
    print(result)