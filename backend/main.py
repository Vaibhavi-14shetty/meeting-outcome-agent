from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes import router
from task_routes import task_router

app = FastAPI(
    title="Meeting Outcome Executor Agent",
    description="Turn meeting transcripts into actionable tasks using Gemini AI.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Existing Gemini extraction and file-upload endpoints.
app.include_router(router)

# New SQLite-backed task management endpoints.
app.include_router(task_router)


@app.get("/")
def root():
    return {"message": "Meeting Outcome Executor Agent API is running"}


@app.get("/health")
def health():
    return {"status": "ok"}
