import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.db.database import SessionLocal
from app.routes.sessions import create_session

db = SessionLocal()
try:
    print(create_session({"employee_email": "test@test.com"}, db))
except Exception as e:
    import traceback
    traceback.print_exc()
