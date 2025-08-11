"""Demonstration script for the Multi-Agent Enterprise Support System."""

import asyncio
import json
from pathlib import Path
from src.orchestrator import EnterpriseSupportOrchestrator
from src.knowledge_base.document_processor import DocumentProcessor
from src.protocol.communication_protocol import CommunicationProtocol
from src.utils.logging_config import logger


async def run_demo():
    """Run a comprehensive demonstration of the multi-agent system."""
    
    print("🚀 Multi-Agent Enterprise Support System Demo")
    print("=" * 60)
    
    # Initialize the system
    print("\n📋 Step 1: Initializing the system...")
    
    # Process documents
    processor = DocumentProcessor()
    processed_data = processor.process_all_documents()
    
    print(f"   ✅ Processed {len(processed_data['manuals'])} manual sections")
    print(f"   ✅ Processed {len(processed_data['tickets'])} historical tickets")
    
    # Initialize orchestrator
    orchestrator = EnterpriseSupportOrchestrator()
    print("   ✅ Multi-agent system initialized")
    
    # Demo scenarios
    demo_scenarios = [
        {
            "title": "💻 IT Emergency - Computer Crash",
            "message": "Help! My computer crashed and I lost all my work. This is urgent!",
            "description": "High-urgency IT issue with emotional distress"
        },
        {
            "title": "💰 Payroll Issue - Missing Salary",
            "message": "I haven't received my salary for this month. Can you help me?",
            "description": "High-priority payroll issue requiring escalation"
        },
        {
            "title": "🏖️ HR Query - Vacation Request",
            "message": "How do I request vacation days? I'm planning a trip next month.",
            "description": "Low-urgency HR information request"
        },
        {
            "title": "🚨 Security Alert - Potential Breach",
            "message": "I think there's been a security breach! Suspicious activity detected!",
            "description": "Critical security issue requiring immediate escalation"
        },
        {
            "title": "🤔 Software Support - Confusion",
            "message": "I'm confused about the new software update. It's not working as expected.",
            "description": "Medium-urgency technical support with user confusion"
        }
    ]
    
    print(f"\n🎭 Step 2: Running {len(demo_scenarios)} demonstration scenarios...")
    
    results = []
    
    for i, scenario in enumerate(demo_scenarios, 1):
        print(f"\n{'-' * 60}")
        print(f"🎬 Scenario {i}: {scenario['title']}")
        print(f"📝 Description: {scenario['description']}")
        print(f"💬 User Message: \"{scenario['message']}\"")
        print(f"\n⏳ Processing...")
        
        # Process the scenario
        result = await orchestrator.process_user_request(scenario["message"])
        
        if result["success"]:
            print(f"\n✅ System Response:")
            print(f"   Score: {result['interaction_score']}/10")
            print(f"   Escalated: {'🚨 Yes' if result['escalated'] else '✅ No'}")
            
            # Show abbreviated response
            response_preview = result["response"][:200] + "..." if len(result["response"]) > 200 else result["response"]
            print(f"   Response Preview: {response_preview}")
            
            results.append({
                "scenario": scenario,
                "result": result,
                "success": True
            })
        else:
            print(f"\n❌ Error: {result['error']}")
            results.append({
                "scenario": scenario,
                "result": result,
                "success": False
            })
    
    # Analyze results
    print(f"\n📊 Step 3: Analyzing demonstration results...")
    
    successful_scenarios = [r for r in results if r["success"]]
    
    if successful_scenarios:
        avg_score = sum(r["result"]["interaction_score"] for r in successful_scenarios) / len(successful_scenarios)
        escalation_rate = sum(1 for r in successful_scenarios if r["result"]["escalated"]) / len(successful_scenarios)
        
        print(f"   ✅ Successful Scenarios: {len(successful_scenarios)}/{len(demo_scenarios)}")
        print(f"   📈 Average Interaction Score: {avg_score:.2f}/10")
        print(f"   🚨 Escalation Rate: {escalation_rate:.1%}")
        
        # Show escalated scenarios
        escalated = [r for r in successful_scenarios if r["result"]["escalated"]]
        if escalated:
            print(f"\n   🚨 Escalated Scenarios:")
            for r in escalated:
                print(f"      - {r['scenario']['title']}")
    
    # Show system status
    print(f"\n🔍 Step 4: System status and protocol development...")
    
    system_status = orchestrator.get_system_status()
    print(f"   📊 Total Sessions Processed: {system_status['total_sessions']}")
    print(f"   🔄 Active Communication Protocols: {system_status['active_protocols']}")
    print(f"   📝 Current Protocol Version: {system_status['current_protocol_version']}")
    
    if system_status.get('top_protocols'):
        print(f"   🏆 Top Performing Protocols:")
        for protocol, score in list(system_status['top_protocols'].items())[:3]:
            print(f"      - {protocol}: {score:.2f}/10")
    
    # Demonstrate protocol learning
    print(f"\n🧠 Step 5: Demonstrating protocol learning...")
    print("   Running mini-training session to show protocol evolution...")
    
    training_result = await orchestrator.train_communication_protocols(20)
    
    print(f"   ✅ Training completed!")
    print(f"   📈 Performance improvement: {training_result['performance_metrics']['average_score']:.2f}/10")
    print(f"   🔄 Protocols evolved: {training_result['active_protocols']}")
    
    # Show agent communication patterns
    print(f"\n🤖 Step 6: Agent communication insights...")
    
    critic_agent = orchestrator.agents["critic"]
    performance_summary = critic_agent.get_performance_summary()
    
    if performance_summary.get("protocol_patterns"):
        print(f"   🔍 Discovered Communication Patterns:")
        for pattern, count in list(performance_summary["protocol_patterns"].items())[:3]:
            print(f"      - {pattern}: Used {count} times")
    
    if performance_summary.get("recent_trends", {}).get("trend"):
        trend = performance_summary["recent_trends"]["trend"]
        print(f"   📈 Performance Trend: {trend.title()}")
    
    # Final summary
    print(f"\n🎉 Demo Complete!")
    print("=" * 60)
    print("🌟 Key Achievements Demonstrated:")
    print("   ✅ Empathetic communication with emotional intelligence")
    print("   ✅ Intelligent knowledge retrieval from enterprise documents")
    print("   ✅ Automatic escalation for critical issues")
    print("   ✅ Self-monitoring and performance evaluation")
    print("   ✅ Communication protocol development and evolution")
    print("   ✅ Multi-language and multi-domain support")
    
    print(f"\n🚀 The agents are now developing their own communication protocols!")
    print("   As the system processes more interactions, the agents will:")
    print("   • Develop more efficient communication patterns")
    print("   • Create domain-specific 'languages' for different issue types")
    print("   • Optimize workflows based on success patterns")
    print("   • Evolve their collaboration strategies over time")
    
    return results


