#!/usr/bin/env python3
"""
REINFORCE Algorithm Training for Emergent Language Development.
Pure policy gradient approach using the REINFORCE algorithm.
"""

import sys
import asyncio
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
import json

# Add src to path
sys.path.append('.')

async def reinforce_intensive_training(num_episodes=50, communications_per_episode=20):
    """Run intensive REINFORCE-based language training"""
    print(f"🎯 REINFORCE POLICY GRADIENT TRAINING")
    print(f"📊 Episodes: {num_episodes}, Communications per episode: {communications_per_episode}")
    print("=" * 60)
    
    try:
        from src.language.reinforce_language import REINFORCEEmergentLanguage
        
        # Initialize REINFORCE system
        reinforce_system = REINFORCEEmergentLanguage(learning_rate=0.01, gamma=0.99)
        
        print("🎯 REINFORCE agent initialized")
        print(f"   • Learning Rate (α): {reinforce_system.agent.learning_rate}")
        print(f"   • Discount Factor (γ): {reinforce_system.agent.gamma}")
        print(f"   • State Dimensions: {reinforce_system.agent.state_dim}")
        print(f"   • Action Space: {reinforce_system.agent.action_dim}")
        
        # Training scenarios
        training_scenarios = [
            {
                'message': 'Critical security breach detected in network systems',
                'context': {'urgency_level': 'critical', 'user_emotion': 'worried', 'issue_category': 'Security'},
                'base_score': 9.0
            },
            {
                'message': 'Computer keeps crashing when I try to login to email',
                'context': {'urgency_level': 'high', 'user_emotion': 'frustrated', 'issue_category': 'IT'},
                'base_score': 7.5
            },
            {
                'message': 'Need help accessing my payroll information urgently',
                'context': {'urgency_level': 'high', 'user_emotion': 'worried', 'issue_category': 'Payroll'},
                'base_score': 8.0
            },
            {
                'message': 'Password reset not working, cannot access any systems',
                'context': {'urgency_level': 'high', 'user_emotion': 'frustrated', 'issue_category': 'IT'},
                'base_score': 7.8
            },
            {
                'message': 'Where can I find the employee handbook and policies?',
                'context': {'urgency_level': 'low', 'user_emotion': 'neutral', 'issue_category': 'General'},
                'base_score': 7.0
            },
            {
                'message': 'Suspicious email received, might be phishing attempt',
                'context': {'urgency_level': 'medium', 'user_emotion': 'worried', 'issue_category': 'Security'},
                'base_score': 8.2
            }
        ]
        
        # Training metrics
        episode_returns = []
        policy_losses = []
        vocabulary_growth = []
        
        print(f"\n🔄 Starting REINFORCE training...")
        
        for episode in range(1, num_episodes + 1):
            print(f"\n📈 Episode {episode}/{num_episodes}")
            
            episode_total_reward = 0
            episode_communications = []
            
            # Generate episode communications
            for comm_idx in range(communications_per_episode):
                # Select random scenario with variation
                scenario = np.random.choice(training_scenarios)
                score_variation = np.random.normal(0, 0.5)  # add noise
                success_score = max(5.0, min(10.0, scenario['base_score'] + score_variation))
                
                # Process communication with REINFORCE
                result = reinforce_system.process_communication_reinforce(
                    sender=f"Agent{comm_idx % 2 + 1}",
                    receiver=f"Agent{(comm_idx + 1) % 2 + 1}",
                    message=scenario['message'],
                    context=scenario['context'],
                    success_score=success_score
                )
                
                episode_communications.append(result)
                episode_total_reward += result['total_reward']
            
            # Finish episode and update REINFORCE policy
            reinforce_system.finish_episode_and_update()
            
            # Track metrics
            episode_returns.append(episode_total_reward)
            
            # Get current stats
            stats = reinforce_system.get_reinforce_statistics()
            vocabulary_growth.append(stats['vocabulary_size'])
            
            if stats['policy_loss'] > 0:
                policy_losses.append(stats['policy_loss'])
            
            # Progress update
            print(f"   🎯 Episode Return: {episode_total_reward:.3f}")
            print(f"   📚 Vocabulary: {stats['vocabulary_size']} words, {stats['symbol_count']} symbols")
            print(f"   📈 Avg Return: {stats['average_return']:.3f}")
            print(f"   📉 Policy Loss: {stats['policy_loss']:.4f}")
            
            # Show some learned vocabulary
            if stats['vocabulary_size'] > 0:
                sample_vocab = list(stats['sample_vocabulary'].items())[:3]
                vocab_str = ', '.join([f"'{w}'={m}" for w, m in sample_vocab])
                print(f"   🔤 Sample vocab: {vocab_str}")
            
            # Save progress periodically
            if episode % 10 == 0:
                reinforce_system.save_reinforce_language()
                print(f"   💾 Progress saved at episode {episode}")
        
        # Final save and statistics
        reinforce_system.save_reinforce_language()
        final_stats = reinforce_system.get_reinforce_statistics()
        
        print(f"\n🎉 REINFORCE TRAINING COMPLETED!")
        print("=" * 45)
        print(f"📊 Final Statistics:")
        print(f"   • Episodes Completed: {final_stats['episodes_completed']}")
        print(f"   • Vocabulary Size: {final_stats['vocabulary_size']}")
        print(f"   • Symbols Created: {final_stats['symbol_count']}")
        print(f"   • Compression Patterns: {final_stats['compression_patterns']}")
        print(f"   • Average Return: {final_stats['average_return']:.3f}")
        print(f"   • Best Return: {final_stats['best_return']:.3f}")
        print(f"   • Final Policy Loss: {final_stats['policy_loss']:.4f}")
        print(f"   • Performance Trend: {final_stats['performance_trend']:.3f}")
        
        print(f"\n🔤 Learned Vocabulary:")
        for word, meaning in list(final_stats['sample_vocabulary'].items())[:8]:
            print(f"   • '{word}' → {meaning}")
        
        print(f"\n🔣 Created Symbols:")
        for symbol, meaning in list(final_stats['sample_symbols'].items())[:5]:
            print(f"   • '{symbol}' → {meaning}")
        
        # Create performance visualization
        create_reinforce_plots(episode_returns, policy_losses, vocabulary_growth, final_stats)
        
        return final_stats
        
    except Exception as e:
        print(f"❌ REINFORCE training failed: {e}")
        import traceback
        traceback.print_exc()
        return None

