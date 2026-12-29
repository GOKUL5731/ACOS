"""
Agent Manager - Manage specialized AI agents
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid
import asyncio

logger = logging.getLogger(__name__)

class AgentManager:
    """
    Manage specialized AI agents for different tasks
    """
    
    def __init__(self):
        self.agents: Dict[str, Dict[str, Any]] = {}
        self.active_tasks: Dict[str, Dict[str, Any]] = {}
        self.lock = asyncio.Lock()
        
        # Initialize default agents
        self._initialize_default_agents()
        
        logger.info("Agent Manager initialized")
    
    def _initialize_default_agents(self):
        """
        Initialize default specialized agents
        """
        default_agents = [
            {
                "name": "research_agent",
                "type": "research",
                "capabilities": ["search", "analyze", "summarize"],
                "status": "active"
            },
            {
                "name": "coding_agent",
                "type": "coding",
                "capabilities": ["write_code", "debug", "refactor"],
                "status": "active"
            },
            {
                "name": "data_agent",
                "type": "data",
                "capabilities": ["process", "analyze", "visualize"],
                "status": "active"
            },
            {
                "name": "creative_agent",
                "type": "creative",
                "capabilities": ["generate", "edit", "brainstorm"],
                "status": "active"
            }
        ]
        
        for agent_config in default_agents:
            agent_id = str(uuid.uuid4())
            self.agents[agent_id] = {
                "id": agent_id,
                **agent_config,
                "created_at": datetime.now().isoformat()
            }
    
    async def create_agent(self, name: str, agent_type: str, capabilities: List[str]) -> str:
        """
        Create a new agent
        """
        agent_id = str(uuid.uuid4())
        
        agent = {
            "id": agent_id,
            "name": name,
            "type": agent_type,
            "capabilities": capabilities,
            "status": "active",
            "created_at": datetime.now().isoformat()
        }
        
        async with self.lock:
            self.agents[agent_id] = agent
        
        logger.info(f"Created agent: {name}")
        return agent_id
    
    async def assign_task(self, agent_id: str, task: Dict[str, Any]) -> str:
        """
        Assign a task to an agent
        """
        async with self.lock:
            if agent_id not in self.agents:
                raise ValueError(f"Agent not found: {agent_id}")
            
            task_id = str(uuid.uuid4())
            
            task_record = {
                "id": task_id,
                "agent_id": agent_id,
                "task": task,
                "status": "assigned",
                "created_at": datetime.now().isoformat()
            }
            
            self.active_tasks[task_id] = task_record
        
        # Execute the task
        result = await self._execute_agent_task(agent_id, task)
        
        async with self.lock:
            self.active_tasks[task_id]["status"] = "completed"
            self.active_tasks[task_id]["result"] = result
            self.active_tasks[task_id]["completed_at"] = datetime.now().isoformat()
        
        return task_id
    
    async def _execute_agent_task(self, agent_id: str, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a task using an agent
        """
        async with self.lock:
            agent = self.agents[agent_id]
        
        task_type = task.get("type")
        
        # Route task based on agent type
        if agent["type"] == "research":
            return await self._execute_research_task(task)
        elif agent["type"] == "coding":
            return await self._execute_coding_task(task)
        elif agent["type"] == "data":
            return await self._execute_data_task(task)
        elif agent["type"] == "creative":
            return await self._execute_creative_task(task)
        else:
            return await self._execute_generic_task(task)
    
    async def _execute_research_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a research task
        """
        return {
            "success": True,
            "agent_type": "research",
            "results": {
                "findings": "Research completed",
                "sources": ["source1", "source2"],
                "summary": "Task summary"
            }
        }
    
    async def _execute_coding_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a coding task
        """
        return {
            "success": True,
            "agent_type": "coding",
            "results": {
                "code": "Generated code",
                "language": "python",
                "explanation": "Code explanation"
            }
        }
    
    async def _execute_data_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a data task
        """
        return {
            "success": True,
            "agent_type": "data",
            "results": {
                "processed": True,
                "insights": ["insight1", "insight2"],
                "visualizations": []
            }
        }
    
    async def _execute_creative_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a creative task
        """
        return {
            "success": True,
            "agent_type": "creative",
            "results": {
                "content": "Generated creative content",
                "ideas": ["idea1", "idea2"]
            }
        }
    
    async def _execute_generic_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a generic task
        """
        return {
            "success": True,
            "agent_type": "generic",
            "results": {
                "output": "Task completed"
            }
        }
    
    async def get_agent(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """
        Get an agent by ID
        """
        async with self.lock:
            return self.agents.get(agent_id)
    
    async def list_agents(self, agent_type: str = None) -> List[Dict[str, Any]]:
        """
        List agents, optionally filtered by type
        """
        async with self.lock:
            agents = list(self.agents.values())
            
            if agent_type:
                agents = [a for a in agents if a["type"] == agent_type]
            
            return agents
    
    async def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a task by ID
        """
        async with self.lock:
            return self.active_tasks.get(task_id)
    
    async def list_tasks(self, agent_id: str = None) -> List[Dict[str, Any]]:
        """
        List tasks, optionally filtered by agent
        """
        async with self.lock:
            tasks = list(self.active_tasks.values())
            
            if agent_id:
                tasks = [t for t in tasks if t["agent_id"] == agent_id]
            
            return tasks
