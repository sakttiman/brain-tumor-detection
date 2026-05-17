from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings

_client: AsyncIOMotorClient | None = None


async def connect_db():
    global _client
    _client = AsyncIOMotorClient(settings.mongodb_url)
    await _client.admin.command("ping")


async def close_db():
    global _client
    if _client:
        _client.close()


def get_db():
    if _client is None:
        raise RuntimeError("Database not connected")
    return _client[settings.db_name]
