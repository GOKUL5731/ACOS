"""
Input Unifier - Unify all input types into a shared context model
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import asyncio

logger = logging.getLogger(__name__)

class InputUnifier:
    """
    Unify all input types (voice, text, camera, gestures, etc.) into a shared context model
    """
    
    def __init__(self):
        self.context_model = {
            "current_session": {
                "start_time": datetime.now().isoformat(),
                "inputs_received": [],
                "active_mode": "general"
            },
            "user_state": {
                "preferences": {},
                "history": [],
                "current_focus": None
            },
            "environment_state": {
                "visible_objects": [],
                "active_processes": [],
                "system_status": "normal"
            }
        }
        
        logger.info("Input Unifier initialized")
    
    async def unify_input(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Unify input data into the shared context model
        """
        input_type = input_data.get("type")
        content = input_data.get("content")
        
        unified_input = {
            "type": input_type,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "context": self._extract_context(input_data),
            "metadata": self._extract_metadata(input_data)
        }
        
        # Update context model
        await self._update_context_model(unified_input)
        
        return unified_input
    
    def _extract_context(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract relevant context from input data
        """
        context = {
            "input_mode": input_data.get("mode", "general"),
            "source": input_data.get("source", "unknown"),
            "confidence": input_data.get("confidence", 1.0)
        }
        
        # Add type-specific context
        input_type = input_data.get("type")
        if input_type == "voice":
            context["audio_level"] = input_data.get("audio_level")
            context["speech_duration"] = input_data.get("duration")
        elif input_type == "gesture":
            context["hand_position"] = input_data.get("hand_position")
            context["gesture_confidence"] = input_data.get("confidence")
        elif input_type == "visual":
            context["scene_description"] = input_data.get("scene_description")
            context["detected_objects"] = input_data.get("objects", [])
        
        return context
    
    def _extract_metadata(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract metadata from input data
        """
        return {
            "processed": False,
            "priority": input_data.get("priority", "normal"),
            "requires_response": input_data.get("requires_response", True),
            "tags": input_data.get("tags", [])
        }
    
    async def _update_context_model(self, unified_input: Dict[str, Any]):
        """
        Update the shared context model with new input
        """
        # Add to session inputs
        self.context_model["current_session"]["inputs_received"].append({
            "type": unified_input["type"],
            "timestamp": unified_input["timestamp"],
            "summary": str(unified_input["content"])[:100]
        })
        
        # Update user state based on input
        if unified_input["type"] == "gesture":
            self.context_model["user_state"]["current_focus"] = unified_input["context"].get("target")
        
        # Update environment state if visual input
        if unified_input["type"] == "visual":
            self.context_model["environment_state"]["visible_objects"] = unified_input["context"].get("detected_objects", [])
    
    async def get_context_snapshot(self) -> Dict[str, Any]:
        """
        Get a snapshot of the current context
        """
        return {
            "session": self.context_model["current_session"],
            "user": self.context_model["user_state"],
            "environment": self.context_model["environment_state"],
            "timestamp": datetime.now().isoformat()
        }
    
    async def reset_session(self):
        """
        Reset the current session
        """
        self.context_model["current_session"] = {
            "start_time": datetime.now().isoformat(),
            "inputs_received": [],
            "active_mode": "general"
        }
        logger.info("Session reset")
    
    async def set_mode(self, mode: str):
        """
        Set the active interaction mode
        """
        self.context_model["current_session"]["active_mode"] = mode
        logger.info(f"Mode set to: {mode}")
    
    async def get_relevant_history(self, input_type: str = None, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get relevant input history
        """
        all_inputs = self.context_model["current_session"]["inputs_received"]
        
        if input_type:
            filtered = [inp for inp in all_inputs if inp["type"] == input_type]
            return filtered[-limit:]
        
        return all_inputs[-limit:]
    
    async def merge_inputs(self, inputs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Merge multiple inputs into a unified context
        """
        merged = {
            "type": "merged",
            "sources": [inp["type"] for inp in inputs],
            "timestamp": datetime.now().isoformat(),
            "content": {},
            "context": {},
            "metadata": {
                "source_count": len(inputs),
                "merged": True
            }
        }
        
        # Merge content
        for inp in inputs:
            merged["content"][inp["type"]] = inp["content"]
            merged["context"].update(inp.get("context", {}))
        
        return merged
