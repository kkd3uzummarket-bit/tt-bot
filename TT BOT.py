import asyncio
import re
import logging
import requests
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import CommandStart

BOT_TOKEN = "8609574999:AAGDJtEBxNEnwd3zyF9Vbq54vxC5qKw0m9s"

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

TIKTOK_URL_REGEX = r'(https?://(?:www\.|vt\.|vm\.)?tiktok\.com/[^\s]+)'

def get_tiktok_video(url: str):
    api_url = "https://www.tikwm.com/api/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    try:
        response = requests.post(api_url, data={"url": url}, headers=headers, timeout=15)
        data = response.json()
        if data.get("code") == 0:
            return data["data"]["play"]
    except Exception as e:
        logging.error(f"Ошибка API: {e}")
    return None

@dp.message(CommandStart())
async def cmd_start(message: Message):
    welcome_text = (
        f"👋 **Привет, {message.from_user.first_name}!**\n\n"
        "🎬 **Я бот для скачивания видео из TikTok без водяных знаков.**\n\n"
        "📌 **Как пользоваться:**\n"
        "Просто отправь мне **ссылку** на любое видео из TikTok, и через пару секунд я пришлю его тебе!"
    )
    
    # Кнопка для удобной отправки друзьям
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📢 Поделиться ботом", switch_inline_query=" Попробуй этого бота для скачивания видео из TikTok!")]
        ]
    )
    
    await message.answer(welcome_text, parse_mode="Markdown", reply_markup=keyboard)

@dp.message(F.text.regexp(TIKTOK_URL_REGEX))
async def handle_tiktok_link(message: Message):
    match = re.search(TIKTOK_URL_REGEX, message.text)
    if not match:
        return

    status_msg = await message.answer("⚡ **Обрабатываю ссылку... Пожалуйста, подождите.**", parse_mode="Markdown")
    video_url = get_tiktok_video(match.group(1))

    if video_url:
        try:
            caption_text = (
                "🎥 **Ваше видео готово!**\n\n"
                "🤖 Скачано с помощью @ttpilot_bot"
            )
            await message.answer_video(video=video_url, caption=caption_text, parse_mode="Markdown")
            await status_msg.delete()
        except Exception as e:
            await status_msg.edit_text("❌ **Произошла ошибка при отправке файла.**", parse_mode="Markdown")
            logging.error(f"Ошибка отправки: {e}")
    else:
        await status_msg.edit_text("❌ **Не удалось найти видео.** Проверьте, правильная ли ссылка.", parse_mode="Markdown")

@dp.message()
async def handle_unknown_message(message: Message):
    await message.answer(
        "🤔 **Я не понял это сообщение.**\n\n"
        "Пожалуйста, отправьте мне **действующую ссылку** на видео из TikTok.",
        parse_mode="Markdown"
    )

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
