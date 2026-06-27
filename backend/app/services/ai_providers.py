"""
AI Provider integration for Gemini and OpenAI - Complete Working Version
"""
import json
import sys
from typing import Optional, Dict, Any
from abc import ABC, abstractmethod

from app.core.config import settings
from app.utils.logging import logger


class AIProvider(ABC):
    """Abstract base class for AI providers."""
    
    @abstractmethod
    async def generate(self, prompt: str, temperature: float = 0.3) -> str:
        """Generate response from AI."""
        pass
    
    @abstractmethod
    async def generate_with_context(self, system_prompt: str, user_prompt: str, temperature: float = 0.3) -> str:
        """Generate with system context."""
        pass


class GeminiProvider(AIProvider):
    """Google Gemini AI provider - Complete working version."""
    
    def __init__(self):
        print("\n" + "=" * 60)
        print("🔍 DEBUG: GeminiProvider Initialization")
        print("=" * 60)
        
        try:
            # Step 1: Check API key
            print(f"🔍 Step 1: Checking API Key...")
            print(f"   GEMINI_API_KEY from settings: {settings.GEMINI_API_KEY[:20] if settings.GEMINI_API_KEY else 'NOT SET'}...")
            
            if not settings.GEMINI_API_KEY:
                raise ValueError("GEMINI_API_KEY not set in .env")
            
            # Step 2: Import the package
            print("🔍 Step 2: Importing google.generativeai...")
            import google.generativeai as genai
            print("✅ Import successful!")
            
            # Step 3: Configure
            print("🔍 Step 3: Configuring genai with API key...")
            genai.configure(api_key=settings.GEMINI_API_KEY)
            print("✅ Configured successfully!")
            
            # Step 4: Get model name
            print("🔍 Step 4: Getting model name...")
            model_name = getattr(settings, 'AI_MODEL', 'gemini-2.5-flash')
            print(f"   AI_MODEL from settings: {model_name}")
            
            # Ensure it has models/ prefix
            if not model_name.startswith('models/'):
                model_name = f'models/{model_name}'
            print(f"   Full model name: {model_name}")
            
            # Step 5: Create the model
            print("🔍 Step 5: Creating GenerativeModel...")
            self.model = genai.GenerativeModel(model_name)
            print("✅ Model created successfully!")
            
            # Step 6: Verify the model works
            print("🔍 Step 6: Testing model with a simple prompt...")
            test_response = self.model.generate_content("Say 'OK' in one word.")
            print(f"✅ Test successful! Response: {test_response.text}")
            
            logger.info(f"✅ Gemini AI initialized with model: {model_name}")
            print("=" * 60 + "\n")
            
        except ImportError as e:
            print(f"❌ ERROR: Failed to import google.generativeai: {e}")
            print("   Run: pip install google-generativeai")
            raise
        
        except Exception as e:
            print(f"❌ ERROR: Gemini initialization failed: {e}")
            import traceback
            traceback.print_exc()
            print("=" * 60 + "\n")
            logger.error(f"❌ Failed to initialize Gemini: {e}")
            raise
    
    async def generate(self, prompt: str, temperature: float = 0.3) -> str:
        """Generate using Gemini."""
        try:
            import google.generativeai as genai
            
            response = self.model.generate_content(
                prompt,
                generation_config={
                    "temperature": temperature,
                    "max_output_tokens": settings.MAX_TOKENS,
                    "top_p": 0.9,
                    "top_k": 40,
                }
            )
            
            # Handle different response formats
            if hasattr(response, 'text'):
                return response.text
            elif hasattr(response, 'candidates') and response.candidates:
                return response.candidates[0].content.parts[0].text
            else:
                return str(response)
                
        except Exception as e:
            logger.error(f"Gemini generation error: {e}")
            return ""
    
    async def generate_with_context(self, system_prompt: str, user_prompt: str, temperature: float = 0.3) -> str:
        """Generate with system context using Gemini."""
        try:
            full_prompt = f"{system_prompt}\n\nUser Request: {user_prompt}"
            return await self.generate(full_prompt, temperature)
        except Exception as e:
            logger.error(f"Gemini context generation error: {e}")
            return ""


