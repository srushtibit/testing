#!/usr/bin/env python3
"""
Protocol training script for the Multi-Agent Enterprise Support System.
This script runs training sessions to develop agent communication protocols.
"""

import sys
import asyncio
from pathlib import Path
from datetime import datetime
import random

# Add src to path
sys.path.append('.')

def generate_training_scenarios():
    """Generate diverse training scenarios for protocol development."""
    
    scenarios = [
        # IT Issues
        {
            "message": "My computer won't start and I have important work to do!",
            "category": "IT",
            "expected_urgency": "high",
            "expected_emotion": "frustrated"
        },
        {
            "message": "The software keeps crashing when I try to save my document",
            "category": "IT", 
            "expected_urgency": "medium",
            "expected_emotion": "frustrated"
        },
        {
            "message": "I can't connect to the company WiFi network",
            "category": "IT",
            "expected_urgency": "medium",
            "expected_emotion": "neutral"
        },
        {
            "message": "My laptop is running very slowly today",
            "category": "IT",
            "expected_urgency": "low",
            "expected_emotion": "neutral"
        },
        
        # HR Issues
        {
            "message": "How do I request vacation days for next month?",
            "category": "HR",
            "expected_urgency": "low",
            "expected_emotion": "neutral"
        },
        {
            "message": "I need to update my emergency contact information",
            "category": "HR",
            "expected_urgency": "low",
            "expected_emotion": "neutral"
        },
        {
            "message": "I'm having issues with workplace harassment",
            "category": "HR",
            "expected_urgency": "high",
            "expected_emotion": "worried"
        },
        {
            "message": "When will I receive my W2 tax documents?",
            "category": "HR",
            "expected_urgency": "medium",
            "expected_emotion": "neutral"
        },
        
        # Payroll Issues
        {
            "message": "I haven't received my salary for this month",
            "category": "Payroll",
            "expected_urgency": "high",
            "expected_emotion": "worried"
        },
        {
            "message": "My overtime hours weren't included in my paycheck",
            "category": "Payroll",
            "expected_urgency": "medium",
            "expected_emotion": "frustrated"
        },
        {
            "message": "How do I change my direct deposit information?",
            "category": "Payroll",
            "expected_urgency": "low",
            "expected_emotion": "neutral"
        },
        
        # Security Issues
        {
            "message": "I think someone has accessed my account without permission!",
            "category": "Security",
            "expected_urgency": "critical",
            "expected_emotion": "worried"
        },
        {
            "message": "I received a suspicious email asking for my password",
            "category": "Security",
            "expected_urgency": "high",
            "expected_emotion": "worried"
        },
        {
            "message": "My computer is showing strange pop-ups and running slowly",
            "category": "Security",
            "expected_urgency": "high",
            "expected_emotion": "worried"
        },
        
        # General Questions
        {
            "message": "Where can I find the employee handbook?",
            "category": "General",
            "expected_urgency": "low",
            "expected_emotion": "neutral"
        },
        {
            "message": "What are the office hours for the IT help desk?",
            "category": "General",
            "expected_urgency": "low",
            "expected_emotion": "neutral"
        }
    ]
    
    return scenarios

