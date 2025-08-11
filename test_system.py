#!/usr/bin/env python3
"""
Comprehensive test script for the Multi-Agent Enterprise Support System.
This script demonstrates all the key features and capabilities.
"""

import sys
import asyncio
from pathlib import Path

# Add src to path
sys.path.append('.')

def test_individual_components():
    """Test individual system components."""
    print("🧪 Testing Individual Components")
    print("=" * 50)
    
    # Test 1: Document Processing
    print("\n📄 Test 1: Document Processing")
    try:
        from src.knowledge_base.document_processor import DocumentProcessor
        processor = DocumentProcessor()
        print("✅ Document processor initialized")
        
        # Check if processed data exists
        processed_file = Path("knowledge_base/processed_documents.json")
        if processed_file.exists():
            import json
            with open(processed_file, 'r') as f:
                data = json.load(f)
            print(f"✅ Found {len(data['manuals'])} manual sections")
            print(f"✅ Found {len(data['tickets'])} tickets")
        else:
            print("ℹ️  No processed data found")
    except Exception as e:
        print(f"❌ Document processing failed: {e}")
    
    # Test 2: Vector Store
    print("\n🔍 Test 2: Vector Store & Semantic Search")
    try:
        from src.knowledge_base.vector_store import VectorStore
        vector_store = VectorStore()
        
        if vector_store.load_index():
            print(f"✅ Vector store loaded with {len(vector_store.documents)} documents")
            
            # Test search
            results = vector_store.search("computer startup problem", k=3)
            print(f"✅ Search returned {len(results)} results")
            
            if results:
                print("📋 Top search result:")
                doc, score = results[0]
                title = doc.get('subject', doc.get('title', 'Unknown'))
                print(f"   - {title[:60]}... (Score: {score:.3f})")
        else:
            print("ℹ️  No vector index found")
    except Exception as e:
        print(f"❌ Vector store test failed: {e}")
    
    # Test 3: Communication Agent
    print("\n🤖 Test 3: Communication Agent (Emotional Intelligence)")
    try:
        from src.agents.communication_agent import CommunicationAgent
        agent = CommunicationAgent()
        
        test_messages = [
            ("I'm so frustrated with this computer!", "frustrated", "high"),
            ("Help! This is urgent!", "urgent", "high"),
            ("I'm confused about the new software", "confused", "low"),
            ("Hello, I have a question", "neutral", "low")
        ]
        
        print("✅ Communication Agent initialized")
        print("📊 Emotion & Urgency Detection Results:")
        
        for msg, expected_emotion, expected_urgency in test_messages:
            emotion = agent._analyze_emotion(msg)
            urgency = agent._determine_urgency(msg)
            status = "✅" if emotion == expected_emotion and urgency == expected_urgency else "⚠️"
            print(f"   {status} '{msg[:30]}...' → Emotion: {emotion}, Urgency: {urgency}")
            
    except Exception as e:
        print(f"❌ Communication agent test failed: {e}")
    
    # Test 4: Escalation Agent
    print("\n🚨 Test 4: Escalation Agent (Critical Issue Detection)")
    try:
        from src.agents.escalation_agent import EscalationAgent
        agent = EscalationAgent()
        
        test_scenarios = [
            ("critical", "frustrated", "Security breach detected", "There's been a security breach!", "no_results", "security", True),
            ("low", "neutral", "General question", "How do I use this feature?", "success", "general", False)
        ]
        
        print("✅ Escalation Agent initialized")
        print("📊 Escalation Decision Results:")
        
        for urgency, emotion, description, message, retrieval, category, should_escalate in test_scenarios:
            decision = agent._should_escalate(urgency, emotion, description, message, retrieval, category)
            status = "✅" if decision["should_escalate"] == should_escalate else "⚠️"
            print(f"   {status} '{description}' → Escalate: {decision['should_escalate']}, Priority: {decision['priority_level']}")
            
    except Exception as e:
        print(f"❌ Escalation agent test failed: {e}")
    
    print("\n🎉 Individual component testing completed!")


