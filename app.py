"""Streamlit UI for the AI Travel Planning Agent.

This is the main entry point for the application.
Run with: streamlit run app.py
"""

import streamlit as st
import os
from dotenv import load_dotenv
from agent.graph import run_travel_agent
from utils.formatting import format_budget_summary

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="AI Travel Planning Agent",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .stAlert {
        margin-top: 1rem;
    }
    </style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header">AI Travel Planning Agent</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Powered by LangGraph & Gemini 1.5 Pro</div>', unsafe_allow_html=True)

# Sidebar - User Profile & Controls
with st.sidebar:
    st.header("User Profile")
    
    # Check for API keys
    has_google_key = bool(os.getenv("GOOGLE_API_KEY"))
    has_tavily_key = bool(os.getenv("TAVILY_API_KEY"))
    
    if not has_google_key or not has_tavily_key:
        st.error("[WARNING] API Keys Missing!")
        st.write("Please create a `.env` file with:")
        st.code("""GOOGLE_API_KEY=your_key
TAVILY_API_KEY=your_key""")
        st.stop()
    else:
        st.success("[OK] API Keys Configured")
    
    st.divider()
    
    # Destination
    destination = st.text_input(
        "Destination",
        value="Tokyo",
        help="Where do you want to travel?"
    )
    
    # Duration
    duration_days = st.slider(
        "Duration (days)",
        min_value=1,
        max_value=14,
        value=5,
        help="How many days will you be traveling?"
    )
    
    # Budget
    total_budget = st.slider(
        "Total Budget (USD)",
        min_value=500,
        max_value=10000,
        value=2000,
        step=100,
        help="What's your total budget for this trip?"
    )
    
    st.divider()
    
    # Travel Style
    travel_style = st.selectbox(
        "Travel Style",
        options=["Adventure", "Relaxed", "Luxury", "Cultural"],
        index=0,
        help="What type of experience are you looking for?"
    )
    
    # Past Travel Interests
    past_interests = st.text_area(
        "Past Travel Interests",
        value="Hiking, local cuisine, photography",
        help="Tell us about your travel preferences",
        height=100
    )
    
    st.divider()
    
    # Budget per day calculation
    budget_per_day = total_budget / duration_days
    st.metric("Budget per Day", f"${budget_per_day:.2f}")

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Describe Your Dream Trip")
    
    user_request = st.text_area(
        "What kind of trip are you planning?",
        value=f"Plan a {travel_style.lower()} trip to {destination} with {past_interests.lower()}",
        height=100,
        help="Describe your ideal trip in natural language"
    )
    
    # Generate button
    generate_btn = st.button("Generate Itinerary", type="primary", use_container_width=True)

with col2:
    st.subheader("Quick Tips")
    st.info("""
    **For best results:**
    - Be specific about activities
    - Mention dietary preferences
    - Specify accommodation style
    - Note any special requirements
    """)

# Main execution
if generate_btn:
    if not user_request.strip():
        st.error("Please describe your trip!")
    else:
        # Show loading state
        with st.spinner("AI Agent is planning your trip..."):
            try:
                # Run the agent
                final_state = run_travel_agent(
                    user_input=user_request,
                    destination=destination,
                    duration_days=duration_days,
                    total_budget=total_budget
                )
                
                # Store in session state
                st.session_state['final_state'] = final_state
                st.session_state['generated'] = True
                
            except Exception as e:
                st.error(f"ERROR: {str(e)}")
                st.error("Please check your API keys and try again.")
                st.session_state['generated'] = False

# Display results if available
if st.session_state.get('generated', False):
    final_state = st.session_state.get('final_state')
    
    st.divider()
    st.header("Your Personalized Itinerary")
    
    # Two columns for layout
    result_col1, result_col2 = st.columns([2, 1])
    
    with result_col1:
        # Itinerary display
        st.subheader(f"{duration_days}-Day Trip to {destination}")
        
        itinerary = final_state.get('itinerary_draft', 'No itinerary generated')
        
        # Display the itinerary
        st.markdown(itinerary)
        
        # Download button
        st.download_button(
            label="Download Itinerary",
            data=itinerary,
            file_name=f"{destination.replace(' ', '_')}_itinerary.md",
            mime="text/markdown"
        )
    
    with result_col2:
        # Budget summary
        st.subheader("Budget Summary")
        
        budget_summary = format_budget_summary(
            total_budget=final_state.get('total_budget', 0),
            spent=final_state.get('total_budget', 0) - final_state.get('budget_remaining', 0),
            remaining=final_state.get('budget_remaining', 0)
        )
        
        st.markdown(budget_summary)
        
        # Travel style badge
        st.success(f"**Travel Style:** {travel_style}")
        
        # Parsed constraints
        constraints = final_state.get('parsed_constraints', {})
        if constraints:
            with st.expander("Detected Preferences"):
                st.json(constraints)
    
    # Reasoning Log Expander
    st.divider()
    with st.expander("Agent Reasoning Log", expanded=False):
        st.write("**See how the AI agent planned your trip step-by-step:**")
        st.write("")
        
        reasoning_log = final_state.get('reasoning_log', [])
        
        if reasoning_log:
            for i, log_entry in enumerate(reasoning_log, 1):
                st.write(f"**Step {i}:** {log_entry}")
        else:
            st.write("No reasoning log available.")
    
    # Show validation status
    validation_feedback = final_state.get('validation_feedback')
    if validation_feedback:
        st.warning(f"[WARNING] Note: {validation_feedback}")
    else:
        st.success("[OK] Itinerary validated and optimized!")

# Footer
st.divider()
st.caption("Built with LangGraph, Gemini 1.5 Pro, Tavily Search, and Streamlit | An Agentic AI Travel Assistant")

# Initialize session state
if 'generated' not in st.session_state:
    st.session_state['generated'] = False
