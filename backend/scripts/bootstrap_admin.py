import asyncio
import getpass
import os

from sqlalchemy import select

from app.db import SessionLocal
from app.models import User
from app.security import hash_password


async def main() -> None:
    email = os.getenv("ADMIN_EMAIL", "").strip().lower() or input("Admin email: ").strip().lower()
    full_name = os.getenv("ADMIN_FULL_NAME", "").strip() or input("Admin full name: ").strip()
    password = os.getenv("ADMIN_PASSWORD") or getpass.getpass("Admin password: ")
    if len(password) < 12:
        raise SystemExit("Password must contain at least 12 characters")

    async with SessionLocal() as db:
        existing = await db.scalar(select(User).where(User.email == email))
        if existing:
            existing.full_name = full_name
            existing.password_hash = hash_password(password)
            existing.is_system_admin = True
            existing.is_active = True
            action = "updated"
        else:
            db.add(
                User(
                    email=email,
                    full_name=full_name,
                    password_hash=hash_password(password),
                    is_system_admin=True,
                )
            )
            action = "created"
        await db.commit()
    print(f"Administrator {action}: {email}")


if __name__ == "__main__":
    asyncio.run(main())
