"""
AI command handlers: /ai, /resume, /full
"""

from telegram import Update
from telegram.ext import ContextTypes

import state
from helpers import is_allowed
from ai_client import ask_ai
from .output import send_output


async def cmd_ai(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Chat with AI."""
    if not is_allowed(update):
        return
    prompt = " ".join(ctx.args)
    if not prompt:
        await update.message.reply_text("Usage: /ai `<message>`", parse_mode="Markdown")
        return
    await update.message.reply_text("🤔 Thinking...")
    reply = await ask_ai(prompt)
    await update.message.reply_text(reply)


async def cmd_resume(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Summarize last output with AI."""
    if not is_allowed(update):
        return
    if not state.last_output:
        await update.message.reply_text("No recent output to summarize.")
        return
    await update.message.reply_text("🤔 Summarizing with AI...")
    prompt = f"Summarize this terminal output clearly and concisely. Highlight the most important points:\n\n{state.last_output[:4000]}"
    reply = await ask_ai(prompt, include_history=False)
    await update.message.reply_text(f"📋 *Summary:*\n{reply}", parse_mode="Markdown")


async def cmd_full(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Show full output if it was summarized."""
    if not is_allowed(update):
        return
    if not state.last_raw_output:
        await update.message.reply_text("No recent output.")
        return
    if not state.last_was_summarized:
        await update.message.reply_text("Last output was already shown in full.")
        return
    # Send full output in chunks
    output = state.last_raw_output
    lines = output.split('\n')
    header = f"📋 Full output ({len(lines)} lines):\n"
    msg = f"{header}```\n{output}\n```"
    if len(msg) > 4096:
        chunks = [output[i:i+3500] for i in range(0, len(output), 3500)]
        for i, chunk in enumerate(chunks):
            part = f"```\n{chunk}\n```"
            if i == 0:
                part = header + part
            await update.message.reply_text(part, parse_mode="Markdown")
    else:
        await update.message.reply_text(msg, parse_mode="Markdown")
