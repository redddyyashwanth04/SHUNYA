import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# Load variables from .env
load_dotenv()

def get_llm(model_name="gemini-2.0-flash", temperature=0.7):
    """
    Returns an initialized LangChain Gemini model.
    Using 'gemini-2.0-flash' for higher free tier limits (1,500 requests/day).
    """
    api_key = os.getenv("GOOGLE_API_KEY")
    
    if not api_key:
        raise ValueError("MISSING API KEY: Please add GOOGLE_API_KEY to your .env file.")

    try:
        return ChatGoogleGenerativeAI(
            model=model_name,  # Changed to gemini-2.0-flash
            google_api_key=api_key,
            temperature=temperature,
            max_output_tokens=2048,
            convert_system_message_to_human=True 
        )
    except Exception as e:
        print(f"Failed to initialize Gemini model: {e}")
        return None
if __name__ == "__main__":
    llm = get_llm()
    if llm:
        print("Gemini model initialized successfully.")
    else:
        print("Failed to initialize Gemini model.")