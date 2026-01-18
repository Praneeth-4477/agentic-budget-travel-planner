"""Check what Gemini models are available with your API key"""

import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("ERROR: No API key found!")
else:
    print(f"[OK] API Key found: {api_key[:20]}...")
    print()
    
    try:
        client = genai.Client(api_key=api_key)
        
        print("Listing available models...")
        print()
        
        models = client.models.list()
        
        print("Available models:")
        for model in models:
            print(f"  - {model.name}")
            
    except Exception as e:
        print(f"ERROR: {e}")
        print()
        print("This means your API key cannot access Gemini models.")
        print()
        print("Solutions:")
        print("1. Get a NEW API key from: https://aistudio.google.com/apikey")
        print("2. Make sure you're signed in with a Google account")
        print("3. Enable Gemini API")
        print("4. Or use OpenAI instead")
