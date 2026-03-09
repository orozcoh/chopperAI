"""
Helper utilities for ChopperAI Bot.
"""

import logging
import re
import subprocess
from pathlib import Path

from config import LOG_FILE, RATE_LIMIT_MESSAGES, DANGEROUS_PATTERNS
import state


# ──────────────────────────────────────────
#  LOGGING
# ──────────────────────────────────────────
def setup_logging():
    """Setup file and console logging."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(LOG_FILE),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)


log = setup_logging()


# ──────────────────────────────────────────
#  AUTH & SECURITY
# ──────────────────────────────────────────
def is_allowed(update) -> bool:
    """Check if user is allowed to use the bot."""
    from config import ALLOWED_USER_ID
    return update.effective_user.id == ALLOWED_USER_ID


def check_rate_limit(user_id: int) -> bool:
    """Check if user is rate limited. Returns True if allowed."""
    import datetime

    now = datetime.datetime.now()
    minute_ago = now - datetime.timedelta(minutes=1)

    # Clean old timestamps and get current count
    if user_id in state.message_timestamps:
        state.message_timestamps[user_id] = [
            ts for ts in state.message_timestamps[user_id] if ts > minute_ago
        ]
        if len(state.message_timestamps[user_id]) >= RATE_LIMIT_MESSAGES:
            return False

    # Add current timestamp
    if user_id not in state.message_timestamps:
        state.message_timestamps[user_id] = []
    state.message_timestamps[user_id].append(now)
    return True


def is_dangerous_command(cmd: str) -> tuple:
    """Check if command matches dangerous patterns. Returns (is_dangerous, reason)."""
    for pattern in DANGEROUS_PATTERNS:
        if re.search(pattern, cmd, re.IGNORECASE):
            return (True, pattern.replace(r'^\s*', '').replace(r'\s+', ' '))
    return (False, None)


# ──────────────────────────────────────────
#  COMMAND EXECUTION
# ──────────────────────────────────────────
def run_cmd(cmd: str, timeout: int = 30, cwd: str = None, log_cmd: bool = True) -> tuple:
    """Execute command with optional logging."""
    if log_cmd:
        log.info(f"CMD: {cmd}")

    try:
        result = subprocess.run(
            cmd, shell=True, capture_output=True,
            text=True, timeout=timeout,
            cwd=cwd or str(Path.home())
        )
        out = (result.stdout + result.stderr).strip()
        return out or "(no output)", result.returncode
    except subprocess.TimeoutExpired:
        log.warning(f"TIMEOUT: {cmd}")
        return f"Timeout ({timeout}s)", -1
    except Exception as e:
        log.error(f"ERROR executing '{cmd}': {e}")
        return f"Error: {e}", -1
