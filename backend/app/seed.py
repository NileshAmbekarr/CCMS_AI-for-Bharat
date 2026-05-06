"""
JudgeAI CCMS — Database Seed Script
Seeds demo users with properly hashed passwords.
Run: python -m app.seed
"""

import asyncio
import uuid
from sqlalchemy import text
from app.database import async_session_maker
from app.auth.jwt_handler import hash_password


DEMO_USERS = [
    {
        "username": "uploader1",
        "password": "upload123",
        "full_name": "Priya Sharma (Uploader)",
        "role": "UPLOADER",
    },
    {
        "username": "reviewer1",
        "password": "review123",
        "full_name": "Amit Patel (Reviewer)",
        "role": "REVIEWER",
    },
    {
        "username": "viewer1",
        "password": "view123",
        "full_name": "Deepak Verma (Viewer)",
        "role": "VIEWER",
    },
]


async def seed_users():
    """Seed demo users into the database."""
    async with async_session_maker() as db:
        for user_data in DEMO_USERS:
            password_hash = hash_password(user_data["password"])

            await db.execute(
                text("""
                    INSERT INTO public.users (id, username, password_hash, full_name, role)
                    VALUES (:id, :username, :password_hash, :full_name, :role)
                    ON CONFLICT (username) DO UPDATE SET
                        password_hash = :password_hash,
                        full_name = :full_name,
                        role = :role
                """),
                {
                    "id": str(uuid.uuid4()),
                    "username": user_data["username"],
                    "password_hash": password_hash,
                    "full_name": user_data["full_name"],
                    "role": user_data["role"],
                },
            )

        await db.commit()
        print("✅ Demo users seeded successfully:")
        for u in DEMO_USERS:
            print(f"   {u['role']:10s} → {u['username']} / {u['password']}")


if __name__ == "__main__":
    asyncio.run(seed_users())
