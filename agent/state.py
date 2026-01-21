"""AgentState TypedDict definition for the Travel Planning Agent.

This module defines the state structure that is passed between all nodes
in the LangGraph workflow. It tracks user input, itinerary drafts, budget,
validation feedback, and the agent's reasoning log.
"""

from typing import TypedDict, List, Dict, Any, Optional


class AgentState(TypedDict):
    """State object that tracks all information across the agent workflow.
    
    Fields:
        user_input: The original natural language travel request from the user
        itinerary_draft: Current working itinerary in Markdown table format
        budget_remaining: How much money is left after accounting for planned costs
        itinerary_history: List of previously attempted itineraries (prevents loops)
        current_step: Which node the workflow is currently in
        parsed_constraints: Dictionary with budget, style, duration from Analyzer
        search_results: Raw data returned from Tavily search tool
        validation_feedback: Specific feedback from Validator for re-search
        reasoning_log: List of thought process strings for UI display
        total_budget: The total budget allocated by the user
        destination: The travel destination
        duration_days: Number of days for the trip
    """
    
    # Core user input
    user_input: str
    destination: str
    duration_days: int
    total_budget: float
    
    # Parsed data from Analyzer
    parsed_constraints: Optional[Dict[str, Any]]
    
    # Research and planning
    search_results: Optional[List[Dict[str, Any]]]
    itinerary_draft: Optional[str]
    itinerary_history: List[str]
    
    # Budget tracking
    budget_remaining: float
    
    # Validation and feedback
    validation_feedback: Optional[str]
    
    # Workflow tracking
    current_step: str
    reasoning_log: List[str]
