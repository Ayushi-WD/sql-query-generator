"""
Test AI Provider Directly - Will Show the Exact Error
"""
import asyncio
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Force load .env
from dotenv import load_dotenv
load_dotenv()

print("=" * 60)
print("🔍 DIRECT TEST: AI Provider")
print("=" * 60)

# Check environment
import os
api_key = os.getenv("GEMINI_API_KEY")
print(f"\n📋 Environment check:")
print(f"   GEMINI_API_KEY from os.getenv: {api_key[:20] if api_key else 'NOT FOUND'}...")
print(f"   Current directory: {os.getcwd()}")
print(f"   .env exists: {os.path.exists('.env')}")

# Import settings
from app.core.config import settings
print(f"\n📋 Settings check:")
print(f"   settings.GEMINI_API_KEY: {settings.GEMINI_API_KEY[:20] if settings.GEMINI_API_KEY else 'NOT FOUND'}...")
print(f"   settings.AI_MODEL: {settings.AI_MODEL}")

# Test the provider
from app.services.ai_providers import AIProviderFactory

async def test():
    print("\n🔧 Creating provider...")
    provider = AIProviderFactory.get_provider()
    print(f"✅ Provider type: {type(provider).__name__}")
    
    print("\n🔧 Generating query...")
    result = await provider.generate("Show all employees with salary greater than 50000")
    print(f"\n📊 Result: {result}")

asyncio.run(test())