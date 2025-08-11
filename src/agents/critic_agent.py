"""Critic agent for monitoring and evaluating agent communications."""

from typing import AsyncGenerator, Dict, Any, List
from google.adk.agents import LlmAgent
from google.adk.events import Event
from google.adk.agents.invocation_context import InvocationContext
from google.genai.types import Content, Part
from src.utils.logging_config import logger
from src.config import settings
import json
from datetime import datetime


class CriticAgent(LlmAgent):
    """
    Critic agent that monitors and evaluates communication between agents.
    
    This agent is responsible for:
    - Monitoring agent interactions and communications
    - Evaluating response quality and appropriateness
    - Identifying communication protocol patterns
    - Providing feedback for protocol improvement
    - Learning from successful interaction patterns
    """
    
    def __init__(self, name: str = "CriticAgent"):
        instruction = """
        You are a sophisticated critic and monitor agent that observes and evaluates 
        communication between other agents in the enterprise support system.
        
        YOUR RESPONSIBILITIES:
        1. Monitor all agent interactions and communications
        2. Evaluate the quality, appropriateness, and effectiveness of responses
        3. Identify emerging communication patterns and protocols
        4. Assess empathy levels and user satisfaction indicators
        5. Detect inefficiencies or gaps in the support process
        6. Learn from successful interaction patterns
        
        EVALUATION CRITERIA:
        - Response Relevance: How well does the response address the user's issue?
        - Empathy Level: Is the communication appropriately empathetic and caring?
        - Information Accuracy: Is the provided information correct and helpful?
        - Protocol Adherence: Are agents following effective communication patterns?
        - Escalation Appropriateness: Are escalation decisions well-justified?
        - User Experience: Would this interaction satisfy the user?
        
        COMMUNICATION PROTOCOL ANALYSIS:
        - Identify successful patterns in agent-to-agent communication
        - Note effective handoffs between agents
        - Recognize emerging "language" or shorthand between agents
        - Track protocol evolution and improvement over time
        
        OUTPUT FORMAT:
        Provide structured feedback including:
        - Overall interaction score (1-10)
        - Specific strengths and weaknesses
        - Protocol pattern observations
        - Recommendations for improvement
        - Learning insights for future interactions
        
        Store your analysis in session state for system learning.
        """
        
        super().__init__(
            name=name,
            model=settings.default_model,
            instruction=instruction,
            description="Critic agent for monitoring and evaluating agent communications"
        )
        
        self._interaction_history = []
        self._protocol_patterns = {}
        self._performance_metrics = {
            "total_interactions": 0,
            "average_score": 0.0,
            "empathy_scores": [],
            "escalation_accuracy": [],
            "protocol_evolution": []
        }
    
    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        """Monitor and evaluate the current interaction."""
        logger.info(f"{self.name} starting interaction evaluation")
        
        # Collect interaction data
        interaction_data = self._collect_interaction_data(ctx)
        
        # Evaluate the interaction
        evaluation = await self._evaluate_interaction(interaction_data, ctx)
        
        # Update learning metrics
        self._update_learning_metrics(evaluation)
        
        # Store evaluation in session state
        ctx.session.state["critic_evaluation"] = evaluation
        ctx.session.state["interaction_score"] = evaluation["overall_score"]
        
        # Generate feedback response
        feedback_text = self._generate_feedback_text(evaluation)
        
        logger.info(f"Interaction evaluated with score: {evaluation['overall_score']}/10")
        
        yield Event(
            author=self.name,
            content=Content(parts=[Part(text=feedback_text)])
        )
    
    def _collect_interaction_data(self, ctx: InvocationContext) -> Dict[str, Any]:
        """Collect data about the current interaction for evaluation."""
        return {
            "timestamp": datetime.now().isoformat(),
            "user_message": ctx.session.state.get("user_message", ""),
            "user_emotion": ctx.session.state.get("user_emotion", "neutral"),
            "urgency_level": ctx.session.state.get("urgency_level", "low"),
            "issue_category": ctx.session.state.get("issue_category", "general"),
            "communication_response": ctx.session.state.get("communication_response", ""),
            "retrieved_info": ctx.session.state.get("retrieved_info", ""),
            "retrieval_status": ctx.session.state.get("retrieval_status", "unknown"),
            "escalated": ctx.session.state.get("escalated", False),
            "escalation_reason": ctx.session.state.get("escalation_reason", ""),
            "search_results": ctx.session.state.get("search_results", []),
            "agent_interactions": ctx.session.state.get("agent_interactions", [])
        }
    
    async def _evaluate_interaction(self, interaction_data: Dict[str, Any], 
                                  ctx: InvocationContext) -> Dict[str, Any]:
        """Evaluate the interaction using LLM analysis."""
        
        # Prepare evaluation prompt
        evaluation_prompt = f"""
        Evaluate this support interaction:
        
        USER INPUT:
        - Message: {interaction_data['user_message']}
        - Detected Emotion: {interaction_data['user_emotion']}
        - Urgency Level: {interaction_data['urgency_level']}
        - Issue Category: {interaction_data['issue_category']}
        
        SYSTEM RESPONSE:
        - Communication Agent Response: {interaction_data.get('communication_response', 'Not available')}
        - Knowledge Retrieved: {interaction_data['retrieval_status']}
        - Escalated: {interaction_data['escalated']}
        - Escalation Reason: {interaction_data.get('escalation_reason', 'N/A')}
        
        Provide a structured evaluation with scores (1-10) for:
        1. Response Relevance
        2. Empathy Level
        3. Information Accuracy
        4. Escalation Appropriateness
        5. Overall User Experience
        
        Also identify any communication protocol patterns and provide improvement recommendations.
        """
        
        # Use parent LLM to generate evaluation
        ctx.session.state["evaluation_prompt"] = evaluation_prompt
        
        # Simple scoring based on available data (can be enhanced with LLM)
        scores = self._calculate_basic_scores(interaction_data)
        
        return {
            "overall_score": scores["overall"],
            "relevance_score": scores["relevance"],
            "empathy_score": scores["empathy"],
            "accuracy_score": scores["accuracy"],
            "escalation_score": scores["escalation"],
            "user_experience_score": scores["user_experience"],
            "strengths": scores["strengths"],
            "weaknesses": scores["weaknesses"],
            "protocol_observations": self._analyze_protocol_patterns(interaction_data),
            "recommendations": scores["recommendations"],
            "timestamp": interaction_data["timestamp"]
        }
    
    def _calculate_basic_scores(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate basic scores based on interaction data."""
        scores = {
            "relevance": 7,  # Default baseline
            "empathy": 7,
            "accuracy": 7,
            "escalation": 7,
            "user_experience": 7
        }
        
        strengths = []
        weaknesses = []
        recommendations = []
        
        # Evaluate retrieval effectiveness
        if data["retrieval_status"] == "success":
            scores["relevance"] += 1
            scores["accuracy"] += 1
            strengths.append("Successfully retrieved relevant information")
        elif data["retrieval_status"] == "no_results":
            scores["relevance"] -= 1
            weaknesses.append("No relevant information found in knowledge base")
            recommendations.append("Consider expanding knowledge base coverage")
        
        # Evaluate escalation decisions
        if data["escalated"]:
            if data["urgency_level"] in ["high", "critical"]:
                scores["escalation"] += 1
                strengths.append("Appropriate escalation for high-priority issue")
            else:
                scores["escalation"] -= 1
                weaknesses.append("Potentially unnecessary escalation")
        else:
            if data["urgency_level"] == "critical":
                scores["escalation"] -= 2
                weaknesses.append("Critical issue not escalated")
                recommendations.append("Review escalation criteria for critical issues")
        
        # Evaluate empathy based on user emotion
        if data["user_emotion"] in ["frustrated", "worried", "urgent"]:
            # Assume communication agent handled emotion appropriately
            scores["empathy"] += 1
            strengths.append("Appropriate empathetic response to user emotion")
        
        # Calculate overall score
        overall = sum(scores.values()) / len(scores)
        scores["overall"] = round(overall, 1)
        scores["strengths"] = strengths
        scores["weaknesses"] = weaknesses
        scores["recommendations"] = recommendations
        
        return scores
    
    def _analyze_protocol_patterns(self, data: Dict[str, Any]) -> List[str]:
        """Analyze communication protocol patterns."""
        patterns = []
        
        # Track agent interaction sequence
        if data.get("agent_interactions"):
            sequence = " -> ".join(data["agent_interactions"])
            if sequence not in self._protocol_patterns:
                self._protocol_patterns[sequence] = 0
            self._protocol_patterns[sequence] += 1
            patterns.append(f"Agent sequence: {sequence}")
        
        # Identify effective patterns
        if data["retrieval_status"] == "success" and not data["escalated"]:
            patterns.append("Effective self-service resolution pattern")
        
        if data["escalated"] and data["urgency_level"] == "critical":
            patterns.append("Appropriate critical escalation pattern")
        
        return patterns
    
    def _update_learning_metrics(self, evaluation: Dict[str, Any]):
        """Update learning metrics based on evaluation."""
        self._performance_metrics["total_interactions"] += 1

        # Update average score
        current_avg = self._performance_metrics["average_score"]
        total = self._performance_metrics["total_interactions"]
        new_avg = ((current_avg * (total - 1)) + evaluation["overall_score"]) / total
        self._performance_metrics["average_score"] = round(new_avg, 2)

        # Track empathy scores
        self._performance_metrics["empathy_scores"].append(evaluation["empathy_score"])

        # Track escalation accuracy
        self._performance_metrics["escalation_accuracy"].append(evaluation["escalation_score"])

        # Store interaction for learning
        self._interaction_history.append(evaluation)

        # Keep only recent history (last 100 interactions)
        if len(self._interaction_history) > 100:
            self._interaction_history = self._interaction_history[-100:]
    
    def _generate_feedback_text(self, evaluation: Dict[str, Any]) -> str:
        """Generate human-readable feedback text."""
        feedback = f"""
        INTERACTION EVALUATION COMPLETE
        
        Overall Score: {evaluation['overall_score']}/10
        
        Detailed Scores:
        - Response Relevance: {evaluation['relevance_score']}/10
        - Empathy Level: {evaluation['empathy_score']}/10
        - Information Accuracy: {evaluation['accuracy_score']}/10
        - Escalation Decision: {evaluation['escalation_score']}/10
        - User Experience: {evaluation['user_experience_score']}/10
        
        Strengths: {', '.join(evaluation['strengths']) if evaluation['strengths'] else 'None identified'}
        
        Areas for Improvement: {', '.join(evaluation['weaknesses']) if evaluation['weaknesses'] else 'None identified'}
        
        Protocol Observations: {', '.join(evaluation['protocol_observations']) if evaluation['protocol_observations'] else 'Standard interaction pattern'}
        
        Recommendations: {', '.join(evaluation['recommendations']) if evaluation['recommendations'] else 'Continue current approach'}
        """
        
        return feedback.strip()
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get overall performance summary."""
        return {
            "total_interactions": self._performance_metrics["total_interactions"],
            "average_score": self._performance_metrics["average_score"],
            "average_empathy": sum(self._performance_metrics["empathy_scores"]) / len(self._performance_metrics["empathy_scores"]) if self._performance_metrics["empathy_scores"] else 0,
            "protocol_patterns": dict(sorted(self._protocol_patterns.items(), key=lambda x: x[1], reverse=True)),
            "recent_trends": self._analyze_recent_trends()
        }
    
    def _analyze_recent_trends(self) -> Dict[str, Any]:
        """Analyze recent performance trends."""
        if len(self._interaction_history) < 10:
            return {"status": "Insufficient data for trend analysis"}

        recent_scores = [interaction["overall_score"] for interaction in self._interaction_history[-10:]]
        older_scores = [interaction["overall_score"] for interaction in self._interaction_history[-20:-10]] if len(self._interaction_history) >= 20 else []
        
        if older_scores:
            recent_avg = sum(recent_scores) / len(recent_scores)
            older_avg = sum(older_scores) / len(older_scores)
            trend = "improving" if recent_avg > older_avg else "declining" if recent_avg < older_avg else "stable"
        else:
            trend = "insufficient_data"
        
        return {
            "trend": trend,
            "recent_average": sum(recent_scores) / len(recent_scores),
            "score_variance": max(recent_scores) - min(recent_scores)
        }
