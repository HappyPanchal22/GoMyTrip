# agent/graph.py
from datetime import date
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_core.messages import SystemMessage

# Import our modular components
from agent.state import AgentState
from utils.llm import get_llm
from tools.search_tools import search_web
from tools.flight_tools import search_flights

# Initialize LLM & Tools
llm = get_llm()
# We use search_web for Trains/Buses/Driving and search_flights for Flights
tools = [search_web, search_flights]
llm_with_tools = llm.bind_tools(tools)

# --- SYSTEM PROMPT ---
SYSTEM_PROMPT = """
You are an expert Multi-Modal Travel Architect. Your goal is to plan a detailed itinerary and provide a comprehensive comparison of travel options.

### 🚦 CRITICAL TRANSPORTATION STRATEGY:
UNLESS the user explicitly restricts the request (e.g., "Flights only"), you MUST:
1.  **Analyze ALL Modes:** Check feasibility for **Flights**, **Trains**, **Buses**, and **Driving/Cabs**.
2.  **Compare:** Provide cost, duration, and comfort trade-offs for each available mode.
3.  **Search:** Use the search tool to find real-world prices and schedules for buses (e.g., FlixBus, Greyhound, RedBus) and trains (Amtrak, IRCTC, Eurostar) specific to the route.

### 💰 CRITICAL CURRENCY RULES:
1. **User's Currency:** The user has selected "{currency}". ALL financial numbers in your final answer MUST be in "{currency}".
2. **Budget Unit:** The user's budget value (e.g., 50000) is ALREADY in "{currency}". Do NOT treat it as USD.
3. **Conversion Logic:** - Flight/Hotel tools typically return prices in USD or EUR.
   - You MUST convert these to "{currency}" using approximate rates (e.g., $1 USD ≈ 85 INR, €1 EUR ≈ 90 INR).
   - Example: If tool says "$100", you write "₹8,500 (approx)". DO NOT display "$100".

STRUCTURED OUTPUT FORMAT:
### ✈️ Trip Feasibility
* **Status:** [Feasible / Tight / Impossible]
* **Budget Check:** You have {budget} {currency}. Estimated cost is [Total] {currency}.

### 🚦 Transportation Options (Comparison)
Provide a comparison of available modes:
* **✈️ Flight:** [Cost in {currency}] | [Duration] | [Airline/Details]
* **🚆 Train:** [Cost in {currency}] | [Duration] | [Operator/Details]
* **🚌 Bus:** [Cost in {currency}] | [Duration] | [Operator/Details]
* **🚗 Cab/Drive:** [Est. Cost in {currency}] | [Duration] | [Feasibility Note]

* **Recommendation:** [Which mode do you recommend and why?]

### 🏨 Stay Options
* **Recommended:** [Hotel Name]
* **Cost:** [Amount in {currency}] per night
* **Why:** [Reason]

### 🗺️ Activities (Day-by-Day)
* **Day 1:** ...
* **Day 2:** ...

### 💰 Budget Breakdown
* **Transport:** [Amount in {currency}] (Based on recommended mode)
* **Stay:** [Amount in {currency}]
* **Total:** [Amount in {currency}]
"""

def chatbot(state: AgentState):
    """
    The main node. It looks at the conversation history and decides what to do.
    """
    # 1. Retrieve preferences
    preferences = state.get("user_preferences", {})
    
    # 2. Extract specific variables for the prompt
    budget = preferences.get('budget', 'Unknown')
    currency = preferences.get('currency', 'USD')
    origin = preferences.get('origin', 'Unknown')
    interests = preferences.get('interests', 'General')

    # GET DYNAMIC DATE
    today = date.today()
    
    # 3. Create a Context String that is UNMISTAKABLE
    context_str = f"""
    [User CONTEXT - STRICTLY FOLLOW]
    - Origin: {origin}
    - User's Wallet Currency: {currency}
    - User's Budget Limit: {budget} {currency} (Do NOT interpret as USD)
    - Interests: {interests}
    
    Current Date: {today}
    """
    
    # 4. Inject variables into System Prompt
    # We format the prompt with the currency so the rules apply dynamically
    formatted_system_prompt = SYSTEM_PROMPT.format(
        currency=currency,
        budget=budget
    )
    
    # 5. Construct message chain
    messages = [SystemMessage(content=formatted_system_prompt + context_str)] + state["messages"]
    
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}

# --- Build the Graph ---
graph_builder = StateGraph(AgentState)
graph_builder.add_node("chatbot", chatbot)
graph_builder.add_node("tools", ToolNode(tools))

graph_builder.add_edge(START, "chatbot")
graph_builder.add_conditional_edges("chatbot", tools_condition)
graph_builder.add_edge("tools", "chatbot")

graph = graph_builder.compile()