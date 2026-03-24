import os
import asyncio
import yt_dlp
from aiogram import Bot, Dispatcher, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils import executor

API_TOKEN = "8232199767:AAGXV6hGuBzz1ccFvHj1fPnzPR2Kl3I_DjA"

bot = Bot(token=API_TOKEN)
dp = Dispatcher(bot)

# USER MODE
user_mode = {}

# MENU
menu = InlineKeyboardMarkup(row_width=2)
menu.add(
    InlineKeyboardButton("📥 Video", callback_data="video"),
    InlineKeyboardButton("🎵 Audio", callback_data="audio"),
)
menu.add(
    InlineKeyboardButton("ℹ️ Yordam", callback_data="help")
)

# START
@dp.message_handler(commands=['start'])
async def start(message: types.Message):
    text = """Assalomu aleykum xush kelibsiz

@Tezkor_ro_bot orqali quyidagilarni yuklab olishingiz mumkin 

• Instagram - post, stories, reels;

• YouTube - video, shorts, audio;

• Tik Tok - suv belgisiz video;

• Facebook - reels

• Pinterest - rasm, video

• Snapchat - rasm, video

• Telegram - hikoya

🚀 Media yuklashni boshlash uchun uning havolasini yuboring."""
    await message.answer(text, reply_markup=menu)

# BUTTON
@dp.callback_query_handler(lambda c: True)
async def menu_handler(callback_query: types.CallbackQuery):
    user_id = callback_query.from_user.id
    data = callback_query.data

    if data == "video":
        user_mode[user_id] = "video"
        await callback_query.message.answer("📥 Video link yuboring")

    elif data == "audio":
        user_mode[user_id] = "audio"
        await callback_query.message.answer("🎵 Audio uchun link yuboring")

    elif data == "help":
        await callback_query.message.answer("📌 Link yuboring — bot o‘zi yuklaydi")

# CLEAN FILES
def clean_files():
    for file in os.listdir():
        if file.endswith((".mp4", ".mp3", ".m4a", ".webm")):
            try:
                os.remove(file)
            except:
                pass

# DOWNLOAD
@dp.message_handler()
async def download(message: types.Message):
    url = message.text.strip()
    user_id = message.from_user.id

    if not url.startswith("http"):
        await message.answer("❗ To‘g‘ri link yuboring")
        return

    msg = await message.answer("⏳ Yuklanmoqda...")

    try:
        mode = user_mode.get(user_id, "video")

        # PLATFORM DETECT
        if "youtube.com" in url or "youtu.be" in url:
            if mode == "audio":
                ydl_opts = {
                    'format': 'bestaudio/best',
                    'outtmpl': 'audio.%(ext)s',
                    'quiet': True,
                    'noplaylist': True,
                    'postprocessors': [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'mp3',
                        'preferredquality': '192',
                    }]
                }
            else:
                ydl_opts = {
                    'format': 'bestvideo+bestaudio/best',
                    'outtmpl': 'video.%(ext)s',
                    'quiet': True,
                    'noplaylist': True,
                    'merge_output_format': 'mp4'
                }

        elif "instagram.com" in url or "tiktok.com" in url:
            ydl_opts = {
                'format': 'mp4',
                'outtmpl': 'video.%(ext)s',
                'quiet': True,
            }

        else:
            await message.answer("❌ Bu link qo‘llab-quvvatlanmaydi")
            return

        # DOWNLOAD
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        await asyncio.sleep(1)

        # SEND
        for file in os.listdir():
            if file.startswith("video"):
                await message.answer_video(open(file, "rb"))
                os.remove(file)
                break

            elif file.startswith("audio"):
                await message.answer_audio(open(file, "rb"))
                os.remove(file)
                break

        await msg.delete()
        clean_files()

    except Exception as e:
        print("ERROR:", e)
        await message.answer("❌ Yuklab bo‘lmadi")

# RUN
if __name__ == '__main__':
    executor.start_polling(dp, skip_updates=True)