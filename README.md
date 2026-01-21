# AI Travel Planning Agent

A sophisticated AI-powered travel assistant built with LangGraph, Google Gemini, and Streamlit.

## Features

### Core Capabilities
*   **Intelligent Planning**: Detailed daily itineraries personalized to your style.
*   **Multi-Step Reasoning**: Analysis → Research → Planning → Validation workflow.
*   **Self-Correction**: Automatically fixes budget overruns or missing preferences.

### Advanced Features (New!)
*   **Chat Interface**: Ask follow-up questions about your itinerary (Context-aware).
*   **Multi-Currency Support**: 15 major currencies (INR, USD, EUR, JPY, etc.) with real-time conversion.
    *   *Special Feature*: INR budget slider caps at ₹100,000 for local relevance.
*   **Destination Previews**: AI-generated photorealistic images of your destination using Google Imagen.
*   **Budget Analytics**: Interactive pie charts and daily spending breakdown (Plotly).
*   **Seasonal Insights**: Best time to visit recommendations powered by AI.

## Tech Stack
*   **Orchestration**: LangGraph
*   **LLM**: Google Gemini 2.5 Flash
*   **Image Gen**: Google Imagen 4.0 Fast
*   **Search**: Tavily API
*   **UI**: Streamlit

## Quick Start

1.  **Clone the repository**
2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
3.  **Configure `.env`**:
    ```
    GOOGLE_API_KEY=your_gemini_key
    TAVILY_API_KEY=your_tavily_key
    ```
4.  **Run the app**:
    ```bash
    streamlit run app.py
    ```

## Reasoning Graph
START → **Analyzer** (Understand Request) → **Researcher** (Find Real Data) → **Planner** (Build Itinerary) → **Validator** (Check Constraints) → END
