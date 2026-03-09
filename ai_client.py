"""
AI client for OpenRouter integration.
"""

import asyncio
import requests

from config import OPENROUTER_MODEL, OPENROUTER_API_KEY, SYSTEM_PROMPT
import state


async def ask_ai(prompt: str, include_history: bool = True) -> str:
    """Send a prompt to the AI and get a response."""

    if include_history:
        state.conversation_history.append({"role": "user", "content": prompt})
        messages = state.conversation_history[-20:]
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
        response.raise_for_status()
        data = response.json()
        if "choices" not in data or not data["choices"]:
            reply = f"Error: API response invalid. Response: {data}"
        else:
            reply = data["choices"][0]["message"]["content"]
    except requests.exceptions.HTTPError as e:
        reply = f"HTTP Error ({response.status_code}): {e}\nResponse: {response.text}"
    except requests.exceptions.RequestException as e:
        reply = f"Connection error: {e}"
    except Exception as e:
        reply = f"Error calling AI: {e}"

    if include_history:
        state.conversation_history.append({"role": "assistant", "content": reply})

    return reply
