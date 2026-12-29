"""
Long-term Memory - Persistent storage for important information
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import uuid
import asyncio
import json

logger = logging.getLogger(__name__)

class LongTermMemory:
    """
    Long-term memory for persistent storage of important information
    Uses importance-based consolidation
    """
    
    def __init__(self, storage_path: str = "data/long_term_memory.json"):
        self.storage_path = storage_path
        self.memories: Dict[str, Dict[str, Any]] = {}
        self.lock = asyncio.Lock()
        
        # Create storage directory if it doesn't exist
        import os
        os.makedirs(os.path.dirname(storage_path) if os.path.dirname(storage_path) else ".", exist_ok=True)
        
        # Load existing memories
        self._load()
        
        logger.info("Long-term Memory initialized")
    
    async def store(self, data: Dict[str, Any], importance: float = 0.5) -> str:
        """
        Store data in long-term memory with importance rating
        """
        async with self.lock:
            memory_id = str(uuid.uuid4())
            
            memory = {
                "id": memory_id,
                "data": data,
                "importance": importance,
                "timestamp": datetime.now().isoformat(),
                "access_count": 0,
                "last_accessed": None,
                "consolidated": False
            }
            
            self.memories[memory_id] = memory
            
            # Save to storage
            self._save()
            
            logger.debug(f"Stored long-term memory: {memory_id} with importance {importance}")
            return memory_id
    
    async def retrieve(self, query: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Retrieve long-term memories matching the query
        """
        async with self.lock:
            results = []
            
            for memory in self.memories.values():
                if self._matches_query(memory["data"], query):
                    memory["access_count"] += 1
                    memory["last_accessed"] = datetime.now().isoformat()
                    results.append(memory)
            
            # Sort by importance and access count
            results.sort(key=lambda x: (x["importance"], x["access_count"]), reverse=True)
            
            return results
    
    async def get(self, memory_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a specific long-term memory by ID
        """
        async with self.lock:
            memory = self.memories.get(memory_id)
            if memory:
                memory["access_count"] += 1
                memory["last_accessed"] = datetime.now().isoformat()
                self._save()
            return memory
    
    async def get_all(self) -> List[Dict[str, Any]]:
        """
        Get all long-term memories
        """
        async with self.lock:
            return list(self.memories.values())
    
    async def remove(self, memory_id: str) -> bool:
        """
        Remove a specific long-term memory
        """
        async with self.lock:
            if memory_id in self.memories:
                del self.memories[memory_id]
                self._save()
                return True
            return False
    
    async def consolidate(self):
        """
        Consolidate memories - strengthen important ones, weaken unused ones
        """
        async with self.lock:
            now = datetime.now()
            
            for memory in self.memories.values():
                # Increase importance for frequently accessed memories
                if memory["access_count"] > 10:
                    memory["importance"] = min(1.0, memory["importance"] + 0.1)
                    memory["consolidated"] = True
                
                # Decrease importance for rarely accessed old memories
                if memory["access_count"] < 2:
                    memory["importance"] = max(0.1, memory["importance"] - 0.05)
                
                # Update last accessed if set
                if memory["last_accessed"]:
                    last_accessed = datetime.fromisoformat(memory["last_accessed"])
                    if (now - last_accessed) > timedelta(days=30):
                        memory["importance"] = max(0.1, memory["importance"] - 0.1)
            
            # Remove very low importance memories
            to_remove = [
                mid for mid, mem in self.memories.items() 
                if mem["importance"] < 0.1 and mem["access_count"] < 2
            ]
            
            for memory_id in to_remove:
                del self.memories[memory_id]
            
            self._save()
            logger.info(f"Consolidated long-term memory, removed {len(to_remove)} low-importance memories")
    
    def _matches_query(self, data: Dict[str, Any], query: Dict[str, Any]) -> bool:
        """
        Check if memory data matches the query
        """
        for key, value in query.items():
            if key not in data:
                # Check nested structure
                if "." in key:
                    keys = key.split(".")
                    current = data
                    try:
                        for k in keys:
                            current = current[k]
                        if current != value:
                            return False
                    except (KeyError, TypeError):
                        return False
                else:
                    return False
            elif data[key] != value:
                return False
        return True
    
    async def search(self, query_text: str) -> List[Dict[str, Any]]:
        """
        Search long-term memory for text content
        """
        async with self.lock:
            results = []
            query_lower = query_text.lower()
            
            for memory in self.memories.values():
                data_str = json.dumps(memory["data"]).lower()
                if query_lower in data_str:
                    results.append(memory)
            
            return results
    
    def _load(self):
        """
        Load memories from storage
        """
        try:
            with open(self.storage_path, 'r') as f:
                self.memories = json.load(f)
            logger.info(f"Loaded {len(self.memories)} long-term memories from storage")
        except FileNotFoundError:
            logger.info("No existing long-term memory storage found, starting fresh")
            self.memories = {}
        except Exception as e:
            logger.error(f"Error loading long-term memory: {e}")
            self.memories = {}
    
    def _save(self):
        """
        Save memories to storage
        """
        try:
            with open(self.storage_path, 'w') as f:
                json.dump(self.memories, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving long-term memory: {e}")
    
    async def get_stats(self) -> Dict[str, Any]:
        """
        Get long-term memory statistics
        """
        async with self.lock:
            total_accesses = sum(m["access_count"] for m in self.memories.values())
            avg_importance = sum(m["importance"] for m in self.memories.values()) / len(self.memories) if self.memories else 0
            consolidated_count = sum(1 for m in self.memories.values() if m["consolidated"])
            
            return {
                "count": len(self.memories),
                "total_accesses": total_accesses,
                "average_importance": avg_importance,
                "consolidated_count": consolidated_count,
                "storage_path": self.storage_path
            }
