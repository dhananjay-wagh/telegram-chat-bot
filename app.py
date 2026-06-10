import asyncio
from dotenv import load_dotenv
load_dotenv()
import os
from groq import Groq
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")

client = Groq(
    api_key= os.environ.get("GROQ_API")
)
histories = {}
def generate_reply(messages):
    chat_completion = client.chat.completions.create(
        temperature = 0.9,
        messages = messages,
        model = "llama-3.3-70b-versatile"
    )
    return chat_completion.choices[0].message.content

async def handle_message(update, context):
    chat_id = update.message.chat_id
    user_input = update.message.text

    if chat_id not in histories:
        histories[chat_id]= []
    
    histories[chat_id].append({
        "role":"user",
        "content":user_input
    })

    result = generate_reply(histories[chat_id])

    histories[chat_id].append({
        "role":"assistant",
        "content":result
    })
    histories[chat_id] = histories[chat_id][-10:]
    await update.message.reply_text(result) 

app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
print("Bot started.......")
app.run_polling()