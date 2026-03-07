# ChopperAI - Telegram Agent Bot

A powerful Telegram bot that provides full terminal access to your Android device via Termux, integrated with OpenRouter AI.

## Installation

1. **Install Termux** from F-Droid (not Play Store)
2. **Install Termux:API** from F-Droid (separate app)


## Dependencies (Alternative: without venv)
```bash
pkg update && pkg upgrade -y
pkg install python nmap iproute2 termux-api -y

# Create virtual environment
python -m venv .venv
# Activate virtual environment
source .venv/bin/activate  # On Linux/Mac/Termux
# OR
.venv\Scripts\activate     # On Windows

# Install dependencies in virtual environment
pip install -r requirements.txt
```

## Configuration
1. Create `.env` file with your credentials:
   ```
   TELEGRAM_TOKEN=your_telegram_bot_token
   OPENROUTER_API_KEY=your_openrouter_api_key  
   TELEGRAM_ALLOWED_USER_ID=your_telegram_user_id
   ```
2. Run: `python ~/agents/chopperAI.py`

## Features
- Full bash command execution (`/run`, `/shell`)
- File management (`/ls`, `/cat`, `/write`, `/rm`)
- Network tools (`/wifi`, `/ping`, `/nmap`, `/bandwidth`)
- AI integration with OpenRouter (`/ai`, `/resume`)
- Background job management (`/bg`, `/jobs`)