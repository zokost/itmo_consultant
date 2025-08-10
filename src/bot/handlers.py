"""
Обработчики команд и сообщений Telegram бота
"""
import asyncio
from typing import Dict, Any
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import CommandStart
from aiogram.exceptions import TelegramBadRequest

from .states import RegistrationStates, ConsultationStates, RecommendationStates
from .keyboards import (
    get_main_menu_keyboard, get_experience_keyboard, get_style_keyboard,
    get_skills_keyboard, get_confirmation_keyboard, get_programs_keyboard, get_back_keyboard
)
from ..recommendation.recommender import EducationRecommender, UserProfile
from ..ai.llm_client import LLMClient

import json
import numpy as np
from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.exceptions import TelegramBadRequest
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


router = Router()

# Глобальные объекты (в реальном приложении лучше использовать DI)
recommender = EducationRecommender()
llm_client = LLMClient()

# Хранилище пользователей (в реальном приложении - база данных)
user_profiles: Dict[int, UserProfile] = {}
# Загрузка заранее сохраненных текстов программ
with open("data/programs_data.json", encoding="utf-8") as f:
    programs = json.load(f)["programs"]

@router.message(CommandStart())
async def start_handler(message: Message):
    """Обработчик команды /start"""
    welcome_text = """
🎓 Добро пожаловать в консультанта по магистерским программам ИТМО!

Я помогу вам выбрать между двумя программами:
• 🤖 **Искусственный интеллект** - техническая программа
• 📱 **Управление ИИ-продуктами** - продуктовая программа

Что я умею:
✅ Анализировать ваш профиль и интересы
✅ Давать персональные рекомендации
✅ Отвечать на вопросы о программах
✅ Сравнивать программы

Выберите действие из меню ниже:
"""
    
    await message.answer(
        welcome_text,
        reply_markup=get_main_menu_keyboard()
    )


@router.message(F.text == "📝 Заполнить профиль")
async def profile_start(message: Message, state: FSMContext):
    """Начало заполнения профиля"""
    await message.answer(
        "Давайте создадим ваш профиль для персональных рекомендаций!\n\n"
        "Как вас зовут?",
        reply_markup=get_back_keyboard()
    )
    await state.set_state(RegistrationStates.waiting_for_name)


@router.message(RegistrationStates.waiting_for_name)
async def process_name(message: Message, state: FSMContext):
    """Обработка имени пользователя"""
    await state.update_data(name=message.text)
    
    await message.answer(
        f"Приятно познакомиться, {message.text}!\n\n"
        "Расскажите о вашем образовании и опыте работы:",
        reply_markup=get_back_keyboard()
    )
    await state.set_state(RegistrationStates.waiting_for_background)


@router.message(RegistrationStates.waiting_for_background)
async def process_background(message: Message, state: FSMContext):
    """Обработка образования и опыта"""
    await state.update_data(background=message.text)
    
    await message.answer(
        "Сколько лет у вас опыта работы в IT/смежных областях?",
        reply_markup=get_experience_keyboard()
    )
    await state.set_state(RegistrationStates.waiting_for_experience)


@router.callback_query(F.data.startswith("exp_"))
async def process_experience(callback: CallbackQuery, state: FSMContext):
    """Обработка опыта работы"""
    try:
        experience = int(callback.data.split("_")[1])
        await state.update_data(experience_years=experience)
        
        # Инициализируем пустой список навыков
        await state.update_data(technical_skills=[])
        
        await callback.message.edit_text(
            "Какие технические навыки у вас есть? Выберите все подходящие:",
            reply_markup=get_skills_keyboard()
        )
        await state.set_state(RegistrationStates.waiting_for_skills)
        await callback.answer()
    except Exception as e:
        print(f"Ошибка в process_experience: {e}")
        await callback.answer("Произошла ошибка. Попробуйте еще раз.")


