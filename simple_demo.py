#!/usr/bin/env python3
"""
Simple demo of the Multi-Agent Enterprise Support System.
This demonstrates the full system working end-to-end.
"""

import sys
import asyncio
from pathlib import Path

# Add src to path
sys.path.append('.')

async def demo_single_interaction():
    """Demo a single interaction through the full system."""
    print("🚀 Multi-Agent Enterprise Support System - Live Demo")
    print("=" * 60)
    
    try:
        from src.orchestrator import EnterpriseSupportOrchestrator
        
        print("📋 Initializing multi-agent system...")
        orchestrator = EnterpriseSupportOrchestrator()
        print("✅ System initialized successfully!")
        
        # Demo scenario
        user_message = "My computer won't start and I have important work to do!"
        print(f"\n💬 User Query: \"{user_message}\"")
        print("⏳ Processing through multi-agent system...")
        print("   🤖 Communication Agent: Analyzing emotion and urgency...")
        print("   🔍 Retrieval Agent: Searching knowledge base...")
        print("   🚨 Escalation Agent: Checking if escalation needed...")
        print("   📊 Critic Agent: Evaluating interaction quality...")
        
        # Process the request
        result = await orchestrator.process_user_request(user_message)
        
        if result["success"]:
            print(f"\n✅ Processing Complete!")
            print(f"📊 Interaction Score: {result['interaction_score']}/10")
            print(f"🚨 Escalated: {'Yes' if result['escalated'] else 'No'}")
            
            print(f"\n🤖 System Response:")
            print("-" * 40)
            print(result["response"])
            print("-" * 40)
            
            # Show system insights
            session_summary = result.get("session_summary", {})
            if session_summary:
                interaction_log = session_summary.get("interaction_log", [])
                print(f"\n🔍 System Insights:")
                print(f"   • Agents involved: {len(interaction_log)}")
                for log_entry in interaction_log:
                    print(f"   • {log_entry['agent']}: {log_entry['events']} events")
                
                session_state = session_summary.get("session_state", {})
                if session_state:
                    print(f"   • Detected emotion: {session_state.get('user_emotion', 'unknown')}")
                    print(f"   • Urgency level: {session_state.get('urgency_level', 'unknown')}")
                    print(f"   • Retrieval status: {session_state.get('retrieval_status', 'unknown')}")
        else:
            print(f"\n❌ Processing failed: {result['error']}")
        
        # Show system status
        print(f"\n📊 System Status:")
        status = orchestrator.get_system_status()
        print(f"   • Total sessions: {status['total_sessions']}")
        print(f"   • Active protocols: {status['active_protocols']}")
        print(f"   • Protocol version: {status['current_protocol_version']}")
        
        return result["success"] if result else False
        
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def interactive_mode():
    """Run interactive mode for testing."""
    print("\n🎮 Interactive Mode")
    print("=" * 30)
    print("Type your support requests below. Type 'quit' to exit.")
    
    try:
        from src.orchestrator import EnterpriseSupportOrchestrator
        orchestrator = EnterpriseSupportOrchestrator()
        
        while True:
            try:
                user_input = input("\n👤 You: ")
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    break
                
                if not user_input.strip():
                    continue
                
                print("⏳ Processing...")
                result = await orchestrator.process_user_request(user_input)
                
                if result["success"]:
                    print(f"\n🤖 Assistant: {result['response']}")
                    print(f"📊 Score: {result['interaction_score']}/10")
                    if result["escalated"]:
                        print("🚨 This issue has been escalated to human support.")
                else:
                    print(f"❌ Error: {result['error']}")
                    
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Error: {e}")
        
        print("\n👋 Thank you for using the Enterprise Support System!")
        
    except Exception as e:
        print(f"❌ Failed to start interactive mode: {e}")

async def main():
    """Main demo function."""
    print("🎯 Choose demo mode:")
    print("1. Single interaction demo")
    print("2. Interactive mode")
    
    try:
        choice = input("\nEnter choice (1 or 2): ").strip()
        
        if choice == "1":
            success = await demo_single_interaction()
            if success:
                print("\n🎉 Demo completed successfully!")
                print("\n💡 Try interactive mode next: python3 simple_demo.py")
            else:
                print("\n⚠️  Demo had some issues. Check the error messages above.")
        
        elif choice == "2":
            await interactive_mode()
        
        else:
            print("Invalid choice. Please run again and choose 1 or 2.")
    
    except KeyboardInterrupt:
        print("\n\n👋 Demo cancelled by user.")
    except Exception as e:
        print(f"\n❌ Demo error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
