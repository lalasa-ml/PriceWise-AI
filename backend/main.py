from dotenv import load_dotenv
import os

# Load .env from the same folder as this file — works on all systems
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"), override=True)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import users, analyses

app = FastAPI(
    title="PriceWise AI API",
    version="1.0.0",
    description="AI-powered pricing assistant for small businesses",
)

# CORS — allow the Next.js frontend
origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(users.router, prefix="/api/v1")
app.include_router(analyses.router, prefix="/api/v1")


@app.get("/health")
async def health():
    env_check = {
        "supabase_url_set": bool(os.getenv("SUPABASE_URL")),
        "service_key_set": bool(os.getenv("SUPABASE_SERVICE_ROLE_KEY")),
        "openai_key_set": bool(os.getenv("OPENAI_API_KEY")),
    }
    return {"status": "ok", "version": "1.0.0", "env": env_check}