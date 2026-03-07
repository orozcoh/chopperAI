#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════╗
║       TERMUX AGENT BOT — Telegram + OpenRouter       ║
║                                                      ║
║  Instalación:                                        ║
║    pip install python-telegram-bot requests          ║
║                                                      ║
║  Configuración:                                      ║
║    Edita las variables de la sección CONFIG          ║
║                                                      ║
║  Uso:                                                ║
║    python termux_agent_bot.py                        ║
╚══════════════════════════════════════════════════════╝

COMANDOS DE TELEGRAM:
  /start         — bienvenida
  /help          — lista de comandos
  /run <cmd>     — ejecuta comando bash
  /shell         — abre sesión interactiva
  /write <file>  — crea archivo (luego manda el contenido)
  /download <f>  — descarga archivo del teléfono
  /ps            — procesos corriendo
  /wifi          — info de red WiFi
  /ping <host>   — ping
  /nmap <target> — escaneo de red
  /bandwidth     — test de velocidad
  /ai <mensaje>  — habla con la IA directamente
  /resume        — IA resume el último output largo
  /bg <cmd>      — ejecuta en background
  /jobs          — lista jobs en background

Usa /run para comandos simples: ls, cat, mkdir, rm, kill
"""

import os
import re
import subprocess
import datetime
import asyncio
import requests
from pathlib import Path
from dotenv import load_dotenv

from telegram import Update
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    filters, ContextTypes,
)

# Load environment variables from .env file
load_dotenv()

# ──────────────────────────────────────────
#  CONFIG — loaded from .env file
# ──────────────────────────────────────────
LLM_MODEL = "openai/gpt-oss-120b"  # Modelo por defecto para OpenRouter
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", LLM_MODEL)
ALLOWED_USER_ID = int(os.getenv("TELEGRAM_ALLOWED_USER_ID"))

# Modelos populares en OpenRouter:
#   anthropic/claude-3.5-haiku        (rápido y barato)
#   anthropic/claude-3.5-sonnet       (más capaz)
#   google/gemini-flash-1.5           (muy barato)
#   meta-llama/llama-3.1-8b-instruct  (gratis)
#   openai/gpt-4o-mini                (balanceado)

# ──────────────────────────────────────────
#  ESTADO GLOBAL
# ──────────────────────────────────────────
last_output = ""
bg_jobs = {}
shell_mode = {}
pending_write = {}
conversation_history = []

SYSTEM_PROMPT = """Eres un agente de terminal corriendo en Termux (Android).
Tienes acceso completo al sistema de archivos y puedes ejecutar cualquier comando bash.
Cuando el usuario te pide hacer algo:
- Si necesitas ejecutar un comando, responde SOLO con: EXEC: <comando>
- Si necesitas crear un archivo, responde con: FILE: <ruta>\n<contenido>
- Si es una pregunta o conversación normal, responde normalmente
- Si el output es muy largo, resúmelo de forma clara y útil
- Habla siempre en el idioma del usuario
- Eres conciso y directo"""

# ──────────────────────────────────────────
#  HELPERS
# ──────────────────────────────────────────

def is_allowed(update: Update) -> bool:
    return update.effective_user.id == ALLOWED_USER_ID

def run_cmd(cmd: str, timeout: int = 30, cwd: str = None) -> tuple:
    try:
        result = subprocess.run(
            cmd, shell=True, capture_output=True,
            text=True, timeout=timeout,
            cwd=cwd or str(Path.home())
        )
        out = (result.stdout + result.stderr).strip()
        return out or "(sin output)", result.returncode
    except subprocess.TimeoutExpired:
        return f"Timeout ({timeout}s)", -1
    except Exception as e:
        return f"Error: {e}", -1

async def send_output(update: Update, output: str, cmd: str = ""):
    global last_output
    last_output = output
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
            f"Output largo ({len(chunks)} partes). Usa /resume para resumen con IA."
        )
    else:
        await update.message.reply_text(msg, parse_mode="Markdown")

async def ask_ai(prompt: str, include_history: bool = True) -> str:
    global conversation_history

    if include_history:
        conversation_history.append({"role": "user", "content": prompt})
        messages = conversation_history[-20:]
    else:
        messages = [{"role": "user", "content": prompt}]

    payload = {
        "model": OPENROUTER_MODEL,
        "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + messages,
        "max_tokens": 1024,
    }
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "termux-agent-bot",
    }

    loop = asyncio.get_event_loop()
    try:
        response = await loop.run_in_executor(
            None,
            lambda: requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                json=payload, headers=headers, timeout=30
            )
        )
        data = response.json()
        reply = data["choices"][0]["message"]["content"]
    except Exception as e:
        reply = f"Error llamando a la IA: {e}"

    if include_history:
        conversation_history.append({"role": "assistant", "content": reply})

    return reply

# ──────────────────────────────────────────
#  COMANDOS
# ──────────────────────────────────────────

async def cmd_start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update): return
    await update.message.reply_text(
        "🤖 *Termux Agent Bot* activo\n\n"
        f"Modelo: `{OPENROUTER_MODEL}`\n\n"
        "Tengo acceso completo al teléfono.\n"
        "Usa /help o escríbeme en lenguaje natural.",
        parse_mode="Markdown"
    )

async def cmd_help(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update): return
    await update.message.reply_text("""
