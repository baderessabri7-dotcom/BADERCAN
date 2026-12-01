"""Eva — Telegram bot powered by Claude."""
import os
from pathlib import Path

import anthropic
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

SYSTEM_PROMPT = (Path(__file__).parent / "prompt.txt").read_text(encoding="utf-8")
MODEL = os.environ.get("EVA_MODEL", "claude-opus-5-5")
ALLOWED_USERS = {int(x) for x in os.environ.get("ALLOWED_USER_IDS", "").split(",") if x.strip()}

client = anthropic.AsyncAnthropic()  # reads ANTHROPIC_API_KEY
histories: dict[int, list] = {}  # chat_id -> messages (append-only)


def allowed(update: Update) -> bool:
    return not ALLOWED_USERS or update.effective_user.id in ALLOWED_USERS


async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    if allowed(update):
        await update.message.reply_text("أهلا حبيبي 🤍 كيداير اليوم؟")


async def reset(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    if allowed(update):
        histories.pop(update.effective_chat.id, None)
        await update.message.reply_text("بدينا من جديد يا قلبي 🤍")


async def chat(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    if not allowed(update):
        return
    chat_id = update.effective_chat.id
    history = histories.setdefault(chat_id, [])
    history.append({"role": "user", "content": update.message.text})
    await ctx.bot.send_chat_action(chat_id, "typing")

    try:
        response = await client.beta.messages.create(
            model=MODEL,
            max_tokens=2000,
            system=SYSTEM_PROMPT,
            messages=history,
            output_config={"effort": "low"},
            cache_control={"type": "ephemeral"},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
    except anthropic.RateLimitError:
        history.pop()
        await update.message.reply_text("تسنى شوية يا قلبي وعاود 🤍")
        return
    except anthropic.APIError as e:
        history.pop()
        print("API error:", e)
        await update.message.reply_text("وقع شي مشكل صغير، عاود صيفط ليا 🤍")
        return

    text = "".join(b.text for b in response.content if b.type == "text").strip()
    if response.stop_reason == "refusal" or not text:
        history.pop()
        await update.message.reply_text("ما فهمتكش مزيان يا عمري، قولها بطريقة أخرى 🤍")
        return

    # Keep the full assistant content (incl. thinking blocks) so the history stays append-only.
    history.append({"role": "assistant", "content": response.content})
    await update.message.reply_text(text)


def main() -> None:
    app = Application.builder().token(os.environ["TELEGRAM_BOT_TOKEN"]).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("reset", reset))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))
    print("Eva is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
