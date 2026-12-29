from fastapi import Body, FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from starlette.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
from pathlib import Path
import sys
import os

# Add parent directory to Python path to import sibling modules
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import cognitive modules
from cognitive_core.orchestrator import CognitiveOrchestrator
from memory_engine.memory_manager import MemoryManager
from knowledge_engine.knowledge_graph import KnowledgeGraph
from interaction_layer.voice_processor import VoiceProcessor
from interaction_layer.gesture_processor import GestureProcessor
from deep_learning.vision_engine import VisionEngine
from deep_learning.speech_engine import SpeechEngine
from deep_learning.embedding_engine import EmbeddingEngine
from deep_learning.llm_engine import LLMEngine

# Global instances
cognitive_orchestrator = None
memory_manager = None
knowledge_graph = None
voice_processor = None
gesture_processor = None
vision_engine = None
speech_engine = None
embedding_engine = None
llm_engine = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    global cognitive_orchestrator, memory_manager, knowledge_graph
    global voice_processor, gesture_processor, vision_engine, speech_engine
    global embedding_engine, llm_engine
    
    logger.info("Initializing ACOS Cognitive System...")
    
    # Initialize core components
    embedding_engine = EmbeddingEngine()
    llm_engine = LLMEngine()
    memory_manager = MemoryManager(embedding_engine=embedding_engine)
    knowledge_graph = KnowledgeGraph()
    voice_processor = VoiceProcessor()
    gesture_processor = GestureProcessor()
    vision_engine = VisionEngine()
    speech_engine = SpeechEngine()
    
    # Initialize cognitive orchestrator
    cognitive_orchestrator = CognitiveOrchestrator(
        memory_manager=memory_manager,
        knowledge_graph=knowledge_graph,
        voice_processor=voice_processor,
        gesture_processor=gesture_processor,
        vision_engine=vision_engine,
        speech_engine=speech_engine,
        embedding_engine=embedding_engine,
        llm_engine=llm_engine
    )
    
    logger.info("ACOS Cognitive System initialized successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down ACOS Cognitive System...")
    if cognitive_orchestrator:
        await cognitive_orchestrator.shutdown()

app = FastAPI(
    title="ACOS - Artificial Cognitive Operating System",
    description="A next-generation AI that perceives, learns, remembers, reasons, and acts in 3D space",
    version="0.1.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "system": "ACOS",
        "version": "0.1.0",
        "components": {
            "cognitive_core": cognitive_orchestrator is not None,
            "memory_engine": memory_manager is not None,
            "knowledge_graph": knowledge_graph is not None,
            "voice_processor": voice_processor is not None,
            "gesture_processor": gesture_processor is not None,
            "vision_engine": vision_engine is not None,
            "speech_engine": speech_engine is not None,
            "embedding_engine": embedding_engine is not None,
            "llm_engine": llm_engine is not None
        }
    }

@app.get("/api/memory/stats")
async def get_memory_stats():
    """Get memory system statistics"""
    if not memory_manager:
        return {"error": "Memory manager not initialized"}
    
    return await memory_manager.get_stats()

@app.get("/api/knowledge/graph")
async def get_knowledge_graph():
    """Get knowledge graph data for visualization"""
    if not knowledge_graph:
        return {"error": "Knowledge graph not initialized"}
    
    return await knowledge_graph.get_graph_data()

@app.websocket("/ws/cognitive")
async def cognitive_websocket(websocket: WebSocket):
    """Main WebSocket endpoint for real-time cognitive interaction"""
    await websocket.accept()
    
    if not cognitive_orchestrator:
        await websocket.close(code=1011, reason="Cognitive system not initialized")
        return
    
    try:
        await cognitive_orchestrator.handle_websocket(websocket)
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        await websocket.close(code=1011, reason="Processing failed")

@app.post("/api/input/text")
async def process_text_input(request: dict):
    """Process text input through cognitive system"""
    if not cognitive_orchestrator:
        return {"error": "Cognitive system not initialized"}
    
    text = request.get("text", "")
    context = request.get("context", {})
    
    result = await cognitive_orchestrator.process_text(text, context)
    return result

@app.post("/api/input/voice")
async def process_voice_input(audio_data: bytes = Body(..., media_type="application/octet-stream")):
    """Process voice input through cognitive system"""
    if not cognitive_orchestrator:
        return {"error": "Cognitive system not initialized"}
    
    result = await cognitive_orchestrator.process_voice(audio_data)
    return result

