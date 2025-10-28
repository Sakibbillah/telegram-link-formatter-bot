import re
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, ContextTypes, filters

# === Replace with your bot token ===
BOT_TOKEN = "7648679366:AAGgRvNRhhsuw-MP8z9E21uzDG5LYFWyYl8"

# ✅ Match both drop and claim links
HOTLAB_PATTERN = re.compile(r'https://app\.hot-labs\.org/link\?(drop|claim)-([A-Za-z0-9]+)')

async def format_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return

    formatted_links = []

    # 1️⃣ Check visible text
    if update.message.text:
        matches = HOTLAB_PATTERN.findall(update.message.text)
        for link_type, code in matches:
            formatted_links.append(f"https://t.me/hot_wallet/app?startapp={link_type}-{code}")

    # 2️⃣ Check hidden links (text links)
    if update.message.entities:
        for entity in update.message.entities:
            if entity.url:  # like <a href="...">
                matches = HOTLAB_PATTERN.findall(entity.url)
                for link_type, code in matches:
                    formatted_links.append(f"https://t.me/hot_wallet/app?startapp={link_type}-{code}")

    # 3️⃣ Check buttons (inline keyboard URLs)
    if update.message.reply_markup and update.message.reply_markup.inline_keyboard:
        for row in update.message.reply_markup.inline_keyboard:
            for button in row:
                if button.url:
                    matches = HOTLAB_PATTERN.findall(button.url)
                    for link_type, code in matches:
                        formatted_links.append(f"https://t.me/hot_wallet/app?startapp={link_type}-{code}")

    # 4️⃣ Reply if any links found
    if formatted_links:
        await update.message.reply_text("\n".join(formatted_links))

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(MessageHandler(filters.ALL, format_link))
    print("🤖 Bot is running... Press Ctrl+C to stop.")
    app.run_polling()

if __name__ == "__main__":
    main()
