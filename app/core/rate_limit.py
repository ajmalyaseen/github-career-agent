import math
import time

import aiosqlite
from fastapi import HTTPException, Request

from app.core.config import settings


async def limit_chat(request: Request) -> None:
    """Reserve a request slot before saving messages or calling the model."""
    client = request.client.host if request.client else "unknown"
    async with aiosqlite.connect(settings.checkpoint_db) as db:
        # Only one writer at a time can check the count and reserve a slot.
        await db.execute("BEGIN IMMEDIATE")
        now = time.time()
        # Drop requests that have left the 60-second window.
        await db.execute("DELETE FROM chat_requests WHERE sent_at <= ?", (now - 60,))
        async with db.execute(
            "SELECT COUNT(*), MIN(sent_at) FROM chat_requests WHERE client = ?",
            (client,),
        ) as cursor:
            count, oldest = await cursor.fetchone()
        if count >= settings.chat_requests_per_minute:
            # The oldest request tells us when the next slot opens.
            raise HTTPException(
                status_code=429,
                detail="Too many chat requests. Please try again later.",
                headers={"Retry-After": str(math.ceil(oldest + 60 - now))},
            )
        await db.execute(
            "INSERT INTO chat_requests (client, sent_at) VALUES (?, ?)", (client, now)
        )
        await db.commit()
