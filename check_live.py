import asyncio
import os
import sys
from datetime import datetime, timezone

import requests
from TikTokLive import TikTokLiveClient

SITE_UPDATE_URL = os.environ.get("SITE_UPDATE_URL", "").strip()
TIKTOK_UPDATE_TOKEN = os.environ.get("TIKTOK_UPDATE_TOKEN", "").strip()
HEADERS = {"X-Tiktok-Token": TIKTOK_UPDATE_TOKEN}


def get_configured_username() -> str:
    """Liest den aktuellen TikTok-Namen geschützt aus dem CMS aus."""
    response = requests.get(SITE_UPDATE_URL, headers=HEADERS, timeout=20)
    response.raise_for_status()
    data = response.json()

    username = str(data.get("username", "")).strip().lstrip("@")
    if not username:
        raise RuntimeError("Das CMS hat keinen TikTok-Benutzernamen geliefert.")
    return username


async def get_live_status(username: str) -> bool:
    client = TikTokLiveClient(unique_id=username)
    try:
        return bool(await client.is_live())
    finally:
        try:
            await client.web.close()
        except Exception:
            pass


def main() -> int:
    if not SITE_UPDATE_URL or not TIKTOK_UPDATE_TOKEN:
        print("Fehler: SITE_UPDATE_URL oder TIKTOK_UPDATE_TOKEN fehlt.", file=sys.stderr)
        return 2

    try:
        username = get_configured_username()
        print(f"Prüfe TikTok-Account aus dem CMS: @{username}")
    except Exception as exc:
        print(f"Benutzername konnte nicht aus dem CMS gelesen werden: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1

    try:
        is_live = asyncio.run(get_live_status(username))
    except Exception as exc:
        # Bei TikTok-Fehler keinen falschen OFFLINE-Status übertragen.
        print(f"TikTok-Abfrage fehlgeschlagen: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1

    payload = {
        "username": username,
        "is_live": is_live,
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }

    try:
        response = requests.post(
            SITE_UPDATE_URL,
            json=payload,
            headers=HEADERS,
            timeout=25,
        )
        response.raise_for_status()
        print(f"TikTok @{username}: {'LIVE' if is_live else 'OFFLINE'}")
        print(f"STRATO-Antwort: {response.text}")
    except requests.RequestException as exc:
        print(f"Übertragung an STRATO fehlgeschlagen: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
