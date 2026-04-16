import time
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters

TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"

# ───────── START ─────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🔍 OSINT", callback_data="osint")],
        [InlineKeyboardButton("🌐 INTEL", callback_data="intel")]
    ]

    await update.message.reply_text(
        "🟢 BOT ONLINE\nChoose mode:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# ───────── MENU ─────────
async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()

    if q.data == "osint":
        context.user_data["mode"] = "OSINT"
        await q.message.reply_text("🔍 OSINT MODE ON\nSend username")

    if q.data == "intel":
        context.user_data["mode"] = "INTEL"
        await q.message.reply_text("🌐 INTEL MODE ON\nSend keyword")

# ───────── CHECK USER ─────────
def check_user(username):
    sites = {
        "Instagram": f"https://instagram.com/{username}",
        "TikTok": f"https://tiktok.com/@{username}",
        "GitHub": f"https://github.com/{username}"
    }

    result = []
    for name, url in sites.items():
        try:
            r = requests.get(url, timeout=5)
            if r.status_code == 200:
                result.append(f"✔ {name} FOUND")
            else:
                result.append(f"❌ {name} NOT FOUND")
        except:
            result.append(f"⚠ {name} ERROR")

    return result

# ───────── HANDLE ─────────
async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    # PING
    if text == "/ping":
        start = time.time()
        requests.get("https://api.telegram.org")
        ms = round((time.time() - start) * 1000, 2)
        await update.message.reply_text(f"⚡ Ping: {ms} ms")
        return

    # OSINT MODE
    if context.user_data.get("mode") == "OSINT":
        results = check_user(text)

        await update.message.reply_text(
            "╔══ OSINT RESULT ══╗\n" +
            "\n".join(results) +
            "\n╚═════════════════╝"
        )
        return

    # INTEL MODE
    if context.user_data.get("mode") == "INTEL":
        await update.message.reply_text(
            "🔎 Search links:\n"
            f"https://t.me/s/{text}\n"
            f"https://tgstat.ru/search?query={text}"
        )
        return

    await update.message.reply_text("⚠ Select mode first")

# ───────── MAIN ─────────
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(menu))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))

app.run_polling()
