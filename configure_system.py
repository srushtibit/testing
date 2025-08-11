#!/usr/bin/env python3
"""
Configuration script for the Multi-Agent Enterprise Support System.
This script helps you set up all the necessary configurations step by step.
"""

import os
import sys
from pathlib import Path
import json


def check_google_cloud_setup():
    """Check if Google Cloud is properly configured."""
    print("🔍 Checking Google Cloud Configuration...")
    
    try:
        import google.auth
        credentials, project = google.auth.default()
        print(f"✅ Google Cloud authentication successful!")
        print(f"📋 Project: {project}")
        print(f"🔑 Credentials: {type(credentials).__name__}")
        return True, project
    except Exception as e:
        print(f"❌ Google Cloud not configured: {e}")
        print("💡 Please follow the setup_google_cloud.md guide")
        return False, None


def setup_environment_file():
    """Help user set up the .env file with proper configuration."""
    print("\n⚙️ Setting up Environment Configuration...")
    
    env_file = Path(".env")
    
    # Check if Google Cloud is configured
    gcp_configured, project_id = check_google_cloud_setup()
    
    config = {}
    
    if gcp_configured and project_id:
        config["GOOGLE_CLOUD_PROJECT"] = project_id
        
        # Check for service account key
        creds_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
        if creds_path and Path(creds_path).exists():
            config["GOOGLE_APPLICATION_CREDENTIALS"] = creds_path
            print(f"✅ Found service account key: {creds_path}")
        else:
            print("ℹ️  Using application default credentials")
    
    # Model configuration
    config["DEFAULT_MODEL"] = "gemini-2.0-flash-exp"
    config["EMBEDDING_MODEL"] = "text-embedding-004"
    
    # Email configuration (user input)
    print("\n📧 Email Configuration for Escalation Notifications:")
    print("(Press Enter to skip email configuration for now)")
    
    smtp_server = input("SMTP Server (e.g., smtp.gmail.com): ").strip()
    if smtp_server:
        config["SMTP_SERVER"] = smtp_server
        config["SMTP_PORT"] = input("SMTP Port (default 587): ").strip() or "587"
        config["EMAIL_USERNAME"] = input("Email Username: ").strip()
        config["EMAIL_PASSWORD"] = input("Email Password/App Password: ").strip()
        config["ESCALATION_EMAIL"] = input("Escalation Email (where to send alerts): ").strip()
    
    # System configuration
    config["LOG_LEVEL"] = "INFO"
    config["ENABLE_CUSTOM_PROTOCOL"] = "true"
    config["PROTOCOL_LEARNING_RATE"] = "0.1"
    
    # Write configuration
    with open(env_file, 'w') as f:
        for key, value in config.items():
            f.write(f"{key}={value}\n")
    
    print(f"✅ Configuration saved to {env_file}")
    return True


def test_system_components():
    """Test that all system components are working."""
    print("\n🧪 Testing System Components...")
    
    try:
        # Test imports
        sys.path.append('.')
        from src.agents.communication_agent import CommunicationAgent
        from src.agents.retrieval_agent import RetrievalAgent
        from src.knowledge_base.vector_store import VectorStore
        
        print("✅ All imports successful")
        
        # Test vector store
        vector_store = VectorStore()
        if vector_store.load_index():
            print(f"✅ Vector store loaded with {len(vector_store.documents)} documents")
        else:
            print("ℹ️  No vector index found - will be created on first use")
        
        # Test communication agent
        comm_agent = CommunicationAgent()
        emotion = comm_agent._analyze_emotion("I'm frustrated with this system!")
        print(f"✅ Communication agent working - detected emotion: {emotion}")
        
        return True
        
    except Exception as e:
        print(f"❌ Component test failed: {e}")
        return False


def create_quick_start_script():
    """Create a quick start script for easy system launch."""
    script_content = '''#!/usr/bin/env python3
"""Quick start script for the Multi-Agent Enterprise Support System."""

import sys
import asyncio
from pathlib import Path

# Add src to path
sys.path.append('.')

async def main():
    """Quick start the system."""
    print("🚀 Starting Multi-Agent Enterprise Support System...")
    
    try:
        from src.orchestrator import EnterpriseSupportOrchestrator
        
        # Initialize system
        orchestrator = EnterpriseSupportOrchestrator()
        print("✅ System initialized successfully!")
        
        # Interactive mode
        print("\\n🤖 Interactive Support Mode")
        print("Type 'quit' to exit, 'help' for commands")
        
        while True:
            try:
                user_input = input("\\n👤 You: ")
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    break
                elif user_input.lower() == 'help':
                    print("Commands:")
                    print("  help - Show this help")
                    print("  status - Show system status")
                    print("  quit - Exit the system")
                    continue
                elif user_input.lower() == 'status':
                    status = orchestrator.get_system_status()
                    print(f"📊 Sessions: {status['total_sessions']}")
                    print(f"🔄 Protocols: {status['active_protocols']}")
                    continue
                
                if not user_input.strip():
                    continue
                
                print("⏳ Processing...")
                result = await orchestrator.process_user_request(user_input)
                
                if result["success"]:
                    print(f"\\n🤖 Assistant: {result['response']}")
                    if result["escalated"]:
                        print("🚨 This issue has been escalated to human support.")
                else:
                    print(f"❌ Error: {result['error']}")
                    
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Error: {e}")
        
        print("\\n👋 Thank you for using the Enterprise Support System!")
        
    except Exception as e:
        print(f"❌ Failed to start system: {e}")
        print("💡 Make sure you have run: python3 configure_system.py")

if __name__ == "__main__":
    asyncio.run(main())
'''
    
    with open("quick_start.py", 'w') as f:
        f.write(script_content)
    
    # Make it executable
    os.chmod("quick_start.py", 0o755)
    print("✅ Created quick_start.py for easy system launch")


def main():
    """Main configuration function."""
    print("🔧 Multi-Agent Enterprise Support System Configuration")
    print("=" * 60)
    
    # Check if we're in the right directory
    if not Path("src").exists():
        print("❌ Please run this script from the project root directory")
        sys.exit(1)
    
    # Step 1: Check Google Cloud
    print("\\n📋 Step 1: Google Cloud Configuration")
    gcp_ok, project = check_google_cloud_setup()
    
    if not gcp_ok:
        print("\\n💡 Next Steps:")
        print("1. Follow the guide in setup_google_cloud.md")
        print("2. Run this script again after setting up Google Cloud")
        return
    
    # Step 2: Environment configuration
    print("\\n📋 Step 2: Environment Configuration")
    if setup_environment_file():
        print("✅ Environment configured successfully")
    
    # Step 3: Test components
    print("\\n📋 Step 3: Component Testing")
    if test_system_components():
        print("✅ All components working correctly")
    
    # Step 4: Create quick start script
    print("\\n📋 Step 4: Creating Quick Start Script")
    create_quick_start_script()
    
    # Final instructions
    print("\\n🎉 Configuration Complete!")
    print("=" * 40)
    print("\\n🚀 Ready to use! Try these commands:")
    print("   python3 quick_start.py          # Interactive mode")
    print("   python3 main.py --mode training # Train communication protocols")
    print("   python3 demo.py                 # Full system demonstration")
    print("   python3 test_system.py          # Run comprehensive tests")
    
    print("\\n📚 Next Steps:")
    print("1. Add more documents to dataset/ folder")
    print("2. Configure email settings for escalation")
    print("3. Run training to develop agent protocols")
    print("4. Deploy to production environment")


if __name__ == "__main__":
    main()
