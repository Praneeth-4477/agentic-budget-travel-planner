# AI Travel Planning Agent

A production-ready AI travel planning agent built with **LangGraph** and **Gemini 1.5 Pro** that creates personalized itineraries using agentic design patterns and real-time data.

## Features

- **Agentic Critic Pattern**: Self-validates itineraries and refines them automatically
- **Real-Time Data**: Uses Tavily Search for current hotel prices, activities, and restaurants
- **Multi-Step Reasoning**: Transparent workflow with visible agent thought process
- **Budget-Aware**: Automatically adjusts plans to stay within budget constraints
- **Travel Style Matching**: Customizes activities based on adventure, relaxed, luxury, or cultural preferences
- **Streamlit UI**: Beautiful, interactive interface with reasoning log

## Architecture

### Agentic Workflow (LangGraph)

```
START → Analyzer → Researcher → Planner → Validator
            ↑____________________________|
            (loops back if validation fails)
```

**Node Responsibilities:**
1. **Analyzer**: Extracts budget, style, duration from natural language
2. **Researcher**: Searches for hotels, activities, restaurants via Tavily
3. **Planner**: Synthesizes search results into day-by-day itinerary
4. **Validator**: Validates budget compliance and style matching (agentic critic)

### Tech Stack

- **LangGraph**: State management and workflow orchestration
- **Gemini 2.5 Flash**: Natural language understanding and generation
- **Tavily Search**: Real-time travel data (hotels, attractions, restaurants)
- **Streamlit**: Interactive web interface
- **Python 3.8+**: Core programming language

## Prerequisites

- Python 3.8 or higher
- Google API Key (for Gemini)
- Tavily API Key (for search)

## Setup Instructions

### 1. Clone or Download

```bash
cd plannergdg
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure API Keys

Create a `.env` file in the project root:

```bash
# Copy the example file
copy .env.example .env
```

Edit `.env` and add your API keys:

```
GOOGLE_API_KEY=your_gemini_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

**Get API Keys:**
- **Gemini**: https://makersuite.google.com/app/apikey
- **Tavily**: https://tavily.com

### 4. Run the Application

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## Usage

1. **Configure Your Trip** (Sidebar):
   - Set destination (e.g., "Tokyo", "Paris")
   - Choose duration (1-14 days)
   - Set total budget ($500-$10,000)
   - Select travel style (Adventure, Relaxed, Luxury, Cultural)
   - Add past travel interests

2. **Describe Your Trip**:
   - Enter a natural language description
   - Example: "Plan an adventure trip to Iceland with hiking and local food"

3. **Generate Itinerary**:
   - Click "Generate Itinerary"
   - Watch the reasoning log to see the agent's thought process
   - Review the day-by-day plan with costs

4. **Review & Download**:
   - Check budget summary
   - Expand reasoning log to see validation steps
   - Download itinerary as Markdown

## Project Structure

```
plannergdg/
├── .env.example          # API key template
├── .env                  # Your API keys (create this)
├── .gitignore           # Git ignore rules
├── requirements.txt      # Python dependencies
├── README.md            # This file
├── app.py               # Streamlit UI (main entry point)
├── agent/
│   ├── __init__.py
│   ├── state.py         # AgentState TypedDict
│   ├── nodes.py         # 4 workflow nodes
│   ├── tools.py         # Tavily & Calculator tools
│   └── graph.py         # LangGraph workflow
└── utils/
    ├── __init__.py
    └── formatting.py    # Markdown formatting helpers
```

## Key Design Patterns

### 1. Agentic Critic Pattern

The **Validator** node acts as a critical reviewer:
- Checks if itinerary fits budget
- Validates activities match travel style
- Provides specific feedback for improvements
- Triggers automatic re-planning if needed

### 2. Stateful Memory

Uses `AgentState` TypedDict to track:
- `itinerary_history`: Prevents suggesting same options repeatedly
- `validation_feedback`: Guides search refinement
- `reasoning_log`: Makes agent thinking transparent

### 3. Conditional Routing

```python
def should_continue(state):
    if state['validation_feedback']:
        return 'researcher'  # Try again with feedback
    return 'end'  # Success!
```

## Example Use Cases

### Budget Adventure Trip
- **Input**: $1,500 budget, 5 days, Adventure style
- **Agent Action**: Finds hostels, free hiking trails, budget restaurants
- **Validation**: Ensures total < $1,500

### Luxury Cultural Experience
- **Input**: $5,000 budget, 3 days, Luxury style
- **Agent Action**: Finds 5-star hotels, fine dining, private tours
- **Validation**: Ensures activities are premium and cultural

## Troubleshooting

### "TAVILY_API_KEY not found"
- Make sure `.env` file exists in project root
- Check that keys are correctly formatted (no quotes needed)
- Restart Streamlit after adding keys

### Agent Returns Generic Results
- Check Tavily API key is valid and has credits
- Try a more popular destination (e.g., "Paris" instead of small towns)
- The agent will use realistic estimates if Tavily data is limited

### Infinite Loop / Max Iterations
- Agent limits retries to 3 attempts
- If budget is too restrictive, it uses the best attempt
- Try increasing budget or reducing duration

## Development Notes

### Adding New Travel Styles
Edit `agent/nodes.py` → `analyze_request()`:
```python
# Add to style_keywords dict in research_options()
"romantic": "romantic sunset couples experiences"
```

### Customizing Validation Rules
Edit `agent/nodes.py` → `validate_itinerary()`:
```python
# Add new validation checks to the prompt
VALIDATION CHECKLIST:
5. Are there vegetarian options? (if user requested)
```

### Changing LLM Provider
Replace in `agent/nodes.py`:
```python
from langchain_openai import ChatOpenAI

def get_llm():
    return ChatOpenAI(model="gpt-4o", temperature=0.7)
```

## Contributing

This is a production-ready template. Feel free to:
- Add new travel data sources
- Implement user accounts with preferences
- Add map visualizations
- Create mobile app version

## License

MIT License - feel free to use for learning or production projects.

## Acknowledgments

- **LangGraph** for powerful agentic workflows
- **Google Gemini** for advanced LLM capabilities
- **Tavily** for real-time travel data
- **Streamlit** for rapid UI development

---

**Built with love using Agentic Design Patterns**

For questions or issues, please check the reasoning log first - it shows exactly what the agent was thinking!
