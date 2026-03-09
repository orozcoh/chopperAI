"""
Termux-API command handlers: /battery, /camera, /location, /torch, /storage, /tts
"""

import datetime
from telegram import Update
from telegram.ext import ContextTypes

from helpers import is_allowed, run_cmd
from .output import send_output


async def cmd_battery(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Get battery information."""
    if not is_allowed(update):
        return
    output, _ = run_cmd("termux-battery-status 2>/dev/null || echo 'install termux-api'")
    await send_output(update, output, "battery status")


async def cmd_camera(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Capture photo with back camera."""
    if not is_allowed(update):
        return
    await update.message.reply_text("📸 Capturing photo...")
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    save_path = f"~/captures/photo_{timestamp}.jpg"
    output, code = run_cmd(f"termux-camera-photo -c 0 {save_path} 2>/dev/null")
    if code == 0:
        await update.message.reply_text(f"✅ Photo saved to `{save_path}`", parse_mode="Markdown")
    else:
        await update.message.reply_text(f"❌ Error: `{output}`", parse_mode="Markdown")


async def cmd_location(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Get current location."""
    if not is_allowed(update):
        return
    output, _ = run_cmd("termux-location 2>/dev/null || echo 'install termux-api'")
    await send_output(update, output, "location")


async def cmd_torch(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Toggle torch - usage: /torch <on|off>"""
    if not is_allowed(update):
        return
    state = ctx.args[0] if ctx.args else "toggle"
    output, code = run_cmd(f"termux-torch {state} 2>/dev/null")
    emoji = "✅" if code == 0 else "⚠️"
    await update.message.reply_text(f"{emoji} Torch {state}: `{output}`", parse_mode="Markdown")


async def cmd_storage(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Get storage information."""
    if not is_allowed(update):
        return
    output, _ = run_cmd("df -h /data /sdcard 2>/dev/null || df -h")
    await send_output(update, output, "storage")


async def cmd_tts(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Text to speech - usage: /tts <text>"""
    if not is_allowed(update):
        return
    if not ctx.args:
        await update.message.reply_text("Usage: /tts `<text>`", parse_mode="Markdown")
        return
    text = " ".join(ctx.args)
    output, code = run_cmd(f'termux-tts-speak "{text}" 2>/dev/null')
    emoji = "✅" if code == 0 else "⚠️"
    await update.message.reply_text(f"{emoji} TTS: `{output}`", parse_mode="Markdown")
