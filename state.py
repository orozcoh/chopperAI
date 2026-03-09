"""
Global state management for ChopperAI Bot.
"""

# ──────────────────────────────────────────
#  OUTPUT STATE
# ──────────────────────────────────────────
last_output = ""
last_raw_output = ""  # Full output when summarized
last_was_summarized = False

# ──────────────────────────────────────────
#  BACKGROUND JOBS
# ──────────────────────────────────────────
bg_jobs = {}

# ──────────────────────────────────────────
#  SHELL MODE
# ──────────────────────────────────────────
shell_mode = {}

# ──────────────────────────────────────────
#  PENDING FILE WRITES
# ──────────────────────────────────────────
pending_write = {}

# ──────────────────────────────────────────
#  AI CONVERSATION HISTORY
# ──────────────────────────────────────────
conversation_history = []

# ──────────────────────────────────────────
#  RATE LIMITING STATE
# ──────────────────────────────────────────
message_timestamps = {}
