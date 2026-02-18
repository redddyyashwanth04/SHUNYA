import os
import sys

# Ensure parent directory is in path to import from utils and campaigns
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.llm_client import get_llm
from campaigns.retriever import get_relevant_context # Importing your new retriever
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

def generate_smart_campaign(product_query):
    """
    Retrieves relevant info from the vector DB and generates a marketing campaign.
    """
    # 1. FETCH CONTEXT: Smartly search your company documents/website data
    print(f"🔍 Searching knowledge base for: {product_query}...")
    context = get_relevant_context(product_query)
    
    if not context or len(context.strip()) < 10:
        return "⚠️ Error: No relevant information found in the knowledge base. Please run ingestion.py first."

    # 2. INITIALIZE LLM (Gemini 3 Flash)
    llm = get_llm()
    if not llm:
        return "Error: Could not initialize LLM."

    # 3. DEFINE PROMPT: Combined Persona + Retrieved Context
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a World-Class B2B Copywriter and Marketing Strategist. 
        Use the following retrieved product details to create a compelling campaign.
        
        Framework: AIDA (Attention, Interest, Desire, Action).
        Tone: Professional, Innovative, and Persuasive.
        Constraint: Use ONLY the facts provided in the context. Do not hallucinate specs."""),
        
        ("human", """
        USER QUERY: {query}
        RETRIVED CONTEXT: {context}
        
        Please provide the output in this format:
        ---
        1. EMAIL SUBJECT LINE
        2. COLD EMAIL (AIDA Structure)
        3. LINKEDIN POST (Include 3 hashtags)
        4. SALES PITCH HOOK
        ---""")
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
        return f"Campaign generation failed: {str(e)}"

if __name__ == "__main__":
    print("--- 🚀 Initializing RAG Campaign Generation ---")
    
    # Example: Even if you just type "camera", it will find the iPhone 16 Pro camera specs
    product_topic = "iPhone 16 Pro Camera" 
    
    result = generate_smart_campaign(product_topic)
    print("\nGenerated Campaign:\n")
    print(result)