"""
Configuration and constants for ChopperAI Bot.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ──────────────────────────────────────────
#  API & AUTH CONFIG
# ──────────────────────────────────────────
LLM_MODEL = "openai/gpt-oss-120b"
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", LLM_MODEL)
ALLOWED_USER_ID = int(os.getenv("TELEGRAM_ALLOWED_USER_ID"))

# ──────────────────────────────────────────
#  LOGGING
# ──────────────────────────────────────────
LOG_FILE = os.path.expanduser("~/chopperai.log")

# ──────────────────────────────────────────
#  RATE LIMITING
# ──────────────────────────────────────────
RATE_LIMIT_MESSAGES = 10  # messages per minute

# ──────────────────────────────────────────
#  SECURITY - Dangerous command patterns
# ──────────────────────────────────────────
DANGEROUS_PATTERNS = [
    r'^\s*rm\s+-rf\s+',           # rm -rf (deletion)
    r'^\s*mkfs\.',                # filesystem creation
    r'^\s*dd\s+',                 # disk dump
    r'^\s*fdisk\s+',              # partition table
    r'^\s*sgdisk\s+',             # gpt partitioning
    r'^\s*nvme\s+',               # nvme commands
    r'^\s*flash_eraseall\s+',     # flash erase
    r'^\s*mtdparts\s+',           # mtd partitions
    r'^\s*su\s+',                 # get root
    r'^\s*sudo\s+',               # sudo commands
    r'^\s*chmod\s+777\s+',        # chmod 777
    r'^\s*chown\s+',              # chown changes
    r'^\s*mount\s+-o\s+.*rw\s+',  # mount read-write
    r'^\s*emerge\s+',             # package manager
    r'^\s*apt-get\s+',            # package manager
    r'^\s*pkg\s+uninstall\s+',    # package removal
    r';\s*rm\s+-rf\s+',           # chained deletion
    r'\|\s*rm\s+-rf\s+',          # piped deletion
]

# ──────────────────────────────────────────
#  AI SYSTEM PROMPT
# ──────────────────────────────────────────
SYSTEM_PROMPT = """You are Chopper, a terminal agent running on Termux (Android).
You have full access to the filesystem and can execute any bash command.
When the user asks you to do something:
- If you need to execute a command, respond ONLY with: EXEC: <command>
- If you need to create a file, respond with: FILE: <path>\n<content>
- If it's a normal question or conversation, respond normally
- If the output is very long, summarize it clearly and helpfully
- Always speak in the user's language
- Be concise and direct"""

# ──────────────────────────────────────────
#  BOT COMMANDS LIST
# ──────────────────────────────────────────
BOT_COMMANDS = [
    ("start",     "Welcome and bot status"),
    ("help",      "Full command list"),
    ("run",       "Execute bash command  e.g.: /run ls -la"),
    ("shell",     "Interactive console mode (toggle)"),
    ("bg",        "Run in background  e.g.: /bg ping google.com"),
    ("jobs",      "View background processes"),
    ("ps",        "List active processes"),
    ("write",     "Create file (send content afterwards)"),
    ("download",  "Receive file from phone via Telegram"),
    ("wifi",      "WiFi info, IP and network devices (ARP)"),
    ("ping",      "Ping a host  e.g.: /ping 8.8.8.8"),
    ("nmap",      "Scan network  e.g.: /nmap 192.168.1.0/24"),
    ("bandwidth", "Download speed test"),
    ("ai",        "Talk to AI  e.g.: /ai how's memory?"),
    ("resume",    "AI summarizes last long output"),
    ("full",      "View full output when summarized"),
    ("battery",   "Battery status"),
    ("camera",    "Capture photo (back camera)"),
    ("location",  "Get GPS coordinates"),
    ("torch",     "LED flashlight  e.g.: /torch on|off"),
    ("storage",   "Disk space info"),
    ("tts",       "Text-to-speech  e.g.: /tts hello world"),
]
