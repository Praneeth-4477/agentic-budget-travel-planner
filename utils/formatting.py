"""Formatting utilities for displaying itineraries and budget summaries."""

from typing import List, Dict, Any


def format_itinerary_table(itinerary_data: List[Dict[str, Any]]) -> str:
    """Format itinerary data into a Markdown table.
    
    Args:
        itinerary_data: List of itinerary items with day, time, activity, cost, reason
        
    Returns:
        Markdown-formatted table string
    """
    if not itinerary_data:
        return "No itinerary data available."
    
    # Create table header
    table = "| Day | Time | Activity | Cost | Why This Fits You |\n"
    table += "|-----|------|----------|------|-------------------|\n"
    
    # Add rows
    for item in itinerary_data:
        day = item.get('day', 'N/A')
        time = item.get('time', 'N/A')
        activity = item.get('activity', 'N/A')
        cost = item.get('cost', 0)
        reason = item.get('reason', 'N/A')
        
        # Format cost as currency
        cost_str = f"${cost:.2f}" if isinstance(cost, (int, float)) else str(cost)
        
        table += f"| {day} | {time} | {activity} | {cost_str} | {reason} |\n"
    
    return table


def format_budget_summary(total_budget: float, spent: float, remaining: float) -> str:
    """Format budget summary with visual indicators.
    
    Args:
        total_budget: Total allocated budget
        spent: Amount spent/planned
        remaining: Amount remaining
        
    Returns:
        Formatted budget summary string
    """
    percentage_used = (spent / total_budget * 100) if total_budget > 0 else 0
    
    # Choose emoji based on budget usage
    if percentage_used < 80:
        emoji = "[OK]"
        status = "Within Budget"
    elif percentage_used < 100:
        emoji = "[WARNING]"
        status = "Close to Budget"
    else:
        emoji = "[ERROR]"
        status = "Over Budget"
    
    summary = f"""
### Budget Summary {emoji}

**Status:** {status}

- **Total Budget:** ${total_budget:.2f}
- **Planned Spending:** ${spent:.2f} ({percentage_used:.1f}%)
- **Remaining:** ${remaining:.2f}
"""
    
    return summary


def format_day_header(day_number: int, date: str = None) -> str:
    """Format a day header for itinerary sections.
    
    Args:
        day_number: Day number (1, 2, 3, etc.)
        date: Optional date string
        
    Returns:
        Formatted header string
    """
    header = f"## Day {day_number}"
    if date:
        header += f" - {date}"
    return header


def create_activity_summary(
    activities: List[Dict[str, Any]], 
    category: str = "Activities"
) -> str:
    """Create a bulleted list summary of activities.
    
    Args:
        activities: List of activity dictionaries
        category: Category name for the header
        
    Returns:
        Markdown-formatted list
    """
    if not activities:
        return f"**{category}:** None planned\n"
    
    summary = f"**{category}:**\n"
    for activity in activities:
        name = activity.get('name', 'Unknown')
        cost = activity.get('cost', 0)
        summary += f"- {name} (${cost:.2f})\n"
    
    return summary
