import os
import sys

# Ensure parent directory is in path to import from utils and campaigns
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.llm_client import get_llm
from campaigns.retriever import get_relevant_context
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

def perform_market_analysis(product_query):
    """
    Analyzes the market positioning and SWOT of a product using RAG.
    """
    # 1. RETRIEVE: Get the facts from the ChromaDB
    print(f"📊 Analyzing market data for: {product_query}...")
    context = get_relevant_context(product_query)
    
    if not context or len(context.strip()) < 10:
        return "⚠️ Error: No data found for analysis. Please ingest relevant documents first."

    # 2. LLM SETUP: Gemini 3 Flash for fast strategic thinking
    llm = get_llm()
    
    # 3. STRATEGIC PROMPT: Define the Analyst persona
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a Senior Market Research Analyst. 
        Your goal is to provide a deep Market Analysis based ONLY on the provided context.
        
        Focus on:
        - SWOT Analysis (Strengths, Weaknesses, Opportunities, Threats).
        - Market Positioning (How it ranks against industry standards).
        - Unique Selling Propositions (USPs)."""),
        
        ("human", """
        PRODUCT/TOPIC: {query}
        RELEVANT DATA: {context}
        
        Please provide the analysis in the following format:
        
        # MARKET ANALYSIS SUMMARY
        
        ## 1. SWOT ANALYSIS
        - **Strengths**: (Internal advantages)
        - **Weaknesses**: (Internal limitations)
        - **Opportunities**: (External growth factors)
        - **Threats**: (External risks)
        
        ## 2. UNIQUE SELLING PROPOSITIONS
        (Bullet points of what makes this unique)
        
        ## 3. STRATEGIC RECOMMENDATION
        (A brief 2-sentence summary for the CEO)
        """)
    ])

    # 4. EXECUTE CHAIN
    chain = prompt | llm | StrOutputParser()

    try:
        return chain.invoke({
            "query": product_query,
            "context": context
        })
    except Exception as e:
        return f"Market Analysis failed: {str(e)}"

if __name__ == "__main__":
    # Test the analysis
    print(perform_market_analysis("iPhone 16 Pro Market Positioning"))