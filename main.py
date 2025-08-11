"""Main application entry point for the Multi-Agent Enterprise Support System."""

import asyncio
import argparse
from pathlib import Path
from src.orchestrator import EnterpriseSupportOrchestrator
from src.knowledge_base.document_processor import DocumentProcessor
from src.protocol.communication_protocol import CommunicationProtocol
from src.utils.logging_config import logger
from src.config import settings


async def initialize_system():
    """Initialize the multi-agent system."""
    logger.info("Initializing Multi-Agent Enterprise Support System...")
    
    # Process documents and build knowledge base
    logger.info("Processing documents and building knowledge base...")
    processor = DocumentProcessor()
    processed_data = processor.process_all_documents()
    
    if not processed_data["manuals"] and not processed_data["tickets"]:
        logger.warning("No documents found in dataset directory. Please add documents to enable knowledge retrieval.")
    
    # Initialize orchestrator
    orchestrator = EnterpriseSupportOrchestrator()
    
    logger.info("System initialization complete!")
    return orchestrator


async def run_interactive_mode(orchestrator: EnterpriseSupportOrchestrator):
    """Run the system in interactive mode for testing."""
    logger.info("Starting interactive mode. Type 'quit' to exit.")
    
    while True:
        try:
            user_input = input("\n🤖 Enterprise Support: How can I help you today? ")
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                break
            
            if not user_input.strip():
                continue
            
            print("\n⏳ Processing your request...")
            
            # Process the user request
            result = await orchestrator.process_user_request(user_input)
            
            if result["success"]:
                print(f"\n✅ Response:")
                print(result["response"])
                
                if result["escalated"]:
                    print("\n🚨 This issue has been escalated to human support.")
                
                print(f"\n📊 Interaction Score: {result['interaction_score']}/10")
            else:
                print(f"\n❌ Error: {result['error']}")
                
        except KeyboardInterrupt:
            break
        except Exception as e:
            logger.error(f"Error in interactive mode: {e}")
            print(f"\n❌ An error occurred: {e}")
    
    print("\n👋 Thank you for using Enterprise Support!")


async def run_training_mode(orchestrator: EnterpriseSupportOrchestrator, sessions: int = 100):
    """Run the system in training mode to develop communication protocols."""
    logger.info(f"Starting training mode with {sessions} sessions...")
    
    print(f"🎓 Training the multi-agent system with {sessions} sessions...")
    print("This will help agents develop their own communication protocols.")
    
    # Run training
    final_status = await orchestrator.train_communication_protocols(sessions)
    
    print("\n✅ Training completed!")
    print(f"📊 Final System Status:")
    print(f"   - Total Sessions: {final_status['total_sessions']}")
    print(f"   - Active Protocols: {final_status['active_protocols']}")
    print(f"   - Protocol Version: {final_status['current_protocol_version']}")
    print(f"   - Average Performance: {final_status['performance_metrics']['average_score']:.2f}/10")
    
    return final_status


async def run_evaluation_mode(orchestrator: EnterpriseSupportOrchestrator):
    """Run system evaluation with test scenarios."""
    logger.info("Starting evaluation mode...")
    
    test_scenarios = [
        {
            "message": "My computer crashed and I lost all my work. This is urgent!",
            "expected_category": "IT",
            "expected_urgency": "high",
            "description": "IT emergency scenario"
        },
        {
            "message": "I haven't received my salary for this month. Can you help?",
            "expected_category": "Payroll",
            "expected_urgency": "high",
            "description": "Payroll issue scenario"
        },
        {
            "message": "How do I request vacation days?",
            "expected_category": "HR",
            "expected_urgency": "low",
            "description": "HR information request"
        },
        {
            "message": "I think there's been a security breach in our system!",
            "expected_category": "Security",
            "expected_urgency": "critical",
            "description": "Security emergency scenario"
        },
        {
            "message": "The new software is confusing. Can someone explain how to use it?",
            "expected_category": "IT",
            "expected_urgency": "medium",
            "description": "Software support request"
        }
    ]
    
    print("🧪 Running evaluation with test scenarios...")
    
    results = []
    for i, scenario in enumerate(test_scenarios, 1):
        print(f"\n📝 Test {i}/{len(test_scenarios)}: {scenario['description']}")
        print(f"   Input: {scenario['message']}")
        
        result = await orchestrator.process_user_request(scenario["message"])
        
        if result["success"]:
            print(f"   ✅ Score: {result['interaction_score']}/10")
            print(f"   🚨 Escalated: {'Yes' if result['escalated'] else 'No'}")
            
            results.append({
                "scenario": scenario,
                "result": result,
                "success": True
            })
        else:
            print(f"   ❌ Failed: {result['error']}")
            results.append({
                "scenario": scenario,
                "result": result,
                "success": False
            })
    
    # Calculate overall performance
    successful_tests = sum(1 for r in results if r["success"])
    average_score = sum(r["result"]["interaction_score"] for r in results if r["success"]) / successful_tests if successful_tests > 0 else 0
    escalation_rate = sum(1 for r in results if r["success"] and r["result"]["escalated"]) / successful_tests if successful_tests > 0 else 0
    
    print(f"\n📊 Evaluation Results:")
    print(f"   - Successful Tests: {successful_tests}/{len(test_scenarios)}")
    print(f"   - Average Score: {average_score:.2f}/10")
    print(f"   - Escalation Rate: {escalation_rate:.1%}")
    
    return results


def main():
    """Main application entry point."""
    parser = argparse.ArgumentParser(description="Multi-Agent Enterprise Support System")
    parser.add_argument("--mode", choices=["interactive", "training", "evaluation"], 
                       default="interactive", help="Run mode")
    parser.add_argument("--training-sessions", type=int, default=100,
                       help="Number of training sessions (for training mode)")
    
    args = parser.parse_args()
    
    async def run():
        try:
            # Initialize system
            orchestrator = await initialize_system()
            
            if args.mode == "interactive":
                await run_interactive_mode(orchestrator)
            elif args.mode == "training":
                await run_training_mode(orchestrator, args.training_sessions)
            elif args.mode == "evaluation":
                await run_evaluation_mode(orchestrator)
                
        except Exception as e:
            logger.error(f"Application error: {e}")
            print(f"❌ Application error: {e}")
    
    # Run the async application
    asyncio.run(run())


if __name__ == "__main__":
    main()
