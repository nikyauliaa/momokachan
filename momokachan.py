import logging
import asyncio
import io
import os
from datetime import datetime, timedelta 
from telegram import ForceReply, Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
from aiodanbooru.api import DanbooruAPI
from PIL import Image
import platform

user_cooldowns = {}

#------------------------------------------------------------------------

# fungsi utama untuk ngambil gambar tidak senonoh dari danbooru (njir)
async def fetch_and_display(img_tag):
    api = DanbooruAPI(base_url="https://danbooru.donmai.us")
    
    # Ambil 5 postingan terbaru dengan tag tersebut
    posts = await api.get_posts(tags=[f"{img_tag}"], limit=5)
    
    if posts:
        # Loop buat download tiap post yang ketemu
        for i, post in enumerate(posts):
            try:
                media_data = await post.get_media()
                img = Image.open(io.BytesIO(media_data))
                
                # Simpan dengan nama unik biar gak ketimpa
                img.save(f'image_{i}.png', quality=60)
            except Exception as e:
                print(f"Gagal download post ke-{i}: {e}")
        return True
    else:
        return False

#------------------------------------------------------------------------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    nama = user.username
    await fetch_and_display("shiroko_(blue_archive)")
    file_path = f'image_{0}.png'

    if os.path.exists(file_path):
                    with open(file_path, 'rb') as photo:
                        await update.message.reply_photo(
                            photo=photo, 
                            caption=f"Halo selamat datang di bot momoka chan, senang bertemu dengan mu {nama}-chan ✨"
                        )
                    os.remove(file_path)

#fungsi utamanya
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.message.from_user.id
    now = datetime.now()
    limit_seconds = 10
    
    if user_id in user_cooldowns:
        last_request = user_cooldowns[user_id]
        if now < last_request + timedelta(seconds=limit_seconds):
            await update.message.reply_text("Gooning must have patience too, dude! 🥺")
            return

    user_cooldowns[user_id] = now
    user_input = update.message.text
    
    await update.message.reply_text(f"⏳ Momoka lagi cari gambar {user_input} buat kamu...")

    # Proses ambil data
    found = await fetch_and_display(user_input)
    
    if found:
        try:
            # Kirim semua gambar yang berhasil di-save
            for i in range(5):
                file_path = f'image_{i}.png'
                if os.path.exists(file_path):
                    with open(file_path, 'rb') as photo:
                        await update.message.reply_photo(
                            photo=photo, 
                            caption=f"Ini koleksi {user_input} ke-{i+1} buat kamu! ✨"
                        )
                    # Hapus file abis dikirim biar storage Fedora kamu gak penuh! 🗑️
                    os.remove(file_path)
        except Exception as e:
            await update.message.reply_text(f"Aduh, gagal kirim foto: {e}")
    else:
        await update.message.reply_text("Yah, gambarnya gak ketemu. Coba tag lain ya! 🧐")

#------------------------------------------------------------------------

def main() -> None:
    # Ganti pake token aslimu dari @BotFather ya!
    application = Application.builder().token("INSERT YOUR TOKEN HERE, STUPID!!!").build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print(f"Bot Momoka-chan udah meluncur di {platform.node()}! 🚀🛡️")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()