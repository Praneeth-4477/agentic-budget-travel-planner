"""Chart generation utilities for budget visualization.

This module provides functions to create interactive charts using Plotly
for visualizing budget breakdown and spending patterns.
"""

import plotly.graph_objects as go
import plotly.express as px
import re
from typing import Dict, List, Tuple


def parse_itinerary_costs(itinerary_text: str, duration_days: int) -> Dict[str, float]:
    """Parse itinerary and categorize costs.
    
    Args:
        itinerary_text: Full itinerary text
        duration_days: Number of days in the trip
        
    Returns:
        Dictionary with categories as keys and total costs as values
    """
    categories = {
        'Hotels': 0.0,
        'Food & Dining': 0.0,
        'Activities': 0.0,
        'Transport': 0.0,
        'Other': 0.0
    }
    
    lines = itinerary_text.split('\n')
    
    for line in lines:
        line_lower = line.lower()
        
        # Extract cost from line
        cost_match = re.search(r'\$(\d+(?:\.\d{2})?)', line)
        if not cost_match:
            continue
            
        cost = float(cost_match.group(1))
        
        # Categorize based on keywords
        if 'hotel' in line_lower or 'accommodation' in line_lower or 'evening' in line_lower:
            # Handle per-night rates
            if '/night' in line_lower or 'per night' in line_lower:
                categories['Hotels'] += cost * duration_days
            else:
                categories['Hotels'] += cost
                
        elif 'restaurant' in line_lower or 'lunch' in line_lower or 'dinner' in line_lower or 'breakfast' in line_lower or 'cafe' in line_lower or 'food' in line_lower:
            categories['Food & Dining'] += cost
            
        elif 'transport' in line_lower or 'taxi' in line_lower or 'train' in line_lower or 'bus' in line_lower or 'metro' in line_lower or 'uber' in line_lower:
            categories['Transport'] += cost
            
        elif 'museum' in line_lower or 'tour' in line_lower or 'activity' in line_lower or 'visit' in line_lower or 'ticket' in line_lower or 'park' in line_lower or 'attraction' in line_lower:
            categories['Activities'] += cost
            
        else:
            # If unsure, put in Other
            categories['Other'] += cost
    
    # Remove categories with 0 cost
    categories = {k: v for k, v in categories.items() if v > 0}
    
    return categories


def create_budget_pie_chart(categories: Dict[str, float]) -> go.Figure:
    """Create a pie chart showing budget distribution by category.
    
    Args:
        categories: Dictionary of category names and costs
        
    Returns:
        Plotly Figure object
    """
    if not categories:
        return None
    
    fig = go.Figure(data=[go.Pie(
        labels=list(categories.keys()),
        values=list(categories.values()),
        hole=0.3,  # Donut chart
        marker=dict(
            colors=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd'],
            line=dict(color='white', width=2)
        ),
        textinfo='label+percent',
        textfont=dict(size=12),
        hovertemplate='<b>%{label}</b><br>$%{value:.2f}<br>%{percent}<extra></extra>'
    )])
    
    fig.update_layout(
        title={
            'text': 'Budget Distribution by Category',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 16, 'color': '#333'}
        },
        showlegend=True,
        height=400,
        margin=dict(t=50, b=20, l=20, r=20)
    )
    
    return fig


def create_daily_spending_chart(itinerary_text: str, duration_days: int) -> go.Figure:
    """Create a bar chart showing spending per day.
    
    Args:
        itinerary_text: Full itinerary text
        duration_days: Number of days
        
    Returns:
        Plotly Figure object
    """
    # Parse spending by day
    daily_costs = {}
    
    lines = itinerary_text.split('\n')
    current_day = None
    
    for line in lines:
        # Detect day headers (e.g., "Day 1:", "## Day 2", etc.)
        day_match = re.search(r'(?:^|\s)Day\s+(\d+)', line, re.IGNORECASE)
        if day_match:
            current_day = int(day_match.group(1))
            if current_day not in daily_costs:
                daily_costs[current_day] = 0.0
            continue
        
        # Extract costs for the current day
        if current_day is not None:
            cost_match = re.search(r'\$(\d+(?:\.\d{2})?)', line)
            if cost_match:
                cost = float(cost_match.group(1))
                # Skip if it's a hotel per-night rate (we'll add that separately)
                if '/night' not in line.lower():
                    daily_costs[current_day] += cost
    
    # Ensure all days are present
    for day in range(1, duration_days + 1):
        if day not in daily_costs:
            daily_costs[day] = 0.0
    
    # Sort by day
    sorted_days = sorted(daily_costs.items())
    days = [f"Day {d}" for d, _ in sorted_days]
    costs = [c for _, c in sorted_days]
    
    if not costs or sum(costs) == 0:
        return None
    
    fig = go.Figure(data=[go.Bar(
        x=days,
        y=costs,
        marker=dict(
            color=costs,
            colorscale='Blues',
            showscale=False,
            line=dict(color='white', width=1)
        ),
        text=[f'${c:.2f}' for c in costs],
        textposition='outside',
        hovertemplate='<b>%{x}</b><br>Spending: $%{y:.2f}<extra></extra>'
    )])
    
    fig.update_layout(
        title={
            'text': 'Daily Spending Breakdown',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 16, 'color': '#333'}
        },
        xaxis_title='Day',
        yaxis_title='Cost (USD)',
        showlegend=False,
        height=400,
        margin=dict(t=50, b=50, l=50, r=20),
        yaxis=dict(gridcolor='#e0e0e0')
    )
    
    return fig


def create_budget_comparison_chart(total_budget: float, spent: float) -> go.Figure:
    """Create a progress bar showing budget vs spending.
    
    Args:
        total_budget: Total allocated budget
        spent: Amount spent/planned
        
    Returns:
        Plotly Figure object
    """
    remaining = total_budget - spent
    percentage = (spent / total_budget * 100) if total_budget > 0 else 0
    
    # Determine color based on percentage
    if percentage <= 80:
        color = '#2ca02c'  # Green
    elif percentage <= 100:
        color = '#ff7f0e'  # Orange
    else:
        color = '#d62728'  # Red
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=spent,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Budget Usage", 'font': {'size': 16}},
        delta={'reference': total_budget, 'increasing': {'color': "red"}},
        gauge={
            'axis': {'range': [None, total_budget * 1.2], 'tickformat': '$,.0f'},
            'bar': {'color': color},
            'steps': [
                {'range': [0, total_budget * 0.8], 'color': "#e8f5e9"},
                {'range': [total_budget * 0.8, total_budget], 'color': "#fff3e0"},
                {'range': [total_budget, total_budget * 1.2], 'color': "#ffebee"}
            ],
            'threshold': {
                'line': {'color': "black", 'width': 4},
                'thickness': 0.75,
                'value': total_budget
            }
        }
    ))
    
    fig.update_layout(
        height=300,
        margin=dict(t=50, b=20, l=20, r=20)
    )
    
    return fig
