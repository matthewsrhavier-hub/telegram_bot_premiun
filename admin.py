from telegram import Update
from telegram.ext import ContextTypes
from config import ADMIN_ID
from database import add_media

async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    await update.message.reply_text(
        "👑 Painel Admin\n\n"
        "/post – Postar foto ou vídeo\n"
        "/preco – Alterar preço\n"
        "/mensal – Alterar valor mensal"
    )

async def post_media(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    msg = update.message

    if msg.photo:
        file = await msg.photo[-1].get_file()
        path = f"media/full/images/{file.file_id}.jpg"
        await file.download_to_drive(path)

        add_media("image", path, path, 5.90)
        await msg.reply_text("✅ Foto adicionada e bloqueada")

    elif msg.video:
        file = await msg.video.get_file()
        path = f"media/full/videos/{file.file_id}.mp4"
        await file.download_to_drive(path)

        add_media("video", path, path, 5.90)
        await msg.reply_text("✅ Vídeo adicionado e bloqueado")