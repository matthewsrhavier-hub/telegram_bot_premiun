import os
import uuid
import mercadopago
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters
)
from PIL import Image, ImageFilter

# ================== CONFIG ==================
TOKEN = "8270235756:AAFvtv9ikbAsMiLM0YhMmcjq5yQciOTirJo"
ADMIN_ID = 7695631506  # SEU ID NUMÉRICO
MP_ACCESS_TOKEN = "APP_USR-4956703293591735-122319-fe7d0d58830cbf9aa2b6b8abbbb3b40e-428533934"

PRICE_ONE = 5.90
PRICE_MONTH = 15.99

MEDIA_PREVIEWS = "media/previews"
MEDIA_FULL = "media/full"

os.makedirs(MEDIA_PREVIEWS, exist_ok=True)
os.makedirs(MEDIA_FULL, exist_ok=True)

mp = mercadopago.SDK(MP_ACCESS_TOKEN)

# ================== UTILS ==================
def is_admin(user_id):
    return user_id == ADMIN_ID

def blur_image(input_path, output_path):
    img = Image.open(input_path)
    img = img.filter(ImageFilter.GaussianBlur(25))
    img.save(output_path)

def create_pix_payment(title, price):
    payment_data = {
        "transaction_amount": float(price),
        "description": title,
        "payment_method_id": "pix",
        "payer": {"email": "cliente@telegram.com"}
    }
    result = mp.payment().create(payment_data)
    return result["response"]

# ================== COMMANDS ==================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    previews = os.listdir(MEDIA_PREVIEWS)

    if not previews:
        await update.message.reply_text("📭 Nenhum conteúdo disponível.")
        return

    await update.message.reply_text("🔞 Conteúdos disponíveis (bloqueados):")

    for file in previews:
        media_id = file.split("_")[0]
        path = os.path.join(MEDIA_PREVIEWS, file)

        keyboard = [
            [InlineKeyboardButton(
                "🔓 Desbloquear esta foto – R$ 5,90",
                callback_data=f"buy_one:{media_id}"
            )],
            [InlineKeyboardButton(
                "⭐ Desbloquear tudo – R$ 15,99/mês",
                callback_data="buy_month"
            )]
        ]

        await update.message.reply_photo(
            photo=open(path, "rb"),
            caption="🔒 Conteúdo bloqueado",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ Acesso negado.")
        return

    keyboard = [
        [InlineKeyboardButton("📤 Postar conteúdo", callback_data="admin_post")],
        [InlineKeyboardButton("📂 Listar conteúdos", callback_data="admin_list")],
        [InlineKeyboardButton("❌ Remover conteúdo", callback_data="admin_remove")],
        [InlineKeyboardButton("💰 Ver preços", callback_data="admin_prices")]
    ]

    await update.message.reply_text(
        "🛠️ Painel Administrativo",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def post(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    context.user_data["waiting_media"] = True
    await update.message.reply_text("📤 Envie uma FOTO ou VÍDEO.")

async def receive_media(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    if not context.user_data.get("waiting_media"):
        return

    media_id = str(uuid.uuid4())[:8]

    if update.message.photo:
        file = await update.message.photo[-1].get_file()
        full_path = f"{MEDIA_FULL}/{media_id}.jpg"
        preview_path = f"{MEDIA_PREVIEWS}/{media_id}_preview.jpg"
        await file.download_to_drive(full_path)
        blur_image(full_path, preview_path)

    elif update.message.video:
        file = await update.message.video.get_file()
        full_path = f"{MEDIA_FULL}/{media_id}.mp4"
        preview_path = f"{MEDIA_PREVIEWS}/{media_id}_preview.jpg"
        await file.download_to_drive(full_path)
        if update.message.video.thumbnail:
            thumb = await update.message.video.thumbnail.get_file()
            await thumb.download_to_drive(preview_path)
            blur_image(preview_path, preview_path)
    else:
        await update.message.reply_text("❌ Envie apenas foto ou vídeo.")
        return

    context.user_data["waiting_media"] = False
    await update.message.reply_text(f"✅ Conteúdo postado com ID: {media_id}")

async def conteudos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return

    previews = os.listdir(MEDIA_PREVIEWS)
    if not previews:
        await update.message.reply_text("📭 Nenhum conteúdo.")
        return

    msg = "📂 Conteúdos cadastrados:\n\n"
    for f in previews:
        msg += f"🆔 {f.split('_')[0]}\n"
    await update.message.reply_text(msg)

async def remover(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    if not context.args:
        await update.message.reply_text("❌ Use: /remover ID")
        return

    media_id = context.args[0]
    removed = False
    for folder in [MEDIA_FULL, MEDIA_PREVIEWS]:
        for f in os.listdir(folder):
            if f.startswith(media_id):
                os.remove(os.path.join(folder, f))
                removed = True

    if removed:
        await update.message.reply_text("🗑️ Conteúdo removido.")
    else:
        await update.message.reply_text("❌ ID não encontrado.")

# ================== CALLBACKS ==================
async def callbacks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    # ADMIN
    if data == "admin_post":
        context.user_data["waiting_media"] = True
        await query.message.reply_text("📤 Envie a FOTO ou VÍDEO.")
    elif data == "admin_list":
        previews = os.listdir(MEDIA_PREVIEWS)
        if not previews:
            await query.message.reply_text("📭 Nenhum conteúdo.")
            return
        msg = "📂 Conteúdos cadastrados:\n\n"
        for f in previews:
            msg += f"🆔 {f.split('_')[0]}\n"
        await query.message.reply_text(msg)
    elif data == "admin_remove":
        await query.message.reply_text("❌ Use o comando:\n/remover ID")
    elif data == "admin_prices":
        await query.message.reply_text(
            f"💰 Preços atuais:\n\n"
            f"🔓 Foto única: R$ {PRICE_ONE}\n"
            f"⭐ Mensal: R$ {PRICE_MONTH}"
        )

    # PAGAMENTOS
    elif data.startswith("buy_one"):
        payment = create_pix_payment("Conteúdo Premium", PRICE_ONE)
        pix = payment["point_of_interaction"]["transaction_data"]
        await query.message.reply_text(
            f"💳 Pix gerado\n\n"
            f"💰 Valor: R$ {PRICE_ONE}\n\n"
            f"📋 Copia e cola:\n{pix['qr_code']}"
        )
    elif data == "buy_month":
        payment = create_pix_payment("Assinatura Mensal", PRICE_MONTH)
        pix = payment["point_of_interaction"]["transaction_data"]
        await query.message.reply_text(
            f"⭐ Assinatura mensal\n\n"
            f"💰 Valor: R$ {PRICE_MONTH}\n\n"
            f"📋 Copia e cola:\n{pix['qr_code']}"
        )

# ================== MAIN ==================
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("admin", admin))
    app.add_handler(CommandHandler("post", post))
    app.add_handler(CommandHandler("conteudos", conteudos))
    app.add_handler(CommandHandler("remover", remover))
    app.add_handler(CallbackQueryHandler(callbacks))
    app.add_handler(MessageHandler(filters.PHOTO | filters.VIDEO, receive_media))

    print("A PORRA DO BOT TA CONECTADO CARAI")
    app.run_polling()

if __name__ == "__main__":
    main()
