
"""
Клавиатуры для Telegram бота
"""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

def get_main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Основное меню"""
    builder = ReplyKeyboardBuilder()
    builder.row(
        KeyboardButton(text="📝 Заполнить профиль"),
        KeyboardButton(text="🎯 Получить рекомендации")
    )
    builder.row(
        KeyboardButton(text="❓ Задать вопрос"),
        KeyboardButton(text="📊 Сравнить программы")
    )
    builder.row(
        KeyboardButton(text="ℹ️ Помощь")
    )

    return builder.as_markup(resize_keyboard=True, persistent=True)

def get_experience_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для выбора опыта"""
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="Без опыта", callback_data="exp_0"))
    builder.row(InlineKeyboardButton(text="1-2 года", callback_data="exp_1"))
    builder.row(InlineKeyboardButton(text="3-5 лет", callback_data="exp_3"))
    builder.row(InlineKeyboardButton(text="5+ лет", callback_data="exp_5"))

    return builder.as_markup()

def get_style_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для выбора стиля обучения"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="🔬 Техническое", callback_data="style_technical"),
        InlineKeyboardButton(text="💼 Бизнес", callback_data="style_business")
    )
    builder.row(InlineKeyboardButton(text="🤝 Смешанное", callback_data="style_mixed"))

    return builder.as_markup()

def get_skills_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для выбора навыков"""
    builder = InlineKeyboardBuilder()

    skills = [
        ("Python", "skill_python"),
        ("Machine Learning", "skill_ml"),
        ("Data Science", "skill_ds"),
        ("Менеджмент", "skill_management"),
        ("Аналитика", "skill_analytics"),
        ("Продукты", "skill_products")
    ]

    for skill_name, callback_data in skills:
        builder.row(InlineKeyboardButton(text=skill_name, callback_data=callback_data))

    builder.row(InlineKeyboardButton(text="✅ Готово", callback_data="skills_done"))

    return builder.as_markup()

def get_confirmation_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура подтверждения"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ Да", callback_data="confirm_yes"),
        InlineKeyboardButton(text="❌ Нет", callback_data="confirm_no")
    )

    return builder.as_markup()

def get_programs_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для выбора программы"""
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🤖 Искусственный интеллект", callback_data="program_ai"))
    builder.row(InlineKeyboardButton(text="📱 Управление ИИ-продуктами", callback_data="program_ai_product"))
    builder.row(InlineKeyboardButton(text="⚖️ Сравнить программы", callback_data="program_compare"))

    return builder.as_markup()

def get_back_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для возврата"""
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_menu"))

    return builder.as_markup()
