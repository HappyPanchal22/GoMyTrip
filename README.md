
# ✈️ GoMyTrip: Autonomous AI Travel Architect

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![LangGraph](https://img.shields.io/badge/Orchestration-LangGraph-orange)](https://langchain-ai.github.io/langgraph/)
[![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-red?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Gemini](https://img.shields.io/badge/AI-Gemini%202.5%20Flash-4285F4?logo=google&logoColor=white)](https://deepmind.google/technologies/gemini/)

**GoMyTrip** is an agentic AI system that automates end-to-end travel planning. Unlike standard chatbots, it orchestrates a **multi-step reasoning loop (ReAct)** to fetch real-time data, compare transport modes (Flights, Trains, Buses), and generate budget-aware itineraries in the user's native currency.

---

## 🧠 System Architecture

This project moves beyond simple "RAG" or "Prompt Engineering" by implementing a **State Machine** architecture using **LangGraph**. The agent maintains conversation state, executes tool calls cyclically, and refines its output based on strict constraints (Budget, Location, Interests, Dates).

### The Agentic Workflow
1.  **Input Analysis:** Ingests structured constraints (Budget, Origin, Currency, Interests) via a custom Streamlit UI.
2.  **Planner Node:** The LLM acts as a reasoning engine, dynamically deciding which tools to call (e.g., "Budget is tight, check buses and trains in addition to flights").
3.  **Tool Execution:**
    * **Amadeus GDS API:** Fetches live flight pricing and availability.
    * **Tavily Search API:** Performs real-time web research for trains, buses, hotels, and weather.
4.  **State Management:** Persists context across turns, allowing for iterative refinement and dynamic date handling.

```mermaid
graph TD
    User[User Input] -->|Origin, Budget, Interests| UI[Streamlit UI]
    UI -->|State Dict| Graph[LangGraph Agent]
    
    subgraph "The 'Brain' (Agent Logic)"
        Graph -->|Context + Prompt| Planner[Planner Node]
        Planner -->|Decision| Router{Router}
    end
    
    subgraph "The 'Hands' (Tools)"
        Router -->|Fetch Flights| Amadeus[Amadeus API]
        Router -->|Fetch Trains/Buses/Hotels| Tavily[Tavily Search API]
    end
    
    Amadeus -->|Flight Data| Planner
    Tavily -->|Search Results| Planner
    
    Planner -->|Structured Itinerary| UI
    UI -->|Generate| PDF[PDF Downloader]

```

---

## 🚀 Key Features

* **Multi-Modal Transport Comparison:** Unlike basic flight bots, GoMyTrip intelligently compares **Flights ✈️, Trains 🚆, Buses 🚌, and Cabs 🚗**, providing cost/time trade-offs for every trip.
* **Context-Aware Reasoning:** The agent respects strict constraints. If you set a budget of ₹50,000 for a trip to London, it will flag the trip as "Impossible" rather than hallucinating fake prices.
* **Real-Time Data (No Hallucinations):** Integrates **Amadeus** for actual flight inventory and **Tavily** for live ground transport and hotel ratings.
* **Smart Date Handling:** Automatically detects the current real-world date to ensure all search queries are for valid future travel dates.
* **Global Currency Support:** Built-in localization logic converts API data (USD/EUR) into the user's preferred currency (INR, JPY, CAD, etc.) for easier budgeting.
* **Geographic Fallback:** Intelligently handles edge cases. If a user departs from a city without an airport, the agent automatically resolves logistics from the nearest major hub.
* **PDF Export:** Serialized "Download Itinerary" feature converts the AI's structured response into a professional PDF document.

---

## 🛠️ Tech Stack

* **Frontend:** `streamlit` - Interactive chat interface with dynamic cards and custom styling.
* **Orchestration:** `langgraph` - Cyclic state graph for agent control flow.
* **LLM:** `langchain-google-genai` (**Gemini 2.5 Flash**) - The core reasoning engine.
* **APIs:**
* `amadeus` - Flight Global Distribution System (GDS).
* `langchain-community` / `tavily-python` - Search engine optimized for LLM agents.


* **Utilities:** `fpdf` (PDF generation), `pydantic` (Data validation), `python-dotenv` (Config).

---

## ⚡ Installation & Setup

1. **Clone the repository**
```bash
git clone [https://github.com/YOUR_USERNAME/GoMyTrip.git](https://github.com/YOUR_USERNAME/GoMyTrip.git)
cd GoMyTrip

```


2. **Install dependencies**
```bash
pip install -r requirements.txt

```


3. **Set up Environment Keys**
Create a `.env` file in the root directory:
```ini
GOOGLE_API_KEY="your_gemini_key"
TAVILY_API_KEY="your_tavily_key"
AMADEUS_CLIENT_ID="your_amadeus_id"
AMADEUS_CLIENT_SECRET="your_amadeus_secret"

```


4. **Run the Application**
```bash
streamlit run main.py

```



---

## 📂 Project Structure

```text
GoMyTrip/
├── agent/
│   ├── graph.py       # Main Logic: LangGraph definition & System Prompts
│   ├── state.py       # Data Structure: TypedDict for conversation state
├── tools/
│   ├── flight_tools.py # Amadeus API integration
│   ├── search_tools.py # Tavily API integration
├── utils/
│   ├── llm.py         # LLM initialization & Tool binding
│   ├── pdf_generator.py # PDF generation logic
├── main.py            # Streamlit Frontend
├── requirements.txt   # Dependencies
└── README.md          # Documentation

```

---

## 🔮 Future Improvements

* **Hotel Booking:** Integrate Amadeus Hotel API for direct booking links.
* **Multi-Modal Inputs:** Allow users to upload screenshots of flight deals for analysis.
* **User Profiles:** Use a database (PostgreSQL) to store long-term user preferences (e.g., "Always prefers window seats").

---

### Author

Built by **Bhumi Panchal**

**Master of Science in AI @ Northeastern University**