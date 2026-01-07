# main.py
import streamlit as st
from langchain_core.messages import HumanMessage, AIMessage
from utils.pdf_generator import generate_trip_pdf
from agent.graph import graph
from utils.helpers import clean_response


# --- 1. CONFIGURATION & STYLING ---
st.set_page_config(page_title="GoMyTrip", page_icon="✈️", layout="wide")

st.markdown("""
<style>
    /* 1. MAIN BACKGROUND: Light Bluish Gradient */
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        font-family: 'Helvetica Neue', sans-serif;
        color: #333333;
    }
    
    /* 2. HIDE STREAMLIT CHROME */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* 3. CHAT MESSAGE STYLING (Forced White) */
    .stChatMessage {
        background-color: #ffffff !important;
        border-radius: 15px !important;
        padding: 20px !important;
        box-shadow: 0 4px 10px rgba(0,0,0,0.05) !important;
        margin-bottom: 15px !important;
        border: 1px solid #e0e0e0 !important;
        color: #333333 !important;
    }
    
    /* Fix text inside chat messages to be dark */
    .stChatMessage p, .stChatMessage li, .stChatMessage div {
        color: #333333 !important;
    }
    
    /* 4. DOWNLOAD BUTTON - GREEN PILL */
    div.stDownloadButton > button {
        background-color: #28a745 !important;
        color: white !important;
        border-radius: 20px !important;
        padding: 0.5rem 1rem !important;
        border: none !important;
        width: 100% !important;
        font-weight: bold !important;
        transition: all 0.3s ease !important;
    }
    div.stDownloadButton > button:hover {
        background-color: #218838 !important;
        transform: scale(1.02) !important;
    }

    /* 5. TITLES */
    h1 {
        color: #0068C9 !important;
        text-align: center !important;
        font-weight: 800 !important;
        margin-bottom: 0px !important;
    }
    .subtitle {
        text-align: center !important;
        color: #666 !important;
        font-size: 1.1rem !important;
        margin-bottom: 30px !important;
        margin-top: 5px !important;
    }
    .section-title {
        text-align: center !important;
        font-size: 1.8rem !important;
        font-weight: 700 !important;
        color: #444 !important;
        margin-bottom: 20px !important;
        margin-top: 20px !important;
    }

    /* 6. IMAGE CARDS (Specific Column Targeting) */
    /* Paris */
    div[data-testid="column"]:nth-of-type(1) button {
        background: linear-gradient(rgba(0,0,0,0.3), rgba(0,0,0,0.6)), url('https://images.unsplash.com/photo-1502602898657-3e91760cbb34?auto=format&fit=crop&w=500&q=80');
    }
    /* Tokyo */
    div[data-testid="column"]:nth-of-type(2) button {
        background: linear-gradient(rgba(0,0,0,0.3), rgba(0,0,0,0.6)), url('https://images.unsplash.com/photo-1503899036084-c55cdd92da26?auto=format&fit=crop&w=500&q=80');
    }
    /* NYC */
    div[data-testid="column"]:nth-of-type(3) button {
        background: linear-gradient(rgba(0,0,0,0.3), rgba(0,0,0,0.6)), url('https://images.unsplash.com/photo-1496442226666-8d4a0ee6d4df?auto=format&fit=crop&w=500&q=80');
    }
    /* Dubai */
    div[data-testid="column"]:nth-of-type(4) button {
        background: linear-gradient(rgba(0,0,0,0.3), rgba(0,0,0,0.6)), url('https://images.unsplash.com/photo-1512453979798-5ea904acfb5a?auto=format&fit=crop&w=500&q=80');
    }

    /* Common Card Button Styles */
    div[data-testid="column"] button {
        background-size: cover !important;
        background-position: center !important;
        height: 180px !important;
        width: 100% !important;
        border: none !important;
        border-radius: 15px !important;
        color: white !important;
        font-weight: 700 !important;
        font-size: 1.2rem !important;
        text-shadow: 0 2px 4px rgba(0,0,0,0.8) !important;
        transition: transform 0.2s !important;
        display: flex !important;
        align-items: flex-end !important;
        justify-content: center !important;
        padding-bottom: 20px !important;
        white-space: pre-wrap !important;
    }
    div[data-testid="column"] button:hover {
        transform: translateY(-5px) !important;
        box-shadow: 0 10px 20px rgba(0,0,0,0.3) !important;
    }
    
    /* 7. SIDEBAR STYLING (Matched to Main UI) */
    section[data-testid="stSidebar"] {
        background-color: #f5f7fa !important;
        border-right: 1px solid #c3cfe2 !important;
    }
    /* Force sidebar text to be dark */
    section[data-testid="stSidebar"] p, 
    section[data-testid="stSidebar"] span, 
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] div {
        color: #333333 !important;
    }
    
    /* 8. INPUT BOX STYLING */
    .stChatInput textarea {
        background-color: white !important;
        color: #333 !important;
        border: 1px solid #ccc !important;
    }
</style>
""", unsafe_allow_html=True)

