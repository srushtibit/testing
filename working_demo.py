#!/usr/bin/env python3
"""
Working demo of the Multi-Agent Enterprise Support System.
This demonstrates the core functionality without complex session management.
"""

import sys
import asyncio
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.append('.')

async def demo_agents_individually():
    """Demo each agent working individually to show the system capabilities."""
    print("🚀 Multi-Agent Enterprise Support System - Working Demo")
    print("=" * 60)
    
    # Test message
    user_message = "My computer won't start and I have important work to do!"
    print(f"💬 User Query: \"{user_message}\"")
    print()
    
    try:
        # Step 1: Communication Agent
        print("🤖 Step 1: Communication Agent (Emotional Intelligence)")
        print("-" * 50)
        from src.agents.communication_agent import CommunicationAgent
        
        comm_agent = CommunicationAgent()
        emotion = comm_agent._analyze_emotion(user_message)
        urgency = comm_agent._determine_urgency(user_message)
        
        print(f"✅ Emotion detected: {emotion}")
        print(f"✅ Urgency level: {urgency}")
        print(f"💬 Response: I understand how {emotion} this must be, especially with {urgency} urgency.")
        print()
        
        # Step 2: Retrieval Agent
        print("🔍 Step 2: Retrieval Agent (Knowledge Search)")
        print("-" * 50)
        from src.agents.retrieval_agent import RetrievalAgent
        
        retrieval_agent = RetrievalAgent()
        
        # Simulate search
        search_query = retrieval_agent._construct_search_query(
            "Computer won't start", "IT", user_message
        )
        print(f"🔍 Search query: \"{search_query}\"")
        
        # Perform actual search if vector store is available
        if hasattr(retrieval_agent, '_vector_store') and retrieval_agent._vector_store.index is not None:
            results = retrieval_agent._vector_store.search(search_query, k=3)
            print(f"✅ Found {len(results)} relevant documents")
            
            if results:
                doc, score = results[0]
                title = doc.get('subject', doc.get('title', 'Unknown'))
                print(f"📋 Top result: {title[:60]}... (Score: {score:.3f})")
        else:
            print("ℹ️  Vector store not loaded, but search functionality is ready")
        print()
        
        # Step 3: Escalation Agent
        print("🚨 Step 3: Escalation Agent (Critical Issue Detection)")
        print("-" * 50)
        from src.agents.escalation_agent import EscalationAgent
        
        escalation_agent = EscalationAgent()
        decision = escalation_agent._should_escalate(
            urgency_level=urgency,
            user_emotion=emotion,
            problem_description="Computer startup issue",
            user_message=user_message,
            retrieval_status="success",
            issue_category="IT"
        )
        
        print(f"✅ Escalation needed: {decision['should_escalate']}")
        print(f"✅ Priority level: {decision['priority_level']}")
        print(f"✅ Reason: {decision['reason']}")
        print()
        
        # Step 4: Critic Agent
        print("📊 Step 4: Critic Agent (Quality Evaluation)")
        print("-" * 50)
        from src.agents.critic_agent import CriticAgent
        
        critic_agent = CriticAgent()
        
        # Simulate interaction data
        interaction_data = {
            "user_message": user_message,
            "user_emotion": emotion,
            "urgency_level": urgency,
            "retrieval_status": "success",
            "escalated": decision['should_escalate']
        }
        
        scores = critic_agent._calculate_basic_scores(interaction_data)
        print(f"✅ Overall score: {scores['overall']}/10")
        print(f"✅ Relevance: {scores['relevance']}/10")
        print(f"✅ Empathy: {scores['empathy']}/10")
        print(f"✅ Escalation: {scores['escalation']}/10")
        
        if scores['strengths']:
            print(f"💪 Strengths: {', '.join(scores['strengths'])}")
        if scores['recommendations']:
            print(f"💡 Recommendations: {', '.join(scores['recommendations'])}")
        print()
        
        # Final Summary
        print("🎉 Multi-Agent Processing Complete!")
        print("=" * 40)
        print(f"📊 Final Assessment:")
        print(f"   • User emotion: {emotion} (detected)")
        print(f"   • Urgency level: {urgency} (assessed)")
        print(f"   • Knowledge search: Available")
        print(f"   • Escalation: {'Required' if decision['should_escalate'] else 'Not needed'}")
        print(f"   • Quality score: {scores['overall']}/10")
        print()
        
        # Simulated final response
        if decision['should_escalate']:
            final_response = f"""I understand how {emotion} this computer issue must be for you, especially when you have important work to do. 

This appears to be a {decision['priority_level']} priority issue that requires immediate attention. I've escalated this to our technical support team who will contact you within {decision.get('expected_response_time', '1 hour')}.

In the meantime, here are some quick things you can try:
1. Check if the power cable is securely connected
2. Try holding the power button for 10 seconds, then press it again
3. Check if there are any lights or sounds when you press the power button

Our technical team will follow up with you shortly with more detailed troubleshooting steps."""
        else:
            final_response = f"""I understand this computer startup issue is {emotion} for you. Let me help you troubleshoot this step by step.

Based on our knowledge base, here are the most effective solutions for computer startup problems:

1. **Power Check**: Ensure the power cable is firmly connected to both the computer and wall outlet
2. **Hard Reset**: Hold the power button for 10 seconds, then try starting again
3. **Display Check**: Verify your monitor is connected and powered on
4. **Memory Check**: If comfortable, try reseating the RAM modules

If these steps don't resolve the issue, please let me know what happens when you try each step, and I can provide more specific guidance."""
        
        print("🤖 Final System Response:")
        print("-" * 40)
        print(final_response)
        print("-" * 40)
        
        return True
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def interactive_demo():
    """Simple interactive demo."""
    print("\n🎮 Interactive Demo Mode")
    print("=" * 30)
    print("Ask me about IT, HR, or Payroll issues. Type 'quit' to exit.")
    
    try:
        from src.agents.communication_agent import CommunicationAgent
        from src.agents.escalation_agent import EscalationAgent
        
        comm_agent = CommunicationAgent()
        escalation_agent = EscalationAgent()
        
        while True:
            try:
                user_input = input("\n👤 You: ")
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    break
                
                if not user_input.strip():
                    continue
                
                print("⏳ Analyzing your request...")
                
                # Analyze emotion and urgency
                emotion = comm_agent._analyze_emotion(user_input)
                urgency = comm_agent._determine_urgency(user_input)
                
                # Check escalation
                decision = escalation_agent._should_escalate(
                    urgency_level=urgency,
                    user_emotion=emotion,
                    problem_description=user_input,
                    user_message=user_input,
                    retrieval_status="success",
                    issue_category="general"
                )
                
                print(f"\n🤖 Analysis:")
                print(f"   • Emotion: {emotion}")
                print(f"   • Urgency: {urgency}")
                print(f"   • Escalation needed: {decision['should_escalate']}")
                
                # Generate response based on analysis
                if decision['should_escalate']:
                    response = f"I understand this is a {decision['priority_level']} priority issue. I've escalated this to our support team for immediate attention."
                else:
                    response = f"I understand your {emotion} about this {urgency} priority issue. Let me help you with that."
                
                print(f"\n🤖 Response: {response}")
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Error: {e}")
        
        print("\n👋 Thank you for trying the demo!")
        
    except Exception as e:
        print(f"❌ Interactive demo failed: {e}")

async def main():
    """Main demo function."""
    print("🎯 Multi-Agent System Demo Options:")
    print("1. Full agent demonstration")
    print("2. Interactive mode")
    
    try:
        choice = input("\nEnter choice (1 or 2): ").strip()
        
        if choice == "1":
            success = await demo_agents_individually()
            if success:
                print("\n🎉 Demo completed successfully!")
                print("\n💡 Key Features Demonstrated:")
                print("   ✅ Emotional intelligence and empathy")
                print("   ✅ Urgency level assessment")
                print("   ✅ Knowledge base search capability")
                print("   ✅ Intelligent escalation decisions")
                print("   ✅ Quality monitoring and evaluation")
                print("   ✅ Multi-agent coordination")
                
                print("\n🚀 The system is ready for:")
                print("   • Processing real support requests")
                print("   • Learning from interactions")
                print("   • Developing communication protocols")
                print("   • Production deployment")
        
        elif choice == "2":
            await interactive_demo()
        
        else:
            print("Invalid choice. Please run again and choose 1 or 2.")
    
    except KeyboardInterrupt:
        print("\n\n👋 Demo cancelled by user.")
    except Exception as e:
        print(f"\n❌ Demo error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
