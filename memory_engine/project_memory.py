"""
Project Memory - Project-specific information and context
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid
import asyncio
import json

logger = logging.getLogger(__name__)

class ProjectMemory:
    """
    Project memory for storing project-specific information and context
    """
    
    def __init__(self, storage_path: str = "data/project_memory.json"):
        self.storage_path = storage_path
        self.projects: Dict[str, Dict[str, Any]] = {}
        self.lock = asyncio.Lock()
        
        # Create storage directory if it doesn't exist
        import os
        os.makedirs(os.path.dirname(storage_path) if os.path.dirname(storage_path) else ".", exist_ok=True)
        
        # Load existing projects
        self._load()
        
        logger.info("Project Memory initialized")
    
    async def store(self, project_name: str, project_data: Dict[str, Any]) -> str:
        """
        Store project information
        """
        async with self.lock:
            project_id = str(uuid.uuid4())
            
            project = {
                "id": project_id,
                "name": project_name,
                "data": project_data,
                "timestamp": datetime.now().isoformat(),
                "last_accessed": datetime.now().isoformat()
            }
            
            self.projects[project_id] = project
            self._save()
            
            logger.debug(f"Stored project: {project_name}")
            return project_id
    
    async def get_project(self, project_name: str) -> Optional[Dict[str, Any]]:
        """
        Get project by name
        """
        async with self.lock:
            for project in self.projects.values():
                if project["name"] == project_name:
                    project["last_accessed"] = datetime.now().isoformat()
                    return project
            return None
    
    async def retrieve(self, query: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Retrieve projects matching the query
        """
        async with self.lock:
            results = []
            
            for project in self.projects.values():
                if self._matches_query(project, query):
                    project["last_accessed"] = datetime.now().isoformat()
                    results.append(project)
            
            return results
    
    async def get_all(self) -> List[Dict[str, Any]]:
        """
        Get all projects
        """
        async with self.lock:
            return list(self.projects.values())
    
    def _matches_query(self, project: Dict[str, Any], query: Dict[str, Any]) -> bool:
        """
        Check if project matches the query
        """
        for key, value in query.items():
            if key not in project or project[key] != value:
                return False
        return True
    
    def _load(self):
        """
        Load projects from storage
        """
        try:
            with open(self.storage_path, 'r') as f:
                self.projects = json.load(f)
            logger.info(f"Loaded {len(self.projects)} projects from storage")
        except FileNotFoundError:
            logger.info("No existing project memory storage found, starting fresh")
            self.projects = {}
        except Exception as e:
            logger.error(f"Error loading project memory: {e}")
            self.projects = {}
    
    def _save(self):
        """
        Save projects to storage
        """
        try:
            with open(self.storage_path, 'w') as f:
                json.dump(self.projects, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving project memory: {e}")
    
    async def get_stats(self) -> Dict[str, Any]:
        """
        Get project memory statistics
        """
        async with self.lock:
            return {
                "project_count": len(self.projects),
                "storage_path": self.storage_path
            }
