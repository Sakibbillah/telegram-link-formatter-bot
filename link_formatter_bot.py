import re
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, ContextTypes, filters

import os
BOT_TOKEN = os.getenv("BOT_TOKEN")


# Pattern to match original or already formatted links
HOTLAB_PATTERN = re.compile(
    r'(?:https://app\.hot-labs\.org/link\?|https://t\.me/hot_wallet/app\?startapp=)'
    r'(drop|claim)-([A-Za-z0-9]+)'
)

async def format_and_repost(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return

    # Use text or caption
    original_text = update.message.text or update.message.caption or ""

    # Collect unique formatted links
    formatted_links_set = set()

    # 1️⃣ Extract all matches from text/caption
    for link_type, code in HOTLAB_PATTERN.findall(original_text):
        formatted_links_set.add(f"https://t.me/hot_wallet/app?startapp={link_type}-{code}")

    # 2️⃣ Extract from entities (hidden hyperlinks)
    if update.message.entities:
        for entity in update.message.entities:
            if entity.url:
                for link_type, code in HOTLAB_PATTERN.findall(entity.url):
                    formatted_links_set.add(f"https://t.me/hot_wallet/app?startapp={link_type}-{code}")

    # 3️⃣ Extract from buttons
    if update.message.reply_markup and update.message.reply_markup.inline_keyboard:
        for row in update.message.reply_markup.inline_keyboard:
            for button in row:
                if button.url:
                    for link_type, code in HOTLAB_PATTERN.findall(button.url):
                        formatted_links_set.add(f"https://t.me/hot_wallet/app?startapp={link_type}-{code}")

    if formatted_links_set:
        formatted_links = "\n".join(sorted(formatted_links_set))

        # --- Determine caption/text for repost ---
        # If the message is only a link, just post formatted link
        if re.fullmatch(HOTLAB_PATTERN, original_text.strip()):
            combined_message = formatted_links
        else:
            # Remove all original links from text and add formatted links at the end
            clean_text = HOTLAB_PATTERN.sub("", original_text).strip()
            combined_message = (clean_text + "\n\n" + formatted_links) if clean_text else formatted_links

        # --- Send message (handle media) ---
        if update.message.photo:
            await context.bot.send_photo(
                chat_id=update.message.chat_id,
                photo=update.message.photo[-1].file_id,
                caption=combined_message,
                disable_notification=True
            )
        elif update.message.video:
            await context.bot.send_video(
                chat_id=update.message.chat_id,
                video=update.message.video.file_id,
                caption=combined_message,
                disable_notification=True
            )
        elif update.message.document:
            await context.bot.send_document(
                chat_id=update.message.chat_id,
                document=update.message.document.file_id,
                caption=combined_message,
                disable_notification=True
            )
        else:
            # Text-only message
            await context.bot.send_message(
                chat_id=update.message.chat_id,
                text=combined_message,
                disable_web_page_preview=True
            )

        # Delete original message
        try:
            await update.message.delete()
        except:
            print("⚠️ Failed to delete original message. Make sure bot is admin.")

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(MessageHandler(filters.ALL, format_and_repost))
    print("🤖 Smart Formatter Bot running — original links replaced with formatted links!")
    app.run_polling()

if __name__ == "__main__":
    main()
