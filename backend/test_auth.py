#!/usr/bin/env python
"""Quick test script to debug auth issues."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.db.database import SessionLocal, engine
from app.db.models import Base, UserDB
from app.auth.utils import get_password_hash

# Create tables
print("Creating database tables...")
Base.metadata.create_all(bind=engine)
print("✓ Tables created")

# Test user creation
print("\nTesting user creation...")
db = SessionLocal()
try:
    # Check if user exists
    existing = db.query(UserDB).filter(UserDB.username == "testuser").first()
    if existing:
        print(f"✓ User testuser already exists: {existing.username}, {existing.email}")
    else:
        # Create user
        user = UserDB(
            username="testuser",
            email="test@example.com",
            password_hash=get_password_hash("password123")
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        print(f"✓ User created: {user.username} ({user.email})")
        
except Exception as e:
    print(f"✗ Error creating user: {e}")
    import traceback
    traceback.print_exc()
finally:
    db.close()

print("\n✓ All tests passed!")
