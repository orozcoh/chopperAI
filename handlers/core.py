"""
Core command handlers: /start, /help, /run, /shell
"""

import re
from telegram import Update
from telegram.ext import ContextTypes

import state
from helpers import is_allowed, is_dangerous_command, run_cmd, log
from .output import send_output


async def cmd_start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Welcome command."""
    if not is_allowed(update):
        return
    from config import OPENROUTER_MODEL
    await update.message.reply_text(
        "🤖 *Termux Agent Bot* active\n\n"
        f"Model: `{OPENROUTER_MODEL}`\n\n"
        "I have full access to the phone.\n"
        "Use /help or write to me in natural language.",
        parse_mode="Markdown"
    )


async def cmd_help(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Help command."""
    if not is_allowed(update):
        return
    await update.message.reply_text("""
🤖 *Termux Agent Bot*

*Execution:*
/run `<cmd>` — execute bash command
/shell — interactive console mode
/bg `<cmd>` — run in background
/jobs — view background processes
/ps — list processes

*Files:*
/write `<file>` — create file (interactive)
/download `<file>` — receive file via Telegram

*Network:*
/wifi — WiFi info and ARP
/ping `<host>` — ping
/nmap `<target>` — network scan
/bandwidth — speed test

*AI:*
/ai `<message>` — talk to AI
/resume — summarize last long output
/full — view full output (if summarized)

*Tips:* Use `/run` for simple commands:
`/run ls -la`, `/run cat file.txt`, `/run mkdir -p dir`,
`/run rm -rf path`, `/run kill 1234`

*Write in natural language* and the agent decides what to do.
""", parse_mode="Markdown")


async def cmd_run(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Run a shell command."""
    if not is_allowed(update):
        return
    cmd = " ".join(ctx.args)
    if not cmd:
        await update.message.reply_text("Usage: /run `<command>`", parse_mode="Markdown")
        return

    # Check for dangerous commands
    is_dangerous, reason = is_dangerous_command(cmd)
    if is_dangerous:
        log.warning(f"DANGEROUS COMMAND blocked: {cmd}")
        await update.message.reply_text(
            f"❌ Dangerous command detected: `{reason}`\n\n"
            f"This command is blocked for security.\n"
            f"If you really need it, use `/shell` and confirm manually.",
            parse_mode="Markdown"
        )
        return

    await update.message.reply_text("⚙️ Executing...")
    output, code = run_cmd(cmd)
    emoji = "✅" if code == 0 else "⚠️"
    await send_output(update, output, f"{emoji} {cmd}")


async def cmd_shell(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Toggle interactive shell mode."""
    if not is_allowed(update):
        return
    chat_id = update.effective_chat.id
    state.shell_mode[chat_id] = not state.shell_mode.get(chat_id, False)
    if state.shell_mode[chat_id]:
        await update.message.reply_text(
            "🐚 *Shell mode active*\nWrite commands directly.\nWrite `exit` to quit.",
            parse_mode="Markdown"
        )
    else:
        await update.message.reply_text("🐚 Shell mode disabled.")
