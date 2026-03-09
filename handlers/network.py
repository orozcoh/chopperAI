"""
Network command handlers: /wifi, /ping, /nmap, /bandwidth
"""

import re
from telegram import Update
from telegram.ext import ContextTypes

from helpers import is_allowed, run_cmd
from .output import send_output


async def cmd_wifi(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """WiFi information."""
    if not is_allowed(update):
        return
    r1, _ = run_cmd("termux-wifi-connectioninfo 2>/dev/null || echo 'install termux-api'", timeout=8)
    r2, _ = run_cmd("ip addr show wlan0 2>/dev/null || ip addr", timeout=5)
    r3, _ = run_cmd("ip neigh", timeout=5)
    output = f"=== WiFi Info ===\n{r1}\n\n=== IP ===\n{r2}\n\n=== ARP (devices) ===\n{r3}"
    await send_output(update, output, "wifi")


async def cmd_ping(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Ping a host."""
    if not is_allowed(update):
        return
    host = ctx.args[0] if ctx.args else "8.8.8.8"
    if not re.match(r'^[a-zA-Z0-9.\-_]+$', host):
        await update.message.reply_text("❌ Invalid host")
        return
    await update.message.reply_text(f"🏓 Pinging {host}...")
    output, _ = run_cmd(f"ping -c 4 {host}", timeout=15)
    await send_output(update, output, f"ping {host}")


async def cmd_nmap(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Network scan with nmap."""
    if not is_allowed(update):
        return
    target = ctx.args[0] if ctx.args else "192.168.1.0/24"
    if not re.match(r'^[a-zA-Z0-9./\-]+$', target):
        await update.message.reply_text("❌ Invalid target")
        return
    await update.message.reply_text(f"🔍 Scanning {target}... (may take a while)")
    output, _ = run_cmd(f"nmap -sn {target}", timeout=120)
    await send_output(update, output, f"nmap {target}")


async def cmd_bandwidth(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Bandwidth speed test."""
    if not is_allowed(update):
        return
    await update.message.reply_text("📶 Measuring speed...")
    ua = "Mozilla/5.0 (Linux; Android 10; Mobile) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
    output, _ = run_cmd(
        f'wget --user-agent="{ua}" --output-document=/dev/null '
        "http://speedtest.ftp.otenet.gr/files/test1Mb.db 2>&1",
        timeout=30
    )
    await send_output(update, output, "bandwidth test")
