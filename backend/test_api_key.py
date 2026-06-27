"""
Test Gemini API Key - Using Available Models
"""
import os
from dotenv import load_dotenv

# Load .env
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if api_key:
    print(f"✅ API Key found: {api_key[:15]}...{api_key[-5:]}")
    
    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        
        print("\n📋 Using available models:")
        
        # Use a model that IS available - gemini-2.0-flash
        model_name = 'models/gemini-2.0-flash'  # This exists!
        print(f"\n🔧 Using model: {model_name}")
        
        model = genai.GenerativeModel(model_name)
        
        # Test the connection
        response = model.generate_content("Say 'Hello, SQL Query Generator!' in one sentence.")
        
        print(f"\n✅ API Key is valid!")
        print(f"   Response: {response.text}")
        
    except Exception as e:
        print(f"❌ API Key test failed: {e}")
        
        # Try alternative models
        print("\n🔄 Trying alternative models...")
        alternatives = [
            'models/gemini-2.5-flash',
            'models/gemini-pro-latest',
        ]
        
        for alt in alternatives:
            try:
                print(f"   Trying: {alt}")
                model = genai.GenerativeModel(alt)
                response = model.generate_content("Say 'Hello!' in one word.")
                print(f"   ✅ {alt} works! Response: {response.text}")
                break
            except Exception as e2:
                print(f"   ❌ {alt} failed: {e2}")
else:
    print("❌ No API Key found in .env")