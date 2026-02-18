import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# Load variables from .env
load_dotenv()

def get_llm(model_name="gemini-2.5-flash", temperature=0.7):
    """
    Returns an initialized LangChain Gemini model.
    Using 'gemini-2.5-flash' for high speed and reliability in 2026.
    """
    api_key = os.getenv("GOOGLE_API_KEY")
    
    if not api_key:
        raise ValueError("MISSING API KEY: Please add GOOGLE_API_KEY to your .env file.")

    # Using the most stable 2026 endpoint
    try:
        return ChatGoogleGenerativeAI(
            model=model_name,
            google_api_key=api_key,
            temperature=temperature,
            max_output_tokens=2048,
            # Ensures compatibility with complex system prompts
            convert_system_message_to_human=True 
        )
    except Exception as e:
        print(f"Failed to initialize Gemini model: {e}")
        return None

if __name__ == "__main__":
    # SELF-TEST: This runs only if you execute this file directly
    print("--- Testing Google Gemini Connection ---")
    llm = get_llm()
    if llm:
        try:
            # Simple test invocation
            test_response = llm.invoke("Confirm connection: Respond with 'System Active'.")
            print(f"Response: {test_response.content}")
        except Exception as e:
            print(f"Connection error: {e}")
            print("\nPRO TIP: If you see 404, try changing model_name to 'gemini-3-flash-preview'")