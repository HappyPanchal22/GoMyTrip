# utils/llm.py (Updated)
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from tools.search_tools import search_web # <--- Import the tool

load_dotenv()

def get_llm():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY not found")

    # Use your working model version here
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash", 
        temperature=0,
        google_api_key=api_key
    )
    
    # BIND THE TOOLS
    # This modifies the LLM so it knows it has a "search_web" function available.
    return llm.bind_tools([search_web])