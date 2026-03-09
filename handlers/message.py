"""
Message and document handlers.
"""

import os
from telegram import Update
from telegram.ext import ContextTypes

import state
from helpers import is_allowed, check_rate_limit, run_cmd, log
from ai_client import ask_ai
from .output import send_output


async def handle_message(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Handle incoming text messages."""
    if not is_allowed(update):
        return

    user_id = update.effective_user.id

    # Check rate limit
    if not check_rate_limit(user_id):
        await update.message.reply_text(
            "❌ Rate limit exceeded. Max 10 messages per minute. Please wait a bit."
        )
        log.warning(f"RATE LIMIT: User {user_id} exceeded message limit")
        return

    chat_id = update.effective_chat.id
    text = update.message.text.strip()

    # Interactive shell mode
    if state.shell_mode.get(chat_id):
        if text.lower() == "exit":
            state.shell_mode[chat_id] = False
            await update.message.reply_text("🐚 Exiting shell mode.")
            return
        output, code = run_cmd(text)
        emoji = "✅" if code == 0 else "⚠️"
        await send_output(update, output, f"{emoji} {text}")
        return

    # Waiting for content for /write
    if chat_id in state.pending_write:
        path = state.pending_write.pop(chat_id)
        path_exp = os.path.expanduser(path)
        dir_name = os.path.dirname(path_exp)
        if dir_name:
            os.makedirs(dir_name, exist_ok=True)
        with open(path_exp, "w") as f:
            f.write(text)
        await update.message.reply_text(f"✅ File saved: `{path}`", parse_mode="Markdown")
        return

    # AI agent
    await update.message.reply_text("🤔 Processing...")
    reply = await ask_ai(text)

    if reply.startswith("EXEC:"):
        cmd = reply[5:].strip()
        await update.message.reply_text(f"⚙️ Executing: `{cmd}`", parse_mode="Markdown")
        output, code = run_cmd(cmd)
        await send_output(update, output, cmd)
        followup = await ask_ai(
            f"The command `{cmd}` returned:\n{output[:2000]}\n\nBriefly explain what this means.",
            include_history=False
        )
        await update.message.reply_text(f"📋 {followup}")

    elif reply.startswith("FILE:"):
        lines = reply[5:].split("\n", 1)
        if len(lines) == 2:
            path = os.path.expanduser(lines[0].strip())
            content = lines[1].strip()
            dir_name = os.path.dirname(path)
            if dir_name:
                os.makedirs(dir_name, exist_ok=True)
            with open(path, "w") as f:
                f.write(content)
            await update.message.reply_text(f"✅ File created: `{path}`", parse_mode="Markdown")
        else:
            await update.message.reply_text(reply)
    else:
        await update.message.reply_text(reply)


async def handle_document(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Handle document downloads."""
    if not is_allowed(update):
        return
    doc = update.message.document
    file = await ctx.bot.get_file(doc.file_id)
    save_path = os.path.expanduser(f"~/downloads/{doc.file_name}")
    os.makedirs(os.path.expanduser("~/downloads"), exist_ok=True)
    await file.download_to_drive(save_path)
    await update.message.reply_text(
        f"✅ Saved to `{save_path}`", parse_mode="Markdown"
    )
