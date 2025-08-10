
"""
Базовые тесты для проверки работоспособности
"""
import pytest
import asyncio
from unittest.mock import Mock, AsyncMock

from src.recommendation.recommender import EducationRecommender, UserProfile
from src.ai.llm_client import LLMClient
from src.parser.data_processor import DataProcessor

def test_user_profile_creation():
    """Тест создания профиля пользователя"""
    profile = UserProfile(
        name="Тест Тестов",
        background="Программист Python",
        experience_years=3,
        technical_skills=["python", "ml"],
        interests=["машинное обучение"],
        career_goals=["data scientist"],
        preferred_style="technical"
    )

    assert profile.name == "Тест Тестов"
    assert profile.experience_years == 3
    assert "python" in profile.technical_skills

def test_recommender():
    """Тест рекомендательной системы"""
    recommender = EducationRecommender()

    # Тестовые данные программ
    programs = [
        {
            "id": "ai",
            "name": "Искусственный интеллект",
            "description": "Техническая программа по ML"
        },
        {
            "id": "ai_product",
            "name": "Управление ИИ-продуктами", 
            "description": "Продуктовая программа"
        }
    ]

    recommender.load_programs(programs)

    # Технический профиль
    tech_profile = UserProfile(
        name="Разработчик",
        background="Python developer",
        experience_years=2,
        technical_skills=["python", "ml"],
        preferred_style="technical"
    )

    recommendations = recommender.get_recommendations(tech_profile)

    assert len(recommendations) == 2
    # Техническая программа должна быть первой для технического профиля
    assert "интеллект" in recommendations[0].program_name.lower()

def test_data_processor():
    """Тест обработчика данных"""
    processor = DataProcessor()

    test_data = [{
        "name": "Искусственный интеллект",
        "description": "Программа по машинному обучению",
        "career_paths": ["Data Scientist", "ML Engineer"]
    }]

    processed = processor.process_programs(test_data)

    assert len(processed) == 1
    assert processed[0].name == "Искусственный интеллект"
    assert len(processed[0].keywords) > 0

if __name__ == "__main__":
    pytest.main([__file__])
