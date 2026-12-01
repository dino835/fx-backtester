"""Send a Telegram message. Never log or raise the bot token."""
from __future__ import annotations
import json
import os
import urllib.error
import urllib.request

API = "https://api.telegram.org/bot{token}/sendMessage"


class TelegramError(RuntimeError):
    pass


def _redact(text: str, token: str) -> str:
    if not token:
        return text
    return text.replace(token, "[redacted]")


def send_message(text: str, token: str | None = None, chat_id: str | None = None, timeout: int = 20) -> dict:
    token = token or os.environ.get("TELEGRAM_BOT_TOKEN") or ""
    chat_id = chat_id or os.environ.get("TELEGRAM_CHAT_ID") or ""
    if not token or not chat_id:
        raise TelegramError("TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID must be set")
    url = API.format(token=token)
    body = json.dumps({
        "chat_id": chat_id,
        "text": text,
        "disable_web_page_preview": True,
    }).encode()
    req = urllib.request.Request(url, data=body, method="POST",
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace") if e.fp else str(e)
        raise TelegramError(_redact(f"HTTP {e.code}: {detail[:200]}", token)) from None
    except Exception as e:
        raise TelegramError(_redact(f"{type(e).__name__}: {e}", token)) from None
    try:
        data = json.loads(raw)
    except Exception:
        raise TelegramError("Telegram returned a non-JSON body") from None
    if not data.get("ok"):
        raise TelegramError(_redact(f"Telegram ok=false: {raw[:200]}", token))
    return data