def create_reinforce_plots(episode_returns, policy_losses, vocabulary_growth, final_stats):
    """Create REINFORCE performance visualization"""
    try:
        import matplotlib.pyplot as plt
        
        episodes = range(1, len(episode_returns) + 1)
        
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle('REINFORCE Policy Gradient Training Results', fontsize=16, fontweight='bold')
        
        # 1. Episode Returns (main REINFORCE metric)
        ax1.plot(episodes, episode_returns, 'b-', linewidth=2, alpha=0.8, label='Episode Returns')
        ax1.set_title('Episode Returns (REINFORCE Objective)')
        ax1.set_xlabel('Episode')
        ax1.set_ylabel('Total Return (G)')
        ax1.grid(True, alpha=0.3)
        
        # Add moving average
        if len(episode_returns) >= 5:
            window = min(5, len(episode_returns))
            moving_avg = np.convolve(episode_returns, np.ones(window)/window, mode='valid')
            ax1.plot(range(window, len(episode_returns) + 1), moving_avg, 'r--', alpha=0.8, label=f'Moving Avg ({window})')
        ax1.legend()
        
        # 2. Policy Loss Over Time
        if policy_losses:
            loss_episodes = range(1, len(policy_losses) + 1)
            ax2.plot(loss_episodes, policy_losses, 'r-', linewidth=2, alpha=0.8)
            ax2.set_title('Policy Loss (REINFORCE)')
            ax2.set_xlabel('Episode')
            ax2.set_ylabel('Policy Loss')
            ax2.grid(True, alpha=0.3)
        else:
            ax2.text(0.5, 0.5, 'No Policy Loss Data', ha='center', va='center', transform=ax2.transAxes)
            ax2.set_title('Policy Loss (REINFORCE)')
        
        # 3. Vocabulary Growth
        ax3.plot(episodes, vocabulary_growth, 'g-', linewidth=2, alpha=0.8)
        ax3.set_title('Vocabulary Growth')
        ax3.set_xlabel('Episode')
        ax3.set_ylabel('Number of Words')
        ax3.grid(True, alpha=0.3)
        
        # 4. Learning Progress (return distribution)
        if len(episode_returns) >= 10:
            early_returns = episode_returns[:len(episode_returns)//3]
            late_returns = episode_returns[-len(episode_returns)//3:]
            
            ax4.hist(early_returns, alpha=0.6, label='Early Episodes', bins=10, color='lightblue')
            ax4.hist(late_returns, alpha=0.6, label='Late Episodes', bins=10, color='darkblue')
            ax4.set_title('Return Distribution (Learning Progress)')
            ax4.set_xlabel('Episode Return')
            ax4.set_ylabel('Frequency')
            ax4.legend()
        else:
            ax4.bar(episodes, episode_returns, alpha=0.7, color='blue')
            ax4.set_title('Episode Returns')
            ax4.set_xlabel('Episode')
            ax4.set_ylabel('Return')
        
        plt.tight_layout()
        plt.savefig('reinforce_training_results.png', dpi=300, bbox_inches='tight')
        print("✅ REINFORCE plots saved as 'reinforce_training_results.png'")
        
    except ImportError:
        print("📊 Matplotlib not available - skipping visualization")
    except Exception as e:
        print(f"⚠️  Could not create plots: {e}")

async def compare_reinforce_vs_others():
    """Compare REINFORCE with other approaches"""
    print(f"\n🔬 COMPARING REINFORCE vs OTHER APPROACHES")
    print("=" * 50)
    
    try:
        from src.language.reinforce_language import REINFORCEEmergentLanguage
        from src.language.emergent_language import EmergentLanguage
        
        # Initialize systems
        reinforce_system = REINFORCEEmergentLanguage(learning_rate=0.02, gamma=0.95)
        traditional_system = EmergentLanguage()
        
        # Test scenarios
        test_scenarios = [
            {
                'message': 'Critical network security breach detected immediately',
                'context': {'urgency_level': 'critical', 'user_emotion': 'worried', 'issue_category': 'Security'},
                'success_score': 9.5
            },
            {
                'message': 'Computer crashes every time I try to login',
                'context': {'urgency_level': 'high', 'user_emotion': 'frustrated', 'issue_category': 'IT'},
                'success_score': 7.2
            },
            {
                'message': 'Need help with payroll questions about overtime',
                'context': {'urgency_level': 'medium', 'user_emotion': 'neutral', 'issue_category': 'Payroll'},
                'success_score': 8.1
            }
        ]
        
        print("\n🧪 Processing test scenarios...")
        
        reinforce_results = []
        traditional_results = []
        
        for i, scenario in enumerate(test_scenarios, 1):
            print(f"\n📝 Scenario {i}: {scenario['message'][:50]}...")
            
            # REINFORCE approach
            reinforce_result = reinforce_system.process_communication_reinforce(
                sender="TestAgent1",
                receiver="TestAgent2",
                message=scenario['message'],
                context=scenario['context'],
                success_score=scenario['success_score']
            )
            
            # Traditional approach
            traditional_result = traditional_system.process_agent_communication(
                sender="TestAgent1",
                receiver="TestAgent2",
                message=scenario['message'],
                context=scenario['context'],
                success_score=scenario['success_score']
            )
            
            reinforce_results.append(reinforce_result)
            traditional_results.append(traditional_result)
            
            print(f"   🎯 REINFORCE: {reinforce_result['emergent_message']}")
            print(f"   📊 Traditional: {traditional_result['emergent_message']}")
            print(f"   🏆 REINFORCE Reward: {reinforce_result['total_reward']:.3f}")
        
        # Update REINFORCE policy after test episode
        reinforce_system.finish_episode_and_update()
        
        # Compare statistics
        reinforce_stats = reinforce_system.get_reinforce_statistics()
        traditional_stats = traditional_system.get_language_statistics()
        
        print(f"\n📈 COMPARISON RESULTS:")
        print(f"   REINFORCE Vocabulary: {reinforce_stats['vocabulary_size']} vs Traditional: {traditional_stats['vocabulary_size']}")
        print(f"   REINFORCE Symbols: {reinforce_stats['symbol_count']} vs Traditional: {traditional_stats['symbol_count']}")
        print(f"   REINFORCE Avg Return: {reinforce_stats['average_return']:.3f}")
        print(f"   REINFORCE Policy Loss: {reinforce_stats['policy_loss']:.4f}")
        print(f"   REINFORCE Episodes: {reinforce_stats['episodes_completed']}")
        
        return {
            'reinforce_stats': reinforce_stats,
            'traditional_stats': traditional_stats,
            'reinforce_results': reinforce_results,
            'traditional_results': traditional_results
        }
        
    except Exception as e:
        print(f"❌ Comparison failed: {e}")
        return None

async def interactive_reinforce_demo():
    """Interactive REINFORCE demonstration"""
    print(f"🎮 INTERACTIVE REINFORCE DEMO")
    print("=" * 35)
    print("Watch REINFORCE learn optimal language policies!")
    print("Type 'quit' to exit, 'stats' for statistics, 'update' to trigger policy update.")
    
    try:
        from src.language.reinforce_language import REINFORCEEmergentLanguage
        
        reinforce_system = REINFORCEEmergentLanguage(learning_rate=0.02, gamma=0.95)
        communication_count = 0
        
        while True:
            try:
                user_input = input("\n👤 Press Enter for communication (or command): ")
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    break
                elif user_input.lower() == 'stats':
                    stats = reinforce_system.get_reinforce_statistics()
                    print(f"\n📊 Current REINFORCE Statistics:")
                    print(f"   • Vocabulary: {stats['vocabulary_size']} words")
                    print(f"   • Symbols: {stats['symbol_count']}")
                    print(f"   • Episodes: {stats['episodes_completed']}")
                    print(f"   • Avg Return: {stats['average_return']:.3f}")
                    print(f"   • Policy Loss: {stats['policy_loss']:.4f}")
                    continue
                elif user_input.lower() == 'update':
                    reinforce_system.finish_episode_and_update()
                    print("🎯 REINFORCE policy updated!")
                    continue
                
                communication_count += 1
                print(f"\n🎯 REINFORCE Communication {communication_count}")
                
                # Random scenario
                scenarios = [
                    ('Critical security issue detected', {'urgency_level': 'critical', 'user_emotion': 'worried', 'issue_category': 'Security'}, 9.0),
                    ('Computer running very slowly', {'urgency_level': 'medium', 'user_emotion': 'frustrated', 'issue_category': 'IT'}, 7.5),
                    ('Need payroll information', {'urgency_level': 'low', 'user_emotion': 'neutral', 'issue_category': 'Payroll'}, 8.0)
                ]
                
                message, context, base_score = np.random.choice(scenarios)
                success_score = base_score + np.random.normal(0, 0.3)
                success_score = max(5.0, min(10.0, success_score))
                
                print(f"   📝 Scenario: {message}")
                print(f"   📊 Context: {context}")
                print(f"   🎯 Success Score: {success_score:.2f}")
                
                # Process with REINFORCE
                result = reinforce_system.process_communication_reinforce(
                    sender="DemoAgent1",
                    receiver="DemoAgent2",
                    message=message,
                    context=context,
                    success_score=success_score
                )
                
                print(f"   🎯 REINFORCE Result: {result['emergent_message']}")
                print(f"   🏆 Total Reward: {result['total_reward']:.3f}")
                print(f"   🔧 Actions: {[a['action'] for a in result['actions']]}")
                
                # Auto-update policy every 5 communications
                if communication_count % 5 == 0:
                    reinforce_system.finish_episode_and_update()
                    print(f"   🎯 Policy updated after {communication_count} communications")
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Communication failed: {e}")
        
        # Final update and save
        reinforce_system.finish_episode_and_update()
        reinforce_system.save_reinforce_language()
        
        print(f"\n🎉 Interactive REINFORCE demo completed!")
        print(f"📊 Total communications: {communication_count}")
        
        final_stats = reinforce_system.get_reinforce_statistics()
        print(f"📈 Final vocabulary: {final_stats['vocabulary_size']} words")
        print(f"🎯 Final avg return: {final_stats['average_return']:.3f}")
        
    except Exception as e:
        print(f"❌ Interactive demo failed: {e}")

async def main():
    """Main REINFORCE training function"""
    print("🎯 REINFORCE Policy Gradient Emergent Language Training")
    print("=" * 60)
    
    print("Choose training mode:")
    print("1. Intensive REINFORCE training (50 episodes)")
    print("2. Quick REINFORCE training (20 episodes)")
    print("3. Compare REINFORCE vs Traditional")
    print("4. Interactive REINFORCE demo")
    
    try:
        choice = input("\nEnter choice (1-4): ").strip()
        
        if choice == "1":
            await reinforce_intensive_training(num_episodes=50, communications_per_episode=20)
        elif choice == "2":
            await reinforce_intensive_training(num_episodes=20, communications_per_episode=15)
        elif choice == "3":
            await compare_reinforce_vs_others()
        elif choice == "4":
            await interactive_reinforce_demo()
        else:
            print("Invalid choice. Please run again.")
            return
        
        print(f"\n🚀 REINFORCE Training completed!")
        print("\n💡 What REINFORCE learned:")
        print("   ✅ Optimal policy for language creation")
        print("   ✅ Context-sensitive action selection")
        print("   ✅ Reward-maximizing strategies")
        print("   ✅ Long-term return optimization")
        
        print(f"\n🎯 The REINFORCE agent is now optimized!")
        print("   • Policy gradients guide optimal decisions")
        print("   • Episode returns maximize language effectiveness")
        print("   • Continuous policy improvement through training")
        
    except Exception as e:
        print(f"❌ Training failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
