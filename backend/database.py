from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection - using existing connection from server.py
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

async def get_database() -> AsyncIOMotorDatabase:
    """Dependency to get database instance"""
    return db

async def create_indexes():
    """Create database indexes for optimal performance"""
    try:
        # Analytics events indexes
        await db.analytics_events.create_index("event_type")
        await db.analytics_events.create_index("timestamp")
        await db.analytics_events.create_index([("event_type", 1), ("timestamp", -1)])
        await db.analytics_events.create_index("session_id")
        
        # Leads indexes
        await db.leads.create_index("email", unique=True)
        await db.leads.create_index("source")
        await db.leads.create_index("status")
        await db.leads.create_index("created_at")
        
        # Contact submissions indexes
        await db.contact_submissions.create_index("status")
        await db.contact_submissions.create_index("created_at")
        await db.contact_submissions.create_index("email")
        
        print("✅ Database indexes created successfully")
    except Exception as e:
        print(f"❌ Error creating indexes: {e}")