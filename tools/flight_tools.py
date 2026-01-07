# tools/flight_tools.py
import os
from dotenv import load_dotenv                    
load_dotenv()
from amadeus import Client, ResponseError
from langchain_core.tools import tool
from datetime import datetime

# Initialize Amadeus Client
# It automatically reads AMADEUS_CLIENT_ID and AMADEUS_CLIENT_SECRET from env
amadeus = Client(
    client_id=os.getenv("AMADEUS_CLIENT_ID"),
    client_secret=os.getenv("AMADEUS_CLIENT_SECRET")
)

@tool
def search_flights(origin: str, destination: str, date: str):
    """
    Finds the cheapest flights between two airport codes.
    
    Args:
        origin: 3-letter IATA code (e.g., 'BOS' for Boston, 'JFK' for New York)
        destination: 3-letter IATA code (e.g., 'LHR' for London)
        date: Departure date in 'YYYY-MM-DD' format (e.g., '2025-12-25')
    """
    print(f"-- [REAL] GoMyTrip is searching flights: {origin} -> {destination} on {date}")
    
    try:
        # 1. Call the API
        response = amadeus.shopping.flight_offers_search.get(
            originLocationCode=origin,
            destinationLocationCode=destination,
            departureDate=date,
            adults=1,
            max=5 # Limit to top 5 cheapest flights
        )
        
        # 2. Parse the results
        # The API returns a huge JSON. We need to simplify it for the AI.
        if not response.data:
            return "No flights found for this route/date."
            
        simplified_results = []
        for flight in response.data:
            price = flight['price']['total']
            currency = flight['price']['currency']
            
            # Get the airline code (e.g., "UA" for United)
            airline = flight['itineraries'][0]['segments'][0]['carrierCode']
            
            simplified_results.append(f"Flight via {airline}: {price} {currency}")
            
        return "\n".join(simplified_results)
        
    except ResponseError as error:
        print(f"Amadeus Error: {error}")
        return "Could not fetch flights. Please check airport codes and date."
    except Exception as e:
        print(f"General Error: {e}")
        return "An error occurred while searching for flights."