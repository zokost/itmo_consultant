
"""
Система рекомендаций для выбора магистерской программы
"""
import json
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
import logging

@dataclass
class UserProfile:
    """Профиль абитуриента"""
    name: str = ""
    background: str = ""
    experience_years: int = 0
    technical_skills: List[str] = None
    interests: List[str] = None
    career_goals: List[str] = None
    preferred_style: str = ""  # "technical" или "business"

    def __post_init__(self):
        if self.technical_skills is None:
            self.technical_skills = []
        if self.interests is None:
            self.interests = []
        if self.career_goals is None:
            self.career_goals = []

@dataclass
class Recommendation:
    """Рекомендация программы"""
    program_id: str
    program_name: str
    match_score: float
    reasons: List[str]
    recommended_courses: List[str]

class EducationRecommender:
    """Рекомендательная система для выбора образовательных программ"""

    def __init__(self):
        self.programs = []
        self.course_recommendations = {
            "ai": [
                "Глубокое обучение",
                "Компьютерное зрение", 
                "Обработка естественного языка",
                "Машинное обучение в продакшене",
                "Нейронные сети"
            ],
            "ai_product": [
                "Управление продуктами",
                "Аналитика продуктов",
                "UX для ИИ-продуктов",
                "Бизнес-модели ИИ",
                "Стратегия продуктов"
            ]
        }

    def load_programs(self, programs_data: List[Dict[str, Any]]):
        """Загружает данные о программах"""
        self.programs = programs_data

    def analyze_user_profile(self, user_profile: UserProfile) -> Dict[str, float]:
        """Анализирует профиль пользователя и определяет его предпочтения"""
        scores = {
            "technical_orientation": 0.0,
            "business_orientation": 0.0,
            "experience_level": 0.0,
            "research_interest": 0.0
        }

        # Анализ технической ориентации
        technical_keywords = [
            "программирование", "python", "машинное обучение", "алгоритмы", 
            "data science", "разработка", "код", "модели"
        ]

        business_keywords = [
            "менеджмент", "продукт", "бизнес", "управление", "стратегия",
            "команда", "проект", "клиенты", "рынок"
        ]

        profile_text = f"{user_profile.background} {' '.join(user_profile.interests)} {' '.join(user_profile.career_goals)}".lower()

        technical_matches = sum(1 for keyword in technical_keywords if keyword in profile_text)
        business_matches = sum(1 for keyword in business_keywords if keyword in profile_text)

        scores["technical_orientation"] = min(technical_matches / len(technical_keywords), 1.0)
        scores["business_orientation"] = min(business_matches / len(business_keywords), 1.0)

        # Анализ уровня опыта
        scores["experience_level"] = min(user_profile.experience_years / 5.0, 1.0)

        # Анализ интереса к исследованиям
        research_keywords = ["исследования", "наука", "статьи", "публикации"]
        research_matches = sum(1 for keyword in research_keywords if keyword in profile_text)
        scores["research_interest"] = min(research_matches / len(research_keywords), 1.0)

        return scores

    def calculate_program_match(self, user_profile: UserProfile, program: Dict[str, Any]) -> Tuple[float, List[str]]:
        """Вычисляет совместимость пользователя с программой"""
        user_scores = self.analyze_user_profile(user_profile)
        reasons = []
        match_score = 0.0

        program_name = program.get('name', '').lower()
        program_description = program.get('description', '').lower()

        # Для программы "Искусственный интеллект"
        if "искусственный интеллект" in program_name and "продукт" not in program_name:
            # Техническая программа
            if user_scores["technical_orientation"] > 0.6:
                match_score += 0.4
                reasons.append("Высокий уровень технических навыков")

            if user_profile.preferred_style == "technical":
                match_score += 0.3
                reasons.append("Предпочтение технического подхода")

            if "python" in user_profile.technical_skills or "машинное обучение" in user_profile.interests:
                match_score += 0.2
                reasons.append("Опыт в ML/программировании")

            if user_scores["research_interest"] > 0.3:
                match_score += 0.1
                reasons.append("Интерес к исследованиям")

        # Для программы "Управление ИИ-продуктами"  
        elif "продукт" in program_name:
            # Продуктовая программа
            if user_scores["business_orientation"] > 0.6:
                match_score += 0.4
                reasons.append("Ориентация на бизнес и продукты")

            if user_profile.preferred_style == "business":
                match_score += 0.3
                reasons.append("Предпочтение бизнес-подхода")

            if user_scores["experience_level"] > 0.4:
                match_score += 0.2
                reasons.append("Достаточный опыт для менеджмента")

            if any("менеджмент" in goal.lower() for goal in user_profile.career_goals):
                match_score += 0.1
                reasons.append("Карьерные цели в менеджменте")

        return min(match_score, 1.0), reasons

    def get_recommendations(self, user_profile: UserProfile) -> List[Recommendation]:
        """Получает рекомендации для пользователя"""
        recommendations = []

        for program in self.programs:
            match_score, reasons = self.calculate_program_match(user_profile, program)

            # Определяем рекомендованные курсы
            program_name = program.get('name', '').lower()
            if "продукт" in program_name:
                recommended_courses = self.course_recommendations["ai_product"]
            else:
                recommended_courses = self.course_recommendations["ai"]

            recommendation = Recommendation(
                program_id=program.get('id', 'unknown'),
                program_name=program.get('name', 'Unknown'),
                match_score=match_score,
                reasons=reasons,
                recommended_courses=recommended_courses[:3]  # Топ 3 курса
            )

            recommendations.append(recommendation)

        # Сортируем по убыванию совпадения
        recommendations.sort(key=lambda x: x.match_score, reverse=True)

        return recommendations

    def create_recommendation_text(self, recommendations: List[Recommendation], user_profile: UserProfile) -> str:
        """Создает текстовое описание рекомендаций"""
        if not recommendations:
            return "К сожалению, не удалось найти подходящие рекомендации."

        text = f"Рекомендации для {user_profile.name or 'абитуриента'}:\n\n"

        for i, rec in enumerate(recommendations, 1):
            text += f"{i}. **{rec.program_name}**\n"
            text += f"   Соответствие: {rec.match_score:.0%}\n"

            if rec.reasons:
                text += f"   Причины: {', '.join(rec.reasons[:3])}\n"

            if rec.recommended_courses:
                text += f"   Рекомендуемые курсы: {', '.join(rec.recommended_courses)}\n"

            text += "\n"

        return text
