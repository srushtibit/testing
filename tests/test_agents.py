"""Tests for individual agents in the multi-agent system."""

import pytest
import asyncio
from unittest.mock import Mock, patch
from google.adk.sessions import Session
from google.adk.agents.invocation_context import InvocationContext

from src.agents.communication_agent import CommunicationAgent
from src.agents.retrieval_agent import RetrievalAgent
from src.agents.escalation_agent import EscalationAgent
from src.agents.critic_agent import CriticAgent


class TestCommunicationAgent:
    """Test cases for the Communication Agent."""
    
    @pytest.fixture
    def communication_agent(self):
        return CommunicationAgent()
    
    @pytest.fixture
    def mock_context(self):
        session = Session()
        return InvocationContext(session=session)
    
    def test_emotion_analysis(self, communication_agent):
        """Test emotion analysis functionality."""
        
        # Test frustration detection
        assert communication_agent._analyze_emotion("I'm so frustrated with this system!") == "frustrated"
        
        # Test urgency detection
        assert communication_agent._analyze_emotion("This is urgent, I need help immediately!") == "urgent"
        
        # Test confusion detection
        assert communication_agent._analyze_emotion("I'm confused and don't understand this") == "confused"
        
        # Test worry detection
        assert communication_agent._analyze_emotion("I'm worried about my data security") == "worried"
        
        # Test neutral
        assert communication_agent._analyze_emotion("Hello, I have a question") == "neutral"
    
    def test_urgency_determination(self, communication_agent):
        """Test urgency level determination."""
        
        # Test critical urgency
        assert communication_agent._determine_urgency("System is down, security breach detected!") == "critical"
        
        # Test high urgency
        assert communication_agent._determine_urgency("This is urgent, I can't work!") == "high"
        
        # Test medium urgency
        assert communication_agent._determine_urgency("This is important, please help soon") == "medium"
        
        # Test low urgency
        assert communication_agent._determine_urgency("I have a general question") == "low"
    
    @pytest.mark.asyncio
    async def test_communication_agent_processing(self, communication_agent, mock_context):
        """Test communication agent processing."""
        
        # Set up test data
        mock_context.session.state["user_message"] = "I'm frustrated, my computer won't start!"
        
        # Process the message
        events = []
        async for event in communication_agent._run_async_impl(mock_context):
            events.append(event)
        
        # Verify state was updated
        assert "user_emotion" in mock_context.session.state
        assert "urgency_level" in mock_context.session.state
        assert mock_context.session.state["user_emotion"] == "frustrated"
        assert mock_context.session.state["urgency_level"] == "high"


class TestRetrievalAgent:
    """Test cases for the Retrieval Agent."""
    
    @pytest.fixture
    def retrieval_agent(self):
        with patch('src.agents.retrieval_agent.VectorStore'):
            return RetrievalAgent()
    
    @pytest.fixture
    def mock_context(self):
        session = Session()
        session.state.update({
            "user_message": "My computer won't start",
            "problem_description": "Computer startup issue",
            "issue_category": "IT"
        })
        return InvocationContext(session=session)
    
    def test_search_query_construction(self, retrieval_agent):
        """Test search query construction."""
        
        query = retrieval_agent._construct_search_query(
            "Computer won't start", "IT", "My laptop is not booting"
        )
        assert "Computer won't start" in query
        assert "IT" in query
    
    def test_search_results_formatting(self, retrieval_agent):
        """Test search results formatting."""
        
        mock_results = [
            ({
                "type": "manual",
                "title": "Computer Startup Issues",
                "content": "To troubleshoot startup issues, first check power connections...",
                "source": "IT Manual"
            }, 0.95),
            ({
                "type": "ticket",
                "subject": "Computer won't boot",
                "answer": "Try holding power button for 10 seconds, then restart",
                "source": "tickets.csv"
            }, 0.87)
        ]
        
        formatted = retrieval_agent._format_search_results(mock_results, "computer startup")
        
        assert "Computer Startup Issues" in formatted
        assert "Computer won't boot" in formatted
        assert "Relevance: 0.95" in formatted