@router.callback_query(F.data.startswith("skill_") | (F.data == "skills_done"))
async def process_skills(callback: CallbackQuery, state: FSMContext):
    """Обработка навыков"""
    try:
        data = await state.get_data()
        skills = data.get('technical_skills', [])
        
        if callback.data == "skills_done":
            # Проверяем, что пользователь в правильном состоянии
            current_state = await state.get_state()
            if current_state != RegistrationStates.waiting_for_skills:
                await callback.answer("Ошибка состояния. Начните заново.")
                return
            
            await state.update_data(technical_skills=skills)
            
            try:
                await callback.message.edit_text(
                    "Отлично! Теперь расскажите о ваших интересах в области ИИ:",
                    reply_markup=get_back_keyboard()
                )
            except TelegramBadRequest as e:
                if "message is not modified" not in str(e):
                    raise
            
            await state.set_state(RegistrationStates.waiting_for_interests)
            await callback.answer()
            return
        
        # Проверяем, что это действительно callback для навыка
        if callback.data.startswith("skill_"):
            # Извлекаем название навыка
            skill_parts = callback.data.split("_", 1)
            if len(skill_parts) > 1:
                skill_name = skill_parts[1]
                
                # Переключаем навык (добавляем или удаляем)
                if skill_name in skills:
                    skills.remove(skill_name)
                else:
                    skills.append(skill_name)
                
                await state.update_data(technical_skills=skills)
                
                # Обновляем текст с выбранными навыками
                if skills:
                    skills_text = f"Выбранные навыки: {', '.join(skills)}"
                else:
                    skills_text = "Навыки не выбраны"
                
                new_text = f"Какие технические навыки у вас есть?\n{skills_text}\n\nВыберите все подходящие:"
                
                # Проверяем, изменился ли текст, чтобы избежать ошибки "message is not modified"
                if callback.message.text != new_text:
                    try:
                        await callback.message.edit_text(
                            new_text,
                            reply_markup=get_skills_keyboard()
                        )
                    except TelegramBadRequest as e:
                        if "message is not modified" not in str(e):
                            raise
                
                await callback.answer()
            else:
                await callback.answer("Ошибка обработки навыка.")
        else:
            await callback.answer("Неизвестная команда.")
            
    except Exception as e:
        print(f"Ошибка в process_skills: {e}")
        await callback.answer("Произошла ошибка. Попробуйте еще раз.")



@router.message(RegistrationStates.waiting_for_interests)
async def process_interests(message: Message, state: FSMContext):
    """Обработка интересов"""
    try:
        interests = [interest.strip() for interest in message.text.split(',')]
        await state.update_data(interests=interests)
        
        await message.answer(
            "Какие у вас карьерные цели? Кем вы видите себя через 3-5 лет?",
            reply_markup=get_back_keyboard()
        )
        await state.set_state(RegistrationStates.waiting_for_goals)
    except Exception as e:
        print(f"Ошибка в process_interests: {e}")
        await message.answer("Произошла ошибка. Попробуйте еще раз.")


@router.message(RegistrationStates.waiting_for_goals)
async def process_goals(message: Message, state: FSMContext):
    """Обработка карьерных целей"""
    try:
        goals = [goal.strip() for goal in message.text.split(',')]
        await state.update_data(career_goals=goals)
        
        await message.answer(
            "Последний вопрос! Какой подход к обучению вам ближе?",
            reply_markup=get_style_keyboard()
        )
        await state.set_state(RegistrationStates.waiting_for_style)
    except Exception as e:
        print(f"Ошибка в process_goals: {e}")
        await message.answer("Произошла ошибка. Попробуйте еще раз.")


