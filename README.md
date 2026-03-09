# ChopperAI - Telegram Agent Bot

A powerful Telegram bot that provides full terminal access to your Android device via Termux, integrated with OpenRouter AI.

## Project Structure

```
chopperAI/
├── main.py             # Entry point
├── config.py           # Configuration & env loading
├── ai_client.py        # OpenRouter AI client
├── state.py            # Bot state management
├── helpers.py          # Utility functions
├── handlers/           # Command handlers
│   ├── __init__.py
│   ├── core.py         # /start, /help, /shell
│   ├── ai.py           # /ai, /resume, /full
│   ├── files.py        # /write, /download
│   ├── network.py      # /wifi, /ping, /nmap, /bandwidth
│   ├── background.py   # /bg, /jobs, /ps
│   ├── termux_api.py   # /battery, /camera, /location, /torch, /tts
│   ├── message.py      # Message processing
│   └── output.py       # Output formatting helpers
├── .env                # Environment variables (create from .env.example)
├── requirements.txt    # Python dependencies
└── README.md
```

## Installation

### On Termux (Android)

```bash
# Install Termux from F-Droid (not Play Store)
# Install Termux:API from F-Droid

pkg update && pkg upgrade -y
pkg install python nmap iproute2 termux-api git -y

# Clone or copy the project
cd /path/to/chopperAI

# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### On Desktop (Development)

```bash
# Clone repository
git clone <repository-url>
cd chopperAI

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Linux/Mac:
source .venv/bin/activate
# On Windows:
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Configuration

1. Create a `.env` file in the project root:

```env
TELEGRAM_TOKEN=your_telegram_bot_token
OPENROUTER_API_KEY=your_openrouter_api_key
TELEGRAM_ALLOWED_USER_ID=your_telegram_user_id
```

2. Get your credentials:
   - **TELEGRAM_TOKEN**: Create a bot via [@BotFather](https://t.me/BotFather) on Telegram
   - **OPENROUTER_API_KEY**: Get from [OpenRouter](https://openrouter.ai/keys)
   - **TELEGRAM_ALLOWED_USER_ID**: Your Telegram user ID (use @userinfobot to find it)

## Running the Bot

```bash
# Activate virtual environment first
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows

# Run the bot
python main.py
```

## Commands

| Command | Description |
|---------|-------------|
| `/start` | Welcome message and bot status |
| `/help` | Full command list |
| `/run <cmd>` | Execute bash command (e.g., `/run ls -la`) |
| `/shell` | Toggle interactive shell mode |
| `/bg <cmd>` | Run command in background |
| `/jobs` | View background processes |
| `/ps` | List active processes |
| `/write` | Create a file |
| `/download` | Receive file from Telegram |
| `/wifi` | WiFi info, IP, and ARP table |
| `/ping <host>` | Ping a host |
| `/nmap <network>` | Scan network (e.g., `/nmap 192.168.1.0/24`) |
| `/bandwidth` | Speed test |
| `/ai <message>` | Talk to AI |
| `/resume` | AI summarizes last long output |
| `/full` | View full output when summarized |
| `/battery` | Battery status |
| `/camera` | Capture photo |
| `/location` | Get GPS coordinates |
| `/torch on|off` | Toggle LED flashlight |
| `/storage` | Disk space info |
| `/tts <text>` | Text-to-speech |

## Requirements

- Python 3.11+
- Termux (for Android deployment)
- Termux:API app
- Telegram Bot Token
- OpenRouter API Key
