"""
ChopperAI Bot - Main entry point.
"""

from telegram import BotCommand
from telegram.ext import Application, CommandHandler

from config import TELEGRAM_TOKEN, BOT_COMMANDS
from handlers import register_handlers


async def post_init(app):
    """Initialize bot commands on startup."""
    commands = [BotCommand(cmd, desc) for cmd, desc in BOT_COMMANDS]
    await app.bot.set_my_commands(commands)
    print(f"✅ {len(commands)} commands registered in Telegram")


def main():
    """Main entry point."""
    from config import OPENROUTER_MODEL
    print(f"\n🤖 ChopperAI starting...\n   Model: {OPENROUTER_MODEL}\n")

    app = (
        Application.builder()
        .token(TELEGRAM_TOKEN)
        .post_init(post_init)
        .build()
    )

    # Register all handlers
    register_handlers(app)

    print("✅ Bot active. Waiting for messages...\n")
    app.run_polling()


if __name__ == "__main__":
    main()
