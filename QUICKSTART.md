# Quick Start Guide

## Get Started in 3 Steps

### 1. Install Dependencies

Open terminal in the project folder and run:

```bash
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. Add Your API Keys

1. Copy `.env.example` to `.env`:
   ```bash
   copy .env.example .env
   ```

2. Edit `.env` with your actual keys:
   ```
   GOOGLE_API_KEY=your_gemini_key_here
   TAVILY_API_KEY=your_tavily_key_here
   ```

**Get Keys Here:**
- Gemini: https://makersuite.google.com/app/apikey
- Tavily: https://tavily.com

### 3. Run the App

```bash
.venv\Scripts\streamlit.exe run app.py
```

Then open http://localhost:8501 in your browser!

---

## Quick Test

Try this in the app:

**Settings (Sidebar):**
- Destination: Tokyo
- Duration: 5 days
- Budget: $2000
- Style: Adventure

**Request:**
"Plan an adventure trip with hiking, local food, and cultural sites"

**Expected Result:**
- Takes 20-30 seconds
- Shows reasoning log with steps
- Creates 5-day itinerary under $2000
- All activities match "adventure" style

---

## What Makes This Special

**Agentic Critic Pattern** = The AI validates its own work and fixes mistakes automatically!

Watch the **Reasoning Log** to see:
1. Analyzed request
2. Searched for options
3. Created itinerary
4. Budget exceeded! (if it happens)
5. Re-searching for cheaper options
6. Validated!

This is the "multi-step reasoning" that makes it truly agentic!

---

## ❓ Troubleshooting

**"API Keys Missing" error?**
→ Make sure `.env` file exists with both keys (no quotes needed)

**"No module named pip"?**
→ Use `.venv\Scripts\python.exe -m pip install ...` instead

**Generic results?**
→ Check Tavily API key is valid - it provides real-time data

**Want to test without API keys?**
→ You'll need both keys - they're essential for the agent to work

---

## Project Structure

```
plannergdg/
├── app.py              ← Main Streamlit UI (run this!)
├── requirements.txt    ← Dependencies
├── .env               ← Your API keys (create this!)
├── agent/
│   ├── state.py       ← AgentState definition
│   ├── nodes.py       ← 4 nodes (Analyzer, Researcher, Planner, Validator)
│   ├── tools.py       ← Tavily Search & Calculator
│   └── graph.py       ← LangGraph workflow
└── utils/
    └── formatting.py  ← Markdown helpers
```

---

## Next Steps

1. Install dependencies
2. Add API keys
3. Run the app
4. Generate your first itinerary!
5. Watch the reasoning log - that's where the magic happens!

**Enjoy your AI Travel Planning Agent!**
