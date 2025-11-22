import os
import asyncio
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# load TELEGRAM_TOKEN from .env or environment
load_dotenv()
TOKEN = os.getenv("TELEGRAM_TOKEN")

# Import the run_agent function (assumes agent.py in same package / path)
# If agent.py is in a subpackage, adjust import accordingly
from agent import run_agent

# Optional: limit maximum run time per agent invocation (seconds)
AGENT_TIMEOUT = int(os.getenv("AGENT_TIMEOUT", "180"))  # 2 minutes default; tune as needed

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("Hi Gokul! I'm your Cortex-R Agent. Send me any task, and I'll help you solve it.")

async def _call_agent_and_reply(chat_id: int, user_input: str, context: ContextTypes.DEFAULT_TYPE):
    """
    Helper that runs the agent and sends back the result.
    Runs in the bot's asyncio loop as a background task.
    """
    try:
        # Run agent with a timeout to avoid runaway tasks
        # If you want to stream intermediate progress, you'd need a different mechanism.
        final_text = await asyncio.wait_for(run_agent(user_input), timeout=AGENT_TIMEOUT)
        # Send final result back to user
        await context.bot.send_message(chat_id=chat_id, text=f"✅ Done. Agent response:\n\n{final_text}")
    except asyncio.TimeoutError:
        await context.bot.send_message(chat_id=chat_id, text="⚠️ Agent timed out. Try a shorter request or increase AGENT_TIMEOUT.")
    except Exception as e:
        # Log server-side and inform the user
        import traceback
        tb = traceback.format_exc()
        print("Agent invocation error:", tb)
        await context.bot.send_message(chat_id=chat_id, text=f"❌ Agent failed: {e}")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_message = update.message.text.strip()
    chat_id = update.effective_chat.id

    # 1) Acknowledge quickly
    ack_msg = await update.message.reply_text("Processing your request — I'll reply here when it's done. (This may take a little while.)")

    # 2) Launch background task to run the agent
    # We intentionally don't 'await' run_agent here so polling remains responsive.
    # Use create_task to schedule the job on the bot's loop.
    # Pass the context so the helper can send replies.
    context.application.create_task(_call_agent_and_reply(chat_id, user_message, context))

def main() -> None:
    application = Application.builder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.run_polling()

if __name__ == '__main__':
    main()

