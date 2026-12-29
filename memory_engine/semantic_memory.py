"""
Semantic Memory - Knowledge and concepts with vector embeddings
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid
import asyncio
import json
import numpy as np
import os

logger = logging.getLogger(__name__)

class SemanticMemory:
    """
    Semantic memory for storing concepts with vector embeddings
    Enables similarity-based retrieval and knowledge relationships
    Now enhanced with real sentence transformers
    """
    
    def __init__(self, storage_path: str = "data/semantic_memory.json", embedding_engine=None):
        self.storage_path = storage_path
        self.concepts: Dict[str, Dict[str, Any]] = {}
        self.relationships: Dict[str, List[str]] = {}  # concept_id -> related concept_ids
        self.lock = asyncio.Lock()
        self.embedding_engine = embedding_engine  # Real embedding engine
        
        # Create storage directory if it doesn't exist
        os.makedirs(os.path.dirname(storage_path) if os.path.dirname(storage_path) else ".", exist_ok=True)
        
        # Load existing concepts
        self._load()
        
        logger.info("Semantic Memory initialized")
    
    async def store(self, concept: str, embedding: List[float] = None, context: Dict[str, Any] = None) -> str:
        """
        Store a concept with its embedding
        If embedding is not provided, generate it using the embedding engine
        """
        async with self.lock:
            concept_id = str(uuid.uuid4())
            
            # Generate embedding if not provided and embedding engine is available
            if embedding is None and self.embedding_engine:
                embedding = await self.embedding_engine.generate_embedding(concept)
            elif embedding is None:
                # Fallback to pseudo embedding
                embedding = self._generate_pseudo_embedding(concept)
            
            concept_data = {
                "id": concept_id,
                "concept": concept,
                "embedding": embedding,
                "context": context or {},
                "timestamp": datetime.now().isoformat(),
                "access_count": 0
            }
            
            self.concepts[concept_id] = concept_data
            self.relationships[concept_id] = []
            
            # Find and establish relationships with similar concepts
            await self._establish_relationships(concept_id, embedding)
            
            self._save()
            
            logger.debug(f"Stored semantic concept: {concept} with embedding")
            return concept_id
    
    async def retrieve(self, query: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Retrieve concepts matching the query
        """
        async with self.lock:
            results = []
            
            for concept in self.concepts.values():
                if self._matches_query(concept, query):
                    concept["access_count"] += 1
                    results.append(concept)
            
            return results
    
    async def retrieve_similar(self, query_text: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Retrieve concepts similar to the query text
        """
        async with self.lock:
            # In production, this would use the query embedding
            # For now, use text similarity
            results = []
            query_lower = query_text.lower()
            
            for concept in self.concepts.values():
                concept_lower = concept["concept"].lower()
                similarity = self._text_similarity(query_lower, concept_lower)
                
                if similarity > 0.3:  # Threshold for similarity
                    results.append({
                        **concept,
                        "similarity": similarity
                    })
            
            # Sort by similarity
            results.sort(key=lambda x: x["similarity"], reverse=True)
            
            return results[:limit]
    
    async def get_related_concepts(self, concept_id: str, depth: int = 1) -> List[Dict[str, Any]]:
        """
        Get concepts related to the given concept
        """
        async with self.lock:
            if concept_id not in self.relationships:
                return []
            
            related_ids = self.relationships[concept_id]
            results = []
            
            for related_id in related_ids:
                if related_id in self.concepts:
                    results.append(self.concepts[related_id])
            
            return results
    
    async def add_relationship(self, concept_id_1: str, concept_id_2: str):
        """
        Add a relationship between two concepts
        """
        async with self.lock:
            if concept_id_1 in self.relationships and concept_id_2 in self.relationships:
                if concept_id_2 not in self.relationships[concept_id_1]:
                    self.relationships[concept_id_1].append(concept_id_2)
                if concept_id_1 not in self.relationships[concept_id_2]:
                    self.relationships[concept_id_2].append(concept_id_1)
                self._save()
    
    async def _establish_relationships(self, concept_id: str, embedding: List[float]):
        """
        Establish relationships with similar existing concepts
        """
        threshold = 0.7  # Similarity threshold
        
        for other_id, other_concept in self.concepts.items():
            if other_id == concept_id:
                continue
            
            other_embedding = other_concept.get("embedding", [])
            if other_embedding:
                similarity = self._cosine_similarity(embedding, other_embedding)
                
                if similarity > threshold:
                    await self.add_relationship(concept_id, other_id)
    
    def _cosine_similarity(self, embedding1: List[float], embedding2: List[float]) -> float:
        """
        Calculate cosine similarity between two embeddings
        """
        try:
            vec1 = np.array(embedding1)
            vec2 = np.array(embedding2)
            
            dot_product = np.dot(vec1, vec2)
            norm1 = np.linalg.norm(vec1)
            norm2 = np.linalg.norm(vec2)
            
            if norm1 == 0 or norm2 == 0:
                return 0.0
            
            return dot_product / (norm1 * norm2)
        except:
            return 0.0
    
    def _text_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate simple text similarity
        """
        # Simple word overlap similarity
        words1 = set(text1.split())
        words2 = set(text2.split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union)
    
    def _generate_pseudo_embedding(self, text: str) -> List[float]:
        """
        Generate a pseudo embedding (fallback when embedding engine is not available)
        """
        # Generate a consistent but pseudo-random embedding based on text
        hash_val = hash(text)
        np.random.seed(hash_val)
        embedding = np.random.rand(384).tolist()  # 384 is common embedding dimension
        return embedding
    
    def _matches_query(self, concept: Dict[str, Any], query: Dict[str, Any]) -> bool:
        """
        Check if concept matches the query
        """
        for key, value in query.items():
            if key not in concept or concept[key] != value:
                return False
        return True
    
    async def search(self, query_text: str) -> List[Dict[str, Any]]:
        """
        Search concepts for text content
        """
        async with self.lock:
            results = []
            query_lower = query_text.lower()
            
            for concept in self.concepts.values():
                concept_str = concept["concept"].lower()
                context_str = json.dumps(concept.get("context", {})).lower()
                
                if query_lower in concept_str or query_lower in context_str:
                    results.append(concept)
            
            return results
    
    async def prune_weak_connections(self):
        """
        Remove weak semantic connections
        """
        async with self.lock:
            pruned = 0
            
            for concept_id, related_ids in list(self.relationships.items()):
                # Keep only strong connections (would use embedding similarity in production)
                # For now, keep all connections
                pass
            
            logger.info(f"Pruned {pruned} weak semantic connections")
    
    async def count(self) -> int:
        """
        Get the number of stored concepts
        """
        async with self.lock:
            return len(self.concepts)
    
    def _load(self):
        """
        Load concepts from storage
        """
        try:
            with open(self.storage_path, 'r') as f:
                data = json.load(f)
                self.concepts = data.get("concepts", {})
                self.relationships = data.get("relationships", {})
            logger.info(f"Loaded {len(self.concepts)} semantic concepts from storage")
        except FileNotFoundError:
            logger.info("No existing semantic memory storage found, starting fresh")
            self.concepts = {}
            self.relationships = {}
        except Exception as e:
            logger.error(f"Error loading semantic memory: {e}")
            self.concepts = {}
            self.relationships = {}
    
    def _save(self):
        """
        Save concepts to storage
        """
        try:
            with open(self.storage_path, 'w') as f:
                json.dump({
                    "concepts": self.concepts,
                    "relationships": self.relationships
                }, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving semantic memory: {e}")
    
    async def get_stats(self) -> Dict[str, Any]:
        """
        Get semantic memory statistics
        """
        async with self.lock:
            total_relationships = sum(len(rels) for rels in self.relationships.values())
            avg_relationships = total_relationships / len(self.relationships) if self.relationships else 0
            
            return {
                "concept_count": len(self.concepts),
                "total_relationships": total_relationships,
                "average_relationships": avg_relationships,
                "storage_path": self.storage_path
            }
