import asyncio
import os
import sys
from datetime import datetime, timezone

import requests
from TikTokLive import TikTokLiveClient

USERNAME = os.environ.get("TIKTOK_USERNAME", "nalolorec").lstrip("@")
SITE_UPDATE_URL = os.environ.get("SITE_UPDATE_URL", "").strip()
TIKTOK_UPDATE_TOKEN = os.environ.get("TIKTOK_UPDATE_TOKEN", "").strip()


async def get_live_status() -> bool:
    client = TikTokLiveClient(unique_id=USERNAME)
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
        is_live = asyncio.run(get_live_status())
    except Exception as exc:
        # Bei einem TikTok-Fehler keinen falschen OFFLINE-Status an STRATO senden.
        print(f"TikTok-Abfrage fehlgeschlagen: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1

    payload = {
        "username": USERNAME,
        "is_live": is_live,
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }
    try:
        response = requests.post(
            SITE_UPDATE_URL,
            json=payload,
            headers={
    "X-Tiktok-Token": TIKTOK_UPDATE_TOKEN,
    "Authorization": f"Bearer {TIKTOK_UPDATE_TOKEN}",
},
            timeout=25,
        )
        response.raise_for_status()
        print(f"TikTok @{USERNAME}: {'LIVE' if is_live else 'OFFLINE'}")
        print(f"STRATO-Antwort: {response.text}")
    except requests.RequestException as exc:
        print(f"Übertragung an STRATO fehlgeschlagen: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
