from motor.motor_asyncio import AsyncIOMotorClient
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    MONGODB_URL: str = "mongodb://localhost:27017"
    DATABASE_NAME: str = "ecommerce_db"
    
    class Config:
        env_file = ".env"

settings = Settings()

class Database:
    client: Optional[AsyncIOMotorClient] = None
    
db = Database()

async def get_database():
    return db.client[settings.DATABASE_NAME]

async def connect_db():
    db.client = AsyncIOMotorClient(settings.MONGODB_URL)
    print("✅ Conectado a MongoDB")
    
async def close_db():
    if db.client:
        db.client.close()
        print("❌ Conexión a MongoDB cerrada")
