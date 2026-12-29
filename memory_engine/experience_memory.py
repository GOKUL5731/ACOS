"""
Experience Memory - Past experiences and learning outcomes
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid
import asyncio
import json

logger = logging.getLogger(__name__)

class ExperienceMemory:
    """
    Experience memory for storing past experiences and learning outcomes
    """
    
    def __init__(self, storage_path: str = "data/experience_memory.json"):
        self.storage_path = storage_path
        self.experiences: Dict[str, Dict[str, Any]] = {}
        self.lock = asyncio.Lock()
        
        # Create storage directory if it doesn't exist
        import os
        os.makedirs(os.path.dirname(storage_path) if os.path.dirname(storage_path) else ".", exist_ok=True)
        
        # Load existing experiences
        self._load()
        
        logger.info("Experience Memory initialized")
    
    async def store(self, experience: Dict[str, Any]) -> str:
        """
        Store an experience
        """
        async with self.lock:
            experience_id = str(uuid.uuid4())
            
            experience_record = {
                "id": experience_id,
                "experience": experience,
                "timestamp": datetime.now().isoformat(),
                "access_count": 0
            }
            
            self.experiences[experience_id] = experience_record
            self._save()
            
            logger.debug(f"Stored experience: {experience_id}")
            return experience_id
    
    async def retrieve(self, query: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Retrieve experiences matching the query
        """
        async with self.lock:
            results = []
            
            for exp_record in self.experiences.values():
                if self._matches_query(exp_record["experience"], query):
                    exp_record["access_count"] += 1
                    results.append(exp_record)
            
            return results
    
    async def retrieve_similar(self, query_text: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Retrieve experiences similar to the query
        """
        async with self.lock:
            results = []
            query_lower = query_text.lower()
            
            for exp_record in self.experiences.values():
                exp_str = json.dumps(exp_record["experience"]).lower()
                if query_lower in exp_str:
                    results.append(exp_record)
            
            return results[:limit]
    
    async def retrieve_similar_plans(self, query: str, limit: int = 3) -> List[Dict[str, Any]]:
        """
        Retrieve experiences with similar plans
        """
        async with self.lock:
            results = []
            query_lower = query.lower()
            
            for exp_record in self.experiences.values():
                experience = exp_record["experience"]
                # Check if experience has plan information
                if "plan" in experience or "reasoning" in experience:
                    exp_str = json.dumps(experience).lower()
                    if query_lower in exp_str:
                        results.append(exp_record)
            
            return results[:limit]
    
    def _matches_query(self, experience: Dict[str, Any], query: Dict[str, Any]) -> bool:
        """
        Check if experience matches the query
        """
        for key, value in query.items():
            if key not in experience or experience[key] != value:
                return False
        return True
    
    async def search(self, query_text: str) -> List[Dict[str, Any]]:
        """
        Search experiences for text content
        """
        async with self.lock:
            results = []
            query_lower = query_text.lower()
            
            for exp_record in self.experiences.values():
                exp_str = json.dumps(exp_record["experience"]).lower()
                if query_lower in exp_str:
                    results.append(exp_record)
            
            return results
    
    def _load(self):
        """
        Load experiences from storage
        """
        try:
            with open(self.storage_path, 'r') as f:
                self.experiences = json.load(f)
            logger.info(f"Loaded {len(self.experiences)} experiences from storage")
        except FileNotFoundError:
            logger.info("No existing experience memory storage found, starting fresh")
            self.experiences = {}
        except Exception as e:
            logger.error(f"Error loading experience memory: {e}")
            self.experiences = {}
    
    def _save(self):
        """
        Save experiences to storage
        """
        try:
            with open(self.storage_path, 'w') as f:
                json.dump(self.experiences, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving experience memory: {e}")
    
    async def get_stats(self) -> Dict[str, Any]:
        """
        Get experience memory statistics
        """
        async with self.lock:
            total_accesses = sum(exp["access_count"] for exp in self.experiences.values())
            successful_experiences = sum(
                1 for exp in self.experiences.values() 
                if exp["experience"].get("success", False)
            )
            
            return {
                "experience_count": len(self.experiences),
                "total_accesses": total_accesses,
                "successful_experiences": successful_experiences,
                "storage_path": self.storage_path
            }