@router.callback_query(F.data.startswith("style_"))
async def process_style(callback: CallbackQuery, state: FSMContext):
    """Обработка стиля обучения - ФИНАЛЬНЫЙ ШАГ"""
    try:
        # Извлекаем стиль из callback_data
        style = callback.data.split("_")[1]
        await state.update_data(preferred_style=style)
        
        # Собираем все данные профиля
        data = await state.get_data()
        
        # Создаем профиль пользователя с безопасными значениями по умолчанию
        profile = UserProfile(
            name=data.get('name', 'Пользователь'),
            background=data.get('background', ''),
            experience_years=data.get('experience_years', 0),
            technical_skills=data.get('technical_skills', []),
            interests=data.get('interests', []),
            career_goals=data.get('career_goals', []),
            preferred_style=style
        )
        
        # Сохраняем профиль
        user_profiles[callback.from_user.id] = profile
        
        # Формируем сообщение о завершении
        skills_display = ', '.join(profile.technical_skills[:3]) if profile.technical_skills else 'Не указаны'
        style_display = {
            'technical': '🔬 Техническое', 
            'business': '💼 Бизнес', 
            'mixed': '🤝 Смешанное'
        }.get(style, style)
        
        completion_text = f"""✅ Профиль создан!

**{profile.name}**
Опыт: {profile.experience_years} лет
Навыки: {skills_display}
Стиль: {style_display}

Теперь вы можете получить персональные рекомендации!"""
        
        # Сначала редактируем сообщение БЕЗ клавиатуры
        try:
            await callback.message.edit_text(
                completion_text,
                parse_mode="Markdown"
            )
        except TelegramBadRequest as e:
            if "message is not modified" not in str(e):
                raise
        
        # Затем отправляем НОВОЕ сообщение с ReplyKeyboard
        await callback.message.answer(
            "Выберите действие:",
            reply_markup=get_main_menu_keyboard()
        )
        
        # Очищаем состояние
        await state.clear()
        await callback.answer("Профиль сохранен!")
        
    except Exception as e:
        print(f"Ошибка в process_style: {e}")
        await callback.answer("Произошла ошибка при создании профиля. Попробуйте еще раз.", show_alert=True)



@router.message(F.text == "🎯 Получить рекомендации")
async def get_recommendations(message: Message):
    """Получение рекомендаций"""
    user_id = message.from_user.id
    
    if user_id not in user_profiles:
        await message.answer(
            "Сначала заполните свой профиль для получения персональных рекомендаций!",
            reply_markup=get_main_menu_keyboard()
        )
        return
    
    profile = user_profiles[user_id]
    
    await message.answer("🔄 Анализирую ваш профиль и готовлю рекомендации...")
    
    # Загружаем данные о программах (в реальности - из базы данных)
    programs_data = [
        {
            "id": "ai_program",
            "name": "Искусственный интеллект",
            "description": "Техническая программа по машинному обучению и ИИ"
        },
        {
            "id": "ai_product_program", 
            "name": "Управление ИИ-продуктами",
            "description": "Продуктовая программа по менеджменту ИИ-продуктов"
        }
    ]
    
    recommender.load_programs(programs_data)
    recommendations = recommender.get_recommendations(profile)
    
    recommendation_text = recommender.create_recommendation_text(recommendations, profile)
    
    await message.answer(
        recommendation_text,
        reply_markup=get_programs_keyboard(),
        parse_mode="Markdown"
    )


# Собираем все справочные абзацы
reference_texts = []
for prog in programs:
    # добавляем описание программы
    reference_texts.append(prog["description"])
    # добавляем каждый пункт учебного плана
    for item in prog.get("curriculum_highlights", []):
        reference_texts.append(item)
    # добавляем карьерные пути
    for path in prog.get("career_paths", []):
        reference_texts.append(path)

# Инициализация модели эмбеддингов once
embedder = SentenceTransformer("all-MiniLM-L6-v2")
ref_embeddings = embedder.encode(reference_texts, convert_to_numpy=True)

@router.message(F.text == "❓ Задать вопрос")
async def ask_question(message: Message, state: FSMContext):
    await message.answer(
        "Задайте вопрос по программам ИТМО..."
    )
    await state.set_state(ConsultationStates.asking_question)

@router.message(ConsultationStates.asking_question)
async def process_question(message: Message, state: FSMContext):
    query = message.text
    await message.answer("🤔 Обрабатываю ваш вопрос…")

    # 1. Эмбеддинг вопроса
    q_emb = embedder.encode([query], convert_to_numpy=True)

    # 2. Косинусное сходство с reference_texts
    sims = cosine_similarity(q_emb, ref_embeddings)[0]
    top_idx = np.argsort(sims)[-3:][::-1]  # три лучших

    # 3. Собираем справку
    context = "\n".join(reference_texts[i] for i in top_idx)

    # 4. Формируем prompt
    system_prompt = llm_client.create_education_system_prompt()
    print(context)
    augmented_prompt = (
        f"Используй только эту справку по программам ИТМО:\n{context}\n\n"
        f"Вопрос: {query}\nОтветь кратко и по фактам."
    )

    # 5. Получаем ответ
    answer = await llm_client.generate_response(augmented_prompt, system_prompt)

    # 6. Отправляем
    try:
        await message.answer(answer or "Извините, не нашёл ответ по справке.")
    except TelegramBadRequest:
        await message.reply(answer or "Ошибка при отправке ответа.")

    await state.clear()



