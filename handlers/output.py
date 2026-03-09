"""
Output helper for handlers.
"""

from telegram import Update

import state
from ai_client import ask_ai


async def send_output(update: Update, output: str, cmd: str = "", summarize: bool = True):
    """Send output to user, auto-summarizing if too long."""
    lines = output.split('\n')
    is_long = len(lines) > 25

    # Store outputs
    state.last_output = output
    state.last_raw_output = output

    if is_long and summarize:
        # Auto-summarize long output
        state.last_was_summarized = True
        header = f"`{cmd}`\n" if cmd else ""
        await update.message.reply_text(f"{header}📊 Long output ({len(lines)} lines), summarizing...", parse_mode="Markdown")

        prompt = f"Summarize this terminal output clearly and concisely. Highlight the most important points:\n\n{output[:4000]}"
        summary = await ask_ai(prompt, include_history=False)
        await update.message.reply_text(f"📋 *Summary:*\n{summary}\n\n_Use /full to see full output._", parse_mode="Markdown")
    else:
        # Short output - send as is
        state.last_was_summarized = False
        header = f"`{cmd}`\n" if cmd else ""
        msg = f"{header}```\n{output}\n```"
        if len(msg) > 4096:
            chunks = [output[i:i+3500] for i in range(0, len(output), 3500)]
            for i, chunk in enumerate(chunks):
                part = f"```\n{chunk}\n```"
                if i == 0 and header:
                    part = header + part
                await update.message.reply_text(part, parse_mode="Markdown")
            await update.message.reply_text(
                f"Long output ({len(chunks)} parts). Use /resume for AI summary."
            )
        else:
            await update.message.reply_text(msg, parse_mode="Markdown")
