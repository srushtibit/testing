"""Main orchestrator for the multi-agent enterprise support system."""

from typing import Dict, Any, List, Optional
from google.adk.agents import SequentialAgent, LlmAgent
from google.adk.tools import agent_tool
from google.adk.sessions import Session
from google.adk.agents.invocation_context import InvocationContext
from src.agents.communication_agent import CommunicationAgent
from src.agents.retrieval_agent import RetrievalAgent
from src.agents.escalation_agent import EscalationAgent
from src.agents.critic_agent import CriticAgent
from src.utils.logging_config import logger
from src.config import settings
import asyncio
from datetime import datetime


class EnterpriseSupportOrchestrator:
    """
    Main orchestrator that coordinates all agents in the enterprise support system.
    
    This orchestrator manages:
    - Agent initialization and coordination
    - Workflow management between agents
    - Communication protocol development
    - Session management and state tracking
    - Performance monitoring and learning
    """
    
    def __init__(self):
        self.agents = {}
        self.communication_protocols = {}
        self.session_history = []
        self._initialize_agents()
        self._setup_orchestration_workflow()
    
    def _initialize_agents(self):
        """Initialize all agents in the system."""
        logger.info("Initializing multi-agent system...")
        
        # Initialize individual agents
        self.agents["communication"] = CommunicationAgent()
        self.agents["retrieval"] = RetrievalAgent()
        self.agents["escalation"] = EscalationAgent()
        self.agents["critic"] = CriticAgent()
        
        # Create agent tools for inter-agent communication
        self.agent_tools = {
            "retrieval_tool": agent_tool.AgentTool(agent=self.agents["retrieval"]),
            "escalation_tool": agent_tool.AgentTool(agent=self.agents["escalation"]),
            "critic_tool": agent_tool.AgentTool(agent=self.agents["critic"])
        }
        
        logger.info("All agents initialized successfully")
    
    def _setup_orchestration_workflow(self):
        """Setup the main orchestration workflow using ADK workflow agents."""
        
        # Create a coordinator agent that manages the workflow
        self.coordinator = LlmAgent(
            name="SupportCoordinator",
            model=settings.default_model,
            instruction="""
            You are the main coordinator for the enterprise support system.
            Your role is to orchestrate the interaction between specialized agents:
            
            1. CommunicationAgent - Handles empathetic user interaction
            2. RetrievalAgent - Searches knowledge base for relevant information
            3. EscalationAgent - Determines if human intervention is needed
            4. CriticAgent - Monitors and evaluates the entire interaction
            
            WORKFLOW:
            1. Start with empathetic communication to understand the user's issue
            2. Use retrieval agent to find relevant information
            3. Check if escalation is needed based on issue severity
            4. Have critic agent evaluate the entire interaction
            5. Provide final response to user
            
            Use the available agent tools to coordinate this workflow effectively.
            Always maintain context between agent interactions and ensure smooth handoffs.
            
            COMMUNICATION PROTOCOL DEVELOPMENT:
            - Learn from successful interaction patterns
            - Develop efficient communication shortcuts between agents
            - Adapt protocols based on critic feedback
            - Track protocol evolution over time
            """,
            description="Main coordinator for multi-agent enterprise support system",
            tools=list(self.agent_tools.values())
        )
        
        # Create the main workflow using SequentialAgent
        self.main_workflow = SequentialAgent(
            name="EnterpriseSupportWorkflow",
            sub_agents=[
                self.agents["communication"],
                self.agents["retrieval"],
                self.agents["escalation"],
                self.agents["critic"]
            ]
        )
        
        logger.info("Orchestration workflow setup complete")
    
    async def process_user_request(self, user_message: str, user_context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Process a user support request through the multi-agent system.
        
        Args:
            user_message: The user's support request
            user_context: Additional context about the user (department, role, etc.)
        
        Returns:
            Dict containing the complete interaction results
        """
        logger.info(f"Processing user request: {user_message[:100]}...")
        
        # Create session for this interaction
        session = Session(
            id=f"session_{hash(user_message)}_{datetime.now().timestamp()}",
            appName="EnterpriseSupportSystem",
            userId=user_context.get("user_id", "anonymous") if user_context else "anonymous"
        )
        
        # Initialize session state
        session.state.update({
            "user_message": user_message,
            "user_context": user_context or {},
            "interaction_start_time": datetime.now().isoformat(),
            "agent_interactions": [],
            "protocol_version": self._get_current_protocol_version()
        })
        
        try:
            # Create invocation context with required fields
            ctx = InvocationContext(
                session=session,
                session_service=None,  # Not needed for our use case
                invocation_id=f"invocation_{datetime.now().timestamp()}",
                agent=self.coordinator  # Use coordinator as the main agent
            )
            
            # Track agent interactions
            interaction_log = []
            
            # Step 1: Communication Agent - Empathetic interaction
            logger.info("Step 1: Communication Agent processing...")
            session.state["agent_interactions"].append("CommunicationAgent")
            
            communication_events = []
            async for event in self.agents["communication"]._run_async_impl(ctx):
                communication_events.append(event)
                if hasattr(event, 'content') and event.content:
                    session.state["communication_response"] = str(event.content)
            
            interaction_log.append({
                "agent": "CommunicationAgent",
                "events": len(communication_events),
                "timestamp": datetime.now().isoformat()
            })
            
            # Step 2: Retrieval Agent - Knowledge search
            logger.info("Step 2: Retrieval Agent processing...")
            session.state["agent_interactions"].append("RetrievalAgent")
            
            retrieval_events = []
            async for event in self.agents["retrieval"]._run_async_impl(ctx):
                retrieval_events.append(event)
            
            interaction_log.append({
                "agent": "RetrievalAgent",
                "events": len(retrieval_events),
                "timestamp": datetime.now().isoformat()
            })
            
            # Step 3: Escalation Agent - Determine if escalation needed
            logger.info("Step 3: Escalation Agent processing...")
            session.state["agent_interactions"].append("EscalationAgent")
            
            escalation_events = []
            async for event in self.agents["escalation"]._run_async_impl(ctx):
                escalation_events.append(event)
            
            interaction_log.append({
                "agent": "EscalationAgent",
                "events": len(escalation_events),
                "timestamp": datetime.now().isoformat()
            })
            
            # Step 4: Critic Agent - Evaluate interaction
            logger.info("Step 4: Critic Agent processing...")
            session.state["agent_interactions"].append("CriticAgent")
            
            critic_events = []
            async for event in self.agents["critic"]._run_async_impl(ctx):
                critic_events.append(event)
            
            interaction_log.append({
                "agent": "CriticAgent",
                "events": len(critic_events),
                "timestamp": datetime.now().isoformat()
            })
            
            # Compile final response
            final_response = self._compile_final_response(session.state)
            
            # Update communication protocols based on this interaction
            self._update_communication_protocols(session.state, interaction_log)
            
            # Store session history
            session_summary = {
                "session_id": id(session),
                "user_message": user_message,
                "final_response": final_response,
                "interaction_log": interaction_log,
                "session_state": dict(session.state),
                "timestamp": datetime.now().isoformat()
            }
            
            self.session_history.append(session_summary)
            
            # Keep only recent history
            if len(self.session_history) > 1000:
                self.session_history = self.session_history[-1000:]
            
            logger.info("User request processing complete")
            
            return {
                "success": True,
                "response": final_response,
                "escalated": session.state.get("escalated", False),
                "interaction_score": session.state.get("interaction_score", 0),
                "session_summary": session_summary
            }
            
        except Exception as e:
            logger.error(f"Error processing user request: {e}")
            return {
                "success": False,
                "error": str(e),
                "response": "I apologize, but I encountered an error while processing your request. Please try again or contact support directly."
            }
    
    def _compile_final_response(self, session_state: Dict[str, Any]) -> str:
        """Compile the final response to the user based on all agent outputs."""
        
        # Get responses from each agent
        communication_response = session_state.get("communication_response", "")
        retrieved_info = session_state.get("retrieved_info", "")
        escalated = session_state.get("escalated", False)
        escalation_reason = session_state.get("escalation_reason", "")
        
        # Build comprehensive response
        response_parts = []
        
        # Start with empathetic communication
        if communication_response:
            response_parts.append(communication_response)
        
        # Add retrieved information if available
        if retrieved_info and not escalated:
            response_parts.append("\nBased on our knowledge base, here's what I found:")
            response_parts.append(retrieved_info)
        
        # Add escalation information if applicable
        if escalated:
            response_parts.append(f"\nThis issue has been escalated to our human support team. Reason: {escalation_reason}")
            response_parts.append("You should receive a response from a human agent soon.")
        
        # Add closing
        if not escalated:
            response_parts.append("\nIs there anything else I can help you with regarding this issue?")
        
        return "\n".join(response_parts)
    
    def _update_communication_protocols(self, session_state: Dict[str, Any], interaction_log: List[Dict[str, Any]]):
        """Update communication protocols based on interaction patterns."""
        
        # Extract protocol patterns
        agent_sequence = " -> ".join(session_state.get("agent_interactions", []))
        interaction_score = session_state.get("interaction_score", 0)
        
        # Update protocol effectiveness tracking
        if agent_sequence not in self.communication_protocols:
            self.communication_protocols[agent_sequence] = {
                "usage_count": 0,
                "total_score": 0,
                "average_score": 0,
                "successful_patterns": []
            }
        
        protocol = self.communication_protocols[agent_sequence]
        protocol["usage_count"] += 1
        protocol["total_score"] += interaction_score
        protocol["average_score"] = protocol["total_score"] / protocol["usage_count"]
        
        # Track successful patterns (score > 7)
        if interaction_score > 7:
            pattern = {
                "escalated": session_state.get("escalated", False),
                "urgency_level": session_state.get("urgency_level", "low"),
                "retrieval_status": session_state.get("retrieval_status", "unknown"),
                "user_emotion": session_state.get("user_emotion", "neutral")
            }
            protocol["successful_patterns"].append(pattern)
        
        logger.info(f"Updated protocol: {agent_sequence} (avg score: {protocol['average_score']:.2f})")
    
    def _get_current_protocol_version(self) -> str:
        """Get current communication protocol version."""
        return f"v1.{len(self.communication_protocols)}"
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get overall system status and performance metrics."""
        
        # Get critic agent performance summary
        critic_summary = self.agents["critic"].get_performance_summary()
        
        return {
            "total_sessions": len(self.session_history),
            "active_protocols": len(self.communication_protocols),
            "current_protocol_version": self._get_current_protocol_version(),
            "performance_metrics": critic_summary,
            "top_protocols": dict(sorted(
                [(k, v["average_score"]) for k, v in self.communication_protocols.items()],
                key=lambda x: x[1],
                reverse=True
            )[:5]),
            "system_health": "operational"
        }
    
    async def train_communication_protocols(self, training_sessions: int = 100):
        """Train the system to develop better communication protocols."""
        logger.info(f"Starting communication protocol training with {training_sessions} sessions...")
        
        # This would involve running simulated interactions to learn better protocols
        # For now, we'll implement a basic version
        
        training_scenarios = [
            {"message": "My computer won't start", "category": "IT", "urgency": "high"},
            {"message": "I haven't received my paycheck", "category": "Payroll", "urgency": "high"},
            {"message": "Need help with vacation request", "category": "HR", "urgency": "low"},
            {"message": "Security breach detected", "category": "Security", "urgency": "critical"},
            {"message": "Software keeps crashing", "category": "IT", "urgency": "medium"}
        ]
        
        for i in range(training_sessions):
            scenario = training_scenarios[i % len(training_scenarios)]
            
            # Add some variation to the message
            varied_message = f"{scenario['message']} - Training scenario {i+1}"
            
            try:
                result = await self.process_user_request(varied_message)
                
                if i % 20 == 0:
                    logger.info(f"Training progress: {i+1}/{training_sessions} sessions completed")
                    
            except Exception as e:
                logger.error(f"Training session {i+1} failed: {e}")
        
        logger.info("Communication protocol training completed")
        return self.get_system_status()
