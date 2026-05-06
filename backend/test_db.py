"""Quick database connection test"""
import asyncio
import ssl
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text

async def test():
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    
    url = "postgresql+asyncpg://postgres:dHmVj4nAXIM7UX8Y@db.plbpwrgnfkkpypejegol.supabase.co:5432/postgres"
    
    engine = create_async_engine(url, connect_args={"ssl": ctx})
    
    try:
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT 1"))
            print("DB CONNECTION OK:", result.scalar())
            
            # Test that our tables exist
            result = await conn.execute(text("SELECT count(*) FROM public.users"))
            print("Users count:", result.scalar())
    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {e}")
    finally:
        await engine.dispose()

asyncio.run(test())
