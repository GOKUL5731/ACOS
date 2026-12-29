"""
Cognitive Orchestrator - Central coordination of all cognitive systems
"""

import asyncio
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime
from fastapi import WebSocket

from .planner import CognitivePlanner
from .reasoner import CognitiveReasoner
from .reflection_engine import ReflectionEngine

logger = logging.getLogger(__name__)

class CognitiveOrchestrator:
    """
    Main orchestrator that coordinates all cognitive systems
    Implements the PERCEIVE -> UNDERSTAND -> REMEMBER -> REASON -> PLAN -> EXECUTE -> VERIFY -> REFLECT -> LEARN -> IMPROVE loop
    """
    
    def __init__(
        self,
        memory_manager,
        knowledge_graph,
        voice_processor,
        gesture_processor,
        vision_engine,
        speech_engine,
        embedding_engine,
        llm_engine
    ):
        self.memory_manager = memory_manager
        self.knowledge_graph = knowledge_graph
        self.voice_processor = voice_processor
        self.gesture_processor = gesture_processor
        self.vision_engine = vision_engine
        self.speech_engine = speech_engine
        self.embedding_engine = embedding_engine
        self.llm_engine = llm_engine
        
        # Initialize cognitive components
        self.planner = CognitivePlanner(memory_manager, knowledge_graph)
        self.reasoner = CognitiveReasoner(memory_manager, knowledge_graph)
        self.reflection_engine = ReflectionEngine(memory_manager)
        
        # Current state
        self.current_state = {
            "phase": "idle",
            "active_tasks": [],
            "perception_buffer": [],
            "working_memory": [],
            "last_update": datetime.now().isoformat()
        }
        
        # WebSocket connections for real-time updates
        self.active_websockets: List[WebSocket] = []
        
        logger.info("Cognitive Orchestrator initialized")
    
    async def handle_websocket(self, websocket: WebSocket):
        """Handle WebSocket connection for real-time communication"""
        self.active_websockets.append(websocket)
        
        try:
            while True:
                # Receive message from client
                data = await websocket.receive_json()
                
                # Process based on message type
                message_type = data.get("type")
                
                if message_type == "text_input":
                    response = await self.process_text(data.get("text", ""), data.get("context", {}))
                    await websocket.send_json(response)
                    
                elif message_type == "voice_input":
                    # Audio data would be handled separately
                    response = await self.process_voice(data.get("audio_data"))
                    await websocket.send_json(response)
                    
                elif message_type == "gesture_input":
                    response = await self.process_gesture(data.get("gesture_data"))
                    await websocket.send_json(response)
                    
                elif message_type == "state_request":
                    state = await self.get_state()
                    await websocket.send_json(state)
                    
                elif message_type == "memory_query":
                    response = await self.query_memory(data.get("query", {}))
                    await websocket.send_json(response)
                    
        except Exception as e:
            logger.error(f"WebSocket handling error: {e}")
        finally:
            self.active_websockets.remove(websocket)
    
    async def broadcast_state(self):
        """Broadcast current state to all connected websockets"""
        state = await self.get_state()
        for ws in self.active_websockets:
            try:
                await ws.send_json({"type": "state_update", "data": state})
            except Exception as e:
                logger.error(f"Error broadcasting to websocket: {e}")
    
    async def process_text(self, text: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Process text input through the cognitive loop
        """
        logger.info(f"Processing text input: {text[:100]}...")
        
        context = context or {}
        
        # PERCEIVE
        self.current_state["phase"] = "perceive"
        await self.broadcast_state()
        
        perception = {
            "type": "text",
            "content": text,
            "context": context,
            "timestamp": datetime.now().isoformat()
        }
        
        # UNDERSTAND
        self.current_state["phase"] = "understand"
        await self.broadcast_state()
        
        understanding = await self.reasoner.understand_input(perception)
        
        # REMEMBER
        self.current_state["phase"] = "remember"
        await self.broadcast_state()
        
        await self.memory_manager.store_working_memory(perception)
        await self.memory_manager.store_working_memory(understanding)
        
        # REASON
        self.current_state["phase"] = "reason"
        await self.broadcast_state()
        
        # Use LLM for reasoning if available
        if self.llm_engine and self.llm_engine.is_available():
            query = understanding.get("interpreted_meaning", {}).get("query", "")
            llm_reasoning = self.llm_engine.reason(query, context)
            reasoning = await self.reasoner.reason(understanding, context)
            reasoning["llm_enhanced"] = True
            reasoning["llm_analysis"] = llm_reasoning
        else:
            reasoning = await self.reasoner.reason(understanding, context)
        
        # PLAN
        self.current_state["phase"] = "plan"
        await self.broadcast_state()
        
        plan = await self.planner.create_plan(reasoning, context)
        
        # EXECUTE
        self.current_state["phase"] = "execute"
        await self.broadcast_state()
        
        execution_result = await self.execute_plan(plan)
        
        # VERIFY
        self.current_state["phase"] = "verify"
        await self.broadcast_state()
        
        verification = await self.verify_result(execution_result, reasoning)
        
        # REFLECT
        self.current_state["phase"] = "reflect"
        await self.broadcast_state()
        
        reflection = await self.reflection_engine.reflect(
            perception, understanding, reasoning, plan, execution_result, verification
        )
        
        # LEARN
        self.current_state["phase"] = "learn"
        await self.broadcast_state()
        
        await self.learn_from_experience(reflection)
        
        # IMPROVE
        self.current_state["phase"] = "improve"
        await self.broadcast_state()
        
        await self.improve_system(reflection)
        
        # Return to idle
        self.current_state["phase"] = "idle"
        self.current_state["last_update"] = datetime.now().isoformat()
        await self.broadcast_state()
        
        return {
            "type": "response",
            "understanding": understanding,
            "reasoning": reasoning,
            "plan": plan,
            "result": execution_result,
            "verification": verification,
            "reflection": reflection
        }
    
    async def process_voice(self, audio_data: bytes) -> Dict[str, Any]:
        """Process voice input through cognitive loop"""
        # Transcribe audio to text
        transcription = await self.voice_processor.transcribe(audio_data)
        
        # Process as text input
        return await self.process_text(transcription, {"input_type": "voice"})
    
    async def process_gesture(self, gesture_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process gesture input through cognitive loop"""
        # Interpret gesture
        interpretation = await self.gesture_processor.interpret(gesture_data)
        
        # Process as contextual input
        return await self.process_text("", {"input_type": "gesture", "gesture": interpretation})
    
    async def execute_plan(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a cognitive plan"""
        results = []
        
        for step in plan.get("steps", []):
            step_result = await self.execute_step(step)
            results.append(step_result)
        
        return {
            "status": "completed",
            "results": results,
            "timestamp": datetime.now().isoformat()
        }
    
    async def execute_step(self, step: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a single plan step"""
        step_type = step.get("type")
        
        if step_type == "query_knowledge":
            return await self.knowledge_graph.query(step.get("query"))
        elif step_type == "retrieve_memory":
            return await self.memory_manager.retrieve(step.get("query"))
        elif step_type == "generate_response":
            return {"response": step.get("content")}
        elif step_type == "call_tool":
            return await self.call_tool(step.get("tool"), step.get("parameters"))
        else:
            return {"status": "unknown_step_type", "type": step_type}
    
    async def call_tool(self, tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Call an external tool or service"""
        # This would integrate with the action layer
        return {"status": "tool_call_placeholder", "tool": tool_name, "parameters": parameters}
    
    async def verify_result(self, result: Dict[str, Any], reasoning: Dict[str, Any]) -> Dict[str, Any]:
        """Verify that execution results match expectations"""
        verification = {
            "success": True,
            "confidence": 0.9,
            "issues": [],
            "timestamp": datetime.now().isoformat()
        }
        
        # Basic verification logic
        if result.get("status") != "completed":
            verification["success"] = False
            verification["confidence"] = 0.3
            verification["issues"].append("Execution did not complete successfully")
        
        return verification
    
    async def learn_from_experience(self, reflection: Dict[str, Any]):
        """Learn from the reflected experience"""
        # Store important insights in long-term memory
        if reflection.get("success"):
            await self.memory_manager.store_experience(reflection)
        
        # Update knowledge graph if new concepts were discovered
        if reflection.get("new_concepts"):
            for concept in reflection["new_concepts"]:
                await self.knowledge_graph.add_concept(concept)
    
    async def improve_system(self, reflection: Dict[str, Any]):
        """Improve the system based on reflection"""
        # Store improvement suggestions
        if reflection.get("improvement_suggestions"):
            await self.memory_manager.store_improvement_suggestions(
                reflection["improvement_suggestions"]
            )
    
    async def query_memory(self, query: Dict[str, Any]) -> Dict[str, Any]:
        """Query the memory system"""
        return await self.memory_manager.retrieve(query)
    
    async def get_state(self) -> Dict[str, Any]:
        """Get current cognitive system state"""
        return {
            "phase": self.current_state["phase"],
            "active_tasks": self.current_state["active_tasks"],
            "working_memory_count": len(self.current_state["working_memory"]),
            "last_update": self.current_state["last_update"],
            "memory_stats": await self.memory_manager.get_stats() if self.memory_manager else {},
            "knowledge_graph_stats": await self.knowledge_graph.get_stats() if self.knowledge_graph else {}
        }
    
    async def shutdown(self):
        """Gracefully shutdown the orchestrator"""
        logger.info("Shutting down Cognitive Orchestrator")
        
        # Close all websocket connections
        for ws in self.active_websockets:
            try:
                await ws.close()
            except:
                pass
        
        self.active_websockets.clear()
