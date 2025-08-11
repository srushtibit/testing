"""Escalation agent for identifying critical issues and notifying human agents."""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import AsyncGenerator, Dict, Any
from datetime import datetime
from google.adk.agents import BaseAgent
from google.adk.events import Event, EventActions
from google.adk.agents.invocation_context import InvocationContext
from google.genai.types import Content, Part
from src.utils.logging_config import logger
from src.config import settings


class EscalationAgent(BaseAgent):
    """
    Escalation agent that identifies critical issues and sends notifications.
    
    This agent is responsible for:
    - Analyzing issue severity and determining escalation needs
    - Sending email notifications to human agents for critical issues
    - Tracking escalation history
    - Providing escalation status updates
    """
    
    def __init__(self, name: str = "EscalationAgent"):
        super().__init__(
            name=name,
            description="Escalation agent for critical issue identification and human notification"
        )
        # Initialize escalation criteria as a class variable instead of instance variable
        self._escalation_criteria = self._define_escalation_criteria()
    
    def _define_escalation_criteria(self) -> Dict[str, Any]:
        """Define criteria for escalating issues to human agents."""
        return {
            "critical_keywords": [
                "security breach", "data breach", "system down", "outage", 
                "data loss", "unauthorized access", "malware", "virus",
                "production down", "critical error", "emergency"
            ],
            "high_priority_keywords": [
                "urgent", "asap", "blocking", "can't work", "multiple users affected",
                "customer facing", "revenue impact", "compliance"
            ],
            "department_escalation": {
                "security": ["breach", "unauthorized", "malware", "virus", "hack"],
                "infrastructure": ["outage", "down", "network", "server", "database"],
                "hr": ["harassment", "discrimination", "legal", "policy violation"],
                "finance": ["payroll", "payment", "billing", "financial"]
            },
            "auto_escalate_conditions": [
                "urgency_level == 'critical'",
                "retrieval_status == 'no_results' and urgency_level == 'high'",
                "user_emotion == 'frustrated' and urgency_level == 'high'"
            ]
        }
    
    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        """Analyze issue and determine if escalation is needed."""
        logger.info(f"{self.name} analyzing issue for escalation")
        
        # Get issue information from session state
        urgency_level = ctx.session.state.get("urgency_level", "low")
        user_emotion = ctx.session.state.get("user_emotion", "neutral")
        problem_description = ctx.session.state.get("problem_description", "")
        user_message = ctx.session.state.get("user_message", "")
        retrieval_status = ctx.session.state.get("retrieval_status", "unknown")
        issue_category = ctx.session.state.get("issue_category", "general")
        
        # Analyze escalation need
        escalation_decision = self._should_escalate(
            urgency_level, user_emotion, problem_description, 
            user_message, retrieval_status, issue_category
        )
        
        response_text = ""
        escalated = False
        
        if escalation_decision["should_escalate"]:
            # Send escalation email
            email_sent = await self._send_escalation_email(
                escalation_decision, ctx.session.state
            )
            
            if email_sent:
                escalated = True
                response_text = f"This issue has been escalated to our human support team due to: {escalation_decision['reason']}. You should receive a response within {escalation_decision['expected_response_time']}."
                
                # Store escalation info
                ctx.session.state["escalated"] = True
                ctx.session.state["escalation_reason"] = escalation_decision["reason"]
                ctx.session.state["escalation_time"] = datetime.now().isoformat()
                
                logger.info(f"Issue escalated: {escalation_decision['reason']}")
            else:
                response_text = "I attempted to escalate this issue but encountered a problem with the notification system. Please contact support directly for urgent matters."
        else:
            response_text = "Based on my analysis, this issue can be handled through our automated support system. No escalation is needed at this time."
            ctx.session.state["escalated"] = False
        
        # Set escalation flag for other agents
        yield Event(
            author=self.name,
            content=Content(parts=[Part(text=response_text)]),
            actions=EventActions(escalate=escalated)
        )
    
    def _should_escalate(self, urgency_level: str, user_emotion: str, 
                        problem_description: str, user_message: str,
                        retrieval_status: str, issue_category: str) -> Dict[str, Any]:
        """Determine if an issue should be escalated."""
        
        escalation_reasons = []
        should_escalate = False
        priority_level = "low"
        expected_response_time = "24 hours"
        
        # Check critical keywords
        full_text = f"{problem_description} {user_message}".lower()

        for keyword in self._escalation_criteria["critical_keywords"]:
            if keyword in full_text:
                escalation_reasons.append(f"Critical keyword detected: {keyword}")
                should_escalate = True
                priority_level = "critical"
                expected_response_time = "1 hour"
                break
        
        # Check urgency level
        if urgency_level == "critical":
            escalation_reasons.append("Critical urgency level")
            should_escalate = True
            priority_level = "critical"
            expected_response_time = "1 hour"
        elif urgency_level == "high":
            if retrieval_status == "no_results":
                escalation_reasons.append("High urgency with no knowledge base results")
                should_escalate = True
                priority_level = "high"
                expected_response_time = "4 hours"
            elif user_emotion in ["frustrated", "angry"]:
                escalation_reasons.append("High urgency with frustrated user")
                should_escalate = True
                priority_level = "high"
                expected_response_time = "4 hours"
        
        # Check department-specific escalation
        for dept, keywords in self._escalation_criteria["department_escalation"].items():
            for keyword in keywords:
                if keyword in full_text:
                    escalation_reasons.append(f"Department-specific escalation: {dept}")
                    should_escalate = True
                    if priority_level == "low":
                        priority_level = "medium"
                        expected_response_time = "8 hours"
        
        return {
            "should_escalate": should_escalate,
            "reason": "; ".join(escalation_reasons) if escalation_reasons else "No escalation needed",
            "priority_level": priority_level,
            "expected_response_time": expected_response_time
        }
    
    async def _send_escalation_email(self, escalation_decision: Dict[str, Any], 
                                   session_state: Dict[str, Any]) -> bool:
        """Send escalation email to human agents."""
        try:
            if not all([settings.email_username, settings.email_password, settings.escalation_email]):
                logger.warning("Email settings not configured, skipping email notification")
                return False
            
            # Create email content
            subject = f"[ESCALATION - {escalation_decision['priority_level'].upper()}] Employee Support Issue"
            
            body = f"""
            A support issue has been escalated and requires human attention.
            
            ESCALATION DETAILS:
            - Reason: {escalation_decision['reason']}
            - Priority: {escalation_decision['priority_level']}
            - Expected Response Time: {escalation_decision['expected_response_time']}
            - Escalation Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            
            ISSUE INFORMATION:
            - Category: {session_state.get('issue_category', 'Unknown')}
            - Urgency Level: {session_state.get('urgency_level', 'Unknown')}
            - User Emotion: {session_state.get('user_emotion', 'Unknown')}
            - Problem Description: {session_state.get('problem_description', 'Not provided')}
            - User Message: {session_state.get('user_message', 'Not provided')}
            
            SYSTEM ANALYSIS:
            - Knowledge Base Search: {session_state.get('retrieval_status', 'Unknown')}
            - Retrieved Information Available: {'Yes' if session_state.get('retrieved_info') else 'No'}
            
            Please review and respond according to the priority level and expected response time.
            """
            
            # Send email
            msg = MIMEMultipart()
            msg['From'] = settings.email_username
            msg['To'] = settings.escalation_email
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(settings.smtp_server, settings.smtp_port)
            server.starttls()
            server.login(settings.email_username, settings.email_password)
            server.send_message(msg)
            server.quit()
            
            logger.info(f"Escalation email sent to {settings.escalation_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send escalation email: {e}")
            return False
