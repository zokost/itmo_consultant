import os
import logging
from typing import Optional
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

class Config:
    """Конфигурация приложения"""

    # Telegram Bot
    BOT_TOKEN: str = os.getenv('BOT_TOKEN', '')

    # LLM API Keys
    GROQ_API_KEY: str = os.getenv('GROQ_API_KEY', '')
    GOOGLE_API_KEY: str = os.getenv('GOOGLE_API_KEY', '')
    HUGGINGFACE_API_TOKEN: str = os.getenv('HUGGINGFACE_API_TOKEN', '')
    OPENROUTER_API_KEY: str = os.getenv('OPENROUTER_API_KEY', '')

    # Database
    DATABASE_URL: str = os.getenv('DATABASE_URL', 'sqlite:///data/bot_database.db')

    # Logging
    LOG_LEVEL: str = os.getenv('LOG_LEVEL', 'INFO')

    # ITMO URLs
    ITMO_AI_URL = "https://abit.itmo.ru/program/master/ai"
    ITMO_AI_PRODUCT_URL = "https://abit.itmo.ru/program/master/ai_product"

    # Рекомендательная система
    MIN_SIMILARITY_SCORE = 0.3
    MAX_RECOMMENDATIONS = 5

    @classmethod
    def validate(cls) -> bool:
        """Проверяет валидность конфигурации"""
        errors = []

        if not cls.BOT_TOKEN:
            errors.append("BOT_TOKEN не установлен")

        llm_keys = [cls.GROQ_API_KEY, cls.GOOGLE_API_KEY, 
                   cls.HUGGINGFACE_API_TOKEN, cls.OPENROUTER_API_KEY]

        if not any(llm_keys):
            errors.append("Не установлен ни один LLM API ключ")

        if errors:
            for error in errors:
                logging.error(f"Configuration error: {error}")
            return False

        return True

config = Config()