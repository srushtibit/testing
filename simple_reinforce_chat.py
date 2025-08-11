#!/usr/bin/env python3
"""
Simple Interactive Chat with REINFORCE Learning.
Focus on watching REINFORCE learn language patterns from your conversations.
"""

import sys
import random
from datetime import datetime

# Add src to path
sys.path.append('.')

def simple_reinforce_chat():
    """Simple chat interface focused on REINFORCE learning"""
    
    print("🎯 SIMPLE REINFORCE CHAT")
    print("=" * 30)
    print("Watch REINFORCE learn language patterns from your messages!")
    print("Commands: 'stats', 'update', 'help', 'quit'")
    print("=" * 30)
    
    try:
        from src.language.reinforce_language import REINFORCEEmergentLanguage
        
        # Initialize REINFORCE system
        reinforce_system = REINFORCEEmergentLanguage(learning_rate=0.02, gamma=0.95)
        print("✅ REINFORCE agent ready!")
        
    except Exception as e:
        print(f"❌ Failed to initialize REINFORCE: {e}")
        return
    
    interaction_count = 0
    episode_count = 0
    
    # Sample responses for demonstration
    sample_responses = [
        "I understand your concern. Let me help you with that.",
        "That sounds like a technical issue. I'll look into it.",
        "I can help you resolve this problem step by step.",
        "This appears to be a priority issue. Let me escalate it.",
        "I have some suggestions that might help with your request."
    ]
    
    while True:
        try:
            # Get user input
            user_input = input(f"\n👤 You: ").strip()
            
            if not user_input:
                continue
            
            # Handle commands
            if user_input.lower() in ['quit', 'exit', 'q']:
                break
            elif user_input.lower() == 'help':
                print("\n💡 How to use:")
                print("   • Type any message to chat")
                print("   • 'stats' - Show learning statistics")
                print("   • 'update' - Trigger REINFORCE learning update")
                print("   • 'quit' - Exit chat")
                continue
            elif user_input.lower() == 'stats':
                stats = reinforce_system.get_reinforce_statistics()
                print(f"\n📊 REINFORCE STATISTICS:")
                print(f"   📚 Vocabulary: {stats['vocabulary_size']} words")
                print(f"   🔣 Symbols: {stats['symbol_count']}")
                print(f"   📈 Episodes: {stats['episodes_completed']}")
                print(f"   🎯 Avg Return: {stats['average_return']:.3f}")
                print(f"   📉 Policy Loss: {stats['policy_loss']:.4f}")
                
                if stats['sample_vocabulary']:
                    print(f"   🔤 Learned Words:")
                    for word, meaning in list(stats['sample_vocabulary'].items())[:5]:
                        print(f"      • '{word}' → {meaning}")
                continue
            elif user_input.lower() == 'update':
                reinforce_system.finish_episode_and_update()
                episode_count += 1
                print(f"🎯 REINFORCE Episode {episode_count} completed!")
                continue
            
            # Analyze user message
            urgency = determine_urgency(user_input)
            emotion = analyze_emotion(user_input)
            category = categorize_issue(user_input)
            
            # Generate success score (simulated based on message characteristics)
            success_score = generate_success_score(user_input, urgency, emotion, category)
            
            # Create context
            context = {
                'urgency_level': urgency,
                'user_emotion': emotion,
                'issue_category': category,
                'success_score': success_score
            }
            
            # Process with REINFORCE
            print("⏳ REINFORCE processing...")
            reinforce_result = reinforce_system.process_communication_reinforce(
                sender="User",
                receiver="System",
                message=user_input,
                context=context,
                success_score=success_score
            )
            
            # Generate system response (simulated)
            system_response = random.choice(sample_responses)
            
            # Display results
            print(f"\n🤖 System: {system_response}")
            print(f"📊 Context: {urgency} urgency, {emotion} emotion, {category} category")
            print(f"🎯 Success Score: {success_score:.1f}/10")
            
            # Show REINFORCE learning
            print(f"\n🧠 REINFORCE LEARNING:")
            print(f"   🎯 Emergent Message: {reinforce_result['emergent_message']}")
            print(f"   🏆 Total Reward: {reinforce_result['total_reward']:.3f}")
            
            if reinforce_result['actions']:
                print(f"   🔧 Actions:")
                for action in reinforce_result['actions']:
                    if action['result']:
                        print(f"      • {action['action']}: '{action['result']}' (reward: {action['reward']:.3f})")
                    else:
                        print(f"      • {action['action']}: blocked (reward: {action['reward']:.3f})")
            
            interaction_count += 1
            
            # Auto-update every 3 interactions
            if interaction_count % 3 == 0:
                reinforce_system.finish_episode_and_update()
                episode_count += 1
                print(f"\n🎯 Auto-update: Episode {episode_count} completed!")
                
                stats = reinforce_system.get_reinforce_statistics()
                print(f"   📈 Learning: Avg Return = {stats['average_return']:.3f}")
                
                if stats['vocabulary_size'] > 0:
                    print(f"   🔤 New vocabulary: {stats['vocabulary_size']} words learned")
        
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"❌ Error: {e}")
    
    # Final results
    print(f"\n🎉 Chat completed!")
    print(f"📊 Total interactions: {interaction_count}")
    print(f"🎯 REINFORCE episodes: {episode_count}")
    
    # Save learning
    reinforce_system.save_reinforce_language()
    print("💾 REINFORCE learning saved!")
    
    # Final statistics
    final_stats = reinforce_system.get_reinforce_statistics()
    print(f"\n📈 Final Results:")
    print(f"   • Vocabulary: {final_stats['vocabulary_size']} words")
    print(f"   • Symbols: {final_stats['symbol_count']}")
    print(f"   • Average Return: {final_stats['average_return']:.3f}")
    print(f"   • Episodes: {final_stats['episodes_completed']}")
    
    if final_stats['sample_vocabulary']:
        print(f"\n🔤 Learned Vocabulary:")
        for word, meaning in list(final_stats['sample_vocabulary'].items())[:8]:
            print(f"   • '{word}' → {meaning}")

