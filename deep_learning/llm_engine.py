"""
LLM Engine - Local LLM integration with Ollama and model management
"""

import logging
import os
from typing import Dict, Any, List, Optional
import requests
import json
from datetime import datetime

logger = logging.getLogger(__name__)

class LLMEngine:
    """
    Local LLM engine using Ollama for offline inference
    """
    
    def __init__(self, ollama_host: str = "http://localhost:11434"):
        self.ollama_host = ollama_host
        self.default_model = os.getenv("ACOS_OLLAMA_MODEL") or "llama2"
        self.available_models = []
        self.current_model = None
        
        # Get available models
        self._refresh_models()
        
        logger.info("LLM Engine initialized")
    
    def _check_ollama_connection(self):
        """Check if Ollama is running"""
        try:
            response = requests.get(f"{self.ollama_host}/api/tags", timeout=5)
            if response.status_code == 200:
                logger.info("Ollama connection established")
                return True
        except Exception as e:
            logger.warning(f"Ollama not available: {e}")
            logger.info("Install Ollama from https://ollama.ai/")
            return False
    
    def _refresh_models(self):
        """Get list of available models from Ollama"""
        try:
            response = requests.get(f"{self.ollama_host}/api/tags", timeout=(2, 5))
            response.raise_for_status()
            if response.status_code == 200:
                data = response.json()
                self.available_models = [model["name"] for model in data.get("models", [])]
                logger.info(f"Available models: {self.available_models}")
                
                # Set default model if available
                if self.current_model in self.available_models:
                    return
                if self.default_model in self.available_models:
                    self.current_model = self.default_model
                elif self.available_models:
                    self.current_model = self.available_models[0]
                else:
                    self.current_model = None
        except Exception as e:
            self.available_models = []
            self.current_model = None
            logger.error(f"Failed to get models: {e}")
    
    def set_model(self, model_name: str):
        """Set the current model to use"""
        if model_name in self.available_models:
            self.current_model = model_name
            logger.info(f"Model set to: {model_name}")
        else:
            logger.warning(f"Model {model_name} not available")
    
    @staticmethod
    def _options(kwargs):
        if os.getenv("ACOS_OLLAMA_CPU") == "1":
            kwargs["options"] = {**kwargs.get("options", {}), "num_gpu": 0}
        return kwargs

    def generate(self, prompt: str, model: str = None, **kwargs) -> str:
        """
        Generate text using the local LLM
        """
        if not self.current_model and not model:
            raise ValueError("No model available")
        
        model_to_use = model or self.current_model
        
        payload = {
            "model": model_to_use,
            "prompt": prompt,
            "stream": False,
            **self._options(kwargs)
        }
        
        try:
            response = requests.post(
                f"{self.ollama_host}/api/generate",
                json=payload,
                timeout=120
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("response", "")
            else:
                logger.error(f"LLM generation failed: {response.status_code}")
                return ""
                
        except Exception as e:
            logger.error(f"LLM generation error: {e}")
            return ""
    
    def chat(self, messages: List[Dict[str, str]], model: str = None, **kwargs) -> str:
        """
        Chat with the LLM using conversation history
        """
        if not self.current_model and not model:
            raise ValueError("No model available")
        
        model_to_use = model or self.current_model
        
        payload = {
            "model": model_to_use,
            "messages": messages,
            "stream": False,
            **self._options(kwargs)
        }
        
        try:
            response = requests.post(
                f"{self.ollama_host}/api/chat",
                json=payload,
                timeout=120
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("message", {}).get("content", "")
            else:
                logger.error(f"LLM chat failed: {response.status_code}")
                return ""
                
        except Exception as e:
            logger.error(f"LLM chat error: {e}")
            return ""
    
    def generate_with_context(self, prompt: str, context: Dict[str, Any], model: str = None) -> str:
        """
        Generate text with additional context
        """
        context_str = self._format_context(context)
        full_prompt = f"Context:\n{context_str}\n\nQuestion:\n{prompt}"
        
        return self.generate(full_prompt, model)
    
    def _format_context(self, context: Dict[str, Any]) -> str:
        """Format context dictionary into string"""
        formatted = []
        for key, value in context.items():
            if isinstance(value, (list, dict)):
                formatted.append(f"{key}: {json.dumps(value, indent=2)}")
            else:
                formatted.append(f"{key}: {value}")
        return "\n".join(formatted)
    
    def reason(self, query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Use LLM for reasoning tasks
        """
        reasoning_prompt = f"""
You are a reasoning AI. Analyze the following query and provide step-by-step reasoning.

Query: {query}

Context: {context if context else 'None'}

Provide your reasoning in this format:
1. Understanding: [What you understand about the query]
2. Analysis: [Your analysis of the situation]
3. Conclusion: [Your conclusion]
"""
        
        response = self.generate(reasoning_prompt)
        
        return {
            "query": query,
            "reasoning": response,
            "timestamp": datetime.now().isoformat()
        }
    
    def plan(self, goal: str, context: Dict[str, Any] = None) -> List[Dict[str, str]]:
        """
        Use LLM for planning tasks
        """
        planning_prompt = f"""
You are a planning AI. Create a step-by-step plan to achieve the following goal.

Goal: {goal}

Context: {context if context else 'None'}

Provide your plan as a numbered list of clear, actionable steps.
"""
        
        response = self.generate(planning_prompt)
        
        # Parse the response into steps
        steps = []
        lines = response.split('\n')
        for line in lines:
            line = line.strip()
            if line and (line[0].isdigit() or line.startswith('-')):
                steps.append({
                    "step": line,
                    "status": "pending"
                })
        
        return steps
    
    def summarize(self, text: str, max_length: int = 200) -> str:
        """
        Summarize text using the LLM
        """
        summary_prompt = f"""
Summarize the following text in {max_length} words or less:

{text}
"""
        
        return self.generate(summary_prompt)
    
    def extract_entities(self, text: str) -> List[Dict[str, str]]:
        """
        Extract entities from text
        """
        entity_prompt = f"""
Extract all important entities (people, places, things, concepts) from the following text.
Return as a JSON list of objects with "entity" and "type" fields.

Text: {text}
"""
        
        response = self.generate(entity_prompt)
        
        try:
            entities = json.loads(response)
            return entities if isinstance(entities, list) else []
        except:
            return []
    
    def get_model_info(self, model: str = None) -> Dict[str, Any]:
        """
        Get information about a specific model
        """
        model_to_check = model or self.current_model
        
        try:
            response = requests.post(
                f"{self.ollama_host}/api/show",
                json={"name": model_to_check}, timeout=(3, 15)
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {}
                
        except Exception as e:
            logger.error(f"Failed to get model info: {e}")
            return {}
    
    def pull_model(self, model_name: str):
        """
        Pull a new model from Ollama
        """
        try:
            logger.info(f"Pulling model: {model_name}")
            response = requests.post(
                f"{self.ollama_host}/api/pull",
                json={"name": model_name},
                stream=True, timeout=(5, 120)
            )
            
            for line in response.iter_lines():
                if line:
                    data = json.loads(line)
                    status = data.get("status", "")
                    logger.info(f"Model pull: {status}")
            
            # Refresh models after pull
            self._refresh_models()
            
        except Exception as e:
            logger.error(f"Failed to pull model: {e}")
    
    def get_available_models(self) -> List[str]:
        """Get list of available models"""
        return self.available_models
    
    def is_available(self) -> bool:
        """Check if LLM engine is available"""
        return len(self.available_models) > 0
    
    def health_check(self) -> Dict[str, Any]:
        """
        Perform health check on the LLM engine
        """
        self._refresh_models()
        return {
            "available": self.is_available(),
            "current_model": self.current_model,
            "available_models": self.available_models,
            "ollama_host": self.ollama_host,
            "timestamp": datetime.now().isoformat()
        }
