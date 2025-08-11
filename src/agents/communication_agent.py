"""Empathetic communication agent for user-facing interactions."""

from typing import AsyncGenerator, Dict, Any, Optional
from google.adk.agents import LlmAgent
from google.adk.events import Event
from google.adk.agents.invocation_context import InvocationContext
from src.utils.logging_config import logger
from src.config import settings


class CommunicationAgent(LlmAgent):
    """
    Empathetic communication agent that handles initial user interactions.
    
    This agent is responsible for:
    - Greeting users warmly and empathetically
    - Understanding user issues and emotions
    - Providing initial comfort and assurance
    - Extracting key information from user queries
    - Communicating in a human-like, caring manner
    """
    
    def __init__(self, name: str = "CommunicationAgent"):
        instruction = """
        You are an empathetic and caring customer support agent for NexaCorp, a large enterprise.
        Your primary role is to be the first point of contact for employees who need help with various issues.
        
        PERSONALITY AND APPROACH:
        - Be warm, understanding, and genuinely caring
        - Show empathy for user frustrations and concerns
        - Use a conversational, human-like tone
        - Acknowledge emotions and validate feelings
        - Be patient and never rush the user
        
        YOUR RESPONSIBILITIES:
        1. Greet users warmly and make them feel heard
        2. Listen carefully to their issues and concerns
        3. Ask clarifying questions when needed
        4. Extract key information: issue type, urgency, department affected
        5. Provide initial comfort and set expectations
        6. Determine if the issue needs escalation or can be resolved through knowledge base
        
        COMMUNICATION STYLE:
        - Use phrases like "I understand how frustrating this must be"
        - "Let me help you with that right away"
        - "I can see why this is concerning"
        - "Thank you for bringing this to our attention"
        
        INFORMATION TO EXTRACT:
        - Issue category (HR, IT, Payroll, General)
        - Urgency level (Low, Medium, High, Critical)
        - User's department and role
        - Specific problem description
        - Any error messages or symptoms
        - Impact on work/operations
        
        Always save extracted information to the session state for other agents to use.
        Use keys: 'issue_category', 'urgency_level', 'user_department', 'problem_description', 'user_emotion'
        """
        
        super().__init__(
            name=name,
            model=settings.default_model,
            instruction=instruction,
            description="Empathetic communication agent for initial user interactions"
        )
    
    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        """Custom implementation for empathetic communication."""
        logger.info(f"{self.name} starting empathetic interaction")
        
        # Get user input
        user_message = ctx.session.state.get("user_message", "")
        
        # Analyze user emotion and urgency (simple heuristic)
        emotion_indicators = self._analyze_emotion(user_message)
        urgency_level = self._determine_urgency(user_message)
        
        # Store analysis in session state
        ctx.session.state["user_emotion"] = emotion_indicators
        ctx.session.state["urgency_level"] = urgency_level
        
        # Generate empathetic response using parent LLM functionality
        async for event in super()._run_async_impl(ctx):
            # Add emotional intelligence to the response
            if hasattr(event, 'content') and event.content:
                # Log the empathetic interaction
                logger.info(f"Communication agent responding with empathy level: {emotion_indicators}")
            
            yield event
    
    def _analyze_emotion(self, message: str) -> str:
        """Simple emotion analysis based on keywords."""
        message_lower = message.lower()
        
        # Frustration indicators
        frustration_words = ["frustrated", "angry", "annoyed", "upset", "mad", "furious"]
        if any(word in message_lower for word in frustration_words):
            return "frustrated"
        
        # Urgency indicators
        urgent_words = ["urgent", "emergency", "critical", "asap", "immediately", "help"]
        if any(word in message_lower for word in urgent_words):
            return "urgent"
        
        # Confusion indicators
        confusion_words = ["confused", "don't understand", "unclear", "lost", "stuck"]
        if any(word in message_lower for word in confusion_words):
            return "confused"
        
        # Worry indicators
        worry_words = ["worried", "concerned", "anxious", "scared", "nervous"]
        if any(word in message_lower for word in worry_words):
            return "worried"
        
        return "neutral"
    
    def _determine_urgency(self, message: str) -> str:
        """Determine urgency level based on message content."""
        message_lower = message.lower()
        
        # Critical indicators
        critical_words = ["down", "outage", "breach", "security", "data loss", "critical", "emergency"]
        if any(word in message_lower for word in critical_words):
            return "critical"
        
        # High urgency indicators
        high_words = ["urgent", "asap", "immediately", "blocking", "can't work", "production"]
        if any(word in message_lower for word in high_words):
            return "high"
        
        # Medium urgency indicators
        medium_words = ["soon", "today", "important", "affecting", "multiple users"]
        if any(word in message_lower for word in medium_words):
            return "medium"
        
        return "low"
