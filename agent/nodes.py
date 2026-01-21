"""LangGraph nodes for the AI Travel Planning Agent.

This module implements the four core nodes:
1. Analyzer - Parses user constraints (budget, style, duration)
2. Researcher - Searches for travel options using Tavily
3. Planner - Synthesizes search results into an itinerary
4. Validator - Agentic critic that validates the plan
"""

import os
from typing import Dict, Any
from google import genai
from google.genai import types
from agent.state import AgentState
from agent.tools import get_tavily_tool, get_calculator_tool


# Initialize LLM
def get_llm():
    """Get configured Gemini model using google.genai Client."""
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY not found in environment variables")
    
    # Create client with API key
    client = genai.Client(api_key=api_key)
    return client


def analyze_request(state: AgentState) -> AgentState:
    """Node 1: Analyzer - Parse natural language for constraints.
    
    Extracts:
    - Budget (numeric)
    - Travel Style (adventure/relaxed/luxury/cultural)
    - Duration (days)
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with parsed_constraints and reasoning log
    """
    llm = get_llm()
    
    # Update current step
    state['current_step'] = 'analyzer'
    
    # Create analysis prompt
    prompt = f"""You are a travel planning assistant. Analyze this travel request and extract key constraints.

User Request: {state['user_input']}
Destination: {state['destination']}
Duration: {state['duration_days']} days
Budget: ${state['total_budget']}

Extract the following:
1. Travel Style: Is this an adventure, relaxed, luxury, or cultural trip?
2. Key Preferences: What activities or experiences does the user want?
3. Budget Constraints: Are there any specific spending priorities?

Respond in this exact JSON format:
{{
    "travel_style": "adventure/relaxed/luxury/cultural",
    "preferences": ["list", "of", "preferences"],
    "budget_priority": "hotels/activities/food/balanced",
    "special_requirements": "any dietary restrictions, accessibility needs, etc."
}}
"""
    
    try:
        response = llm.models.generate_content(
            model='models/gemini-2.5-flash',
            contents=prompt
        )
        content = response.text
        
        # Parse JSON from response (handle potential markdown formatting)
        import json
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        parsed = json.loads(content)
        
        state['parsed_constraints'] = {
            'budget': state['total_budget'],
            'duration': state['duration_days'],
            'destination': state['destination'],
            'travel_style': parsed.get('travel_style', 'general'),
            'preferences': parsed.get('preferences', []),
            'budget_priority': parsed.get('budget_priority', 'balanced'),
            'special_requirements': parsed.get('special_requirements', '')
        }
        
        # Add reasoning log
        reasoning = f"✓ Analyzed request - Budget: ${state['total_budget']}, Style: {parsed.get('travel_style', 'general')}, Duration: {state['duration_days']} days"
        state['reasoning_log'].append(reasoning)
        
    except Exception as e:
        # Fallback to basic parsing
        state['parsed_constraints'] = {
            'budget': state['total_budget'],
            'duration': state['duration_days'],
            'destination': state['destination'],
            'travel_style': 'general',
            'preferences': [],
            'budget_priority': 'balanced',
            'special_requirements': ''
        }
        state['reasoning_log'].append(f"[WARNING] Analysis error (using defaults): {str(e)}")
    
    return state


def research_options(state: AgentState) -> AgentState:
    """Node 2: Researcher - Search for travel options using Tavily.
    
    Searches for:
    - Hotels with pricing
    - Activities based on travel style
    - Restaurants
    
    If validation_feedback exists, refines the search based on that feedback.
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with search_results
    """
    state['current_step'] = 'researcher'
    
    constraints = state['parsed_constraints']
    destination = constraints['destination']
    travel_style = constraints['travel_style']
    budget = constraints['budget']
    duration = constraints['duration']
    
    # Check if we need to refine search based on validation feedback
    feedback = state.get('validation_feedback')
    if feedback:
        state['reasoning_log'].append(f"Refining search based on feedback: {feedback}")
        # Adjust search parameters based on feedback
        if "cheaper" in feedback.lower() or "budget" in feedback.lower():
            max_hotel_price = budget / (duration * 2)  # More conservative estimate
        else:
            max_hotel_price = budget / duration * 0.6  # 60% of daily budget for hotel
    else:
        max_hotel_price = budget / duration * 0.6
        state['reasoning_log'].append(f"Searching for travel options in {destination}...")
    
    try:
        tavily = get_tavily_tool()
        
        # Perform comprehensive search
        results = tavily.comprehensive_search(
            destination=destination,
            travel_style=travel_style,
            max_hotel_price=max_hotel_price
        )
        
        state['search_results'] = results
        
        # Log what was found
        num_hotels = len(results.get('hotels', []))
        num_activities = len(results.get('activities', []))
        num_restaurants = len(results.get('restaurants', []))
        
        state['reasoning_log'].append(
            f"✓ Found {num_hotels} hotels, {num_activities} activities, {num_restaurants} restaurants"
        )
        
    except Exception as e:
        state['reasoning_log'].append(f"Search error: {str(e)}")
        state['search_results'] = {'hotels': [], 'activities': [], 'restaurants': []}
    
    return state