🤖 *Termux Agent Bot*

*Ejecución:*
/run `<cmd>` — ejecuta comando bash
/shell — modo consola interactiva
/bg `<cmd>` — ejecuta en background
/jobs — ver procesos background
/ps — listar procesos

*Archivos:*
/write `<file>` — crear archivo (interactivo)
/download `<file>` — recibir archivo por Telegram

*Red:*
/wifi — info WiFi y ARP
/ping `<host>` — ping
/nmap `<target>` — escaneo de red
/bandwidth — test velocidad

*IA:*
/ai `<mensaje>` — hablar con la IA
/resume — resumir último output largo

*Tips:* Usa `/run` para comandos simples:
`/run ls -la`, `/run cat file.txt`, `/run mkdir -p dir`,
`/run rm -rf path`, `/run kill 1234`

*Escribe en lenguaje natural* y el agente decide qué hacer.
""", parse_mode="Markdown")

async def cmd_run(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update): return
    cmd = " ".join(ctx.args)
    if not cmd:
        await update.message.reply_text("Uso: /run `<comando>`", parse_mode="Markdown")
        return
    await update.message.reply_text("⚙️ Ejecutando...")
    output, code = run_cmd(cmd)
    emoji = "✅" if code == 0 else "⚠️"
    await send_output(update, output, f"{emoji} {cmd}")

async def cmd_shell(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update): return
    chat_id = update.effective_chat.id
    shell_mode[chat_id] = not shell_mode.get(chat_id, False)
    if shell_mode[chat_id]:
        await update.message.reply_text(
            "🐚 *Modo shell activo*\nEscribe comandos directamente.\nEscribe `exit` para salir.",
            parse_mode="Markdown"
        )
    else:
        await update.message.reply_text("🐚 Modo shell desactivado.")

async def cmd_write(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update): return
    if not ctx.args:
        await update.message.reply_text("Uso: /write `<ruta/archivo.txt>`", parse_mode="Markdown")
        return
    path = " ".join(ctx.args)
    pending_write[update.effective_chat.id] = path
    await update.message.reply_text(
        f"📝 Manda el contenido para `{path}` en el siguiente mensaje.",
        parse_mode="Markdown"
    )

async def cmd_download(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update): return
    if not ctx.args:
        await update.message.reply_text("Uso: /download `<archivo>`", parse_mode="Markdown")
        return
    path = os.path.expanduser(" ".join(ctx.args))
    if not os.path.exists(path):
        await update.message.reply_text(f"❌ No existe: `{path}`", parse_mode="Markdown")
        return
    await update.message.reply_text(f"📤 Enviando `{path}`...", parse_mode="Markdown")
    with open(path, "rb") as f:
        await update.message.reply_document(document=f, filename=os.path.basename(path))

async def cmd_ps(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update): return
    output, _ = run_cmd("ps aux | head -30")
    await send_output(update, output, "ps aux")

async def cmd_wifi(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update): return
    r1, _ = run_cmd("termux-wifi-connectioninfo 2>/dev/null || echo 'instala termux-api'", timeout=8)
    r2, _ = run_cmd("ip addr show wlan0 2>/dev/null || ip addr", timeout=5)
    r3, _ = run_cmd("ip neigh", timeout=5)
    output = f"=== WiFi Info ===\n{r1}\n\n=== IP ===\n{r2}\n\n=== ARP (dispositivos) ===\n{r3}"
    await send_output(update, output, "wifi")

async def cmd_ping(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update): return
    host = ctx.args[0] if ctx.args else "8.8.8.8"
    if not re.match(r'^[a-zA-Z0-9.\-_]+$', host):
        await update.message.reply_text("❌ Host inválido")
        return
    await update.message.reply_text(f"🏓 Pinging {host}...")
    output, _ = run_cmd(f"ping -c 4 {host}", timeout=15)
    await send_output(update, output, f"ping {host}")

async def cmd_nmap(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update): return
    target = ctx.args[0] if ctx.args else "192.168.1.0/24"
    if not re.match(r'^[a-zA-Z0-9./\-]+$', target):
        await update.message.reply_text("❌ Target inválido")
        return
    await update.message.reply_text(f"🔍 Escaneando {target}... (puede tardar)")
    output, _ = run_cmd(f"nmap -sn {target}", timeout=120)
    await send_output(update, output, f"nmap {target}")

async def cmd_bandwidth(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update): return
    await update.message.reply_text("📶 Midiendo velocidad...")
    ua = "Mozilla/5.0 (Linux; Android 10; Mobile) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
    output, _ = run_cmd(
        f'wget --user-agent="{ua}" --output-document=/dev/null '
        "http://speedtest.ftp.otenet.gr/files/test1Mb.db 2>&1",
        timeout=30
    )
    await send_output(update, output, "bandwidth test")

async def cmd_bg(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update): return
    cmd = " ".join(ctx.args)
    if not cmd:
        await update.message.reply_text("Uso: /bg `<comando>`", parse_mode="Markdown")
        return
    proc = subprocess.Popen(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    job_id = len(bg_jobs) + 1
    bg_jobs[job_id] = {"cmd": cmd, "pid": proc.pid, "proc": proc,
                       "start": datetime.datetime.now().strftime("%H:%M:%S")}
    await update.message.reply_text(
        f"⚙️ Job #{job_id} iniciado\nPID: `{proc.pid}`\nCmd: `{cmd}`",
        parse_mode="Markdown"
    )

async def cmd_jobs(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update): return
    if not bg_jobs:
        await update.message.reply_text("No hay jobs en background.")
        return
    lines = []
    for jid, job in bg_jobs.items():
        status = "🟢 corriendo" if job["proc"].poll() is None else "🔴 terminado"
        lines.append(f"#{jid} PID:{job['pid']} {status} [{job['start']}]\n   `{job['cmd']}`")
    await update.message.reply_text("\n\n".join(lines), parse_mode="Markdown")

async def cmd_ai(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update): return
    prompt = " ".join(ctx.args)
    if not prompt:
        await update.message.reply_text("Uso: /ai `<mensaje>`", parse_mode="Markdown")
        return
    await update.message.reply_text("🤔 Pensando...")
    reply = await ask_ai(prompt)
    await update.message.reply_text(reply)

async def cmd_resume(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update): return
    if not last_output:
        await update.message.reply_text("No hay output reciente para resumir.")
        return
    await update.message.reply_text("🤔 Resumiendo con IA...")
    prompt = f"Resume este output de terminal de forma clara y concisa. Destaca lo más importante:\n\n{last_output[:4000]}"
    reply = await ask_ai(prompt, include_history=False)
    await update.message.reply_text(f"📋 *Resumen:*\n{reply}", parse_mode="Markdown")

# ──────────────────────────────────────────
#  MANEJADOR DE MENSAJES
# ──────────────────────────────────────────

async def handle_message(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update): return
    chat_id = update.effective_chat.id
    text = update.message.text.strip()

    # Modo shell interactivo
    if shell_mode.get(chat_id):
        if text.lower() == "exit":
            shell_mode[chat_id] = False
            await update.message.reply_text("🐚 Saliendo del modo shell.")
            return
        output, code = run_cmd(text)
        emoji = "✅" if code == 0 else "⚠️"
        await send_output(update, output, f"{emoji} {text}")
        return

    # Esperando contenido para /write
    if chat_id in pending_write:
        path = pending_write.pop(chat_id)
        path_exp = os.path.expanduser(path)
        dir_name = os.path.dirname(path_exp)
        if dir_name:
            os.makedirs(dir_name, exist_ok=True)
        with open(path_exp, "w") as f:
            f.write(text)
        await update.message.reply_text(f"✅ Archivo guardado: `{path}`", parse_mode="Markdown")
        return

    # Agente IA
    await update.message.reply_text("🤔 Procesando...")
    reply = await ask_ai(text)

    if reply.startswith("EXEC:"):
        cmd = reply[5:].strip()
        await update.message.reply_text(f"⚙️ Ejecutando: `{cmd}`", parse_mode="Markdown")
        output, code = run_cmd(cmd)
        await send_output(update, output, cmd)
        followup = await ask_ai(
            f"El comando `{cmd}` devolvió:\n{output[:2000]}\n\nExplica brevemente qué significa.",
            include_history=False
        )
        await update.message.reply_text(f"📋 {followup}")

    elif reply.startswith("FILE:"):
        lines = reply[5:].split("\n", 1)
        if len(lines) == 2:
            path = os.path.expanduser(lines[0].strip())
            content = lines[1].strip()
            dir_name = os.path.dirname(path)
            if dir_name:
                os.makedirs(dir_name, exist_ok=True)
            with open(path, "w") as f:
                f.write(content)
            await update.message.reply_text(f"✅ Archivo creado: `{path}`", parse_mode="Markdown")
        else:
            await update.message.reply_text(reply)
    else:
        await update.message.reply_text(reply)

async def handle_document(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update): return
    doc = update.message.document
    file = await ctx.bot.get_file(doc.file_id)
    save_path = os.path.expanduser(f"~/downloads/{doc.file_name}")
    os.makedirs(os.path.expanduser("~/downloads"), exist_ok=True)
    await file.download_to_drive(save_path)
    await update.message.reply_text(
        f"✅ Guardado en `{save_path}`", parse_mode="Markdown"
    )

# ──────────────────────────────────────────
#  MAIN
# ──────────────────────────────────────────

# Lista de comandos para registrar en Telegram (aparecen al escribir "/")
BOT_COMMANDS = [
    ("start",     "Bienvenida y estado del bot"),
    ("help",      "Lista completa de comandos"),
    ("run",       "Ejecutar comando bash  ej: /run ls -la"),
    ("shell",     "Modo consola interactiva (toggle)"),
    ("bg",        "Ejecutar en background  ej: /bg ping google.com"),
    ("jobs",      "Ver procesos en background"),
    ("ps",        "Listar procesos activos"),
    ("write",     "Crear archivo (manda el contenido después)"),
    ("download",  "Recibir archivo del teléfono por Telegram"),
    ("wifi",      "Info WiFi, IP y dispositivos en la red (ARP)"),
    ("ping",      "Ping a un host  ej: /ping 8.8.8.8"),
    ("nmap",      "Escanear red  ej: /nmap 192.168.1.0/24"),
    ("bandwidth", "Test de velocidad de descarga"),
    ("ai",        "Hablar con la IA  ej: /ai cómo va la memoria?"),
    ("resume",    "IA resume el último output largo"),
]

async def post_init(app):
    """Se ejecuta al arrancar — registra los comandos en BotFather automáticamente."""
    from telegram import BotCommand
    commands = [BotCommand(cmd, desc) for cmd, desc in BOT_COMMANDS]
    await app.bot.set_my_commands(commands)
    print(f"✅ {len(commands)} comandos registrados en Telegram")

def main():
    print(f"\n🤖 ChopperAI iniciando...\n   Modelo: {OPENROUTER_MODEL}\n")
    app = (
        Application.builder()
        .token(TELEGRAM_TOKEN)
        .post_init(post_init)
        .build()
    )
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(CommandHandler("run", cmd_run))
    app.add_handler(CommandHandler("shell", cmd_shell))
    app.add_handler(CommandHandler("write", cmd_write))
    app.add_handler(CommandHandler("download", cmd_download))
    app.add_handler(CommandHandler("ps", cmd_ps))
    app.add_handler(CommandHandler("wifi", cmd_wifi))
    app.add_handler(CommandHandler("ping", cmd_ping))
    app.add_handler(CommandHandler("nmap", cmd_nmap))
    app.add_handler(CommandHandler("bandwidth", cmd_bandwidth))
    app.add_handler(CommandHandler("bg", cmd_bg))
    app.add_handler(CommandHandler("jobs", cmd_jobs))
    app.add_handler(CommandHandler("ai", cmd_ai))
    app.add_handler(CommandHandler("resume", cmd_resume))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("✅ Bot activo. Esperando mensajes...\n")
    app.run_polling()

if __name__ == "__main__":
    main()