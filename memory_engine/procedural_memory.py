"""
Procedural Memory - Skills, procedures, and how-to knowledge
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid
import asyncio
import json

logger = logging.getLogger(__name__)

class ProceduralMemory:
    """
    Procedural memory for storing skills, procedures, and how-to knowledge
    """
    
    def __init__(self, storage_path: str = "data/procedural_memory.json"):
        self.storage_path = storage_path
        self.procedures: Dict[str, Dict[str, Any]] = {}
        self.lock = asyncio.Lock()
        
        # Create storage directory if it doesn't exist
        import os
        os.makedirs(os.path.dirname(storage_path) if os.path.dirname(storage_path) else ".", exist_ok=True)
        
        # Load existing procedures
        self._load()
        
        logger.info("Procedural Memory initialized")
    
    async def store(self, skill: str, steps: List[Dict[str, Any]], context: Dict[str, Any] = None) -> str:
        """
        Store a procedural skill/steps
        """
        async with self.lock:
            procedure_id = str(uuid.uuid4())
            
            procedure = {
                "id": procedure_id,
                "skill": skill,
                "steps": steps,
                "context": context or {},
                "timestamp": datetime.now().isoformat(),
                "access_count": 0,
                "success_rate": 1.0
            }
            
            self.procedures[procedure_id] = procedure
            self._save()
            
            logger.debug(f"Stored procedural skill: {skill}")
            return procedure_id
    
    async def retrieve(self, query: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Retrieve procedures matching the query
        """
        async with self.lock:
            results = []
            
            for procedure in self.procedures.values():
                if self._matches_query(procedure, query):
                    procedure["access_count"] += 1
                    results.append(procedure)
            
            return results
    
    async def get(self, procedure_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a specific procedure by ID
        """
        async with self.lock:
            procedure = self.procedures.get(procedure_id)
            if procedure:
                procedure["access_count"] += 1
            return procedure
    
    async def update_success_rate(self, procedure_id: str, success: bool):
        """
        Update the success rate of a procedure
        """
        async with self.lock:
            if procedure_id in self.procedures:
                procedure = self.procedures[procedure_id]
                # Simple exponential moving average
                current_rate = procedure["success_rate"]
                new_rate = current_rate * 0.9 + (1.0 if success else 0.0) * 0.1
                procedure["success_rate"] = new_rate
                self._save()
    
    def _matches_query(self, procedure: Dict[str, Any], query: Dict[str, Any]) -> bool:
        """
        Check if procedure matches the query
        """
        for key, value in query.items():
            if key not in procedure or procedure[key] != value:
                return False
        return True
    
    async def search(self, query_text: str) -> List[Dict[str, Any]]:
        """
        Search procedures for text content
        """
        async with self.lock:
            results = []
            query_lower = query_text.lower()
            
            for procedure in self.procedures.values():
                skill_str = procedure["skill"].lower()
                steps_str = json.dumps(procedure["steps"]).lower()
                
                if query_lower in skill_str or query_lower in steps_str:
                    results.append(procedure)
            
            return results
    
    async def count(self) -> int:
        """
        Get the number of stored procedures
        """
        async with self.lock:
            return len(self.procedures)
    
    def _load(self):
        """
        Load procedures from storage
        """
        try:
            with open(self.storage_path, 'r') as f:
                self.procedures = json.load(f)
            logger.info(f"Loaded {len(self.procedures)} procedures from storage")
        except FileNotFoundError:
            logger.info("No existing procedural memory storage found, starting fresh")
            self.procedures = {}
        except Exception as e:
            logger.error(f"Error loading procedural memory: {e}")
            self.procedures = {}
    
    def _save(self):
        """
        Save procedures to storage
        """
        try:
            with open(self.storage_path, 'w') as f:
                json.dump(self.procedures, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving procedural memory: {e}")
    
    async def get_stats(self) -> Dict[str, Any]:
        """
        Get procedural memory statistics
        """
        async with self.lock:
            total_accesses = sum(p["access_count"] for p in self.procedures.values())
            avg_success_rate = sum(p["success_rate"] for p in self.procedures.values()) / len(self.procedures) if self.procedures else 0
            
            return {
                "procedure_count": len(self.procedures),
                "total_accesses": total_accesses,
                "average_success_rate": avg_success_rate,
                "storage_path": self.storage_path
            }
