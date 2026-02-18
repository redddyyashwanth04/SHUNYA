import os
import sys

# Standard path setup
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.llm_client import get_llm
from campaigns.retriever import get_relevant_context
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

def generate_personalized_pitch(prospect_profile, product_name):
    """
    Combines RAG product data with a prospect's bio to create a tailored pitch.
    """
    # 1. Get Product Facts from Vector DB
    product_context = get_relevant_context(product_name)
    
    # 2. Initialize LLM
    llm = get_llm()
    
    # 3. Personalized Sales Prompt
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a High-Ticket Sales Executive. 
        Your goal is to connect a product's unique value to a specific person's career and needs.
        
        Strategy:
        - Mention a specific detail from their profile to build rapport.
        - Bridge their current role to a problem the product solves.
        - Use a soft-CTA (Call to Action) asking for a brief chat."""),
        
        ("human", """
        PROSPECT PROFILE: {profile}
        PRODUCT DATA: {context}
        
        Task: Write a highly personalized 1-on-1 sales pitch for {product}.
        Format:
        - SUBJECT: (Personalized)
        - THE HOOK: (Reference their profile)
        - THE BRIDGE: (Connect product value to their role)
        - THE ASK: (Low-friction request)
        """)
    ])

    chain = prompt | llm | StrOutputParser()

    try:
        return chain.invoke({
            "profile": prospect_profile,
            "context": product_context,
            "product": product_name
        })
    except Exception as e:
        return f"Pitch generation failed: {str(e)}"

if __name__ == "__main__":
    # TEST CASE
    prospect_bio = "Marketing Manager at a Series B Fintech startup. Focused on scaling lead gen and reducing CAC."
    product = "AI Marketing Automation Suite"
    
    print(generate_personalized_pitch(prospect_bio, product))