from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routers import interactions, hcps, chat
from backend.database import engine, Base
from dotenv import load_dotenv
import os

# Load .env BEFORE importing anything else
load_dotenv()

print("MAIN DEBUG API KEY:", os.getenv("GROQ_API_KEY"))
# Create all tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="CRM HCP Module API",
    description="AI-First CRM for Healthcare Professional Interaction Logging",
    version="1.0.0"
)

# CORS - allow React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(interactions.router, prefix="/api/interactions", tags=["Interactions"])
app.include_router(hcps.router, prefix="/api/hcps", tags=["HCPs"])
app.include_router(chat.router, prefix="/api/chat", tags=["AI Chat"])

@app.get("/")
def root():
    return {"message": "CRM HCP Module API is running"}