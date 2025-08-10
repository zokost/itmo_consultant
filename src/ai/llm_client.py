"""
Клиент для работы с бесплатными LLM API
"""
import asyncio
from typing import Optional, Dict, Any
import json
import logging
from abc import ABC, abstractmethod

try:
    import groq
except ImportError:
    groq = None

try:
    import google.generativeai as genai
except ImportError:
    genai = None

try:
    from anthropic import Anthropic
except ImportError:
    Anthropic = None

try:
    import aiohttp
except ImportError:
    aiohttp = None

class LLMProvider(ABC):
    """Абстрактный провайдер LLM"""
    
    @abstractmethod
    async def generate_response(self, prompt: str, system_prompt: str = "") -> Optional[str]:
        pass

class GroqProvider(LLMProvider):
    """Провайдер Groq (бесплатно)"""
    
    def __init__(self, api_key: str):
        if not groq:
            raise ImportError("Установите groq: pip install groq")
        self.client = groq.Groq(api_key=api_key)
    
    async def generate_response(self, prompt: str, system_prompt: str = "") -> Optional[str]:
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            completion = await asyncio.to_thread(
                self.client.chat.completions.create,
                model="google/gemini-2.5-pro",
                messages=messages
            )
            
            return completion.choices[0].message.content
        except Exception as e:
            print(f"Ошибка Groq API: {e}")
            return None

class GoogleProvider(LLMProvider):
    """Провайдер Google AI Studio (бесплатно)"""
    
    def __init__(self, api_key: str):
        if not genai:
            raise ImportError("Установите google-generativeai: pip install google-generativeai")
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-pro')
    
    async def generate_response(self, prompt: str, system_prompt: str = "") -> Optional[str]:
        try:
            full_prompt = f"{system_prompt}\n\n{prompt}" if system_prompt else prompt
            
            response = await asyncio.to_thread(
                self.model.generate_content,
                full_prompt
            )
            
            return response.text
        except Exception as e:
            print(f"Ошибка Google API: {e}")
            return None

class OpenRouterProvider(LLMProvider):
    """Провайдер OpenRouter (есть бесплатные модели)"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://openrouter.ai/api/v1/chat/completions"
    
    async def generate_response(self, prompt: str, system_prompt: str = "") -> Optional[str]:
        if not aiohttp:
            print("Ошибка OpenRouter: установите aiohttp - pip install aiohttp")
            return None
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "HTTP-Referer": "https://github.com/itmo-education-bot",
                "X-Title": "ITMO Education Bot",
                "Content-Type": "application/json"
            }
            
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            data = {
                "model": "google/gemini-2.5-pro",  # Бесплатная модель
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 2000
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(self.base_url, headers=headers, json=data) as response:
                    if response.status == 200:
                        result = await response.json()
                        return result["choices"][0]["message"]["content"]
                    else:
                        error_text = await response.text()
                        print(f"OpenRouter API error: {response.status} - {error_text}")
                        return None
        except Exception as e:
            print(f"Ошибка OpenRouter API: {e}")
            return None

class LLMClient:
    """Клиент для работы с различными LLM провайдерами"""
    
    def __init__(self):
        self.providers = []
        self.current_provider_index = 0
    
    def add_provider(self, provider: LLMProvider):
        """Добавляет провайдера"""
        self.providers.append(provider)
    
    def add_groq_provider(self, api_key: str):
        """Добавляет Groq провайдера"""
        if api_key and groq:
            try:
                provider = GroqProvider(api_key)
                self.add_provider(provider)
                print("Groq провайдер добавлен")
            except Exception as e:
                print(f"Не удалось добавить Groq провайдера: {e}")
    
    def add_google_provider(self, api_key: str):
        """Добавляет Google провайдера"""
        if api_key and genai:
            try:
                provider = GoogleProvider(api_key)
                self.add_provider(provider)
                print("Google провайдер добавлен")
            except Exception as e:
                print(f"Не удалось добавить Google провайдера: {e}")
    
    def add_openrouter_provider(self, api_key: str):
        """Добавляет OpenRouter провайдера"""
        if api_key:
            try:
                provider = OpenRouterProvider(api_key)
                self.add_provider(provider)
                print("OpenRouter провайдер добавлен")
            except Exception as e:
                print(f"Не удалось добавить OpenRouter провайдера: {e}")
    
    async def generate_response(self, prompt: str, system_prompt: str = "") -> Optional[str]:
        """Генерирует ответ, пробуя разных провайдеров"""
        if not self.providers:
            return "Извините, нет доступных LLM провайдеров. Проверьте настройки API ключей."
        
        for i in range(len(self.providers)):
            provider_index = (self.current_provider_index + i) % len(self.providers)
            provider = self.providers[provider_index]
            
            try:
                response = await provider.generate_response(prompt, system_prompt)
                if response:
                    self.current_provider_index = provider_index
                    return response
            except Exception as e:
                print(f"Ошибка с провайдером {provider_index}: {e}")
                continue
        
        return "Извините, все LLM сервисы временно недоступны. Попробуйте позже."
    
    def create_education_system_prompt(self) -> str:
        """Создает системный промпт для образовательного бота"""
        return """Ты - консультант по магистерским программам ИТМО в области ИИ. 
Ты помогаешь абитуриентам выбрать между двумя программами:
1. "Искусственный интеллект" - техническая программа
2. "Управление ИИ-продуктами" - продуктовая программа

Отвечай только на вопросы, связанные с этими программами ИТМО.
Если вопрос не относится к образованию или ИТМО - вежливо перенаправь на тему обучения.
Будь конкретным, полезным и дружелюбным.
Отвечай на русском языке."""
