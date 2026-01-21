"""LangGraph workflow construction for the AI Travel Planning Agent.

This module builds the state graph with conditional routing:
- START → Analyzer → Researcher → Planner → Validator
- Validator can route back to Researcher if validation fails
- Ends when validation passes
"""

from langgraph.graph import StateGraph, END
from agent.state import AgentState
from agent.nodes import (
    analyze_request,
    research_options,
    create_itinerary,
    validate_itinerary
)


def should_continue(state: AgentState) -> str:
    """Conditional routing logic after Validator.
    
    Routes to:
    - 'researcher' if validation failed (need to refine search)
    - 'end' if validation passed
    
    Args:
        state: Current agent state
        
    Returns:
        Next node name: 'researcher' or 'end'
    """
    validation_feedback = state.get('validation_feedback')
    
    if validation_feedback:
        # Validation failed, go back to research with feedback
        return 'researcher'
    else:
        # Validation passed, we're done!
        return 'end'


def create_travel_agent_graph() -> StateGraph:
    """Create and compile the LangGraph workflow.
    
    Graph structure:
    ```
    START → Analyzer → Researcher → Planner → Validator
                          ↑__________________________|
                          (if validation fails)
    ```
    
    Returns:
        Compiled StateGraph ready for execution
    """
    # Initialize the graph with our state schema
    workflow = StateGraph(AgentState)
    
    # Add all nodes
    workflow.add_node("analyzer", analyze_request)
    workflow.add_node("researcher", research_options)
    workflow.add_node("planner", create_itinerary)
    workflow.add_node("validator", validate_itinerary)
    
    # Define the flow
    # Start -> Analyzer
    workflow.set_entry_point("analyzer")
    
    # Analyzer -> Researcher (always)
    workflow.add_edge("analyzer", "researcher")
    
    # Researcher -> Planner (always)
    workflow.add_edge("researcher", "planner")
    
    # Planner -> Validator (always)
    workflow.add_edge("planner", "validator")
    
    # Validator -> Conditional routing
    # Goes to 'researcher' if invalid, 'end' if valid
    workflow.add_conditional_edges(
        "validator",
        should_continue,
        {
            "researcher": "researcher",  # Loop back to refine
            "end": END  # Finish
        }
    )
    
    # Compile the graph
    app = workflow.compile()
    
    return app


def run_travel_agent(
    user_input: str,
    destination: str,
    duration_days: int,
    total_budget: float
) -> AgentState:
    """Execute the travel planning agent workflow.
    
    Args:
        user_input: Natural language travel request
        destination: Travel destination
        duration_days: Number of days for the trip
        total_budget: Total budget in USD
        
    Returns:
        Final AgentState with complete itinerary
    """
    # Create the graph
    app = create_travel_agent_graph()
    
    # Initialize state
    initial_state: AgentState = {
        'user_input': user_input,
        'destination': destination,
        'duration_days': duration_days,
        'total_budget': total_budget,
        'budget_remaining': total_budget,
        'parsed_constraints': None,
        'search_results': None,
        'itinerary_draft': None,
        'itinerary_history': [],
        'validation_feedback': None,
        'current_step': 'start',
        'reasoning_log': []
    }
    
    # Run the workflow
    final_state = app.invoke(initial_state)
    
    return final_state
