"""
Document Parser - Parse and extract knowledge from documents
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import asyncio
import os

logger = logging.getLogger(__name__)

class DocumentParser:
    """
    Parse documents and extract knowledge for the knowledge graph
    """
    
    def __init__(self):
        self.supported_formats = [
            "txt", "md", "pdf", "docx", "html", "json"
        ]
        
        logger.info("Document Parser initialized")
    
    async def parse_document(self, file_path: str) -> Dict[str, Any]:
        """
        Parse a document and extract structured knowledge
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Document not found: {file_path}")
        
        file_ext = self._get_file_extension(file_path)
        
        if file_ext not in self.supported_formats:
            raise ValueError(f"Unsupported file format: {file_ext}")
        
        # Parse based on file type
        if file_ext in ["txt", "md"]:
            return await self._parse_text_file(file_path)
        elif file_ext == "json":
            return await self._parse_json_file(file_path)
        elif file_ext == "html":
            return await self._parse_html_file(file_path)
        else:
            # For PDF, DOCX, etc., would use specialized libraries
            return await self._parse_generic_file(file_path)
    
    async def _parse_text_file(self, file_path: str) -> Dict[str, Any]:
        """
        Parse a plain text or markdown file
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Extract structure
        lines = content.split('\n')
        
        # Extract headings (markdown style)
        headings = []
        for i, line in enumerate(lines):
            if line.startswith('#'):
                level = len(line) - len(line.lstrip('#'))
                text = line.lstrip('#').strip()
                headings.append({
                    "level": level,
                    "text": text,
                    "line": i
                })
        
        # Extract paragraphs
        paragraphs = []
        current_paragraph = []
        for line in lines:
            if line.strip():
                current_paragraph.append(line.strip())
            else:
                if current_paragraph:
                    paragraphs.append(' '.join(current_paragraph))
                    current_paragraph = []
        
        if current_paragraph:
            paragraphs.append(' '.join(current_paragraph))
        
        # Extract key concepts (simple keyword extraction)
        concepts = self._extract_concepts(content)
        
        return {
            "type": "text_document",
            "file_path": file_path,
            "content": content,
            "headings": headings,
            "paragraphs": paragraphs,
            "concepts": concepts,
            "line_count": len(lines),
            "word_count": len(content.split()),
            "parsed_at": datetime.now().isoformat()
        }
    
    async def _parse_json_file(self, file_path: str) -> Dict[str, Any]:
        """
        Parse a JSON file
        """
        import json
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return {
            "type": "json_document",
            "file_path": file_path,
            "data": data,
            "structure": self._analyze_json_structure(data),
            "parsed_at": datetime.now().isoformat()
        }
    
    async def _parse_html_file(self, file_path: str) -> Dict[str, Any]:
        """
        Parse an HTML file
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Simple HTML parsing (would use BeautifulSoup in production)
        # Extract text content
        text_content = self._extract_text_from_html(content)
        
        # Extract links
        links = self._extract_links_from_html(content)
        
        return {
            "type": "html_document",
            "file_path": file_path,
            "content": content,
            "text_content": text_content,
            "links": links,
            "parsed_at": datetime.now().isoformat()
        }
    
    async def _parse_generic_file(self, file_path: str) -> Dict[str, Any]:
        """
        Parse a generic file (placeholder for specialized parsers)
        """
        return {
            "type": "generic_document",
            "file_path": file_path,
            "note": "Specialized parser needed for this file type",
            "parsed_at": datetime.now().isoformat()
        }
    
    def _get_file_extension(self, file_path: str) -> str:
        """
        Get file extension
        """
        return os.path.splitext(file_path)[1].lower().lstrip('.')
    
    def _extract_concepts(self, text: str) -> List[str]:
        """
        Extract key concepts from text
        """
        # Simple keyword extraction
        words = text.lower().split()
        
        # Filter out common words
        common_words = {
            "the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
            "have", "has", "had", "do", "does", "did", "will", "would", "could",
            "should", "may", "might", "must", "shall", "can", "to", "of", "in",
            "for", "on", "with", "at", "by", "from", "as", "into", "through",
            "during", "before", "after", "above", "below", "between", "under",
            "again", "further", "then", "once", "here", "there", "when", "where",
            "why", "how", "all", "each", "few", "more", "most", "other", "some",
            "such", "no", "nor", "not", "only", "own", "same", "so", "than",
            "too", "very", "just", "and", "but", "if", "or", "because", "until",
            "while", "about", "against", "between", "into", "through"
        }
        
        # Count word frequencies
        word_freq = {}
        for word in words:
            if len(word) > 3 and word not in common_words:
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Get top concepts
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        concepts = [word for word, freq in sorted_words[:10]]
        
        return concepts
    
    def _analyze_json_structure(self, data: Any, path: str = "") -> Dict[str, Any]:
        """
        Analyze the structure of JSON data
        """
        structure = {
            "type": type(data).__name__,
            "path": path
        }
        
        if isinstance(data, dict):
            structure["keys"] = list(data.keys())
            structure["key_count"] = len(data.keys())
        elif isinstance(data, list):
            structure["length"] = len(data)
            if len(data) > 0:
                structure["item_type"] = type(data[0]).__name__
        
        return structure
    
    def _extract_text_from_html(self, html: str) -> str:
        """
        Extract text content from HTML
        """
        # Simple HTML tag removal
        import re
        text = re.sub(r'<[^>]+>', '', html)
        return text.strip()
    
    def _extract_links_from_html(self, html: str) -> List[Dict[str, str]]:
        """
        Extract links from HTML
        """
        import re
        link_pattern = r'<a\s+(?:[^>]*?\s+)?href="([^"]*)"[^>]*>([^<]*)</a>'
        matches = re.findall(link_pattern, html)
        
        links = []
        for url, text in matches:
            links.append({"url": url, "text": text})
        
        return links
    
    async def extract_summaries(self, parsed_document: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract summaries from a parsed document
        """
        doc_type = parsed_document.get("type")
        
        if doc_type == "text_document":
            return self._summarize_text_document(parsed_document)
        elif doc_type == "json_document":
            return self._summarize_json_document(parsed_document)
        else:
            return {"note": "Summary generation not implemented for this document type"}
    
    def _summarize_text_document(self, doc: Dict[str, Any]) -> Dict[str, Any]:
        """
        Summarize a text document
        """
        paragraphs = doc.get("paragraphs", [])
        headings = doc.get("headings", [])
        
        # Create summary from first few paragraphs
        summary_paragraphs = paragraphs[:3]
        summary = ' '.join(summary_paragraphs)
        
        return {
            "title": headings[0]["text"] if headings else "Untitled",
            "summary": summary[:500] + "..." if len(summary) > 500 else summary,
            "key_headings": [h["text"] for h in headings[:5]],
            "concept_count": len(doc.get("concepts", []))
        }
    
    def _summarize_json_document(self, doc: Dict[str, Any]) -> Dict[str, Any]:
        """
        Summarize a JSON document
        """
        data = doc.get("data", {})
        structure = doc.get("structure", {})
        
        return {
            "type": structure.get("type"),
            "key_count": structure.get("key_count", 0),
            "keys": structure.get("keys", [])[:10],
            "size": len(str(data))
        }
