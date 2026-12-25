# Telegram AI Agent

An open-source Python Telegram AI Agent bot powered by **Groq** (fast LLM inference) and **Tavily** (live web search), bundled with a lightweight **Flask** keep-alive HTTP server for zero-cost deployment on free-tier cloud platforms like Render.

## Features

- **Fast AI Responses:** Powered by Groq LLM inference (`llama-3.3-70b-versatile` by default, configurable via environment variables).
- **Live Web Search (`/search`):** Uses Tavily to fetch up-to-date web results and synthesizes concise answers with sources.
- **Non-Blocking Async Architecture:** Built on `python-telegram-bot` v20+ with threaded I/O offloading via `asyncio.to_thread`.
- **Free-Tier Hosting Ready:** Runs an embedded Flask health-check endpoint (`/`) in a background daemon thread so platforms requiring an open HTTP port (such as Render Free Web Services) can host a polling bot seamlessly.
- **Environment-First Configuration:** All credentials are loaded strictly via environment variables with zero hardcoded keys.

## Project Structure

- `bot.py` - Telegram bot handlers, Groq and Tavily integration, and Flask keep-alive server
- `requirements.txt` - Pinned Python dependencies
- `.env.example` - Environment variable template
- `.gitignore` - Python gitignore rules (excludes `.env`)
- `LICENSE` - MIT License
- `README.md` - Project documentation

## Quick Start (Local)

1. Clone this repository and enter the directory:
   `gh repo clone karthikbshetty19-cell/telegram-ai-agent && cd telegram-ai-agent`

2. Create a virtual environment and install dependencies:
   `python -m venv venv`
   `pip install -r requirements.txt`

3. Configure environment variables by copying `.env.example` to `.env` and filling in your own keys:
   - `TELEGRAM_TOKEN`: Create a bot via `@BotFather` on Telegram.
   - `GROQ_API_KEY`: Create an API key in the Groq Console.
   - `TAVILY_API_KEY`: Create an API key on Tavily (optional; required for `/search`).

4. Run the bot:
   `python bot.py`

## Deploying on Render (Free Tier)

1. Fork or push this repository on GitHub.
2. Create a new **Web Service** on Render and connect the repository.
3. Set the build and start commands:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python bot.py`
4. Add `TELEGRAM_TOKEN`, `GROQ_API_KEY`, and `TAVILY_API_KEY` under **Environment Variables**.
5. Deploy. The embedded Flask server automatically binds to Render's `PORT` and responds `200 OK` on `/`.

## Commands

| Command | Description |
| --- | --- |
| `/start` | Display welcome message and usage overview |
| `/help` | List all available commands |
| `/search <query>` | Search the live web with Tavily and summarize with Groq |
| `<any text>` | Chat directly with the Groq LLM |

## Contributing

Contributions, bug reports, and feature requests are welcome. Please open an issue first to discuss major changes, or submit a pull request directly.

## License

This project is licensed under the MIT License (see `LICENSE`).
