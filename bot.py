import os
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
from openai import OpenAI

BOT_TOKEN = os.getenv("BOT_TOKEN")
OPENAI_KEY = os.getenv("OPENAI_KEY")

client = OpenAI(api_key=OPENAI_KEY)

async def check_sentence(update: Update, context: ContextTypes.DEFAULT_TYPE):
    thread_id = update.message.message_thread_id
    topic_name = (await context.bot.get_forum_topic(update.effective_chat.id, thread_id)).name
    user_text = update.message.text

    prompt = (
        f"You are an English tutor. A student named {topic_name} wrote:\n"
        f"'{user_text}'\n"
        "1) Give corrected version.\n2) Explain mistakes simply in 1-2 sentences.\n"
    )

    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role":"user","content":prompt}]
    )

    answer = resp.choices[0].message.content

    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        message_thread_id=thread_id,
        text=answer
    )

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, check_sentence))
    app.run_polling()

if __name__ == "__main__":
    main()
