
import asyncio
import json
from datetime import datetime, timezone
from TikTokLive import TikTokLiveClient

USERNAME = "nalolorec"

async def main():
    client = TikTokLiveClient(unique_id=USERNAME)

    result = {
        "username": USERNAME,
        "is_live": False,
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "error": None
    }

    try:
        result["is_live"] = bool(await client.is_live())
    except Exception as error:
        result["error"] = str(error)

    print(json.dumps(result, ensure_ascii=False))

if __name__ == "__main__":
    asyncio.run(main())
