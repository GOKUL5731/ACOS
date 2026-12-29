"""
Reflection Engine - Enables the system to reflect on its actions and learn
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class ReflectionEngine:
    """
    Enables the system to reflect on its actions, learn from experience, and improve
    """
    
    def __init__(self, memory_manager):
        self.memory_manager = memory_manager
        
        logger.info("Reflection Engine initialized")
    
    async def reflect(
        self,
        perception: Dict[str, Any],
        understanding: Dict[str, Any],
        reasoning: Dict[str, Any],
        plan: Dict[str, Any],
        execution_result: Dict[str, Any],
        verification: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Reflect on the entire cognitive cycle
        """
        reflection = {
            "success": verification.get("success", False),
            "confidence": verification.get("confidence", 0.0),
            "perception_analysis": self._analyze_perception(perception),
            "understanding_quality": self._evaluate_understanding(understanding),
            "reasoning_quality": self._evaluate_reasoning(reasoning),
            "plan_effectiveness": self._evaluate_plan(plan, execution_result),
            "execution_quality": self._evaluate_execution(execution_result),
            "issues_identified": [],
            "improvement_suggestions": [],
            "learned_insights": [],
            "new_concepts": [],
            "strategies_to_reuse": [],
            "strategies_to_avoid": [],
            "timestamp": datetime.now().isoformat()
        }
        
        # Analyze what went well and what didn't
        if not verification.get("success"):
            reflection["issues_identified"] = self._identify_issues(
                perception, understanding, reasoning, plan, execution_result
            )
            reflection["improvement_suggestions"] = self._generate_improvements(
                reflection["issues_identified"]
            )
        else:
            # Identify successful strategies
            reflection["strategies_to_reuse"] = self._identify_successful_strategies(
                plan, execution_result
            )
            # Extract insights
            reflection["learned_insights"] = self._extract_insights(
                reasoning, execution_result
            )
            # Identify new concepts
            reflection["new_concepts"] = self._identify_new_concepts(understanding)
        
        return reflection
    
    def _analyze_perception(self, perception: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze the quality of perception
        """
        return {
            "input_type": perception.get("type"),
            "content_quality": "good" if perception.get("content") else "poor",
            "context_adequacy": len(perception.get("context", {})) > 0
        }
    
    def _evaluate_understanding(self, understanding: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate the quality of understanding
        """
        confidence = understanding.get("confidence", 0.0)
        
        return {
            "confidence": confidence,
            "intent_clarity": "clear" if understanding.get("intent") else "unclear",
            "entity_coverage": len(understanding.get("entities", [])),
            "overall_quality": "high" if confidence > 0.7 else "medium" if confidence > 0.4 else "low"
        }
    
    def _evaluate_reasoning(self, reasoning: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate the quality of reasoning
        """
        return {
            "novelty_handling": "appropriate" if reasoning.get("novelty", 0) < 0.5 else "challenging",
            "requirement_identification": len(reasoning.get("requirements", [])),
            "tool_assessment": "accurate" if reasoning.get("requires_tools") else "not_applicable",
            "learning_assessment": "appropriate" if reasoning.get("requires_learning") else "not_applicable"
        }
    
    def _evaluate_plan(self, plan: Dict[str, Any], execution_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate the effectiveness of the plan
        """
        success = execution_result.get("status") == "completed"
        
        return {
            "strategy_appropriateness": "good" if success else "needs_improvement",
            "step_count": len(plan.get("steps", [])),
            "resource_estimation": "accurate" if success else "inaccurate",
            "adaptive_used": plan.get("adaptive", False)
        }
    
    def _evaluate_execution(self, execution_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate the quality of execution
        """
        return {
            "completion_status": execution_result.get("status"),
            "results_count": len(execution_result.get("results", [])),
            "error_rate": 0.0 if execution_result.get("status") == "completed" else 1.0
        }
    
    def _identify_issues(
        self,
        perception: Dict[str, Any],
        understanding: Dict[str, Any],
        reasoning: Dict[str, Any],
        plan: Dict[str, Any],
        execution_result: Dict[str, Any]
    ) -> List[str]:
        """
        Identify issues that occurred during the cognitive cycle
        """
        issues = []
        
        # Check understanding
        if understanding.get("confidence", 0) < 0.5:
            issues.append("Low confidence in understanding")
        
        # Check reasoning
        if reasoning.get("novelty", 0) > 0.7:
            issues.append("High novelty may have affected reasoning")
        
        # Check execution
        if execution_result.get("status") != "completed":
            issues.append("Execution did not complete successfully")
        
        # Check for missing requirements
        if not reasoning.get("requirements"):
            issues.append("No requirements identified")
        
        return issues
    
    def _generate_improvements(self, issues: List[str]) -> List[str]:
        """
        Generate improvement suggestions based on identified issues
        """
        improvements = []
        
        for issue in issues:
            if "understanding" in issue.lower():
                improvements.append("Improve input parsing and entity recognition")
            elif "novelty" in issue.lower():
                improvements.append("Enhance reasoning for novel situations")
            elif "execution" in issue.lower():
                improvements.append("Improve execution reliability and error handling")
            elif "requirements" in issue.lower():
                improvements.append("Enhance requirement identification")
        
        return improvements
    
    def _identify_successful_strategies(
        self, 
        plan: Dict[str, Any], 
        execution_result: Dict[str, Any]
    ) -> List[str]:
        """
        Identify strategies that worked well
        """
        strategies = []
        
        strategy = plan.get("strategy", "unknown")
        strategies.append(f"Planning strategy: {strategy}")
        
        if plan.get("based_on_experience"):
            strategies.append("Experience-based planning")
        
        if execution_result.get("status") == "completed":
            strategies.append("Successful execution flow")
        
        return strategies
    
    def _extract_insights(
        self, 
        reasoning: Dict[str, Any], 
        execution_result: Dict[str, Any]
    ) -> List[str]:
        """
        Extract insights from the successful execution
        """
        insights = []
        
        # Extract reasoning insights
        if reasoning.get("requires_learning"):
            insights.append("Learning requirements were correctly identified")
        
        if reasoning.get("requires_tools"):
            insights.append("Tool requirements were correctly identified")
        
        # Extract execution insights
        if execution_result.get("status") == "completed":
            insights.append("Execution flow was efficient")
        
        return insights
    
    def _identify_new_concepts(self, understanding: Dict[str, Any]) -> List[str]:
        """
        Identify new concepts that were encountered
        """
        entities = understanding.get("entities", [])
        new_concepts = []
        
        for entity in entities:
            concept = entity.get("value")
            if concept and len(concept) > 3:
                new_concepts.append(concept)
        
        return new_concepts[:3]  # Return top 3 new concepts
    
    async def should_modify_code(self, reflection: Dict[str, Any]) -> bool:
        """
        Determine if code modification is warranted based on reflection
        """
        # Code modification should only happen with explicit user approval
        # This method is for analysis only
        return False
    
    async def generate_learning_update(self, reflection: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a learning update based on reflection
        """
        return {
            "type": "learning_update",
            "success": reflection.get("success", False),
            "insights": reflection.get("learned_insights", []),
            "new_concepts": reflection.get("new_concepts", []),
            "strategies_to_reuse": reflection.get("strategies_to_reuse", []),
            "strategies_to_avoid": reflection.get("strategies_to_avoid", []),
            "timestamp": datetime.now().isoformat()
        }
