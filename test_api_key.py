"""
Quick test to check if the current API key works
"""
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# Load environment
load_dotenv()

api_key = os.getenv('GEMINI_API_KEY')
print(f"🔑 API Key (first 20 chars): {api_key[:20]}...")
print(f"🔑 API Key (last 10 chars): ...{api_key[-10:]}")
print()

# Test with gemini-2.5-flash
print("Testing gemini-2.5-flash...")
try:
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=api_key,
        temperature=0.1
    )
    response = llm.invoke("Say only 'API key works'")
    print(f"✅ SUCCESS: {response.content}")
except Exception as e:
    error_str = str(e)
    if "429" in error_str or "quota" in error_str.lower():
        print(f"❌ QUOTA EXCEEDED: This API key has also reached its quota limit")
        print(f"   Error: {error_str[:200]}")
    else:
        print(f"❌ ERROR: {error_str[:200]}")
