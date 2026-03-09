"""
File command handlers: /write, /download
"""

import os
from telegram import Update
from telegram.ext import ContextTypes

import state
from helpers import is_allowed


async def cmd_write(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Start writing a file."""
    if not is_allowed(update):
        return
    if not ctx.args:
        await update.message.reply_text("Usage: /write `<path/file.txt>`", parse_mode="Markdown")
        return
    path = " ".join(ctx.args)
    state.pending_write[update.effective_chat.id] = path
    await update.message.reply_text(
        f"📝 Send content for `{path}` in the next message.",
        parse_mode="Markdown"
    )


async def cmd_download(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Download a file from the device."""
    if not is_allowed(update):
        return
    if not ctx.args:
        await update.message.reply_text("Usage: /download `<file>`", parse_mode="Markdown")
        return
    path = os.path.expanduser(" ".join(ctx.args))
    if not os.path.exists(path):
        await update.message.reply_text(f"❌ Does not exist: `{path}`", parse_mode="Markdown")
        return
    await update.message.reply_text(f"📤 Sending `{path}`...", parse_mode="Markdown")
    with open(path, "rb") as f:
        await update.message.reply_document(document=f, filename=os.path.basename(path))
