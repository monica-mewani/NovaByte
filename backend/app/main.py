from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes.sessions import router as session_router
from app.routes.auth import router as auth_router
from app.routes.knowledge import router as knowledge_router
from app.routes.settings import router as settings_router
from app.routes.profile import router as profile_router
from app.routes.dashboard import router as dashboard_router
from app.db.init_db import init_db
from dotenv import load_dotenv
import os

load_dotenv()

app = FastAPI()

# Initialize database tables on startup
init_db()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:5175",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://127.0.0.1:5175",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(auth_router, prefix="/api")
app.include_router(session_router, prefix="/api")
app.include_router(knowledge_router, prefix="/api")
app.include_router(settings_router, prefix="/api")
app.include_router(profile_router, prefix="/api")
app.include_router(dashboard_router, prefix="/api")

# Debug: Print all registered routes
print("Registered Routes:")
for route in app.routes:
    print(f" - {route.path}")


@app.get("/")
def root():
    return {"message": "Autonomous Developer Onboarding Agent API"}

@app.get("/favicon.ico")
def favicon():
    return {}