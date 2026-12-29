"""
Working Memory - Short-term memory for current cognitive operations
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import uuid
import asyncio

logger = logging.getLogger(__name__)

class WorkingMemory:
    """
    Short-term memory for holding information during cognitive processing
    Similar to human working memory - limited capacity, fast access
    """
    
    def __init__(self, capacity: int = 7, duration_minutes: int = 30):
        self.capacity = capacity
        self.duration = timedelta(minutes=duration_minutes)
        self.memories: Dict[str, Dict[str, Any]] = {}
        self.lock = asyncio.Lock()
        
        logger.info(f"Working Memory initialized with capacity {capacity}")
    
    async def store(self, data: Dict[str, Any]) -> str:
        """
        Store data in working memory
        """
        async with self.lock:
            # Generate unique ID
            memory_id = str(uuid.uuid4())
            
            memory = {
                "id": memory_id,
                "data": data,
                "timestamp": datetime.now().isoformat(),
                "access_count": 0,
                "importance": data.get("importance", 0.5)
            }
            
            # Add to memory
            self.memories[memory_id] = memory
            
            # Enforce capacity
            await self._enforce_capacity()
            
            logger.debug(f"Stored working memory: {memory_id}")
            return memory_id
    
    async def retrieve(self, query: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Retrieve working memories matching the query
        """
        async with self.lock:
            # Cleanup expired memories first
            await self._cleanup_expired()
            
            results = []
            
            for memory_id, memory in self.memories.items():
                if self._matches_query(memory["data"], query):
                    # Update access count
                    memory["access_count"] += 1
                    memory["last_accessed"] = datetime.now().isoformat()
                    results.append(memory)
            
            return results
    
    async def get(self, memory_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a specific working memory by ID
        """
        async with self.lock:
            memory = self.memories.get(memory_id)
            if memory:
                memory["access_count"] += 1
                memory["last_accessed"] = datetime.now().isoformat()
            return memory
    
    async def get_all(self) -> List[Dict[str, Any]]:
        """
        Get all working memories
        """
        async with self.lock:
            await self._cleanup_expired()
            return list(self.memories.values())
    
    async def remove(self, memory_id: str) -> bool:
        """
        Remove a specific working memory
        """
        async with self.lock:
            if memory_id in self.memories:
                del self.memories[memory_id]
                return True
            return False
    
    async def clear(self):
        """
        Clear all working memories
        """
        async with self.lock:
            self.memories.clear()
            logger.info("Working memory cleared")
    
    async def _enforce_capacity(self):
        """
        Enforce capacity limit by removing least important/accessed memories
        """
        while len(self.memories) > self.capacity:
            # Find memory to remove (lowest importance, lowest access count)
            to_remove = min(
                self.memories.items(),
                key=lambda x: (x[1]["importance"], x[1]["access_count"])
            )
            del self.memories[to_remove[0]]
            logger.debug(f"Removed working memory due to capacity: {to_remove[0]}")
    
    async def _cleanup_expired(self):
        """
        Remove expired memories
        """
        now = datetime.now()
        expired_ids = []
        
        for memory_id, memory in self.memories.items():
            timestamp = datetime.fromisoformat(memory["timestamp"])
            if now - timestamp > self.duration:
                expired_ids.append(memory_id)
        
        for memory_id in expired_ids:
            del self.memories[memory_id]
            logger.debug(f"Removed expired working memory: {memory_id}")
    
    def _matches_query(self, data: Dict[str, Any], query: Dict[str, Any]) -> bool:
        """
        Check if memory data matches the query
        """
        for key, value in query.items():
            if key not in data or data[key] != value:
                return False
        return True
    
    async def search(self, query_text: str) -> List[Dict[str, Any]]:
        """
        Search working memory for text content
        """
        async with self.lock:
            results = []
            query_lower = query_text.lower()
            
            for memory in self.memories.values():
                # Search in data fields
                data_str = str(memory["data"]).lower()
                if query_lower in data_str:
                    results.append(memory)
            
            return results
    
    async def cleanup(self):
        """
        Perform cleanup operations
        """
        await self._cleanup_expired()
        await self._enforce_capacity()
    
    async def get_stats(self) -> Dict[str, Any]:
        """
        Get working memory statistics
        """
        async with self.lock:
            await self._cleanup_expired()
            
            total_accesses = sum(m["access_count"] for m in self.memories.values())
            avg_importance = sum(m["importance"] for m in self.memories.values()) / len(self.memories) if self.memories else 0
            
            return {
                "count": len(self.memories),
                "capacity": self.capacity,
                "utilization": len(self.memories) / self.capacity if self.capacity > 0 else 0,
                "total_accesses": total_accesses,
                "average_importance": avg_importance,
                "duration_minutes": self.duration.total_seconds() / 60
            }
