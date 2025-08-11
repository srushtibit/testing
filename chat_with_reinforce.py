#!/usr/bin/env python3
"""
Interactive Chat with REINFORCE-powered Emergent Language System.
Chat with the system and watch REINFORCE learn optimal language strategies in real-time!
"""

import sys
import asyncio
import json
from datetime import datetime
from typing import Dict, Any

# Add src to path
sys.path.append('.')

class REINFORCEChatInterface:
    """Interactive chat interface with REINFORCE learning"""
    
    def __init__(self):
        self.reinforce_system = None
        self.orchestrator = None
        self.conversation_history = []
        self.episode_count = 0
        self.total_interactions = 0
        
    async def initialize_systems(self):
        """Initialize the REINFORCE and orchestrator systems"""
        try:
            from src.language.reinforce_language import REINFORCEEmergentLanguage
            from src.orchestrator import EnterpriseSupportOrchestrator
            
            print("🎯 Initializing REINFORCE-powered chat system...")
            
            # Initialize REINFORCE system
            self.reinforce_system = REINFORCEEmergentLanguage(learning_rate=0.02, gamma=0.95)
            print("✅ REINFORCE agent ready")
            
            # Initialize orchestrator
            self.orchestrator = EnterpriseSupportOrchestrator()
            print("✅ Multi-agent orchestrator ready")
            
            return True
            
        except Exception as e:
            print(f"❌ Failed to initialize systems: {e}")
            return False
    
    async def process_user_message(self, user_message: str) -> Dict[str, Any]:
        """Process user message through both orchestrator and REINFORCE"""
        
        # Get response from orchestrator
        orchestrator_result = await self.orchestrator.process_user_request(user_message)
        
        # Extract context for REINFORCE
        context = {
            'urgency_level': self._determine_urgency(user_message),
            'user_emotion': self._analyze_emotion(user_message),
            'issue_category': self._categorize_issue(user_message),
            'success_score': orchestrator_result.get('interaction_score', 5.0)
        }
        
        # Process with REINFORCE
        reinforce_result = self.reinforce_system.process_communication_reinforce(
            sender="User",
            receiver="System",
            message=user_message,
            context=context,
            success_score=context['success_score']
        )
        
        return {
            'orchestrator_response': orchestrator_result.get('response', 'No response available'),
            'success_score': context['success_score'],
            'escalated': orchestrator_result.get('escalated', False),
            'reinforce_result': reinforce_result,
            'context': context
        }
    
    def _determine_urgency(self, message: str) -> str:
        """Determine urgency level from message"""
        message_lower = message.lower()
        
        if any(word in message_lower for word in ['critical', 'urgent', 'emergency', 'immediately', 'asap']):
            return 'critical'
        elif any(word in message_lower for word in ['important', 'soon', 'quickly', 'priority']):
            return 'high'
        elif any(word in message_lower for word in ['when possible', 'sometime', 'eventually']):
            return 'low'
        else:
            return 'medium'
    
    def _analyze_emotion(self, message: str) -> str:
        """Analyze emotion from message"""
        message_lower = message.lower()
        
        if any(word in message_lower for word in ['angry', 'furious', 'outraged']):
            return 'angry'
        elif any(word in message_lower for word in ['frustrated', 'annoyed', 'irritated']):
            return 'frustrated'
        elif any(word in message_lower for word in ['worried', 'concerned', 'anxious']):
            return 'worried'
        elif any(word in message_lower for word in ['confused', 'lost', 'unclear']):
            return 'confused'
        elif any(word in message_lower for word in ['calm', 'fine', 'okay']):
            return 'calm'
        else:
            return 'neutral'
    
    def _categorize_issue(self, message: str) -> str:
        """Categorize the issue type"""
        message_lower = message.lower()
        
        if any(word in message_lower for word in ['security', 'breach', 'hack', 'virus', 'malware']):
            return 'Security'
        elif any(word in message_lower for word in ['computer', 'software', 'login', 'password', 'network']):
            return 'IT'
        elif any(word in message_lower for word in ['payroll', 'salary', 'pay', 'benefits']):
            return 'Payroll'
        elif any(word in message_lower for word in ['hr', 'human resources', 'policy', 'vacation']):
            return 'HR'
        else:
            return 'General'
    
    def display_reinforce_learning(self, reinforce_result: Dict[str, Any]):
        """Display what REINFORCE learned from this interaction"""
        print(f"\n🧠 REINFORCE LEARNING:")
        print(f"   🎯 Emergent Message: {reinforce_result['emergent_message']}")
        print(f"   🏆 Total Reward: {reinforce_result['total_reward']:.3f}")
        
        if reinforce_result['actions']:
            print(f"   🔧 Actions Taken:")
            for action in reinforce_result['actions']:
                if action['result']:
                    print(f"      • {action['action']}: '{action['result']}' (reward: {action['reward']:.3f})")
                else:
                    print(f"      • {action['action']}: no result (reward: {action['reward']:.3f})")
    
    def display_system_stats(self):
        """Display current system statistics"""
        if not self.reinforce_system:
            return
            
        stats = self.reinforce_system.get_reinforce_statistics()
        
        print(f"\n📊 SYSTEM STATISTICS:")
        print(f"   📚 Vocabulary: {stats['vocabulary_size']} words")
        print(f"   🔣 Symbols: {stats['symbol_count']}")
        print(f"   📈 Episodes: {stats['episodes_completed']}")
        print(f"   🎯 Avg Return: {stats['average_return']:.3f}")
        print(f"   📉 Policy Loss: {stats['policy_loss']:.4f}")
        
        if stats['sample_vocabulary']:
            print(f"   🔤 Recent Vocabulary:")
            for word, meaning in list(stats['sample_vocabulary'].items())[:3]:
                print(f"      • '{word}' → {meaning}")
    
    async def chat_loop(self):
        """Main chat loop"""
        print("🎯 REINFORCE-POWERED CHAT SYSTEM")
        print("=" * 40)
        print("Chat with the system and watch REINFORCE learn!")
        print("Commands: 'stats' (show statistics), 'update' (trigger learning), 'quit' (exit)")
        print("=" * 40)
        
        while True:
            try:
                # Get user input
                user_input = input(f"\n👤 You: ").strip()
                
                if not user_input:
                    continue
                
                # Handle commands
                if user_input.lower() in ['quit', 'exit', 'q']:
                    break
                elif user_input.lower() == 'stats':
                    self.display_system_stats()
                    continue
                elif user_input.lower() == 'update':
                    self.reinforce_system.finish_episode_and_update()
                    print("🎯 REINFORCE policy updated!")
                    continue
                
                # Process message
                print("⏳ Processing...")
                result = await self.process_user_message(user_input)
                
                # Display response
                print(f"\n🤖 System: {result['orchestrator_response']}")
                print(f"📊 Success Score: {result['success_score']:.1f}/10")
                
                if result['escalated']:
                    print("🚨 Issue escalated to human agent")
                
                # Display REINFORCE learning
                self.display_reinforce_learning(result['reinforce_result'])
                
                # Store conversation
                self.conversation_history.append({
                    'user_message': user_input,
                    'system_response': result['orchestrator_response'],
                    'context': result['context'],
                    'reinforce_result': result['reinforce_result'],
                    'timestamp': datetime.now().isoformat()
                })
                
                self.total_interactions += 1
                
                # Trigger REINFORCE update every 5 interactions
                if self.total_interactions % 5 == 0:
                    self.reinforce_system.finish_episode_and_update()
                    self.episode_count += 1
                    print(f"\n🎯 REINFORCE Episode {self.episode_count} completed!")
                    
                    # Show learning progress
                    stats = self.reinforce_system.get_reinforce_statistics()
                    print(f"   📈 Learning Progress: Avg Return = {stats['average_return']:.3f}")
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Error: {e}")
        
        # Final statistics
        print(f"\n🎉 Chat session completed!")
        print(f"📊 Total interactions: {self.total_interactions}")
        print(f"🎯 REINFORCE episodes: {self.episode_count}")
        
        if self.reinforce_system:
            self.reinforce_system.save_reinforce_language()
            print("💾 REINFORCE learning saved!")
            
            final_stats = self.reinforce_system.get_reinforce_statistics()
            print(f"\n📈 Final Learning Results:")
            print(f"   • Vocabulary: {final_stats['vocabulary_size']} words")
            print(f"   • Symbols: {final_stats['symbol_count']}")
            print(f"   • Average Return: {final_stats['average_return']:.3f}")

async def main():
    """Main function"""
    chat_interface = REINFORCEChatInterface()
    
    # Initialize systems
    if not await chat_interface.initialize_systems():
        print("❌ Failed to initialize. Please check your setup.")
        return
    
    print(f"\n💡 How this works:")
    print("   1. You chat with the multi-agent system")
    print("   2. REINFORCE learns from each interaction")
    print("   3. Watch vocabulary and strategies develop")
    print("   4. System gets smarter with each conversation!")
    
    # Start chat loop
    await chat_interface.chat_loop()

if __name__ == "__main__":
    asyncio.run(main())
