#!/usr/bin/env python3
"""
Taharrur API Server

FastAPI backend server providing CBT-based therapeutic interventions
for behavioral addiction recovery. This server bridges the web/mobile
frontend with the Python CBT engine and local Ollama AI inference.

Architecture:
    - FastAPI for REST API endpoints
    - Ollama (aya:8b) for local AI inference
    - SQLite for data persistence
    - CORS enabled for cross-origin requests

Author: Taharrur Contributors
License: MIT
Repository: https://github.com/h9-tec/Taharrur
"""
import logging
import os
from typing import Optional, List, Dict, Any
import uvicorn

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from src.core.cbt_engine import CBTEngine
from src.core.ollama_client import OllamaCBTClient
from src.data.database import TaharrurDatabase
from src.data.models import User

# ============================================================================
# CONFIGURATION
# ============================================================================

# Load configuration from environment variables with sensible defaults
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "aya:8b")
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", "8000"))
API_DEBUG = os.getenv("API_DEBUG", "false").lower() == "true"
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173").split(",")

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

logging.basicConfig(
    level=logging.INFO if not API_DEBUG else logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ============================================================================
# FASTAPI APPLICATION
# ============================================================================

app = FastAPI(
    title="Taharrur API",
    description="Evidence-based digital therapeutic platform for behavioral addiction management",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

# ============================================================================
# SERVICE INITIALIZATION
# ============================================================================

# Global services (initialized at startup)
db: TaharrurDatabase = None
ollama: OllamaCBTClient = None
cbt_engine: CBTEngine = None
demo_user_id: str = None


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class ThoughtProcessRequest(BaseModel):
    """Request model for processing automatic thoughts"""
    situation: str = Field(..., description="Description of the situation triggering the thought")
    thought: str = Field(..., description="The automatic thought to analyze")
    emotion: str = Field(..., description="Primary emotion associated with the thought")
    emotion_intensity: int = Field(..., ge=1, le=10, description="Intensity of emotion (1-10)")
    urge_intensity: Optional[int] = Field(None, ge=1, le=10, description="Optional urge intensity (1-10)")


class UrgeHandleRequest(BaseModel):
    """Request model for handling urgent cravings"""
    urge_intensity: int = Field(..., ge=1, le=10, description="Intensity of urge (1-10)")
    trigger_type: str = Field(..., description="Type of trigger (e.g., boredom, stress, cue)")
    trigger_description: Optional[str] = Field(None, description="Optional detailed trigger description")


class ThoughtCompleteRequest(BaseModel):
    """Request model for completing thought restructuring"""
    thought_record_id: str = Field(..., description="ID of the thought record to complete")
    alternative_thought: str = Field(..., description="Alternative balanced thought")
    outcome_emotion_intensity: int = Field(..., ge=1, le=10, description="Emotion intensity after restructuring")


class ChatRequest(BaseModel):
    """Request model for conversational chat interface"""
    message: str = Field(..., min_length=1, description="User's message")
    conversation_history: Optional[List[Dict[str, str]]] = Field(None, description="Previous conversation messages")
    language: str = Field('ar', pattern='^(ar|en)$', description="Language code (ar or en)")


# ============================================================================
# LIFECYCLE EVENTS
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """
    Initialize services and perform startup checks.

    This function:
        1. Initializes database, Ollama client, and CBT engine
        2. Checks Ollama service health
        3. Creates a demo user for MVP development
        4. Logs startup status

    Raises:
        Exception: If critical services fail to initialize
    """
    global db, ollama, cbt_engine, demo_user_id

    logger.info("=" * 60)
    logger.info("Starting Taharrur API Server")
    logger.info("=" * 60)

    try:
        # Initialize services
        db = TaharrurDatabase()
        ollama = OllamaCBTClient(base_url=OLLAMA_BASE_URL, model=OLLAMA_MODEL)
        cbt_engine = CBTEngine(db, ollama, use_arabic_model=False)

        logger.info(f"Database initialized successfully")
        logger.info(f"Ollama client configured: {OLLAMA_BASE_URL} (model: {OLLAMA_MODEL})")

        # Health check for Ollama
        if not ollama.check_health():
            logger.warning("⚠️  Ollama is not running or not accessible!")
            logger.warning("Start Ollama with: ollama serve")
            logger.warning("API will still work but responses will use fallback mode only")
        else:
            logger.info("✅ Ollama is running and accessible")

        # Create demo user for MVP
        user = User(
            age_range="25-35",
            gender="unknown",
            language_preference="ar",
            has_adhd=False,
            is_religious=False
        )

        demo_user_id = db.create_user(user)
        logger.info(f"✅ Demo user created successfully (ID: {demo_user_id})")

        logger.info("=" * 60)
        logger.info("API Server startup completed successfully")
        logger.info(f"Endpoints available at: http://{API_HOST}:{API_PORT}")
        logger.info(f"Documentation: http://{API_HOST}:{API_PORT}/docs")
        logger.info("=" * 60)

    except Exception as e:
        logger.error(f"❌ Failed to start API server: {e}", exc_info=True)
        raise


# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.get("/health", tags=["System"])
async def health_check():
    """
    Health check endpoint for monitoring system status.

    Returns:
        dict: System health status including:
            - status: Overall system status ('healthy' or 'degraded')
            - ollama_running: Whether Ollama service is accessible
            - model: AI model name being used
            - database_initialized: Whether database is initialized

    Example:
        >>> GET /health
        {
            "status": "healthy",
            "ollama_running": true,
            "model": "aya:8b",
            "database_initialized": true
        }
    """
    ollama_status = ollama.check_health() if ollama else False

    return {
        "status": "healthy" if ollama_status else "degraded",
        "ollama_running": ollama_status,
        "model": OLLAMA_MODEL,
        "database_initialized": db is not None,
    }


@app.post("/api/thought/process", tags=["CBT Interventions"])
async def process_thought(request: ThoughtProcessRequest):
    """
    Process an automatic thought using CBT cognitive restructuring.

    This endpoint analyzes user's automatic thoughts, identifies cognitive
    distortions, and provides Socratic questioning to facilitate reframing.

    Args:
        request: ThoughtProcessRequest containing situation, thought, emotion, and intensities

    Returns:
        dict: CBT analysis including:
            - detected_distortions: List of cognitive distortions
            - socratic_questions: Questions to challenge the thought
            - suggested_alternatives: Alternative balanced thoughts
            - record_id: ID for tracking this thought record

    Raises:
        HTTPException: 500 if processing fails

    Example:
        >>> POST /api/thought/process
        {
            "situation": "Saw triggering content",
            "thought": "I can't resist this",
            "emotion": "anxiety",
            "emotion_intensity": 8,
            "urge_intensity": 7
        }
    """
    try:
        logger.debug(f"Processing thought for user {demo_user_id}: {request.thought[:50]}...")

        response = cbt_engine.process_automatic_thought(
            user_id=demo_user_id,
            situation=request.situation,
            thought=request.thought,
            emotion=request.emotion,
            emotion_intensity=request.emotion_intensity,
            urge_intensity=request.urge_intensity,
        )

        logger.info(f"Thought processed successfully for user {demo_user_id}")
        return response

    except Exception as e:
        logger.error(f"Error processing thought: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to process thought: {str(e)}")


@app.post("/api/urge/handle")
async def handle_urge(request: UrgeHandleRequest):
    """Handle an urge with immediate intervention"""
    try:
        response = cbt_engine.handle_urge(
            user_id=demo_user_id,
            urge_intensity=request.urge_intensity,
            trigger_type=request.trigger_type,
            trigger_description=request.trigger_description,
        )

        return response

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/thought/complete")
async def complete_thought(request: ThoughtCompleteRequest):
    """Complete a thought record with alternative thought"""
    try:
        response = cbt_engine.complete_thought_restructuring(
            thought_record_id=request.thought_record_id,
            alternative_thought=request.alternative_thought,
            outcome_emotion_intensity=request.outcome_emotion_intensity,
        )

        return response

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/progress")
async def get_progress(days: int = 7):
    """Get user progress"""
    try:
        progress = cbt_engine.get_user_progress(
            user_id=demo_user_id,
            days=days
        )

        return progress

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/thought-records")
async def get_thought_records(limit: int = 50):
    """Get recent thought records"""
    try:
        records = db.get_thought_records(demo_user_id, limit=limit)

        return {
            "records": [
                {
                    "record_id": r.record_id,
                    "situation": r.situation,
                    "automatic_thought": r.automatic_thought,
                    "emotion": r.emotion,
                    "emotion_intensity": r.emotion_intensity,
                    "cognitive_distortions": r.cognitive_distortions,
                    "alternative_thought": r.alternative_thought,
                    "outcome_emotion_intensity": r.outcome_emotion_intensity,
                    "timestamp": r.timestamp.isoformat(),
                }
                for r in records
            ]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/urge-logs")
async def get_urge_logs(hours: int = 24):
    """Get recent urge logs"""
    try:
        urges = db.get_recent_urges(demo_user_id, hours=hours)

        return {
            "urges": [
                {
                    "log_id": u.log_id,
                    "urge_intensity": u.urge_intensity,
                    "trigger_type": u.trigger_type,
                    "trigger_description": u.trigger_description,
                    "coping_strategy": u.coping_strategy,
                    "outcome": u.outcome,
                    "duration_minutes": u.duration_minutes,
                    "timestamp": u.timestamp.isoformat(),
                }
                for u in urges
            ]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/chat", tags=["Chat"])
async def chat(request: ChatRequest):
    """
    Conversational chat interface with AI therapist.

    This endpoint provides a conversational interface using the Ollama aya:8b model
    for natural language interaction in Arabic or English. Maintains conversation
    history and applies CBT therapeutic principles in responses.

    Args:
        request: ChatRequest containing message, optional conversation history, and language

    Returns:
        dict: Response containing:
            - success: Whether the request was successful
            - response: AI therapist's response text
            - model: Model name used for generation

    Raises:
        HTTPException: 503 if Ollama is not running
        HTTPException: 500 for other processing errors

    Example:
        >>> POST /api/chat
        {
            "message": "أنا حاسس إني مش قادر أقاوم",
            "conversation_history": [],
            "language": "ar"
        }

        Response:
        {
            "success": true,
            "response": "أفهم أن هذا صعب جداً...",
            "model": "aya:8b"
        }
    """
    try:
        logger.debug(f"Chat request received - Language: {request.language}, Message length: {len(request.message)}")

        if not ollama.check_health():
            logger.warning("Chat request failed: Ollama service not accessible")
            raise HTTPException(
                status_code=503,
                detail="Ollama AI service is not running. Please start it with: ollama serve"
            )

        response_text = ollama.chat(
            message=request.message,
            conversation_history=request.conversation_history,
            language=request.language
        )

        logger.info(f"Chat response generated successfully - Response length: {len(response_text)}")

        return {
            "success": True,
            "response": response_text,
            "model": OLLAMA_MODEL
        }

    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        logger.error(f"Unexpected error in chat endpoint: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate response: {str(e)}"
        )


# ============================================================================
# APPLICATION ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("🚀 Starting Taharrur API Server")
    logger.info("=" * 60)
    logger.info("")
    logger.info("Configuration:")
    logger.info(f"  Host: {API_HOST}")
    logger.info(f"  Port: {API_PORT}")
    logger.info(f"  Debug Mode: {API_DEBUG}")
    logger.info(f"  CORS Origins: {CORS_ORIGINS}")
    logger.info(f"  Ollama URL: {OLLAMA_BASE_URL}")
    logger.info(f"  Ollama Model: {OLLAMA_MODEL}")
    logger.info("")
    logger.info("Available Endpoints:")
    logger.info(f"  - http://{API_HOST}:{API_PORT}/health")
    logger.info(f"  - http://{API_HOST}:{API_PORT}/api/thought/process")
    logger.info(f"  - http://{API_HOST}:{API_PORT}/api/urge/handle")
    logger.info(f"  - http://{API_HOST}:{API_PORT}/api/progress")
    logger.info(f"  - http://{API_HOST}:{API_PORT}/api/chat")
    logger.info("")
    logger.info(f"Documentation: http://{API_HOST}:{API_PORT}/docs")
    logger.info("=" * 60)

    uvicorn.run(
        app,
        host=API_HOST,
        port=API_PORT,
        log_level="debug" if API_DEBUG else "info"
    )
