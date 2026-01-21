"""Seasonal analysis utilities for travel recommendations.

This module provides functions to analyze the best time to visit destinations
based on weather, events, crowds, and pricing patterns.
"""

import os
from google import genai
from typing import Dict, List


def get_seasonal_recommendations(destination: str) -> Dict[str, any]:
    """Get seasonal recommendations for a destination using LLM analysis.
    
    Args:
        destination: Travel destination to analyze
        
    Returns:
        Dictionary with best_months, weather_info, events, and tips
    """
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return {
            'best_months': 'N/A',
            'weather_info': 'API key not configured',
            'events': [],
            'tips': ''
        }
    
    client = genai.Client(api_key=api_key)
    
    prompt = f"""Analyze the best time to visit {destination} for tourism.

Provide a comprehensive analysis covering:
1. Best months to visit (top 3 months)
2. Weather patterns throughout the year
3. Major festivals and events by month
4. Peak vs off-peak seasons
5. Budget considerations (when prices are lower)
6. Crowd levels by season

Format your response as JSON:
{{
    "best_months": ["Month 1", "Month 2", "Month 3"],
    "weather_summary": "Brief overview of weather patterns",
    "peak_season": "Months when it's most crowded",
    "off_peak_season": "Months when it's less crowded",
    "events": [
        {{"month": "January", "event": "Festival Name", "description": "Brief desc"}},
        ...
    ],
    "budget_tips": "When to visit for lower prices",
    "overall_recommendation": "Best overall month and why"
}}

Be specific and practical."""
    
    try:
        response = client.models.generate_content(
            model='models/gemini-2.5-flash',
            contents=prompt
        )
        
        content = response.text
        
        # Parse JSON response
        import json
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        data = json.loads(content)
        
        return {
            'best_months': data.get('best_months', []),
            'weather_summary': data.get('weather_summary', ''),
            'peak_season': data.get('peak_season', ''),
            'off_peak_season': data.get('off_peak_season', ''),
            'events': data.get('events', []),
            'budget_tips': data.get('budget_tips', ''),
            'overall_recommendation': data.get('overall_recommendation', '')
        }
        
    except Exception as e:
        print(f"Error getting seasonal recommendations: {e}")
        return {
            'best_months': ['N/A'],
            'weather_summary': f'Error: {str(e)}',
            'peak_season': 'N/A',
            'off_peak_season': 'N/A',
            'events': [],
            'budget_tips': 'N/A',
            'overall_recommendation': 'Unable to generate recommendations'
        }


def format_seasonal_info(recommendations: Dict) -> str:
    """Format seasonal recommendations as markdown.
    
    Args:
        recommendations: Dictionary from get_seasonal_recommendations
        
    Returns:
        Formatted markdown string
    """
    if not recommendations or recommendations.get('best_months') == ['N/A']:
        return "Seasonal information unavailable"
    
    best_months = recommendations.get('best_months', [])
    weather = recommendations.get('weather_summary', '')
    peak = recommendations.get('peak_season', '')
    off_peak = recommendations.get('off_peak_season', '')
    budget = recommendations.get('budget_tips', '')
    overall = recommendations.get('overall_recommendation', '')
    events = recommendations.get('events', [])
    
    markdown = f"""
### Best Time to Visit

**Top Months:** {', '.join(best_months)}

**Weather:** {weather}

**Seasons:**
- Peak Season: {peak}
- Off-Peak: {off_peak}

**Budget Tip:** {budget}

**Recommendation:** {overall}
"""
    
    if events:
        markdown += "\n**Notable Events:**\n"
        for event in events[:5]:  # Show max 5 events
            month = event.get('month', '')
            name = event.get('event', '')
            desc = event.get('description', '')
            markdown += f"- **{month}:** {name} - {desc}\n"
    
    return markdown


def get_month_score(destination: str, month: str) -> Dict[str, any]:
    """Get a detailed score for visiting a destination in a specific month.
    
    Args:
        destination: Travel destination
        month: Month name (e.g., "January")
        
    Returns:
        Dictionary with scores for weather, crowds, prices, events
    """
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return {'error': 'API key not configured'}
    
    client = genai.Client(api_key=api_key)
    
    prompt = f"""Rate {destination} for the month of {month} on these factors (scale 1-10):

1. Weather Quality (10 = perfect weather, 1 = very bad)
2. Crowd Level (10 = very crowded, 1 = empty)
3. Price Level (10 = very expensive, 1 = very cheap)
4. Events & Activities (10 = lots happening, 1 = nothing special)

Respond in JSON format:
{{
    "weather_score": X,
    "crowd_score": X,
    "price_score": X,
    "events_score": X,
    "overall_score": X,
    "notes": "Brief explanation"
}}"""
    
    try:
        response = client.models.generate_content(
            model='models/gemini-2.5-flash',
            contents=prompt
        )
        
        content = response.text
        
        import json
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        return json.loads(content)
        
    except Exception as e:
        return {'error': str(e)}
