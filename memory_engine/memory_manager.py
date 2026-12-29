"""
Memory Manager - Coordinates all memory systems
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import asyncio

from .working_memory import WorkingMemory
from .long_term_memory import LongTermMemory
from .semantic_memory import SemanticMemory
from .procedural_memory import ProceduralMemory
from .preference_memory import PreferenceMemory
from .project_memory import ProjectMemory
from .experience_memory import ExperienceMemory

logger = logging.getLogger(__name__)

class MemoryManager:
    """
    Central coordinator for all memory systems
    """
    
    def __init__(self, embedding_engine=None):
        # Initialize all memory systems
        self.working_memory = WorkingMemory()
        self.long_term_memory = LongTermMemory()
        self.semantic_memory = SemanticMemory(embedding_engine=embedding_engine)
        self.procedural_memory = ProceduralMemory()
        self.preference_memory = PreferenceMemory()
        self.project_memory = ProjectMemory()
        self.experience_memory = ExperienceMemory()
        
        logger.info("Memory Manager initialized with all memory systems")
    
    async def store_working_memory(self, data: Dict[str, Any]) -> str:
        """Store data in working memory"""
        return await self.working_memory.store(data)
    
    async def store_long_term(self, data: Dict[str, Any], importance: float = 0.5) -> str:
        """Store data in long-term memory"""
        return await self.long_term_memory.store(data, importance)
    
    async def store_semantic(self, concept: str, embedding: List[float], context: Dict[str, Any] = None) -> str:
        """Store semantic memory with embedding"""
        return await self.semantic_memory.store(concept, embedding, context)
    
    async def store_procedural(self, skill: str, steps: List[Dict[str, Any]], context: Dict[str, Any] = None) -> str:
        """Store procedural memory (skills and procedures)"""
        return await self.procedural_memory.store(skill, steps, context)
    
    async def store_preference(self, preference_type: str, value: Any, context: Dict[str, Any] = None) -> str:
        """Store user preference"""
        return await self.preference_memory.store(preference_type, value, context)
    
    async def store_project(self, project_name: str, project_data: Dict[str, Any]) -> str:
        """Store project-specific memory"""
        return await self.project_memory.store(project_name, project_data)
    
    async def store_experience(self, experience: Dict[str, Any]) -> str:
        """Store experience for learning"""
        return await self.experience_memory.store(experience)
    
    async def store_improvement_suggestions(self, suggestions: List[str]) -> str:
        """Store improvement suggestions for future reference"""
        return await self.long_term_memory.store({
            "type": "improvement_suggestions",
            "suggestions": suggestions,
            "timestamp": datetime.now().isoformat()
        }, importance=0.7)
    
    async def retrieve(self, query: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Retrieve memories across all systems based on query
        """
        results = []
        
        # Search working memory
        working_results = await self.working_memory.retrieve(query)
        results.extend(working_results)
        
        # Search semantic memory if query involves concepts
        if query.get("concepts") or query.get("query"):
            semantic_results = await self.semantic_memory.retrieve(query)
            results.extend(semantic_results)
        
        # Search long-term memory
        long_term_results = await self.long_term_memory.retrieve(query)
        results.extend(long_term_results)
        
        # Search procedural memory if query involves skills
        if query.get("skill") or query.get("procedure"):
            procedural_results = await self.procedural_memory.retrieve(query)
            results.extend(procedural_results)
        
        # Search experience memory
        experience_results = await self.experience_memory.retrieve(query)
        results.extend(experience_results)
        
        # Rank and deduplicate results
        ranked_results = self._rank_results(results)
        
        return ranked_results[:10]  # Return top 10 results
    
    async def retrieve_similar(self, query_text: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Retrieve memories similar to the query text
        """
        # This would use embeddings in production
        return await self.semantic_memory.retrieve_similar(query_text, limit)
    
    async def retrieve_similar_plans(self, query: str, limit: int = 3) -> List[Dict[str, Any]]:
        """
        Retrieve similar past plans
        """
        return await self.experience_memory.retrieve_similar_plans(query, limit)
    
    def _rank_results(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Rank retrieval results by relevance and importance
        """
        # Simple ranking by importance and recency
        # In production, this would use more sophisticated ranking
        ranked = sorted(
            results,
            key=lambda x: (
                x.get("importance", 0.5),
                -self._recency_score(x.get("timestamp", ""))
            ),
            reverse=True
        )
        
        # Remove duplicates
        seen = set()
        unique_results = []
        for result in ranked:
            key = str(result.get("id", "")) + str(result.get("content", ""))
            if key not in seen:
                seen.add(key)
                unique_results.append(result)
        
        return unique_results
    
    def _recency_score(self, timestamp: str) -> float:
        """
        Calculate recency score from timestamp
        More recent = higher score
        """
        if not timestamp:
            return 0.0
        
        try:
            dt = datetime.fromisoformat(timestamp)
            age = (datetime.now() - dt).total_seconds()
            # Normalize to 0-1 range (24 hours = 1.0)
            return max(0, 1.0 - (age / 86400))
        except:
            return 0.0
    
    async def cleanup(self):
        """
        Perform memory cleanup and maintenance
        """
        logger.info("Performing memory cleanup")
        
        # Cleanup working memory (remove old items)
        await self.working_memory.cleanup()
        
        # Consolidate long-term memory
        await self.long_term_memory.consolidate()
        
        # Remove weak semantic associations
        await self.semantic_memory.prune_weak_connections()
        
        logger.info("Memory cleanup completed")
    
    async def get_stats(self) -> Dict[str, Any]:
        """
        Get statistics for all memory systems
        """
        return {
            "working_memory": await self.working_memory.get_stats(),
            "long_term_memory": await self.long_term_memory.get_stats(),
            "semantic_memory": await self.semantic_memory.get_stats(),
            "procedural_memory": await self.procedural_memory.get_stats(),
            "preference_memory": await self.preference_memory.get_stats(),
            "project_memory": await self.project_memory.get_stats(),
            "experience_memory": await self.experience_memory.get_stats(),
            "total_memories": sum([
                len(await self.working_memory.get_all()),
                len(await self.long_term_memory.get_all()),
                await self.semantic_memory.count(),
                await self.procedural_memory.count(),
                len(await self.preference_memory.get_all()),
                len(await self.project_memory.get_all()),
                len(await self.experience_memory.get_all())
            ])
        }
    
    async def search_all(self, query: str) -> List[Dict[str, Any]]:
        """
        Search across all memory systems
        """
        all_results = []
        
        # Search each memory system
        all_results.extend(await self.working_memory.search(query))
        all_results.extend(await self.long_term_memory.search(query))
        all_results.extend(await self.semantic_memory.search(query))
        all_results.extend(await self.procedural_memory.search(query))
        all_results.extend(await self.experience_memory.search(query))
        
        return self._rank_results(all_results)
