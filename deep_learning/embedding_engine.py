"""
Embedding Engine - Generate and manage text embeddings using sentence transformers
"""

import logging
from typing import Dict, Any, List, Optional
import asyncio
import numpy as np
import hashlib
import re
import unicodedata
import torch
from datetime import datetime

logger = logging.getLogger(__name__)

class EmbeddingEngine:
    """
    Generate and manage text embeddings for semantic search and similarity
    Uses sentence-transformers for high-quality embeddings
    """
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.model = None
        self.embedding_dimension = 384  # Default for MiniLM
        self.embedding_cache = {}
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        # Load the model
        self._load_model()
        
        logger.info(f"Embedding Engine initialized with {model_name}")
    
    def _load_model(self):
        """Load the sentence transformer model"""
        try:
            from sentence_transformers import SentenceTransformer
            logger.info(f"Loading embedding model: {self.model_name}")
            self.model = SentenceTransformer(self.model_name, device=self.device)
            
            # Get embedding dimension
            test_embedding = self.model.encode("test")
            self.embedding_dimension = len(test_embedding)
            
            logger.info(f"Model loaded successfully. Embedding dimension: {self.embedding_dimension}")
            logger.info(f"Using device: {self.device}")
            
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            logger.info("Using offline lexical search")
            self.model = None
    
    async def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for text
        """
        if not text or not text.strip():
            return [0.0] * self.embedding_dimension
        
        # Check cache
        cache_key = text.lower().strip()
        if cache_key in self.embedding_cache:
            return self.embedding_cache[cache_key]
        
        # Generate embedding
        if self.model:
            try:
                # Run in thread pool to avoid blocking
                loop = asyncio.get_event_loop()
                embedding = await loop.run_in_executor(
                    None, 
                    self.model.encode, 
                    text
                )
                embedding = embedding.tolist()
            except Exception as e:
                logger.error(f"Error generating embedding: {e}")
                embedding = self._generate_pseudo_embedding(text)
        else:
            embedding = self._generate_pseudo_embedding(text)
        
        # Cache the embedding
        self.embedding_cache[cache_key] = embedding
        
        return embedding
    
    def _generate_pseudo_embedding(self, text: str) -> List[float]:
        """Signed feature hashing provides reproducible offline token matching."""
        vector = np.zeros(self.embedding_dimension)
        normalized = unicodedata.normalize("NFKC", text).casefold()
        for word in re.findall(r"\w+", normalized):
            digest = hashlib.blake2b(word.encode(), digest_size=8).digest()
            index = int.from_bytes(digest[:7], "little") % self.embedding_dimension
            vector[index] += 1 if digest[7] & 1 else -1
        return (vector / (np.linalg.norm(vector) or 1)).tolist()
    
    async def generate_batch_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts efficiently
        """
        if not texts:
            return []
        
        # Filter out empty texts and check cache
        valid_texts = []
        cached_embeddings = []
        indices_to_generate = []
        
        for i, text in enumerate(texts):
            if not text or not text.strip():
                cached_embeddings.append([0.0] * self.embedding_dimension)
                continue
            
            cache_key = text.lower().strip()
            if cache_key in self.embedding_cache:
                cached_embeddings.append(self.embedding_cache[cache_key])
            else:
                cached_embeddings.append(None)
                valid_texts.append(text)
                indices_to_generate.append(i)
        
        # Generate embeddings for uncached texts
        if valid_texts and self.model:
            try:
                loop = asyncio.get_event_loop()
                new_embeddings = await loop.run_in_executor(
                    None,
                    self.model.encode,
                    valid_texts
                )
                new_embeddings = new_embeddings.tolist()
                
                # Cache and place in correct positions
                for idx, (text_idx, embedding) in enumerate(zip(indices_to_generate, new_embeddings)):
                    cache_key = valid_texts[idx].lower().strip()
                    self.embedding_cache[cache_key] = embedding
                    cached_embeddings[text_idx] = embedding
                    
            except Exception as e:
                logger.error(f"Error generating batch embeddings: {e}")
                # Fall back to pseudo embeddings
                for text_idx, text in zip(indices_to_generate, valid_texts):
                    cached_embeddings[text_idx] = self._generate_pseudo_embedding(text)
        elif valid_texts:
            # Model not available, use pseudo embeddings
            for text_idx, text in zip(indices_to_generate, valid_texts):
                cached_embeddings[text_idx] = self._generate_pseudo_embedding(text)
        
        return cached_embeddings
    
    async def calculate_similarity(self, embedding1: List[float], embedding2: List[float]) -> float:
        """
        Calculate cosine similarity between two embeddings
        """
        vec1 = np.array(embedding1)
        vec2 = np.array(embedding2)
        
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return float(dot_product / (norm1 * norm2))
    
    async def find_similar(self, query_embedding: List[float], corpus_embeddings: List[List[float]], threshold: float = 0.7) -> List[tuple]:
        """
        Find similar embeddings in corpus
        """
        if not corpus_embeddings:
            return []
        
        similar_indices = []
        
        for i, corpus_embedding in enumerate(corpus_embeddings):
            similarity = await self.calculate_similarity(query_embedding, corpus_embedding)
            if similarity >= threshold:
                similar_indices.append((i, similarity))
        
        # Sort by similarity
        similar_indices.sort(key=lambda x: x[1], reverse=True)
        
        return similar_indices
    
    async def semantic_search(self, query: str, documents: List[str], top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Perform semantic search over documents
        """
        if not documents:
            return []
        
        # Generate query embedding
        query_embedding = await self.generate_embedding(query)
        
        # Generate document embeddings
        doc_embeddings = await self.generate_batch_embeddings(documents)
        
        # Calculate similarities
        results = []
        for i, doc_embedding in enumerate(doc_embeddings):
            similarity = await self.calculate_similarity(query_embedding, doc_embedding)
            results.append({
                "document": documents[i],
                "similarity": similarity,
                "index": i
            })
        
        # Sort by similarity and return top_k
        results.sort(key=lambda x: x["similarity"], reverse=True)
        
        return results[:top_k]
    
    async def cluster_embeddings(self, embeddings: List[List[float]], n_clusters: int = 3) -> List[int]:
        """
        Cluster embeddings into groups using K-means
        """
        if not embeddings or len(embeddings) < n_clusters:
            return [0] * len(embeddings)
        
        try:
            from sklearn.cluster import KMeans
            
            embeddings_array = np.array(embeddings)
            kmeans = KMeans(n_clusters=n_clusters, random_state=42)
            clusters = kmeans.fit_predict(embeddings_array)
            
            return clusters.tolist()
            
        except ImportError:
            logger.warning("scikit-learn not available, using random clustering")
            import random
            return [random.randint(0, n_clusters - 1) for _ in embeddings]
        except Exception as e:
            logger.error(f"Clustering error: {e}")
            return [0] * len(embeddings)
    
    async def classify_text(self, text: str, categories: List[str]) -> Dict[str, float]:
        """
        Classify text into categories with confidence scores
        """
        if not categories:
            return {}
        
        # Generate embedding for input text
        text_embedding = await self.generate_embedding(text)
        
        # Generate embeddings for categories
        category_embeddings = await self.generate_batch_embeddings(categories)
        
        # Calculate similarities
        scores = {}
        for category, cat_embedding in zip(categories, category_embeddings):
            similarity = await self.calculate_similarity(text_embedding, cat_embedding)
            scores[category] = similarity
        
        return scores
    
    async def detect_duplicates(self, texts: List[str], threshold: float = 0.95) -> List[tuple]:
        """
        Detect duplicate or near-duplicate texts
        """
        if len(texts) < 2:
            return []
        
        # Generate embeddings
        embeddings = await self.generate_batch_embeddings(texts)
        
        # Find similar pairs
        duplicates = []
        for i in range(len(texts)):
            for j in range(i + 1, len(texts)):
                similarity = await self.calculate_similarity(embeddings[i], embeddings[j])
                if similarity >= threshold:
                    duplicates.append((i, j, similarity))
        
        # Sort by similarity
        duplicates.sort(key=lambda x: x[2], reverse=True)
        
        return duplicates
    
    async def clear_cache(self):
        """
        Clear the embedding cache
        """
        self.embedding_cache.clear()
        logger.info("Embedding cache cleared")
    
    async def get_cache_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics
        """
        cache_size = len(str(self.embedding_cache))
        return {
            "cached_embeddings": len(self.embedding_cache),
            "cache_size_mb": cache_size / (1024 * 1024),
            "model_name": self.model_name,
            "embedding_dimension": self.embedding_dimension,
            "device": self.device,
            "model_loaded": self.model is not None
        }
    
    async def health_check(self) -> Dict[str, Any]:
        """
        Perform health check on the embedding engine
        """
        test_text = "Health check test"
        try:
            embedding = await self.generate_embedding(test_text)
            success = len(embedding) == self.embedding_dimension
        except Exception as e:
            success = False
            logger.error(f"Health check failed: {e}")
        
        return {
            "healthy": success,
            "mode": "transformer" if self.model is not None else "lexical",
            "model_loaded": self.model is not None,
            "model_name": self.model_name,
            "embedding_dimension": self.embedding_dimension,
            "device": self.device,
            "cache_stats": await self.get_cache_stats(),
            "timestamp": datetime.now().isoformat()
        }
