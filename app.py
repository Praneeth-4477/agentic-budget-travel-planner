"""Streamlit UI for the AI Travel Planning Agent.

This is the main entry point for the application.
Run with: streamlit run app.py
"""

import streamlit as st
import os
from dotenv import load_dotenv
from agent.graph import run_travel_agent
from utils.formatting import format_budget_summary
from utils.charts import (
    parse_itinerary_costs, 
    create_budget_pie_chart, 
    create_daily_spending_chart,
    create_budget_comparison_chart
)
from utils.seasonal_analysis import get_seasonal_recommendations, format_seasonal_info
from utils.image_gen import generate_destination_image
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
    
    st.divider()
    
    # Currency Selector
    currencies = {
        "USD": {"symbol": "$", "rate": 1.0, "name": "US Dollar"},
        "EUR": {"symbol": "€", "rate": 0.92, "name": "Euro"},
        "GBP": {"symbol": "£", "rate": 0.79, "name": "British Pound"},
        "JPY": {"symbol": "¥", "rate": 149.50, "name": "Japanese Yen"},
        "AUD": {"symbol": "A$", "rate": 1.52, "name": "Australian Dollar"},
        "CAD": {"symbol": "C$", "rate": 1.36, "name": "Canadian Dollar"},
        "CHF": {"symbol": "CHF", "rate": 0.88, "name": "Swiss Franc"},
        "CNY": {"symbol": "¥", "rate": 7.24, "name": "Chinese Yuan"},
        "INR": {"symbol": "₹", "rate": 83.12, "name": "Indian Rupee"},
        "AED": {"symbol": "د.إ", "rate": 3.67, "name": "UAE Dirham"},
        "SGD": {"symbol": "S$", "rate": 1.34, "name": "Singapore Dollar"},
        "KRW": {"symbol": "₩", "rate": 1320.50, "name": "South Korean Won"},
        "MXN": {"symbol": "Mex$", "rate": 17.12, "name": "Mexican Peso"},
        "BRL": {"symbol": "R$", "rate": 4.97, "name": "Brazilian Real"},
        "ZAR": {"symbol": "R", "rate": 18.73, "name": "South African Rand"}
    }
    
    selected_currency = st.selectbox(
        "Currency",
        options=list(currencies.keys()),
        format_func=lambda x: f"{x} - {currencies[x]['name']}",
        help="Select your preferred currency"
    )
    
    currency_info = currencies[selected_currency]
    currency_symbol = currency_info["symbol"]
    conversion_rate = currency_info["rate"]
    
    # Set max slider value (100k limit for INR, 50k USD equiv for others)
    if selected_currency == "INR":
        max_slider_value = 100000
    else:
        max_slider_value = int(50000 * conversion_rate)
    
    # Budget
    total_budget_usd = st.slider(
        f"Total Budget ({selected_currency})",
        min_value=0,
        max_value=max_slider_value,
        value=int(2000 * conversion_rate),
        step=int(100 * conversion_rate),
        help=f"What's your total budget for this trip in {currencies[selected_currency]['name']}?"
    )
    
    # Convert back to USD for processing
    total_budget = total_budget_usd / conversion_rate if total_budget_usd > 0 else 0
    
    # Show conversion info
    if selected_currency != "USD":
        st.caption(f"≈ ${total_budget:.2f} USD")
    
    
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
    
    # Best Time to Visit Section (Optional, with error handling)
    st.divider()
    st.subheader("Best Time to Visit")
    
    # Store in session state to avoid repeated API calls
    seasonal_cache_key = f"seasonal_{destination}"
    
    if st.button("Get Seasonal Recommendations", key="seasonal_btn"):
        try:
            with st.spinner(f"Analyzing best time for {destination}..."):
                seasonal_info = get_seasonal_recommendations(destination)
                st.session_state[seasonal_cache_key] = seasonal_info
        except Exception as e:
            st.warning(f"Could not load seasonal data: {str(e)}")
            st.session_state[seasonal_cache_key] = None
    
    # Display cached seasonal info if available
    if seasonal_cache_key in st.session_state and st.session_state[seasonal_cache_key]:
        seasonal_info = st.session_state[seasonal_cache_key]
        # Show best months as badges
        best_months = seasonal_info.get('best_months', [])
        if best_months and best_months != ['N/A']:
            st.success(f"**Recommended:** {', '.join(best_months[:3])}")
        
        # Expandable detailed info
        with st.expander("See Seasonal Details"):
            formatted_info = format_seasonal_info(seasonal_info)
            st.markdown(formatted_info)
    else:
        st.info("Click above to get seasonal recommendations")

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
    
    # Generate and display destination image
    st.subheader(f"{destination}")
    
    # Check if image already generated in session
    image_cache_key = f"dest_image_{destination}"
    if image_cache_key not in st.session_state:
        with st.spinner(f"Generating preview image of {destination}..."):
            try:
                image_bytes = generate_destination_image(destination, style="photorealistic")
                if image_bytes:
                    st.session_state[image_cache_key] = image_bytes
                else:
                    st.session_state[image_cache_key] = None
            except Exception as e:
                st.warning(f"Could not generate image: {str(e)}")
                st.session_state[image_cache_key] = None
    
    # Display image if available
    if st.session_state.get(image_cache_key):
        st.image(st.session_state[image_cache_key], caption=f"AI-generated preview of {destination}", use_container_width=True)
    
    st.markdown("---")
    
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
        
        total_budget_val = final_state.get('total_budget', 0)
        spent_val = total_budget_val - final_state.get('budget_remaining', 0)
        remaining_val = final_state.get('budget_remaining', 0)
        
        budget_summary = format_budget_summary(
            total_budget=total_budget_val,
            spent=spent_val,
            remaining=remaining_val
        )
        
        st.markdown(budget_summary)
        
        # Travel style badge
        st.success(f"**Travel Style:** {travel_style}")
        
        # Parsed constraints
        constraints = final_state.get('parsed_constraints', {})
        if constraints:
            with st.expander("Detected Preferences"):
                st.json(constraints)
    
    # Budget Visualization Charts - Full Width
    st.divider()
    st.header("Budget Breakdown")
    
    chart_col1, chart_col2 = st.columns(2)
    
    with chart_col1:
        # Pie chart for category breakdown
        try:
            categories = parse_itinerary_costs(itinerary, duration_days)
            if categories:
                pie_chart = create_budget_pie_chart(categories)
                if pie_chart:
                    st.plotly_chart(pie_chart, use_container_width=True)
            else:
                st.info("No categorical data available for visualization")
        except Exception as e:
            st.warning(f"Chart generation issue: {str(e)}")
    
    with chart_col2:
        # Bar chart for daily spending
        try:
            bar_chart = create_daily_spending_chart(itinerary, duration_days)
            if bar_chart:
                st.plotly_chart(bar_chart, use_container_width=True)
            else:
                st.info("No daily spending data available")
        except Exception as e:
            st.warning(f"Chart generation issue: {str(e)}")
    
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
    
    # Chat Interface for Follow-up Questions
    st.divider()
    st.header("Ask Questions About Your Itinerary")
    st.markdown("Have questions about your trip? Ask me anything!")
    
    # Initialize chat history in session state
    if 'chat_history' not in st.session_state:
        st.session_state['chat_history'] = []
    
    # Display chat history
    for message in st.session_state['chat_history']:
        role = message['role']
        content = message['content']
        
        if role == 'user':
            st.markdown(f"**You:** {content}")
        else:
            st.markdown(f"**AI Assistant:** {content}")
        st.markdown("---")
    
    # Chat input
    user_question = st.text_input(
        "Ask a question:",
        key="chat_input",
        placeholder="e.g., What should I pack? Are there vegetarian options? How do I get around?"
    )
    
    if st.button("Send", type="primary") and user_question:
        # Add user message to history
        st.session_state['chat_history'].append({
            'role': 'user',
            'content': user_question
        })
        
        # Generate response using LLM with itinerary context
        try:
            from google import genai
            client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
            
            # Build context-aware prompt
            chat_prompt = f"""You are a helpful travel assistant. The user has the following itinerary for {destination}:

{itinerary}

Budget: ${total_budget_val}
Duration: {duration_days} days
Travel Style: {travel_style}

User Question: {user_question}

Provide a helpful, specific answer based on the itinerary and travel details above. Be concise but informative."""
            
            response = client.models.generate_content(
                model='models/gemini-2.5-flash',
                contents=chat_prompt
            )
            
            ai_response = response.text
            
            # Add AI response to history
            st.session_state['chat_history'].append({
                'role': 'assistant',
                'content': ai_response
            })
            
            # Rerun to display new messages
            st.rerun()
            
        except Exception as e:
            st.error(f"Error generating response: {str(e)}")
    
    # Clear chat button
    if st.session_state['chat_history'] and st.button("Clear Chat"):
        st.session_state['chat_history'] = []
        st.rerun()


# Footer
st.divider()
st.caption("Built with LangGraph, Gemini 1.5 Pro, Tavily Search, and Streamlit | An Agentic AI Travel Assistant")

# Initialize session state
if 'generated' not in st.session_state:
    st.session_state['generated'] = False