def create_itinerary(state: AgentState) -> AgentState:
    """Node 3: Planner - Synthesize search results into structured itinerary.
    
    Creates a day-by-day plan with:
    - Time slots
    - Activities
    - Cost estimates
    - Personalized "Why this fits you" notes
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with itinerary_draft and budget_remaining
    """
    state['current_step'] = 'planner'
    
    llm = get_llm()
    calculator = get_calculator_tool()
    
    constraints = state['parsed_constraints']
    search_results = state.get('search_results', {})
    
    # Create planning prompt with all available data
    prompt = f"""You are creating a detailed travel itinerary. Use the real search results provided.

DESTINATION: {constraints['destination']}
DURATION: {constraints['duration']} days
BUDGET: ${constraints['budget']}
TRAVEL STYLE: {constraints['travel_style']}
PREFERENCES: {', '.join(constraints['preferences'])}

AVAILABLE OPTIONS:
Hotels: {search_results.get('hotels', [])}
Activities: {search_results.get('activities', [])}
Restaurants: {search_results.get('restaurants', [])}

Create a detailed {constraints['duration']}-day itinerary in this EXACT format:

Day 1:
- 09:00 AM | [Activity Name] | $[Cost] | [Why this fits the {constraints['travel_style']} style]
- 12:00 PM | [Restaurant Name] | $[Cost] | [Why this fits]
- 02:00 PM | [Activity Name] | $[Cost] | [Why this fits]
- 07:00 PM | [Restaurant Name] | $[Cost] | [Why this fits]
- Evening | [Hotel Name] | $[Cost/night] | [Why this fits]

Day 2:
[Continue same format...]

IMPORTANT:
1. Use ACTUAL names from the search results, not generic placeholders
2. Provide realistic cost estimates for each item
3. Distribute activities logically throughout each day
4. Ensure total cost stays under ${constraints['budget']}
5. Make "Why this fits" personal and specific to the {constraints['travel_style']} style
6. If search results are limited, use well-known real places in {constraints['destination']}
"""
    
    try:
        response = llm.models.generate_content(
            model='models/gemini-2.5-flash',
            contents=prompt
        )
        itinerary_text = response.text
        
        # Parse costs from itinerary to calculate total
        # Improved: Extract costs more intelligently to avoid double-counting
        import re
        
        # Parse line by line to avoid counting recurring costs multiple times
        lines = itinerary_text.split('\n')
        total_cost = 0.0
        hotel_cost_per_night = 0.0
        hotel_nights = 0
        
        for line in lines:
            line_lower = line.lower()
            
            # Check if this is a hotel/accommodation line
            if 'hotel' in line_lower or 'accommodation' in line_lower or 'evening' in line_lower:
                # Extract cost and check for /night indicator
                cost_match = re.search(r'\$(\d+(?:\.\d{2})?)', line)
                if cost_match:
                    cost = float(cost_match.group(1))
                    # If it's a per-night cost, track it separately
                    if '/night' in line_lower or 'per night' in line_lower:
                        hotel_cost_per_night = max(hotel_cost_per_night, cost)  # Use highest hotel cost
                        hotel_nights += 1
                    else:
                        # If no /night indicator, assume it's total hotel cost
                        total_cost += cost
            # For non-hotel lines, extract and sum costs normally
            elif '|' in line and '$' in line:
                # This looks like an activity/restaurant line with format: time | name | $cost | reason
                cost_match = re.search(r'\$(\d+(?:\.\d{2})?)', line)
                if cost_match:
                    total_cost += float(cost_match.group(1))
        
        # Add hotel costs (multiply per-night rate by number of nights if applicable)
        if hotel_cost_per_night > 0 and hotel_nights > 0:
            # Use duration_days instead of hotel_nights to avoid over-counting
            total_cost += hotel_cost_per_night * constraints['duration']
        
        state['itinerary_draft'] = itinerary_text
        state['budget_remaining'] = calculator.calculate_budget_remaining(
            constraints['budget'],
            total_cost
        )
        
        # Add to history to prevent duplicates
        state['itinerary_history'].append(itinerary_text[:200])  # Store snippet
        
        state['reasoning_log'].append(
            f"✓ Created itinerary - Total cost: ${total_cost:.2f}, Remaining: ${state['budget_remaining']:.2f}"
        )
        
    except Exception as e:
        state['reasoning_log'].append(f"Planning error: {str(e)}")
        state['itinerary_draft'] = "Error creating itinerary. Please try again."
        state['budget_remaining'] = constraints['budget']
    
    return state


