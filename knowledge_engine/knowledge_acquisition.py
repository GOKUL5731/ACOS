"""
Knowledge Acquisition - Learn from trusted sources and user-provided material
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import asyncio
import os

logger = logging.getLogger(__name__)

class KnowledgeAcquisition:
    """
    Acquire knowledge from trusted sources and user-provided material
    """
    
    def __init__(self, knowledge_graph, document_parser):
        self.knowledge_graph = knowledge_graph
        self.document_parser = document_parser
        
        # Trusted sources configuration
        self.trusted_sources = {
            "documentation": {
                "enabled": True,
                "priority": 1.0
            },
            "user_provided": {
                "enabled": True,
                "priority": 0.9
            },
            "external": {
                "enabled": False,  # Requires user approval
                "priority": 0.5
            }
        }
        
        logger.info("Knowledge Acquisition system initialized")
    
    async def learn_from_document(self, file_path: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Learn from a document file
        """
        logger.info(f"Learning from document: {file_path}")
        
        # Parse the document
        parsed_doc = await self.document_parser.parse_document(file_path)
        
        # Extract knowledge
        knowledge = await self._extract_knowledge(parsed_doc)
        
        # Add to knowledge graph
        added_nodes = []
        added_edges = []
        
        for concept in knowledge.get("concepts", []):
            node_id = await self.knowledge_graph.add_concept(
                concept,
                {"source": file_path, "context": context}
            )
            added_nodes.append(node_id)
        
        # Create relationships between concepts
        for i, concept1 in enumerate(knowledge.get("concepts", [])):
            for concept2 in knowledge.get("concepts", [])[i+1:]:
                await self.knowledge_graph.relate_concepts(
                    concept1, concept2, "co_occurs_in"
                )
                added_edges.append((concept1, concept2))
        
        return {
            "status": "success",
            "document": file_path,
            "concepts_learned": len(added_nodes),
            "relationships_created": len(added_edges),
            "summary": await self.document_parser.extract_summaries(parsed_doc),
            "timestamp": datetime.now().isoformat()
        }
    
    async def learn_from_text(self, text: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Learn from text input
        """
        logger.info("Learning from text input")
        
        # Treat text as a document
        knowledge = {
            "concepts": self.document_parser._extract_concepts(text),
            "source": "text_input",
            "context": context
        }
        
        # Add to knowledge graph
        added_nodes = []
        for concept in knowledge["concepts"]:
            node_id = await self.knowledge_graph.add_concept(
                concept,
                {"source": "text_input", "context": context}
            )
            added_nodes.append(node_id)
        
        return {
            "status": "success",
            "concepts_learned": len(added_nodes),
            "concepts": knowledge["concepts"],
            "timestamp": datetime.now().isoformat()
        }
    
    async def learn_from_directory(self, directory_path: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Learn from all documents in a directory
        """
        logger.info(f"Learning from directory: {directory_path}")
        
        if not os.path.exists(directory_path):
            raise FileNotFoundError(f"Directory not found: {directory_path}")
        
        results = []
        total_concepts = 0
        total_relationships = 0
        
        # Process all supported files
        for filename in os.listdir(directory_path):
            file_path = os.path.join(directory_path, filename)
            
            if os.path.isfile(file_path):
                file_ext = self.document_parser._get_file_extension(file_path)
                
                if file_ext in self.document_parser.supported_formats:
                    try:
                        result = await self.learn_from_document(file_path, context)
                        results.append(result)
                        total_concepts += result["concepts_learned"]
                        total_relationships += result["relationships_created"]
                    except Exception as e:
                        logger.error(f"Error processing {filename}: {e}")
        
        return {
            "status": "success",
            "directory": directory_path,
            "files_processed": len(results),
            "total_concepts_learned": total_concepts,
            "total_relationships_created": total_relationships,
            "results": results,
            "timestamp": datetime.now().isoformat()
        }
    
    async def _extract_knowledge(self, parsed_document: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract knowledge from a parsed document
        """
        doc_type = parsed_document.get("type")
        
        if doc_type == "text_document":
            return {
                "concepts": parsed_document.get("concepts", []),
                "structure": {
                    "headings": parsed_document.get("headings", []),
                    "paragraphs": len(parsed_document.get("paragraphs", []))
                }
            }
        elif doc_type == "json_document":
            return {
                "concepts": self._extract_json_concepts(parsed_document.get("data", {})),
                "structure": parsed_document.get("structure", {})
            }
        else:
            return {
                "concepts": [],
                "structure": {}
            }
    
    def _extract_json_concepts(self, data: Any, prefix: str = "") -> List[str]:
        """
        Extract concepts from JSON data
        """
        concepts = []
        
        if isinstance(data, dict):
            for key, value in data.items():
                concepts.append(key)
                if isinstance(value, (dict, list)):
                    concepts.extend(self._extract_json_concepts(value, f"{prefix}.{key}"))
        elif isinstance(data, list):
            for item in data:
                if isinstance(item, (dict, list)):
                    concepts.extend(self._extract_json_concepts(item, prefix))
        
        return concepts
    
    async def verify_knowledge_quality(self, knowledge: Dict[str, Any]) -> Dict[str, Any]:
        """
        Verify the quality of acquired knowledge
        """
        concepts = knowledge.get("concepts", [])
        
        quality_metrics = {
            "concept_count": len(concepts),
            "unique_concepts": len(set(concepts)),
            "avg_concept_length": sum(len(c) for c in concepts) / len(concepts) if concepts else 0,
            "has_structure": bool(knowledge.get("structure")),
            "source_reliability": self._assess_source_reliability(knowledge)
        }
        
        # Calculate overall quality score
        quality_score = (
            min(quality_metrics["unique_concepts"] / 10, 1.0) * 0.3 +
            min(quality_metrics["avg_concept_length"] / 10, 1.0) * 0.2 +
            (1.0 if quality_metrics["has_structure"] else 0.0) * 0.2 +
            quality_metrics["source_reliability"] * 0.3
        )
        
        return {
            "quality_score": quality_score,
            "metrics": quality_metrics,
            "acceptable": quality_score > 0.5
        }
    
    def _assess_source_reliability(self, knowledge: Dict[str, Any]) -> float:
        """
        Assess the reliability of the knowledge source
        """
        source = knowledge.get("source", "unknown")
        
        if source == "documentation":
            return 1.0
        elif source == "user_provided":
            return 0.9
        elif source == "text_input":
            return 0.7
        else:
            return 0.5
    
    async def configure_trusted_source(self, source_type: str, enabled: bool, priority: float = 0.5):
        """
        Configure a trusted source
        """
        if source_type in self.trusted_sources:
            self.trusted_sources[source_type]["enabled"] = enabled
            self.trusted_sources[source_type]["priority"] = priority
            logger.info(f"Updated trusted source: {source_type}")
        else:
            logger.warning(f"Unknown source type: {source_type}")
    
    async def get_trusted_sources(self) -> Dict[str, Any]:
        """
        Get current trusted source configuration
        """
        return self.trusted_sources
