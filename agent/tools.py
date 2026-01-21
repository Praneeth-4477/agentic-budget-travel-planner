"""Tools for the AI Travel Planning Agent.

This module provides:
1. Tavily Search Tool - Real-time travel data (hotels, activities, restaurants)
2. Calculator Tool - Budget calculations and cost validation
"""

import os
from typing import List, Dict, Any
from tavily import TavilyClient
import json


class TavilySearchTool:
    """Wrapper around Tavily API for real-time travel information."""
    
    def __init__(self):
        """Initialize Tavily client with API key from environment."""
        api_key = os.getenv("TAVILY_API_KEY")
        if not api_key:
            raise ValueError("TAVILY_API_KEY not found in environment variables")
        self.client = TavilyClient(api_key=api_key)
    
    def search_hotels(
        self, 
        destination: str, 
        max_price: float = None,
        num_results: int = 5
    ) -> List[Dict[str, Any]]:
        """Search for hotels in the destination.
        
        Args:
            destination: City or region to search
            max_price: Maximum price per night (optional)
            num_results: Number of results to return
            
        Returns:
            List of hotel dictionaries with name, price, rating, location
        """
        query = f"hotels in {destination}"
        if max_price:
            query += f" under ${max_price} per night"
        query += " with ratings and prices"
        
        try:
            response = self.client.search(
                query=query,
                search_depth="advanced",
                max_results=num_results
            )
            
            # Parse results into structured format
            hotels = []
            for result in response.get('results', []):
                hotels.append({
                    'type': 'hotel',
                    'name': result.get('title', 'Unknown Hotel'),
                    'description': result.get('content', ''),
                    'url': result.get('url', ''),
                    'score': result.get('score', 0)
                })
            return hotels
        except Exception as e:
            print(f"Error searching hotels: {e}")
            return []
    
    def search_activities(
        self, 
        destination: str, 
        travel_style: str = "general",
        num_results: int = 5
    ) -> List[Dict[str, Any]]:
        """Search for activities and attractions.
        
        Args:
            destination: City or region to search
            travel_style: Type of activities (adventure, relaxed, luxury, cultural)
            num_results: Number of results to return
            
        Returns:
            List of activity dictionaries
        """
        style_keywords = {
            "adventure": "outdoor hiking adventure activities",
            "relaxed": "relaxing scenic peaceful activities",
            "luxury": "luxury premium exclusive experiences",
            "cultural": "cultural museums historical sites"
        }
        
        keywords = style_keywords.get(travel_style.lower(), "top attractions")
        query = f"{keywords} in {destination} with prices and ratings"
        
        try:
            response = self.client.search(
                query=query,
                search_depth="advanced",
                max_results=num_results
            )
            
            activities = []
            for result in response.get('results', []):
                activities.append({
                    'type': 'activity',
                    'name': result.get('title', 'Unknown Activity'),
                    'description': result.get('content', ''),
                    'url': result.get('url', ''),
                    'score': result.get('score', 0),
                    'style': travel_style
                })
            return activities
        except Exception as e:
            print(f"Error searching activities: {e}")
            return []
    
    def search_restaurants(
        self, 
        destination: str, 
        cuisine_type: str = "local",
        num_results: int = 5
    ) -> List[Dict[str, Any]]:
        """Search for restaurants and dining options.
        
        Args:
            destination: City or region to search
            cuisine_type: Type of cuisine (local, fine dining, casual, etc.)
            num_results: Number of results to return
            
        Returns:
            List of restaurant dictionaries
        """
        query = f"{cuisine_type} restaurants in {destination} with ratings and prices"
        
        try:
            response = self.client.search(
                query=query,
                search_depth="advanced",
                max_results=num_results
            )
            
            restaurants = []
            for result in response.get('results', []):
                restaurants.append({
                    'type': 'restaurant',
                    'name': result.get('title', 'Unknown Restaurant'),
                    'description': result.get('content', ''),
                    'url': result.get('url', ''),
                    'score': result.get('score', 0)
                })
            return restaurants
        except Exception as e:
            print(f"Error searching restaurants: {e}")
            return []
    
    def comprehensive_search(
        self,
        destination: str,
        travel_style: str,
        max_hotel_price: float = None
    ) -> Dict[str, List[Dict[str, Any]]]:
        """Perform comprehensive search for all travel components.
        
        Args:
            destination: Where to travel
            travel_style: Type of trip (adventure, relaxed, luxury, cultural)
            max_hotel_price: Maximum nightly hotel rate
            
        Returns:
            Dictionary with 'hotels', 'activities', and 'restaurants' keys
        """
        return {
            'hotels': self.search_hotels(destination, max_hotel_price),
            'activities': self.search_activities(destination, travel_style),
            'restaurants': self.search_restaurants(destination, "local")
        }


