"""
Preference Memory - User preferences and settings
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid
import asyncio
import json

logger = logging.getLogger(__name__)

class PreferenceMemory:
    """
    Preference memory for storing user preferences and settings
    """
    
    def __init__(self, storage_path: str = "data/preference_memory.json"):
        self.storage_path = storage_path
        self.preferences: Dict[str, Dict[str, Any]] = {}
        self.lock = asyncio.Lock()
        
        # Create storage directory if it doesn't exist
        import os
        os.makedirs(os.path.dirname(storage_path) if os.path.dirname(storage_path) else ".", exist_ok=True)
        
        # Load existing preferences
        self._load()
        
        logger.info("Preference Memory initialized")
    
    async def store(self, preference_type: str, value: Any, context: Dict[str, Any] = None) -> str:
        """
        Store a user preference
        """
        async with self.lock:
            preference_id = str(uuid.uuid4())
            
            preference = {
                "id": preference_id,
                "type": preference_type,
                "value": value,
                "context": context or {},
                "timestamp": datetime.now().isoformat()
            }
            
            self.preferences[preference_id] = preference
            self._save()
            
            logger.debug(f"Stored preference: {preference_type} = {value}")
            return preference_id
    
    async def get(self, preference_type: str) -> Optional[Any]:
        """
        Get the latest value for a preference type
        """
        async with self.lock:
            # Find the most recent preference of this type
            matching = [
                pref for pref in self.preferences.values() 
                if pref["type"] == preference_type
            ]
            
            if matching:
                # Return the most recent
                latest = max(matching, key=lambda x: x["timestamp"])
                return latest["value"]
            
            return None
    
    async def retrieve(self, query: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Retrieve preferences matching the query
        """
        async with self.lock:
            results = []
            
            for preference in self.preferences.values():
                if self._matches_query(preference, query):
                    results.append(preference)
            
            return results
    
    async def get_all(self) -> List[Dict[str, Any]]:
        """
        Get all preferences
        """
        async with self.lock:
            return list(self.preferences.values())
    
    def _matches_query(self, preference: Dict[str, Any], query: Dict[str, Any]) -> bool:
        """
        Check if preference matches the query
        """
        for key, value in query.items():
            if key not in preference or preference[key] != value:
                return False
        return True
    
    def _load(self):
        """
        Load preferences from storage
        """
        try:
            with open(self.storage_path, 'r') as f:
                self.preferences = json.load(f)
            logger.info(f"Loaded {len(self.preferences)} preferences from storage")
        except FileNotFoundError:
            logger.info("No existing preference memory storage found, starting fresh")
            self.preferences = {}
        except Exception as e:
            logger.error(f"Error loading preference memory: {e}")
            self.preferences = {}
    
    def _save(self):
        """
        Save preferences to storage
        """
        try:
            with open(self.storage_path, 'w') as f:
                json.dump(self.preferences, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving preference memory: {e}")
    
    async def get_stats(self) -> Dict[str, Any]:
        """
        Get preference memory statistics
        """
        async with self.lock:
            # Count unique preference types
            unique_types = len(set(pref["type"] for pref in self.preferences.values()))
            
            return {
                "preference_count": len(self.preferences),
                "unique_types": unique_types,
                "storage_path": self.storage_path
            }