def validate_itinerary(state: AgentState) -> AgentState:
    """Node 4: Validator - Agentic critic that validates the plan.
    
    Checks:
    - Total cost <= budget
    - Activities match travel style
    - Logical time flow
    - No duplicate suggestions from history
    
    If invalid, sets validation_feedback for researcher to fix.
    
    Args:
        state: Current agent state
        
    Returns:
        Updated state with validation_feedback (or None if valid)
    """
    state['current_step'] = 'validator'
    
    llm = get_llm()
    calculator = get_calculator_tool()
    
    itinerary = state.get('itinerary_draft', '')
    constraints = state['parsed_constraints']
    budget_remaining = state.get('budget_remaining', 0)
    
    # Create validation prompt
    prompt = f"""You are a critical reviewer of travel itineraries. Validate this plan.

ITINERARY:
{itinerary}

CONSTRAINTS:
- Total Budget: ${constraints['budget']}
- Budget Remaining: ${budget_remaining}
- Required Style: {constraints['travel_style']}
- Duration: {constraints['duration']} days

VALIDATION CHECKLIST:
1. Is total cost <= budget? (Check if budget_remaining >= 0)
2. Do activities match the {constraints['travel_style']} style?
3. Are activities scheduled at logical times (no overlaps)?
4. Are all costs realistic for {constraints['destination']}?

If ALL checks pass, respond: "VALID"

If ANY check fails, respond with:
"INVALID: [specific issue]
FEEDBACK: [how to fix it, be specific about what to search for instead]"

Examples:
- "INVALID: Budget exceeded by $200
   FEEDBACK: Find hotels under $100/night instead of current options"
- "INVALID: Activities don't match luxury style
   FEEDBACK: Replace hiking with spa treatments and fine dining experiences"

Your response:
"""
    
    try:
        response = llm.models.generate_content(
            model='models/gemini-2.5-flash',
            contents=prompt
        )
        validation_result = response.text.strip()
        
        if "VALID" in validation_result.upper() and "INVALID" not in validation_result.upper():
            # Validation passed
            state['validation_feedback'] = None
            state['reasoning_log'].append("[OK] Itinerary validated successfully!")
        else:
            # Validation failed - extract feedback
            if "FEEDBACK:" in validation_result:
                feedback = validation_result.split("FEEDBACK:")[1].strip()
            else:
                feedback = validation_result
            
            state['validation_feedback'] = feedback
            state['reasoning_log'].append(f"[WARNING] Validation failed: {feedback}")
            
            # Limit number of retries to prevent infinite loops
            if len(state['itinerary_history']) >= 3:
                state['reasoning_log'].append("[WARNING] Max iterations reached, using best attempt")
                state['validation_feedback'] = None  # Force end
        
    except Exception as e:
        state['reasoning_log'].append(f"Validation error: {str(e)}")
        state['validation_feedback'] = None  # Assume valid on error to prevent loop
    
    return state