class OpenAIProvider(AIProvider):
    """OpenAI provider."""
    
    def __init__(self):
        print("\n" + "=" * 60)
        print("🔍 DEBUG: OpenAIProvider Initialization")
        print("=" * 60)
        
        try:
            import openai
            
            if not settings.OPENAI_API_KEY:
                raise ValueError("OPENAI_API_KEY not set in .env")
            
            self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
            self.model = settings.AI_MODEL
            
            logger.info(f"✅ OpenAI initialized with model: {self.model}")
            print(f"✅ OpenAI initialized with model: {self.model}")
            print("=" * 60 + "\n")
        except Exception as e:
            print(f"❌ ERROR: OpenAI initialization failed: {e}")
            logger.error(f"❌ Failed to initialize OpenAI: {e}")
            raise
    
    async def generate(self, prompt: str, temperature: float = 0.3) -> str:
        """Generate using OpenAI."""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature,
                max_tokens=settings.MAX_TOKENS,
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI generation error: {e}")
            return ""
    
    async def generate_with_context(self, system_prompt: str, user_prompt: str, temperature: float = 0.3) -> str:
        """Generate with system context using OpenAI."""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=temperature,
                max_tokens=settings.MAX_TOKENS,
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI context generation error: {e}")
            return ""


class MockAIProvider(AIProvider):
    """Mock AI provider for testing without API keys."""
    
    async def generate(self, prompt: str, temperature: float = 0.3) -> str:
        """Generate mock responses based on prompt."""
        prompt_lower = prompt.lower()
        
        # Salary queries
        if "salary" in prompt_lower and "greater" in prompt_lower:
            return "SELECT * FROM employees WHERE salary > 50000;"
        elif "salary" in prompt_lower and "increase" in prompt_lower:
            return "UPDATE employees SET salary = salary * 1.10 WHERE department = 'IT';"
        
        # Student queries
        elif "student" in prompt_lower and "cgpa" in prompt_lower:
            if "top" in prompt_lower or "highest" in prompt_lower:
                return "SELECT * FROM students ORDER BY cgpa DESC LIMIT 5;"
            else:
                return "SELECT * FROM students WHERE cgpa > 3.5;"
        
        # Department queries
        elif "department" in prompt_lower or "dept" in prompt_lower:
            return "SELECT * FROM departments;"
        
        # Employee queries
        elif "employee" in prompt_lower or "staff" in prompt_lower:
            if "top" in prompt_lower or "highest" in prompt_lower:
                return "SELECT * FROM employees ORDER BY salary DESC LIMIT 10;"
            else:
                return "SELECT * FROM employees LIMIT 10;"
        
        # Default
        return "SELECT * FROM employees LIMIT 10;"
    
    async def generate_with_context(self, system_prompt: str, user_prompt: str, temperature: float = 0.3) -> str:
        """Generate mock with context."""
        return await self.generate(user_prompt, temperature)


class AIProviderFactory:
    """Factory to create AI providers."""
    
    @staticmethod
    def get_provider() -> AIProvider:
        """Get the appropriate AI provider."""
        print("\n" + "=" * 60)
        print("🔍 DEBUG: AIProviderFactory.get_provider()")
        print("=" * 60)
        
        # Check if API keys are configured
        print(f"🔍 GEMINI_API_KEY exists: {'Yes' if settings.GEMINI_API_KEY else 'No'}")
        if settings.GEMINI_API_KEY:
            print(f"   Value: {settings.GEMINI_API_KEY[:20]}...")
        
        print(f"🔍 OPENAI_API_KEY exists: {'Yes' if settings.OPENAI_API_KEY else 'No'}")
        
        # Try Gemini first (if configured)
        if settings.GEMINI_API_KEY:
            print("🔍 Attempting to initialize Gemini...")
            try:
                provider = GeminiProvider()
                print("✅ Gemini provider created successfully!")
                print("=" * 60 + "\n")
                return provider
            except Exception as e:
                print(f"⚠️ Gemini init failed: {e}")
                logger.warning(f"⚠️ Gemini init failed: {e}. Trying OpenAI...")
        
        # Try OpenAI (if configured)
        if settings.OPENAI_API_KEY:
            print("🔍 Attempting to initialize OpenAI...")
            try:
                provider = OpenAIProvider()
                print("✅ OpenAI provider created successfully!")
                print("=" * 60 + "\n")
                return provider
            except Exception as e:
                print(f"⚠️ OpenAI init failed: {e}")
                logger.warning(f"⚠️ OpenAI init failed: {e}. Using Mock provider...")
        
        # Fallback to mock
        print("⚠️ Using Mock AI provider as fallback.")
        print("=" * 60 + "\n")
        logger.warning("⚠️ Using Mock AI provider as fallback.")
        return MockAIProvider()