import logging
from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message
import asyncio

# 🔹 Твой токен
TOKEN = "8492691594:AAFSmXXPnv3lL_SEwyJJs9rumwQtisM7r_U"


# === НАСТРОЙКА ЛОГИРОВАНИЯ ===

# Основной лог — INFO
info_logger = logging.getLogger("bot_info")
info_logger.setLevel(logging.INFO)
info_handler = logging.FileHandler("bot.log", encoding="utf-8")
info_formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
info_handler.setFormatter(info_formatter)
info_logger.addHandler(info_handler)

# Лог ошибок — ERROR
error_logger = logging.getLogger("bot_errors")
error_logger.setLevel(logging.ERROR)
error_handler = logging.FileHandler("errors.log", encoding="utf-8")
error_formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
error_handler.setFormatter(error_formatter)
error_logger.addHandler(error_handler)


# === СОЗДАНИЕ БОТА ===
bot = Bot(token=TOKEN)
dp = Dispatcher()


# --- Команда /start ---
@dp.message(Command("start"))
async def start_command(message: Message):
    info_logger.info(f"Пользователь {message.from_user.id} вызвал /start")
    await message.answer(
        "👋 Привет! Я бот-помощник.\n\n"
        "Команды:\n"
        "🔹 /divide <a> <b> — деление чисел\n"
        "🔹 /calc <выражение> — вычисление выражения\n"
    )


# --- Команда /divide ---
@dp.message(Command("divide"))
async def divide_numbers(message: Message):
    info_logger.info(f"Пользователь {message.from_user.id} ввёл: {message.text}")

    try:
        parts = message.text.split()
        if len(parts) != 3:
            await message.answer("⚠️ Формат команды: /divide <число1> <число2>")
            return

        a = float(parts[1])
        b = float(parts[2])

        if b == 0:
            await message.answer("❌ Деление на ноль невозможно")
            return

        result = a / b
        await message.answer(f"✅ Результат: {result}")

    except ValueError:
        await message.answer("⚠️ Формат команды: /divide <число1> <число2>")
    except Exception as e:
        error_logger.error(f"Ошибка при выполнении /divide: {e}")
        await message.answer("⚠️ Что-то пошло не так, попробуй позже")


# --- Команда /calc ---
@dp.message(Command("calc"))
async def calc_expression(message: Message):
    info_logger.info(f"Пользователь {message.from_user.id} ввёл: {message.text}")

    try:
        expression = message.text.replace("/calc", "").strip()
        if not expression:
            await message.answer("⚠️ Введите выражение после команды /calc")
            return

        # Защита от небезопасных символов
        if not all(ch in "0123456789+-*/(). " for ch in expression):
            await message.answer("Неверное выражение!")
            return

        result = eval(expression)
        await message.answer(f"🧮 Результат: {result}")

    except Exception as e:
        error_logger.error(f"Ошибка при выполнении /calc: {e}")
        await message.answer("Неверное выражение!")


# --- Глобальный обработчик ошибок ---
@dp.errors()
async def global_error_handler(update, exception):
    error_logger.error(f"Глобальная ошибка: {exception}")
    try:
        if update.message:
            await update.message.answer("⚠️ Что-то пошло не так, попробуй позже")
    except Exception as e:
        error_logger.error(f"Ошибка при отправке сообщения пользователю: {e}")
    return True


# --- Запуск бота ---
async def main():
    info_logger.info("Бот запущен ✅")
    try:
        await dp.start_polling(bot)
    finally:
        info_logger.info("Бот остановлен 🛑")


if __name__ == "__main__":
    asyncio.run(main())
