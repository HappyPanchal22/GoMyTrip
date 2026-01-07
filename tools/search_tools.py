# tools/search_tools.py
import os                                         
from dotenv import load_dotenv                    
load_dotenv()

from langchain_community.tools import TavilySearchResults
from langchain_core.tools import tool

# Initialize Tavily
# k=3 means "give me the top 3 results" to save tokens
tavily_tool = TavilySearchResults(max_results=3)

@tool
def search_web(query: str):
    """
    Searches the web for real-time information.
    Use this to find current events, weather, specific hotel prices, 
    or travel blog recommendations.
    """
    # Debug print so you see it working in the terminal
    print(f"-- [REAL] GoMyTrip is searching the web for: {query}")
    
    # Return the search results
    return tavily_tool.invoke({"query": query})