"""
Handlers package - register all command handlers.
"""

from telegram.ext import CommandHandler, MessageHandler, filters

from .core import cmd_start, cmd_help, cmd_run, cmd_shell
from .files import cmd_write, cmd_download
from .network import cmd_wifi, cmd_ping, cmd_nmap, cmd_bandwidth
from .background import cmd_ps, cmd_bg, cmd_jobs
from .ai import cmd_ai, cmd_resume, cmd_full
from .termux_api import cmd_battery, cmd_camera, cmd_location, cmd_torch, cmd_storage, cmd_tts
from .message import handle_message, handle_document


def register_handlers(app):
    """Register all command handlers with the application."""
    # Core commands
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(CommandHandler("run", cmd_run))
    app.add_handler(CommandHandler("shell", cmd_shell))

    # File commands
    app.add_handler(CommandHandler("write", cmd_write))
    app.add_handler(CommandHandler("download", cmd_download))

    # Network commands
    app.add_handler(CommandHandler("ps", cmd_ps))
    app.add_handler(CommandHandler("wifi", cmd_wifi))
    app.add_handler(CommandHandler("ping", cmd_ping))
    app.add_handler(CommandHandler("nmap", cmd_nmap))
    app.add_handler(CommandHandler("bandwidth", cmd_bandwidth))

    # Background jobs
    app.add_handler(CommandHandler("bg", cmd_bg))
    app.add_handler(CommandHandler("jobs", cmd_jobs))

    # AI commands
    app.add_handler(CommandHandler("ai", cmd_ai))
    app.add_handler(CommandHandler("resume", cmd_resume))
    app.add_handler(CommandHandler("full", cmd_full))

    # Termux-API commands
    app.add_handler(CommandHandler("battery", cmd_battery))
    app.add_handler(CommandHandler("camera", cmd_camera))
    app.add_handler(CommandHandler("location", cmd_location))
    app.add_handler(CommandHandler("torch", cmd_torch))
    app.add_handler(CommandHandler("storage", cmd_storage))
    app.add_handler(CommandHandler("tts", cmd_tts))

    # Message and document handlers
    app.add_handler(MessageHandler(filters.Document.ALL, handle_message))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