def determine_urgency(message):
    """Determine urgency from message"""
    message_lower = message.lower()
    
    if any(word in message_lower for word in ['critical', 'urgent', 'emergency', 'immediately', 'help!']):
        return 'critical'
    elif any(word in message_lower for word in ['important', 'soon', 'quickly', 'asap']):
        return 'high'
    elif any(word in message_lower for word in ['when possible', 'sometime', 'later']):
        return 'low'
    else:
        return 'medium'

def analyze_emotion(message):
    """Analyze emotion from message"""
    message_lower = message.lower()
    
    if any(word in message_lower for word in ['angry', 'furious', 'mad']):
        return 'angry'
    elif any(word in message_lower for word in ['frustrated', 'annoyed', 'irritated']):
        return 'frustrated'
    elif any(word in message_lower for word in ['worried', 'concerned', 'anxious']):
        return 'worried'
    elif any(word in message_lower for word in ['confused', 'lost', 'unclear']):
        return 'confused'
    elif any(word in message_lower for word in ['happy', 'great', 'excellent']):
        return 'calm'
    else:
        return 'neutral'

def categorize_issue(message):
    """Categorize the issue"""
    message_lower = message.lower()
    
    if any(word in message_lower for word in ['security', 'breach', 'hack', 'virus']):
        return 'Security'
    elif any(word in message_lower for word in ['computer', 'software', 'login', 'password']):
        return 'IT'
    elif any(word in message_lower for word in ['payroll', 'salary', 'pay']):
        return 'Payroll'
    elif any(word in message_lower for word in ['hr', 'policy', 'vacation']):
        return 'HR'
    else:
        return 'General'

def generate_success_score(message, urgency, emotion, category):
    """Generate realistic success score based on message characteristics"""
    base_score = 7.0
    
    # Adjust based on urgency
    urgency_bonus = {'low': -0.5, 'medium': 0.0, 'high': 0.5, 'critical': 1.0}
    base_score += urgency_bonus.get(urgency, 0.0)
    
    # Adjust based on emotion
    emotion_bonus = {'angry': -1.0, 'frustrated': -0.5, 'worried': 0.0, 'neutral': 0.5, 'calm': 1.0}
    base_score += emotion_bonus.get(emotion, 0.0)
    
    # Adjust based on category
    category_bonus = {'Security': 1.0, 'IT': 0.5, 'Payroll': 0.0, 'HR': 0.0, 'General': -0.5}
    base_score += category_bonus.get(category, 0.0)
    
    # Add some randomness
    base_score += random.uniform(-0.5, 0.5)
    
    # Clamp to valid range
    return max(3.0, min(10.0, base_score))

if __name__ == "__main__":
    simple_reinforce_chat()
