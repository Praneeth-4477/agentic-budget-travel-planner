"""Simple terminal test for the AI Travel Planning Agent.

Run this to test the agent without the Streamlit UI.
"""

import os
from dotenv import load_dotenv
from agent.graph import run_travel_agent

# Load environment variables
load_dotenv()

def main():
    print("=" * 60)
    print("AI Travel Planning Agent - Terminal Test")
    print("=" * 60)
    print()
    
    # Check API keys
    if not os.getenv("GOOGLE_API_KEY"):
        print("ERROR: GOOGLE_API_KEY not found!")
        print("Please create a .env file with your API keys.")
        print("See .env.example for the format.")
        return
    
    if not os.getenv("TAVILY_API_KEY"):
        print("ERROR: TAVILY_API_KEY not found!")
        print("Please create a .env file with your API keys.")
        print("See .env.example for the format.")
        return
    
    print("[OK] API Keys found!")
    print()
    
    # Test parameters
    print("Test Configuration:")
    print("-" * 60)
    destination = "Tokyo"
    duration_days = 3
    total_budget = 1500.0
    user_input = "Plan an adventure trip with hiking, local food, and cultural sites"
    
    print(f"Destination: {destination}")
    print(f"Duration: {duration_days} days")
    print(f"Budget: ${total_budget}")
    print(f"Request: {user_input}")
    print("-" * 60)
    print()
    
    print("Running AI Travel Agent...")
    print("(This may take 20-40 seconds)")
    print()
    
    try:
        # Run the agent
        final_state = run_travel_agent(
            user_input=user_input,
            destination=destination,
            duration_days=duration_days,
            total_budget=total_budget
        )
        
        print("=" * 60)
        print("REASONING LOG:")
        print("=" * 60)
        for i, log in enumerate(final_state['reasoning_log'], 1):
            print(f"{i}. {log}")
        print()
        
        print("=" * 60)
        print("GENERATED ITINERARY:")
        print("=" * 60)
        print(final_state['itinerary_draft'])
        print()
        
        print("=" * 60)
        print("BUDGET SUMMARY:")
        print("=" * 60)
        total_cost = total_budget - final_state['budget_remaining']
        print(f"Total Budget: ${total_budget:.2f}")
        print(f"Total Cost: ${total_cost:.2f}")
        print(f"Remaining: ${final_state['budget_remaining']:.2f}")
        
        if final_state['budget_remaining'] >= 0:
            print("[OK] Within budget!")
        else:
            print("[WARNING] Over budget!")
        print()
        
        print("=" * 60)
        print("[OK] Test completed successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"ERROR: {str(e)}")
        print()
        print("Troubleshooting:")
        print("1. Check your API keys are correct")
        print("2. Ensure you have internet connection")
        print("3. Verify all dependencies are installed")

if __name__ == "__main__":
    main()
