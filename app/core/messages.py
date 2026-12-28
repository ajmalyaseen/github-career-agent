"""Chat transcripts kept independently of the agent's summarized state."""

import aiosqlite

from app.core.config import settings


async def init_messages() -> None:
    # Run at startup so a new database has both tables before the first request.
    async with aiosqlite.connect(settings.checkpoint_db) as db:
        await db.executescript("""
            CREATE TABLE IF NOT EXISTS chat_requests (
                client TEXT NOT NULL,
                sent_at REAL NOT NULL
            );
            CREATE INDEX IF NOT EXISTS chat_requests_time ON chat_requests(sent_at);
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY,
                thread_id TEXT NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE INDEX IF NOT EXISTS messages_thread_id_id
                ON messages(thread_id, id);
        """)


async def save_message(thread_id: str, role: str, content: str) -> None:
    async with aiosqlite.connect(settings.checkpoint_db) as db:
        await db.execute(
            "INSERT INTO messages (thread_id, role, content) VALUES (?, ?, ?)",
            (thread_id, role, content),
        )
        # Commit the message before this connection closes.
        await db.commit()


async def get_messages(thread_id: str) -> list[dict[str, str]]:
    async with aiosqlite.connect(settings.checkpoint_db) as db:
        # IDs preserve the order when two messages share the same timestamp.
        rows = await db.execute_fetchall(
            "SELECT role, content FROM messages WHERE thread_id = ? ORDER BY id",
            (thread_id,),
        )
    return [{"role": role, "content": content} for role, content in rows]