@router.message(ConsultationStates.asking_question)
async def process_question(message: Message, state: FSMContext):
    """Обработка вопроса пользователя"""
    question = message.text
    
    await message.answer("🤔 Обрабатываю ваш вопрос...")
    
    # Создаем системный промпт
    system_prompt = llm_client.create_education_system_prompt()
    
    # Добавляем контекст о программах
    context = """
Программа "Искусственный интеллект":
- Техническая программа
- Фокус на машинном обучении, алгоритмах, программировании
- Подходит для разработчиков, исследователей
- Карьерные пути: Data Scientist, ML Engineer, AI Researcher

Программа "Управление ИИ-продуктами":
- Продуктовая программа  
- Фокус на менеджменте, бизнесе, стратегии
- Подходит для менеджеров, аналитиков
- Карьерные пути: Product Manager, AI Product Owner, Tech Lead
"""
    
    full_prompt = f"Контекст: {context}\n\nВопрос пользователя: {question}"
    
    # Получаем ответ от LLM
    response = await llm_client.generate_response(full_prompt, system_prompt)
    
    await message.answer(
        response or "Извините, не смог обработать ваш вопрос. Попробуйте переформулировать.",
        reply_markup=get_main_menu_keyboard()
    )
    await state.clear()


@router.message(F.text == "📊 Сравнить программы")
async def compare_programs(message: Message):
    """Сравнение программ"""
    comparison_text = """
**🤖 Искусственный интеллект VS 📱 Управление ИИ-продуктами**

| Критерий | ИИ | ИИ-продукты |
|----------|----|---------| 
| **Фокус** | Техническая экспертиза | Бизнес и менеджмент |
| **Целевая аудитория** | Разработчики, исследователи | Менеджеры, аналитики |
| **Ключевые навыки** | Программирование, алгоритмы | Стратегия, управление |
| **Карьерные пути** | Data Scientist, ML Engineer | Product Manager, Tech Lead |
| **Проекты** | Исследования, модели | Продукты, стратегии |

**Выбирайте ИИ, если:**
✅ Любите программировать
✅ Интересуют алгоритмы и математика
✅ Хотите заниматься исследованиями

**Выбирайте ИИ-продукты, если:**
✅ Нравится работа с людьми
✅ Интересен бизнес и продукты  
✅ Хотите руководить проектами
"""
    
    await message.answer(
        comparison_text,
        reply_markup=get_programs_keyboard(),
        parse_mode="Markdown"
    )


@router.message(F.text == "ℹ️ Помощь")
async def help_handler(message: Message):
    """Справка по боту"""
    help_text = """
**🤖 Справка по боту-консультанту**

**Основные функции:**
• 📝 **Заполнить профиль** - создайте персональный профиль
• 🎯 **Получить рекомендации** - получите персональные советы
• ❓ **Задать вопрос** - спросите о программах
• 📊 **Сравнить программы** - сравните два направления

**О программах:**
🤖 **Искусственный интеллект** - для технических специалистов
📱 **Управление ИИ-продуктами** - для менеджеров и аналитиков

**Как получить лучшие рекомендации:**
1. Подробно заполните профиль
2. Укажите реальный опыт и навыки
3. Честно ответьте на все вопросы

❓ Есть вопросы? Просто напишите их в чате!
"""
    
    await message.answer(
        help_text,
        reply_markup=get_main_menu_keyboard(),
        parse_mode="Markdown"
    )


@router.callback_query(F.data == "back_to_menu")
async def back_to_menu(callback: CallbackQuery, state: FSMContext):
    """Возврат в главное меню"""
    await state.clear()
    try:
        await callback.message.edit_text(
            "Вы вернулись в главное меню. Выберите действие:",
            reply_markup=get_main_menu_keyboard()
        )
    except TelegramBadRequest as e:
        if "message is not modified" not in str(e):
            raise
    await callback.answer()
