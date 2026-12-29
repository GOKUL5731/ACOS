"""
Cognitive Planner - Creates structured plans for complex tasks
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class CognitivePlanner:
    """
    Creates structured plans for achieving goals based on reasoning and available knowledge
    """
    
    def __init__(self, memory_manager, knowledge_graph):
        self.memory_manager = memory_manager
        self.knowledge_graph = knowledge_graph
        
        # Planning strategies
        self.strategies = {
            "simple": self._simple_plan,
            "decomposition": self._decomposition_plan,
            "hierarchical": self._hierarchical_plan,
            "adaptive": self._adaptive_plan
        }
        
        logger.info("Cognitive Planner initialized")
    
    async def create_plan(
        self, 
        reasoning: Dict[str, Any], 
        context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Create a plan based on reasoning output
        """
        context = context or {}
        
        # Determine task complexity
        complexity = self._assess_complexity(reasoning, context)
        
        # Select appropriate planning strategy
        strategy = self._select_strategy(complexity, reasoning, context)
        
        # Generate plan
        plan = await self.strategies[strategy](reasoning, context)
        
        # Enhance plan with knowledge
        enhanced_plan = await self._enhance_with_knowledge(plan, reasoning)
        
        # Estimate resources and time
        plan = await self._estimate_resources(enhanced_plan)
        
        return {
            "strategy": strategy,
            "complexity": complexity,
            "steps": plan["steps"],
            "estimated_duration": plan.get("estimated_duration"),
            "required_resources": plan.get("required_resources", []),
            "alternatives": plan.get("alternatives", []),
            "created_at": datetime.now().isoformat()
        }
    
    def _assess_complexity(self, reasoning: Dict[str, Any], context: Dict[str, Any]) -> str:
        """
        Assess the complexity of the task based on reasoning
        """
        intent = reasoning.get("intent", "unknown")
        entities = reasoning.get("entities", [])
        confidence = reasoning.get("confidence", 0.0)
        
        # Simple tasks: direct questions, simple commands
        if intent in ["query", "simple_command"]:
            if len(entities) <= 2 and confidence > 0.8:
                return "simple"
        
        # Complex tasks: multi-step, requires external tools
        if intent in ["complex_command", "analysis", "learning"]:
            if len(entities) > 2 or reasoning.get("requires_tools"):
                return "complex"
        
        # Very complex: novel situations, learning required
        if reasoning.get("novelty", 0) > 0.7:
            return "very_complex"
        
        return "moderate"
    
    def _select_strategy(
        self, 
        complexity: str, 
        reasoning: Dict[str, Any], 
        context: Dict[str, Any]
    ) -> str:
        """
        Select the appropriate planning strategy
        """
        if complexity == "simple":
            return "simple"
        elif complexity == "moderate":
            return "decomposition"
        elif complexity == "complex":
            return "hierarchical"
        else:
            return "adaptive"
    
    async def _simple_plan(
        self, 
        reasoning: Dict[str, Any], 
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Create a simple single-step plan
        """
        intent = reasoning.get("intent")
        
        if intent == "query":
            return {
                "steps": [{
                    "type": "query_knowledge",
                    "query": reasoning.get("query"),
                    "description": "Query knowledge base"
                }]
            }
        elif intent == "simple_command":
            return {
                "steps": [{
                    "type": "generate_response",
                    "content": reasoning.get("response"),
                    "description": "Generate direct response"
                }]
            }
        
        return {
            "steps": [{
                "type": "generate_response",
                "content": "I understand your request.",
                "description": "Acknowledgment"
            }]
        }
    
    async def _decomposition_plan(
        self, 
        reasoning: Dict[str, Any], 
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Create a plan by decomposing the task into steps
        """
        steps = []
        
        # Step 1: Understand the query
        steps.append({
            "type": "retrieve_memory",
            "query": reasoning.get("query"),
            "description": "Retrieve relevant memories"
        })
        
        # Step 2: Query knowledge base
        steps.append({
            "type": "query_knowledge",
            "query": reasoning.get("query"),
            "description": "Query knowledge graph"
        })
        
        # Step 3: Synthesize response
        steps.append({
            "type": "generate_response",
            "description": "Synthesize comprehensive response"
        })
        
        return {"steps": steps}
    
    async def _hierarchical_plan(
        self, 
        reasoning: Dict[str, Any], 
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Create a hierarchical plan with sub-goals
        """
        steps = []
        
        # Phase 1: Information gathering
        steps.append({
            "type": "sub_plan",
            "description": "Information gathering phase",
            "steps": [
                {
                    "type": "retrieve_memory",
                    "query": reasoning.get("query"),
                    "description": "Retrieve relevant memories"
                },
                {
                    "type": "query_knowledge", 
                    "query": reasoning.get("query"),
                    "description": "Query knowledge graph"
                }
            ]
        })
        
        # Phase 2: Analysis
        steps.append({
            "type": "sub_plan",
            "description": "Analysis phase",
            "steps": [
                {
                    "type": "call_tool",
                    "tool": "analyzer",
                    "parameters": {"query": reasoning.get("query")},
                    "description": "Analyze gathered information"
                }
            ]
        })
        
        # Phase 3: Response generation
        steps.append({
            "type": "sub_plan",
            "description": "Response generation phase",
            "steps": [
                {
                    "type": "generate_response",
                    "description": "Generate comprehensive response"
                }
            ]
        })
        
        return {"steps": steps}
    
    async def _adaptive_plan(
        self, 
        reasoning: Dict[str, Any], 
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Create an adaptive plan that can adjust based on feedback
        """
        steps = []
        
        # Initial exploration
        steps.append({
            "type": "explore",
            "query": reasoning.get("query"),
            "description": "Initial exploration of problem space",
            "adaptive": True
        })
        
        # Learning phase if needed
        if reasoning.get("requires_learning"):
            steps.append({
                "type": "learn",
                "topic": reasoning.get("learning_topic"),
                "description": "Acquire new knowledge",
                "adaptive": True
            })
        
        # Iterative refinement
        steps.append({
            "type": "iterative_refinement",
            "description": "Refine approach based on feedback",
            "adaptive": True
        })
        
        return {
            "steps": steps,
            "adaptive": True
        }
    
    async def _enhance_with_knowledge(
        self, 
        plan: Dict[str, Any], 
        reasoning: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Enhance the plan with relevant knowledge and past experiences
        """
        # Retrieve similar past plans
        similar_plans = await self.memory_manager.retrieve_similar_plans(
            reasoning.get("query", "")
        )
        
        # If similar successful plans exist, incorporate their insights
        if similar_plans:
            plan["based_on_experience"] = True
            plan["similar_plans_count"] = len(similar_plans)
        
        return plan
    
    async def _estimate_resources(
        self, 
        plan: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Estimate required resources and duration
        """
        step_count = len(plan.get("steps", []))
        
        # Basic estimation (would be more sophisticated in production)
        estimated_duration = step_count * 2  # seconds per step
        
        required_resources = []
        
        # Check if steps require specific resources
        for step in plan.get("steps", []):
            if step.get("type") == "call_tool":
                required_resources.append(step.get("tool"))
            if step.get("type") == "learn":
                required_resources.append("knowledge_source")
        
        plan["estimated_duration"] = estimated_duration
        plan["required_resources"] = list(set(required_resources))
        
        return plan
