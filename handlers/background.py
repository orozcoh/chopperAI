"""
Background job handlers: /bg, /jobs, /ps
"""

import subprocess
import datetime
from telegram import Update
from telegram.ext import ContextTypes

import state
from helpers import is_allowed, run_cmd
from .output import send_output


async def cmd_ps(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """List running processes."""
    if not is_allowed(update):
        return
    output, _ = run_cmd("ps aux | head -30")
    await send_output(update, output, "ps aux")


async def cmd_bg(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Run command in background."""
    if not is_allowed(update):
        return
    cmd = " ".join(ctx.args)
    if not cmd:
        await update.message.reply_text("Usage: /bg `<command>`", parse_mode="Markdown")
        return
    proc = subprocess.Popen(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    job_id = len(state.bg_jobs) + 1
    state.bg_jobs[job_id] = {"cmd": cmd, "pid": proc.pid, "proc": proc,
                             "start": datetime.datetime.now().strftime("%H:%M:%S")}
    await update.message.reply_text(
        f"⚙️ Job #{job_id} started\nPID: `{proc.pid}`\nCmd: `{cmd}`",
        parse_mode="Markdown"
    )


async def cmd_jobs(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """List background jobs."""
    if not is_allowed(update):
        return
    if not state.bg_jobs:
        await update.message.reply_text("No background jobs.")
        return
    lines = []
    for jid, job in state.bg_jobs.items():
        status = "🟢 running" if job["proc"].poll() is None else "🔴 finished"
        lines.append(f"#{jid} PID:{job['pid']} {status} [{job['start']}]\n   `{job['cmd']}`")
    await update.message.reply_text("\n\n".join(lines), parse_mode="Markdown")
