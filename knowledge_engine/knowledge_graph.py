"""
Knowledge Graph - Structured knowledge representation with relationships
"""

import logging
from typing import Dict, Any, List, Optional, Set
from datetime import datetime
import uuid
import asyncio
import json

logger = logging.getLogger(__name__)

class KnowledgeGraph:
    """
    Knowledge graph for storing structured knowledge with relationships
    """
    
    def __init__(self, storage_path: str = "data/knowledge_graph.json"):
        self.storage_path = storage_path
        self.nodes: Dict[str, Dict[str, Any]] = {}  # node_id -> node data
        self.edges: Dict[str, List[Dict[str, Any]]] = {}  # node_id -> list of edges
        self.lock = asyncio.Lock()
        
        # Create storage directory if it doesn't exist
        import os
        os.makedirs(os.path.dirname(storage_path) if os.path.dirname(storage_path) else ".", exist_ok=True)
        
        # Load existing graph
        self._load()
        
        logger.info("Knowledge Graph initialized")
    
    async def add_node(self, node_type: str, properties: Dict[str, Any]) -> str:
        """
        Add a node to the knowledge graph
        """
        async with self.lock:
            node_id = str(uuid.uuid4())
            
            node = {
                "id": node_id,
                "type": node_type,
                "properties": properties,
                "timestamp": datetime.now().isoformat(),
                "access_count": 0
            }
            
            self.nodes[node_id] = node
            self.edges[node_id] = []
            
            self._save()
            
            logger.debug(f"Added node: {node_type} with properties {properties}")
            return node_id
    
    async def add_edge(self, source_id: str, target_id: str, edge_type: str, properties: Dict[str, Any] = None) -> str:
        """
        Add an edge between two nodes
        """
        async with self.lock:
            if source_id not in self.nodes or target_id not in self.nodes:
                raise ValueError("Source or target node does not exist")
            
            edge_id = str(uuid.uuid4())
            
            edge = {
                "id": edge_id,
                "source": source_id,
                "target": target_id,
                "type": edge_type,
                "properties": properties or {},
                "timestamp": datetime.now().isoformat()
            }
            
            self.edges[source_id].append(edge)
            
            self._save()
            
            logger.debug(f"Added edge: {source_id} -> {target_id} ({edge_type})")
            return edge_id
    
    async def get_node(self, node_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a node by ID
        """
        async with self.lock:
            node = self.nodes.get(node_id)
            if node:
                node["access_count"] += 1
            return node
    
    async def get_neighbors(self, node_id: str) -> List[Dict[str, Any]]:
        """
        Get all neighboring nodes of a node
        """
        async with self.lock:
            if node_id not in self.edges:
                return []
            
            neighbors = []
            for edge in self.edges[node_id]:
                target_id = edge["target"]
                if target_id in self.nodes:
                    neighbors.append({
                        "node": self.nodes[target_id],
                        "edge": edge
                    })
            
            return neighbors
    
    async def query(self, query: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Query the knowledge graph
        """
        async with self.lock:
            results = []
            
            for node in self.nodes.values():
                if self._matches_query(node, query):
                    node["access_count"] += 1
                    results.append(node)
            
            return results
    
    async def get_graph_data(self) -> Dict[str, Any]:
        """
        Get graph data for visualization
        """
        async with self.lock:
            nodes_data = []
            edges_data = []
            
            for node in self.nodes.values():
                nodes_data.append({
                    "id": node["id"],
                    "type": node["type"],
                    "properties": node["properties"],
                    "access_count": node["access_count"]
                })
            
            for source_id, edges in self.edges.items():
                for edge in edges:
                    edges_data.append({
                        "source": edge["source"],
                        "target": edge["target"],
                        "type": edge["type"],
                        "properties": edge["properties"]
                    })
            
            return {
                "nodes": nodes_data,
                "edges": edges_data,
                "stats": await self.get_stats()
            }
    
    async def add_concept(self, concept: str, context: Dict[str, Any] = None) -> str:
        """
        Add a concept node to the graph
        """
        return await self.add_node("concept", {
            "name": concept,
            "context": context or {}
        })
    
    async def relate_concepts(self, concept1: str, concept2: str, relationship: str):
        """
        Create a relationship between two concepts
        """
        # Find or create concept nodes
        concept1_id = await self._find_or_create_concept(concept1)
        concept2_id = await self._find_or_create_concept(concept2)
        
        # Add edge
        await self.add_edge(concept1_id, concept2_id, relationship)
    
    async def _find_or_create_concept(self, concept: str) -> str:
        """
        Find existing concept node or create a new one
        """
        # Search for existing concept
        for node_id, node in self.nodes.items():
            if node["type"] == "concept" and node["properties"].get("name") == concept:
                return node_id
        
        # Create new concept
        return await self.add_concept(concept)
    
    def _matches_query(self, node: Dict[str, Any], query: Dict[str, Any]) -> bool:
        """
        Check if node matches the query
        """
        node_type = query.get("type")
        properties = query.get("properties", {})
        
        if node_type and node["type"] != node_type:
            return False
        
        for key, value in properties.items():
            if key not in node["properties"] or node["properties"][key] != value:
                return False
        
        return True
    
    def _load(self):
        """
        Load graph from storage
        """
        try:
            with open(self.storage_path, 'r') as f:
                data = json.load(f)
                self.nodes = data.get("nodes", {})
                self.edges = data.get("edges", {})
            logger.info(f"Loaded knowledge graph with {len(self.nodes)} nodes and {sum(len(e) for e in self.edges.values())} edges")
        except FileNotFoundError:
            logger.info("No existing knowledge graph storage found, starting fresh")
            self.nodes = {}
            self.edges = {}
        except Exception as e:
            logger.error(f"Error loading knowledge graph: {e}")
            self.nodes = {}
            self.edges = {}
    
    def _save(self):
        """
        Save graph to storage
        """
        try:
            with open(self.storage_path, 'w') as f:
                json.dump({
                    "nodes": self.nodes,
                    "edges": self.edges
                }, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving knowledge graph: {e}")
    
    async def get_stats(self) -> Dict[str, Any]:
        """
        Get knowledge graph statistics
        """
        async with self.lock:
            total_edges = sum(len(edges) for edges in self.edges.values())
            node_types = {}
            
            for node in self.nodes.values():
                node_type = node["type"]
                node_types[node_type] = node_types.get(node_type, 0) + 1
            
            return {
                "node_count": len(self.nodes),
                "edge_count": total_edges,
                "node_types": node_types,
                "storage_path": self.storage_path
            }
