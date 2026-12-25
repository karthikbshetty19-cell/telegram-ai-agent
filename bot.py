import asyncio
import logging
import os
from threading import Thread

from dotenv import load_dotenv
from flask import Flask
from groq import Groq
from tavily import TavilyClient
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

load_dotenv()

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
PORT = int(os.getenv("PORT", "10000"))

groq_client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None
tavily_client = TavilyClient(api_key=TAVILY_API_KEY) if TAVILY_API_KEY else None

# Lightweight Flask server so free-tier hosts (e.g., Render Web Service) stay alive
web_app = Flask(__name__)


@web_app.route("/")
def health_check():
    return {"status": "ok", "service": "telegram-ai-agent"}, 200


def run_keep_alive_server() -> None:
    web_app.run(host="0.0.0.0", port=PORT, use_reloader=False)


def _search_web(query: str) -> str:
    if not tavily_client:
        return ""
    response = tavily_client.search(query=query, max_results=3)
    results = response.get("results", [])
    formatted = []
    for item in results:
        title = item.get("title", "Untitled")
        url = item.get("url", "")
        snippet = item.get("content", "")
        formatted.append(f"- {title} ({url}): {snippet}")
    return "\n".join(formatted)


def _ask_groq(prompt: str, context: str = "") -> str:
    if not groq_client:
        raise RuntimeError("GROQ_API_KEY is not configured.")
    system_prompt = (
        "You are a concise, helpful AI assistant inside Telegram. "
        "Use the provided web search context when relevant and cite URLs clearly."
    )
    user_content = prompt
    if context:
        user_content = f"Web search context:\n{context}\n\nUser question:\n{prompt}"

    completion = groq_client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
        temperature=0.4,
        max_tokens=1024,
    )
    return completion.choices[0].message.content.strip()


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Hi! I am an open-source Telegram AI Agent powered by Groq and Tavily.\n\n"
        "Send me any message to chat, or use:\n"
        "/search <query> - Search the web and get a summarized answer\n"
        "/help - Show available commands"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Available commands:\n"
        "/start - Welcome message\n"
        "/search <query> - Live web search via Tavily + Groq summary\n"
        "/help - Show this help message\n\n"
        "Or simply send any text message to ask a question."
    )


async def search_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = " ".join(context.args).strip()
    if not query:
        await update.message.reply_text("Usage: /search <your query>")
        return

    if not tavily_client:
        await update.message.reply_text("Web search is unavailable: TAVILY_API_KEY is not set.")
        return

    try:
        search_context = await asyncio.to_thread(_search_web, query)
        reply = await asyncio.to_thread(_ask_groq, query, search_context)
        await update.message.reply_text(reply)
    except Exception as exc:
        logger.exception("Error in /search command: %s", exc)
        await update.message.reply_text("Something went wrong while searching. Please try again.")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_text = (update.message.text or "").strip()
    if not user_text:
        return

    try:
        reply = await asyncio.to_thread(_ask_groq, user_text)
        await update.message.reply_text(reply)
    except Exception as exc:
        logger.exception("Error handling message: %s", exc)
        await update.message.reply_text("Sorry, I ran into an error generating a response.")


def main() -> None:
    if not TELEGRAM_TOKEN:
        raise RuntimeError("Missing TELEGRAM_TOKEN environment variable.")
    if not GROQ_API_KEY:
        raise RuntimeError("Missing GROQ_API_KEY environment variable.")

    server_thread = Thread(target=run_keep_alive_server, daemon=True)
    server_thread.start()
    logger.info("Flask keep-alive server listening on port %s", PORT)

    application = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("search", search_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Starting Telegram AI Agent bot...")
    application.run_polling()


if __name__ == "__main__":
    main()