@app.post("/api/input/gesture")
async def process_gesture_input(gesture_data: dict):
    """Process gesture input through cognitive system"""
    if not cognitive_orchestrator:
        return {"error": "Cognitive system not initialized"}
    
    result = await cognitive_orchestrator.process_gesture(gesture_data)
    return result

@app.get("/api/cognitive/state")
async def get_cognitive_state():
    """Get current cognitive system state"""
    if not cognitive_orchestrator:
        return {"error": "Cognitive system not initialized"}
    
    return await cognitive_orchestrator.get_state()

@app.get("/api/llm/health")
async def llm_health_check():
    """Get LLM engine health status"""
    if not llm_engine:
        return {"error": "LLM engine not initialized"}
    
    return await run_in_threadpool(llm_engine.health_check)

@app.post("/api/llm/generate")
async def llm_generate(request: dict):
    """Generate text using LLM"""
    if not llm_engine:
        return {"error": "LLM engine not initialized"}
    
    prompt = request.get("prompt", "")
    model = request.get("model")
    
    if not isinstance(prompt, str) or not prompt.strip():
        raise HTTPException(422, "Enter a nonempty prompt")
    result = await _infer(llm_engine.generate, prompt, model)
    return {"result": result}


async def _infer(operation, content, model):
    if model is not None and not isinstance(model, str):
        raise HTTPException(422, "Invalid model name")
    try:
        result = await run_in_threadpool(operation, content, model)
    except ValueError as exc:
        raise HTTPException(503, "No local model available") from exc
    if not result.strip():
        raise HTTPException(503, "Local generation unavailable")
    return result

@app.post("/api/llm/chat")
async def llm_chat(request: dict):
    """Chat with LLM"""
    if not llm_engine:
        return {"error": "LLM engine not initialized"}
    
    messages = request.get("messages", [])
    model = request.get("model")
    
    if not isinstance(messages, list) or not messages or any(
        not isinstance(m, dict) or m.get("role") not in ("system", "assistant", "user")
        or not isinstance(m.get("content"), str) or not m["content"].strip() for m in messages
    ):
        raise HTTPException(422, "Invalid chat messages")
    result = await _infer(llm_engine.chat, messages, model)
    return {"result": result}

@app.post("/api/llm/reason")
async def llm_reason(request: dict):
    """Use LLM for reasoning"""
    if not llm_engine:
        return {"error": "LLM engine not initialized"}
    
    query = request.get("query", "")
    context = request.get("context", {})
    
    result = await run_in_threadpool(llm_engine.reason, query, context)
    return result

@app.get("/api/embedding/health")
async def embedding_health_check():
    """Get embedding engine health status"""
    if not embedding_engine:
        return {"error": "Embedding engine not initialized"}
    
    return await embedding_engine.health_check()

@app.post("/api/embedding/generate")
async def embedding_generate(request: dict):
    """Generate embedding for text"""
    if not embedding_engine:
        return {"error": "Embedding engine not initialized"}
    
    text = request.get("text", "")
    embedding = await embedding_engine.generate_embedding(text)
    
    return {"embedding": embedding}

@app.post("/api/embedding/search")
async def semantic_search(request: dict):
    """Perform semantic search"""
    if not embedding_engine:
        return {"error": "Embedding engine not initialized"}
    
    query = request.get("query", "")
    documents = request.get("documents", [])
    top_k = request.get("top_k", 5)
    
    results = await embedding_engine.semantic_search(query, documents, top_k)
    return {"results": results}

@app.get("/api/vision/health")
async def vision_health_check():
    """Get vision engine health status"""
    if not vision_engine:
        return {"error": "Vision engine not initialized"}
    
    return await vision_engine.health_check()

@app.get("/api/speech/health")
async def speech_health_check():
    """Get speech engine health status"""
    if not speech_engine:
        return {"error": "Speech engine not initialized"}
    
    return await speech_engine.health_check()

if __name__ == "__main__":
    import uvicorn
    import sys
    port = 8001
    if len(sys.argv) > 1 and sys.argv[1] == "--port":
        port = int(sys.argv[2])
    uvicorn.run(app, host="0.0.0.0", port=port)
