python
import os
import logging
import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder

# Включаем логирование для отслеживания ошибок и работы бота
logging.basicConfig(level=logging.INFO)

# Получаем токен из переменных окружения, которые предоставляет Render
API_TOKEN = os.getenv("TOKEN")

if not API_TOKEN:
    raise ValueError("Переменная окружения TOKEN не найдена. Пожалуйста, добавьте её в настройках Render.")

# Инициализируем бота и диспетчер
bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# ID стикера с китом из вашего лога
WHALE_STICKER_ID = "CAACAgEAAxkBAAFKV1RqEF_JacpzbFDVm0tHXYhFeNMFegACGwMAArAHGESRLvZwzZJ9sjsE"
OFFICIAL_CHANNEL_URL = "https://t.me/samosoboy_official"
MINI_APP_URL = "https://t.me/samosoboy_bot/app"  # Замените на реальную ссылку вашего Mini App в Telegram

# --- МЕНЮ И КНОПКИ ---

def get_start_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="🎣 Начать отлавливать", callback_data="step_1")
    return builder.as_markup()

def get_step_1_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="1-3 кораблика", callback_data="step_2")
    builder.button(text="3-5 корабликов", callback_data="step_2")
    builder.button(text="5-7 корабликов", callback_data="step_2")
    builder.button(text="Я не хочу", callback_data="step_2")
    # Располагаем по одной кнопке в ряд (в столбик)
    builder.adjust(1)
    return builder.as_markup()

def get_step_2_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="9-13 лет", callback_data="step_3")
    builder.button(text="13-15 лет", callback_data="step_3")
    builder.button(text="16-18 лет", callback_data="step_3")
    builder.button(text="18 и старше", callback_data="step_3")
    builder.button(text="Не имеет значения", callback_data="step_3")
    builder.adjust(1)
    return builder.as_markup()

def get_step_3_keyboard():
    builder = InlineKeyboardBuilder()
    # Кнопка со ссылкой на официальный канал
    builder.button(text="📢 Подписаться", url=OFFICIAL_CHANNEL_URL)
    # Кнопка завершения настройки
    builder.button(text="🏁 Завершить", callback_data="finish")
    builder.adjust(1)
    return builder.as_markup()

def get_final_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="⛵️ Отправить кораблик", callback_data="send_boat")
    builder.button(text="📱 Открыть приложение", web_app=types.WebAppInfo(url=MINI_APP_URL))
    builder.adjust(1)
    return builder.as_markup()


# --- ОБРАБОТЧИКИ СОБЫТИЙ ---

# Обработка команды /start
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    # Теплое, но лаконичное приветствие
    welcome_text = (
        f"Привет, {message.from_user.first_name}! 👋\n\n"
        "Рады видеть тебя на борту. **СамоСобой** — это уютный океан, "
        "куда люди запускают свои мысли на бумажных корабликах.\n\n"
        "Давай быстро настроим твой радар."
    )
    await message.answer(
        welcome_text, 
        reply_markup=get_start_keyboard(),
        parse_mode="Markdown"
    )

# Переход к Шагу 1
@dp.callback_query(F.data == "step_1")
async def process_step_1(callback: types.CallbackQuery):
    step_1_text = (
        "*Шаг 1*\n\n"
        "Сколько корабликов в час вы хотели бы получать от других пользователей, находясь оффлайн?"
    )
    await callback.message.edit_text(
        text=step_1_text,
        reply_markup=get_step_1_keyboard(),
        parse_mode="Markdown"
    )
    await callback.answer()

# Переход к Шагу 2
@dp.callback_query(F.data == "step_2")
async def process_step_2(callback: types.CallbackQuery):
    step_2_text = (
        "*Шаг 2*\n\n"
        "Вы бы хотели получать кораблики от людей определенного возраста?"
    )
    await callback.message.edit_text(
        text=step_2_text,
        reply_markup=get_step_2_keyboard(),
        parse_mode="Markdown"
    )
    await callback.answer()

# Переход к Шагу 3
@dp.callback_query(F.data == "step_3")
async def process_step_3(callback: types.CallbackQuery):
    step_3_text = (
        "*Шаг 3*\n\n"
        "Вы бы хотели подписаться на канал бота, чтобы не пропускать важные обновления, опросы и новости?"
    )
    await callback.message.edit_text(
        text=step_3_text,
        reply_markup=get_step_3_keyboard(),
        parse_mode="Markdown"
    )
    await callback.answer()

# Финал настройки: удаление сообщения, стикер и финальный блок приветствия
@dp.callback_query(F.data == "finish")
async def process_finish(callback: types.CallbackQuery):
    chat_id = callback.message.chat.id
    first_name = callback.from_user.first_name
    
    # 1. Удаляем интерактивное сообщение опроса
    try:
        await callback.message.delete()
    except Exception as e:
        logging.error(f"Не удалось удалить сообщение: {e}")
        
    # Подтверждаем callback во избежание бесконечной загрузки кнопки
    await callback.answer()

    # 2. Отправляем стикер кита
    try:
        await bot.send_sticker(chat_id=chat_id, sticker=WHALE_STICKER_ID)
    except Exception as e:
        logging.error(f"Не удалось отправить стикер: {e}")

    # 3. Отправляем финальное теплое напутствие и открываем функционал
    final_text = (
        f"*Добро пожаловать, {first_name}!* 🌊\n\n"
        "Отправьте свой первый кораблик в плавание через приложение "
        "или с помощью бота, если нет сети.\n\n"
        "⚠️ _Пожалуйста, будьте добры к другим и не оставляйте слишком личную информацию._"
    )
    
    await bot.send_message(
        chat_id=chat_id,
        text=final_text,
        reply_markup=get_final_keyboard(),
        parse_mode="Markdown"
    )

# Заглушка для ручной отправки кораблика текстом
@dp.callback_query(F.data == "send_boat")
async def process_send_boat(callback: types.CallbackQuery):
    await callback.message.answer(
        "Напишите текст вашей мысли (до 280 символов), и я упакую её в бутылку и запущу на воду. ⛵️"
    )
    await callback.answer()


# --- ЗАПУСК БОТА ---

async def main():
    # Удаляем вебхуки (если они были) и запускаем лонг-поллинг
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
