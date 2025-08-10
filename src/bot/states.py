
"""
Состояния для машины состояний бота
"""
from aiogram.fsm.state import State, StatesGroup

class RegistrationStates(StatesGroup):
    """Состояния для регистрации пользователя"""
    waiting_for_name = State()
    waiting_for_background = State()
    waiting_for_experience = State()
    waiting_for_skills = State()
    waiting_for_interests = State()
    waiting_for_goals = State()
    waiting_for_style = State()

class ConsultationStates(StatesGroup):
    """Состояния для консультации"""
    asking_question = State()
    waiting_for_clarification = State()

class RecommendationStates(StatesGroup):
    """Состояния для получения рекомендаций"""
    showing_recommendations = State()
    explaining_choice = State()