async def run_training_session(num_sessions=50):
    """Run a training session to develop communication protocols."""
    print(f"🎓 Starting Protocol Training Session")
    print(f"📊 Training with {num_sessions} scenarios")
    print("=" * 50)
    
    try:
        # Import required components
        from src.agents.communication_agent import CommunicationAgent
        from src.agents.retrieval_agent import RetrievalAgent
        from src.agents.escalation_agent import EscalationAgent
        from src.agents.critic_agent import CriticAgent
        from src.protocol.communication_protocol import CommunicationProtocol
        
        # Initialize agents
        print("🤖 Initializing agents...")
        comm_agent = CommunicationAgent()
        retrieval_agent = RetrievalAgent()
        escalation_agent = EscalationAgent()
        critic_agent = CriticAgent()
        protocol_engine = CommunicationProtocol()
        
        print("✅ All agents initialized")
        
        # Get training scenarios
        scenarios = generate_training_scenarios()
        
        # Training loop
        results = []
        for i in range(num_sessions):
            # Select random scenario
            scenario = random.choice(scenarios)
            
            print(f"\\n📝 Training Session {i+1}/{num_sessions}")
            print(f"   Scenario: {scenario['message'][:50]}...")
            
            try:
                # Simulate agent processing
                start_time = datetime.now()
                
                # Step 1: Communication Agent
                emotion = comm_agent._analyze_emotion(scenario["message"])
                urgency = comm_agent._determine_urgency(scenario["message"])
                
                # Step 2: Escalation Decision
                escalation_decision = escalation_agent._should_escalate(
                    urgency_level=urgency,
                    user_emotion=emotion,
                    problem_description=scenario["message"],
                    user_message=scenario["message"],
                    retrieval_status="success",  # Assume successful retrieval
                    issue_category=scenario["category"]
                )
                
                # Step 3: Quality Evaluation
                interaction_data = {
                    "user_message": scenario["message"],
                    "user_emotion": emotion,
                    "urgency_level": urgency,
                    "issue_category": scenario["category"],
                    "escalated": escalation_decision["should_escalate"],
                    "retrieval_status": "success",
                    "agent_interactions": ["CommunicationAgent", "RetrievalAgent", "EscalationAgent", "CriticAgent"]
                }
                
                scores = critic_agent._calculate_basic_scores(interaction_data)
                
                # Record interaction for protocol learning
                protocol_engine.record_interaction(interaction_data)
                
                # Update critic metrics
                evaluation = {
                    "overall_score": scores["overall"],
                    "empathy_score": scores["empathy"],
                    "escalation_score": scores["escalation"]
                }
                critic_agent._update_learning_metrics(evaluation)
                
                processing_time = (datetime.now() - start_time).total_seconds()
                
                result = {
                    "session": i + 1,
                    "scenario": scenario,
                    "detected_emotion": emotion,
                    "detected_urgency": urgency,
                    "escalated": escalation_decision["should_escalate"],
                    "score": scores["overall"],
                    "processing_time": processing_time
                }
                
                results.append(result)
                
                # Show progress every 10 sessions
                if (i + 1) % 10 == 0:
                    avg_score = sum(r["score"] for r in results[-10:]) / 10
                    print(f"   📊 Last 10 sessions avg score: {avg_score:.2f}/10")
                
            except Exception as e:
                print(f"   ❌ Session {i+1} failed: {e}")
                continue
        
        # Training complete - analyze results
        print(f"\\n🎉 Training Complete!")
        print("=" * 30)
        
        successful_sessions = [r for r in results if r["score"] > 0]
        if successful_sessions:
            avg_score = sum(r["score"] for r in successful_sessions) / len(successful_sessions)
            escalation_rate = sum(1 for r in successful_sessions if r["escalated"]) / len(successful_sessions)
            avg_processing_time = sum(r["processing_time"] for r in successful_sessions) / len(successful_sessions)
            
            print(f"📊 Training Results:")
            print(f"   • Successful sessions: {len(successful_sessions)}/{num_sessions}")
            print(f"   • Average score: {avg_score:.2f}/10")
            print(f"   • Escalation rate: {escalation_rate:.1%}")
            print(f"   • Avg processing time: {avg_processing_time:.3f}s")
            
            # Show emotion detection accuracy
            emotion_accuracy = sum(1 for r in successful_sessions 
                                 if r["detected_emotion"] == r["scenario"]["expected_emotion"]) / len(successful_sessions)
            print(f"   • Emotion detection accuracy: {emotion_accuracy:.1%}")
            
            # Show protocol development
            protocol_stats = protocol_engine.get_protocol_statistics()
            print(f"\\n🔄 Protocol Development:")
            print(f"   • Total protocols: {protocol_stats['total_protocols']}")
            print(f"   • Active protocols: {protocol_stats['active_protocols']}")
            print(f"   • Average score: {protocol_stats['average_score']:.2f}/10")
            
            if protocol_stats.get('top_protocols'):
                print(f"   • Top protocol score: {protocol_stats['top_protocols'][0]['score']:.2f}/10")
            
            # Show agent performance
            performance_summary = critic_agent.get_performance_summary()
            print(f"\\n🤖 Agent Performance:")
            print(f"   • Total interactions: {performance_summary['total_interactions']}")
            print(f"   • Average empathy: {performance_summary['average_empathy']:.2f}/10")
            
            if performance_summary.get('protocol_patterns'):
                print(f"   • Communication patterns discovered: {len(performance_summary['protocol_patterns'])}")
            
            return True
        else:
            print("❌ No successful training sessions")
            return False
            
    except Exception as e:
        print(f"❌ Training failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def interactive_training():
    """Run interactive training where user can provide scenarios."""
    print("🎮 Interactive Training Mode")
    print("=" * 30)
    print("Provide training scenarios for the agents to learn from.")
    print("Type 'quit' to exit, 'auto' for automatic training.")
    
    try:
        from src.agents.communication_agent import CommunicationAgent
        from src.agents.escalation_agent import EscalationAgent
        from src.agents.critic_agent import CriticAgent
        
        comm_agent = CommunicationAgent()
        escalation_agent = EscalationAgent()
        critic_agent = CriticAgent()
        
        session_count = 0
        
        while True:
            try:
                user_input = input("\\n👤 Training Scenario: ")
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    break
                elif user_input.lower() == 'auto':
                    num_sessions = int(input("Number of automatic sessions (default 20): ") or "20")
                    await run_training_session(num_sessions)
                    continue
                
                if not user_input.strip():
                    continue
                
                session_count += 1
                print(f"\\n🎓 Training Session {session_count}")
                print("⏳ Processing scenario...")
                
                # Process the scenario
                emotion = comm_agent._analyze_emotion(user_input)
                urgency = comm_agent._determine_urgency(user_input)
                
                escalation_decision = escalation_agent._should_escalate(
                    urgency_level=urgency,
                    user_emotion=emotion,
                    problem_description=user_input,
                    user_message=user_input,
                    retrieval_status="success",
                    issue_category="general"
                )
                
                interaction_data = {
                    "user_message": user_input,
                    "user_emotion": emotion,
                    "urgency_level": urgency,
                    "escalated": escalation_decision["should_escalate"],
                    "retrieval_status": "success"
                }
                
                scores = critic_agent._calculate_basic_scores(interaction_data)
                
                print(f"\\n📊 Training Results:")
                print(f"   • Emotion: {emotion}")
                print(f"   • Urgency: {urgency}")
                print(f"   • Escalated: {escalation_decision['should_escalate']}")
                print(f"   • Score: {scores['overall']}/10")
                
                if scores['strengths']:
                    print(f"   • Strengths: {', '.join(scores['strengths'])}")
                if scores['recommendations']:
                    print(f"   • Recommendations: {', '.join(scores['recommendations'])}")
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Error: {e}")
        
        print(f"\\n🎉 Interactive training completed!")
        print(f"📊 Total sessions: {session_count}")
        
    except Exception as e:
        print(f"❌ Interactive training failed: {e}")

async def main():
    """Main training function."""
    print("🎓 Multi-Agent System - Protocol Training")
    print("=" * 45)
    
    print("Choose training mode:")
    print("1. Automatic training (recommended)")
    print("2. Interactive training")
    
    try:
        choice = input("\\nEnter choice (1 or 2): ").strip()
        
        if choice == "1":
            num_sessions = input("Number of training sessions (default 50): ").strip()
            num_sessions = int(num_sessions) if num_sessions else 50
            
            success = await run_training_session(num_sessions)
            
            if success:
                print(f"\\n🚀 Training completed successfully!")
                print("\\n💡 What happened during training:")
                print("   ✅ Agents processed diverse support scenarios")
                print("   ✅ Communication patterns were recorded and analyzed")
                print("   ✅ Protocol efficiency metrics were calculated")
                print("   ✅ Agent performance was evaluated and improved")
                
                print(f"\\n🔄 The agents are now developing their communication protocols!")
                print("   • Run more training sessions to further improve protocols")
                print("   • Test the improved system with: python3 working_demo.py")
                print("   • Monitor protocol evolution over time")
            else:
                print("\\n⚠️  Training had some issues. Check the error messages above.")
        
        elif choice == "2":
            await interactive_training()
        
        else:
            print("Invalid choice. Please run again and choose 1 or 2.")
    
    except KeyboardInterrupt:
        print("\\n\\n👋 Training cancelled by user.")
    except Exception as e:
        print(f"\\n❌ Training error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