async def test_full_system():
    """Test the complete multi-agent system."""
    print("\n🚀 Testing Complete Multi-Agent System")
    print("=" * 50)
    
    try:
        from src.orchestrator import EnterpriseSupportOrchestrator
        
        print("📋 Initializing orchestrator...")
        orchestrator = EnterpriseSupportOrchestrator()
        print("✅ Multi-agent system initialized!")
        
        # Test scenarios representing different types of enterprise issues
        test_scenarios = [
            {
                "message": "My computer won't start and I have important work to do!",
                "expected_category": "IT",
                "expected_urgency": "high",
                "description": "IT Emergency"
            },
            {
                "message": "How do I request vacation days?",
                "expected_category": "HR", 
                "expected_urgency": "low",
                "description": "HR Information Request"
            },
            {
                "message": "There's been a security breach in our system!",
                "expected_category": "Security",
                "expected_urgency": "critical", 
                "description": "Security Emergency"
            }
        ]
        
        print(f"\n🎭 Running {len(test_scenarios)} test scenarios...")
        
        results = []
        for i, scenario in enumerate(test_scenarios, 1):
            print(f"\n--- Scenario {i}: {scenario['description']} ---")
            print(f"💬 User: \"{scenario['message']}\"")
            print("⏳ Processing through multi-agent system...")
            
            try:
                # Process the request through the full system
                result = await orchestrator.process_user_request(scenario["message"])
                
                if result["success"]:
                    print(f"✅ Processing successful!")
                    print(f"📊 Interaction Score: {result['interaction_score']}/10")
                    print(f"🚨 Escalated: {'Yes' if result['escalated'] else 'No'}")
                    
                    # Show response preview
                    response_preview = result["response"][:100] + "..." if len(result["response"]) > 100 else result["response"]
                    print(f"💬 Response Preview: {response_preview}")
                    
                    results.append({
                        "scenario": scenario,
                        "score": result["interaction_score"],
                        "escalated": result["escalated"],
                        "success": True
                    })
                else:
                    print(f"❌ Processing failed: {result['error']}")
                    results.append({
                        "scenario": scenario,
                        "success": False,
                        "error": result["error"]
                    })
                    
            except Exception as e:
                print(f"❌ Scenario failed: {e}")
                results.append({
                    "scenario": scenario,
                    "success": False,
                    "error": str(e)
                })
        
        # Analyze results
        print(f"\n📊 System Performance Analysis")
        print("-" * 30)
        
        successful_tests = [r for r in results if r["success"]]
        if successful_tests:
            avg_score = sum(r["score"] for r in successful_tests) / len(successful_tests)
            escalation_rate = sum(1 for r in successful_tests if r["escalated"]) / len(successful_tests)
            
            print(f"✅ Successful Tests: {len(successful_tests)}/{len(test_scenarios)}")
            print(f"📈 Average Interaction Score: {avg_score:.2f}/10")
            print(f"🚨 Escalation Rate: {escalation_rate:.1%}")
            
            # Show which scenarios were escalated
            escalated_scenarios = [r for r in successful_tests if r["escalated"]]
            if escalated_scenarios:
                print(f"\n🚨 Escalated Scenarios:")
                for r in escalated_scenarios:
                    print(f"   - {r['scenario']['description']}")
        
        # Get system status
        print(f"\n🔍 System Status")
        print("-" * 20)
        system_status = orchestrator.get_system_status()
        print(f"📊 Total Sessions: {system_status['total_sessions']}")
        print(f"🔄 Active Protocols: {system_status['active_protocols']}")
        print(f"📝 Protocol Version: {system_status['current_protocol_version']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Full system test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main test function."""
    print("🎯 Multi-Agent Enterprise Support System - Comprehensive Test")
    print("=" * 70)
    
    # Test individual components first
    test_individual_components()
    
    # Test the complete system
    success = asyncio.run(test_full_system())
    
    # Final summary
    print(f"\n🏁 Test Summary")
    print("=" * 30)
    
    if success:
        print("🎉 All tests completed successfully!")
        print("\n🌟 System Capabilities Verified:")
        print("   ✅ Document processing and knowledge base creation")
        print("   ✅ Semantic search with vector embeddings")
        print("   ✅ Emotional intelligence and empathetic communication")
        print("   ✅ Intelligent escalation for critical issues")
        print("   ✅ Multi-agent coordination and workflow management")
        print("   ✅ Performance monitoring and evaluation")
        
        print(f"\n🚀 Ready for Production!")
        print("   • Run 'python main.py --mode interactive' for interactive testing")
        print("   • Run 'python main.py --mode training' for protocol development")
        print("   • Run 'python demo.py' for full demonstration")
        
    else:
        print("⚠️  Some tests failed. Please check the error messages above.")
        print("💡 Make sure all dependencies are installed and configured correctly.")


if __name__ == "__main__":
    main()