# --- HERO SECTION ---
st.title("✈️ GoMyTrip")
st.markdown('<p class="subtitle">Your AI-Powered Travel Architect • Plan Smarter, Travel Further</p>', unsafe_allow_html=True)

# --- 2. SIDEBAR ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3125/3125848.png", width=60)
    st.header("Trip Settings")
    
    user_origin = st.text_input("🛫 Departure City", value="BOS", help="e.g. BOS, JFK, DEL")
    
    CURRENCY_MAP = {
        "USD": "United States Dollar", "EUR": "Euro", "INR": "Indian Rupee",
        "GBP": "British Pound", "JPY": "Japanese Yen", "AUD": "Australian Dollar",
        "CAD": "Canadian Dollar", "AED": "UAE Dirham"
    }
    
    col1, col2 = st.columns([1.5, 2])
    with col1:
        currency = st.selectbox("Currency", options=list(CURRENCY_MAP.keys()))
    with col2:
        default_val = 100000 if currency == "INR" else 2000
        user_budget = st.number_input(f"Budget ({currency})", min_value=100, value=default_val, step=100)
    
    st.subheader("🌟 Interests")
    INTEREST_OPTIONS = ["History", "Food", "Nature", "Adventure", "Relaxation", "Shopping", "Nightlife"]
    selected_interests = st.multiselect("Vibes", INTEREST_OPTIONS, default=["Food"])
    custom_interest = st.text_input("Other", placeholder="e.g. Anime, Jazz")
    
    st.markdown("---")
    st.caption("Powered by Gemini 2.0 • LangGraph")

# --- 3. SESSION STATE ---
if "messages" not in st.session_state:
    st.session_state["messages"] = []

# --- 4. LANDING PAGE (CARDS) ---
if not st.session_state.messages:
    st.markdown('<div class="section-title">🌍 Popular Destinations</div>', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    
    def start_trip(city):
        st.session_state.messages.append(HumanMessage(content=f"Plan a trip to {city}"))
        st.rerun()
    
    # Clickable Buttons (Images handled by CSS)
    with col1:
        if st.button("🗼 Paris\n\nArt & Romance"): start_trip("Paris")
    with col2:
        if st.button("🍣 Tokyo\n\nTech & Sushi"): start_trip("Tokyo")
    with col3:
        if st.button("🗽 New York\n\nThe Big Apple"): start_trip("New York City")
    with col4:
        if st.button("🏙️ Dubai\n\nLuxury & Sand"): start_trip("Dubai")
        
    st.markdown("---")

# --- 5. DISPLAY HISTORY ---
for msg in st.session_state.messages:
    if isinstance(msg, HumanMessage):
        with st.chat_message("user"):
            st.markdown(clean_response(msg.content)) # Use clean_response to fix formatting
    elif isinstance(msg, AIMessage):
        with st.chat_message("assistant"):
            st.markdown(clean_response(msg.content)) # Use clean_response to fix formatting

# --- 6. HANDLE INPUT & AGENT LOGIC ---
# A. Handle Keyboard Input
user_input = st.chat_input("Where do you want to go?")

if user_input:
    st.session_state.messages.append(HumanMessage(content=user_input))
    st.rerun()

# B. RUN AGENT
if st.session_state.messages and isinstance(st.session_state.messages[-1], HumanMessage):
    
    # Prepare Inputs
    final_interests = selected_interests.copy()
    if custom_interest:
        final_interests.append(custom_interest)
    
    inputs = {
        "messages": st.session_state.messages,
        "user_preferences": {
            "origin": user_origin,
            "budget": user_budget,
            "currency": currency,
            "interests": ", ".join(final_interests)
        }
    }
    
    # Run Agent
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        final_response_content = ""
        
        with st.spinner("Planning your trip..."):
            for event in graph.stream(inputs):
                for value in event.values():
                    if "messages" in value:
                        last_msg = value["messages"][-1]
                        if isinstance(last_msg, AIMessage) and last_msg.content:
                            # We clean response here to ensure immediate display is correct
                            final_response_content = clean_response(last_msg.content)
        
        message_placeholder.markdown(final_response_content)
        # Store original content in state, we clean it when displaying
        st.session_state.messages.append(AIMessage(content=last_msg.content))
        
        # Download PDF Logic
        is_itinerary = len(final_response_content) > 500 or "Day 1" in final_response_content
        if final_response_content and is_itinerary:
            pdf_data = generate_trip_pdf(final_response_content)
            st.download_button(
                label="📄 Download Itinerary as PDF",
                data=pdf_data,
                file_name="my_trip_plan.pdf",
                mime="application/pdf"
            )