class CalculatorTool:
    """Python-based calculator for budget and cost calculations."""
    
    @staticmethod
    def calculate_total_cost(items: List[Dict[str, float]]) -> float:
        """Calculate total cost from a list of items.
        
        Args:
            items: List of dicts with 'cost' key
            
        Returns:
            Total sum of all costs
        """
        total = sum(item.get('cost', 0) for item in items)
        return round(total, 2)
    
    @staticmethod
    def calculate_budget_remaining(total_budget: float, spent: float) -> float:
        """Calculate remaining budget.
        
        Args:
            total_budget: Total allocated budget
            spent: Amount already spent/planned
            
        Returns:
            Remaining budget
        """
        return round(total_budget - spent, 2)
    
    @staticmethod
    def is_within_budget(total_cost: float, budget: float) -> bool:
        """Check if total cost is within budget.
        
        Args:
            total_cost: Total planned expenses
            budget: Available budget
            
        Returns:
            True if within budget, False otherwise
        """
        return total_cost <= budget
    
    @staticmethod
    def calculate_daily_budget(total_budget: float, num_days: int, fixed_costs: float = 0) -> float:
        """Calculate daily spending budget after fixed costs.
        
        Args:
            total_budget: Total trip budget
            num_days: Number of days
            fixed_costs: Fixed costs like hotels (optional)
            
        Returns:
            Daily budget for activities and food
        """
        remaining = total_budget - fixed_costs
        if num_days <= 0:
            return 0
        return round(remaining / num_days, 2)
    
    @staticmethod
    def estimate_price_from_text(description: str) -> float:
        """Estimate price from text description (fallback for missing data).
        
        This is a simple fallback when Tavily doesn't return explicit pricing.
        Uses keyword matching to estimate costs.
        
        Args:
            description: Text description that might contain price info
            
        Returns:
            Estimated price in USD
        """
        description_lower = description.lower()
        
        # Hotel/accommodation estimates
        if 'hotel' in description_lower or 'accommodation' in description_lower:
            if 'luxury' in description_lower or 'premium' in description_lower:
                return 250.0
            elif 'budget' in description_lower or 'hostel' in description_lower:
                return 50.0
            else:
                return 120.0  # Mid-range
        
        # Activity estimates
        elif 'museum' in description_lower or 'gallery' in description_lower:
            return 25.0
        elif 'tour' in description_lower:
            return 75.0
        elif 'hike' in description_lower or 'walk' in description_lower or 'free' in description_lower:
            return 0.0
        elif 'adventure' in description_lower:
            return 100.0
        
        # Restaurant estimates
        elif 'restaurant' in description_lower or 'dining' in description_lower:
            if 'fine' in description_lower or 'michelin' in description_lower:
                return 80.0
            elif 'casual' in description_lower or 'cafe' in description_lower:
                return 25.0
            else:
                return 40.0  # Mid-range
        
        # Default
        return 50.0


# Initialize global instances
def get_tavily_tool() -> TavilySearchTool:
    """Get or create TavilySearchTool instance."""
    return TavilySearchTool()


def get_calculator_tool() -> CalculatorTool:
    """Get CalculatorTool instance."""
    return CalculatorTool()
