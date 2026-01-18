"""Quick diagnostic test for API keys"""

import os
from dotenv import load_dotenv

load_dotenv()

print("=== API KEY DIAGNOSTIC ===\n")

# Check if keys exist
google_key = os.getenv("GOOGLE_API_KEY")
tavily_key = os.getenv("TAVILY_API_KEY")

print(f"Google API Key: {'Found' if google_key else 'Missing'}")
if google_key:
    print(f"  Length: {len(google_key)} characters")
    print(f"  Starts with: {google_key[:10]}...")

print(f"\nTavily API Key: {'Found' if tavily_key else 'Missing'}")
if tavily_key:
    print(f"  Length: {len(tavily_key)} characters")
    print(f"  Starts with: {tavily_key[:10]}...")

print("\n=== TESTING GOOGLE GENAI ===")
try:
    from langchain_google_genai import ChatGoogleGenerativeAI
    
    # Try listing models or making a simple call
    llm = ChatGoogleGenerativeAI(
        model="gemini-pro",
        google_api_key=google_key
    )
    print("[OK] LangChain Google GenAI initialized successfully")
    
    # Try a simple call
    response = llm.invoke("Say hello in one word")
    print(f"[OK] Test call successful: {response.content}")
    
except Exception as e:
    print(f"ERROR: {str(e)}")

print("\n=== RECOMMENDATIONS ===")
print("1. Make sure your Google API key is from: https://makersuite.google.com/app/apikey")
print("2. Ensure the API key has Gemini API enabled")
print("3. Check if you need to enable billing (some models require it)")
print("4. Try using 'gemini-pro' model which is free tier")
