
"""
Основной файл Telegram бота-консультанта по образованию
"""
import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from ..utils.config import config
from ..utils.logging_config import setup_logging, get_logger
from .handlers import router
from ..ai.llm_client import LLMClient

logger = get_logger(__name__)

async def setup_llm_client(llm_client: LLMClient):
    """Настройка LLM клиента"""
    try:
        # Добавляем провайдеров в порядке приоритета
        if config.GROQ_API_KEY:
            llm_client.add_groq_provider(config.GROQ_API_KEY)

        if config.GOOGLE_API_KEY:
            llm_client.add_google_provider(config.GOOGLE_API_KEY)

        if config.OPENROUTER_API_KEY:
            llm_client.add_openrouter_provider(config.OPENROUTER_API_KEY)

        logger.info("LLM клиент настроен")
    except Exception as e:
        logger.error(f"Ошибка настройки LLM клиента: {e}")

async def main():
    """Главная функция запуска бота"""
    # Настройка логирования
    setup_logging(config.LOG_LEVEL)

    # Проверка конфигурации
    if not config.validate():
        logger.error("Невалидная конфигурация! Проверьте .env файл")
        return

    logger.info("Запуск Telegram бота...")

    # Создание бота и диспетчера
    bot = Bot(token=config.BOT_TOKEN)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    # Регистрация роутеров
    dp.include_router(router)

    # Настройка LLM клиента (импортируем из handlers)
    from .handlers import llm_client
    await setup_llm_client(llm_client)

    try:
        logger.info("Бот запущен и готов к работе!")

        # Запуск поллинга
        await dp.start_polling(bot)

    except Exception as e:
        logger.error(f"Ошибка при запуске бота: {e}")
    finally:
        await bot.session.close()
        logger.info("Бот остановлен")

if __name__ == "__main__":
    asyncio.run(main())
