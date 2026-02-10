"""
Quick script to check available Gemini models with your API key
"""
import os
from dotenv import load_dotenv

load_dotenv()

try:
    import google.generativeai as genai
    
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        print("❌ GEMINI_API_KEY not found in .env file")
        exit(1)
    
    genai.configure(api_key=api_key)
    
    print("🔍 Checking available Gemini models...\n")
    
    models = genai.list_models()
    
    print("Available models for generateContent (chat/text):\n")
    for model in models:
        if 'generateContent' in model.supported_generation_methods:
            print(f"✅ {model.name}")
            print(f"   Display Name: {model.display_name}")
            print(f"   Description: {model.description[:80]}...")
            print()
    
    print("\n💡 Recommended for this app: Use 'gemini-1.5-flash' or 'gemini-1.5-pro'")
    
except Exception as e:
    print(f"❌ Error: {e}")
    print("\n💡 Try: pip install google-generativeai")