class TestEscalationAgent:
    """Test cases for the Escalation Agent."""
    
    @pytest.fixture
    def escalation_agent(self):
        return EscalationAgent()
    
    def test_escalation_criteria(self, escalation_agent):
        """Test escalation decision logic."""
        
        # Test critical escalation
        decision = escalation_agent._should_escalate(
            urgency_level="critical",
            user_emotion="frustrated",
            problem_description="Security breach detected",
            user_message="There's been a security breach!",
            retrieval_status="no_results",
            issue_category="security"
        )
        
        assert decision["should_escalate"] is True
        assert decision["priority_level"] == "critical"
        assert "Critical urgency level" in decision["reason"]
    
    def test_no_escalation_needed(self, escalation_agent):
        """Test when no escalation is needed."""
        
        decision = escalation_agent._should_escalate(
            urgency_level="low",
            user_emotion="neutral",
            problem_description="General question about software",
            user_message="How do I use this feature?",
            retrieval_status="success",
            issue_category="general"
        )
        
        assert decision["should_escalate"] is False
    
    @patch('src.agents.escalation_agent.smtplib.SMTP')
    @pytest.mark.asyncio
    async def test_email_sending(self, mock_smtp, escalation_agent):
        """Test email sending functionality."""
        
        # Mock SMTP server
        mock_server = Mock()
        mock_smtp.return_value = mock_server
        
        escalation_decision = {
            "reason": "Critical issue",
            "priority_level": "critical",
            "expected_response_time": "1 hour"
        }
        
        session_state = {
            "user_message": "System is down!",
            "urgency_level": "critical"
        }
        
        # Test email sending (will fail due to missing config, but we can test the logic)
        result = await escalation_agent._send_escalation_email(escalation_decision, session_state)
        
        # Should return False due to missing email configuration
        assert result is False


class TestCriticAgent:
    """Test cases for the Critic Agent."""
    
    @pytest.fixture
    def critic_agent(self):
        return CriticAgent()
    
    def test_basic_scoring(self, critic_agent):
        """Test basic scoring algorithm."""
        
        interaction_data = {
            "user_message": "My computer won't start",
            "user_emotion": "frustrated",
            "urgency_level": "high",
            "retrieval_status": "success",
            "escalated": False
        }
        
        scores = critic_agent._calculate_basic_scores(interaction_data)
        
        assert "overall" in scores
        assert "relevance" in scores
        assert "empathy" in scores
        assert scores["overall"] > 0
        assert scores["overall"] <= 10
    
    def test_protocol_pattern_analysis(self, critic_agent):
        """Test protocol pattern analysis."""
        
        interaction_data = {
            "agent_interactions": ["CommunicationAgent", "RetrievalAgent", "EscalationAgent"],
            "retrieval_status": "success",
            "escalated": False
        }
        
        patterns = critic_agent._analyze_protocol_patterns(interaction_data)
        
        assert len(patterns) > 0
        assert any("Agent sequence" in pattern for pattern in patterns)
    
    def test_performance_metrics_update(self, critic_agent):
        """Test performance metrics updating."""
        
        initial_total = critic_agent.performance_metrics["total_interactions"]
        
        evaluation = {
            "overall_score": 8.5,
            "empathy_score": 9.0,
            "escalation_score": 7.5
        }
        
        critic_agent._update_learning_metrics(evaluation)
        
        assert critic_agent.performance_metrics["total_interactions"] == initial_total + 1
        assert len(critic_agent.performance_metrics["empathy_scores"]) == 1
        assert critic_agent.performance_metrics["empathy_scores"][0] == 9.0


@pytest.mark.asyncio
async def test_agent_integration():
    """Test basic integration between agents."""
    
    # Create agents
    comm_agent = CommunicationAgent()
    retrieval_agent = RetrievalAgent()
    
    # Create session and context
    session = Session()
    session.state["user_message"] = "I need help with my computer"
    ctx = InvocationContext(session=session)
    
    # Test communication agent
    comm_events = []
    async for event in comm_agent._run_async_impl(ctx):
        comm_events.append(event)
    
    # Verify state was updated by communication agent
    assert "user_emotion" in session.state
    assert "urgency_level" in session.state
    
    # Test retrieval agent (will work even without actual knowledge base)
    retrieval_events = []
    async for event in retrieval_agent._run_async_impl(ctx):
        retrieval_events.append(event)
    
    # Verify retrieval agent processed the request
    assert "retrieval_status" in session.state


if __name__ == "__main__":
    pytest.main([__file__])