def save_demo_results(results, filename="demo_results.json"):
    """Save demo results to a file."""
    
    # Prepare results for JSON serialization
    serializable_results = []
    for result in results:
        serializable_result = {
            "scenario": result["scenario"],
            "success": result["success"],
            "interaction_score": result["result"].get("interaction_score", 0) if result["success"] else 0,
            "escalated": result["result"].get("escalated", False) if result["success"] else False,
            "error": result["result"].get("error") if not result["success"] else None
        }
        serializable_results.append(serializable_result)
    
    with open(filename, 'w') as f:
        json.dump(serializable_results, f, indent=2)
    
    print(f"📁 Demo results saved to {filename}")


async def main():
    """Main demo function."""
    try:
        results = await run_demo()
        save_demo_results(results)
        
        print(f"\n💡 Next Steps:")
        print("   1. Try the interactive mode: python main.py --mode interactive")
        print("   2. Run extended training: python main.py --mode training --training-sessions 500")
        print("   3. Evaluate performance: python main.py --mode evaluation")
        print("   4. Add your own documents to the dataset/ folder")
        print("   5. Configure email settings for real escalation notifications")
        
    except Exception as e:
        logger.error(f"Demo failed: {e}")
        print(f"❌ Demo failed: {e}")
        print("💡 Make sure you have:")
        print("   - Installed all requirements: pip install -r requirements.txt")
        print("   - Set up Google Cloud credentials")
        print("   - Added documents to the dataset/ folder")


if __name__ == "__main__":
    asyncio.run(main())
