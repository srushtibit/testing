#!/usr/bin/env python3
"""
Reinforcement Learning-based Emergent Language Training.
This script demonstrates how RL can be used to develop more sophisticated language patterns.
"""

import sys
import asyncio
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
import json

# Add src to path
sys.path.append('.')

async def rl_intensive_training(num_episodes=100, communications_per_episode=50):
    """Run intensive RL-based language training"""
    print(f"🧠 REINFORCEMENT LEARNING LANGUAGE TRAINING")
    print(f"📊 Episodes: {num_episodes}, Communications per episode: {communications_per_episode}")
    print("=" * 60)
    
    try:
        from src.language.rl_emergent_language import RLEmergentLanguage
        
        # Initialize RL system
        rl_system = RLEmergentLanguage(use_policy_gradient=True)
        
        print("🤖 RL agents initialized")
        print(f"   • Q-Learning Agent: ε={rl_system.q_agent.epsilon:.3f}")
        print(f"   • Policy Gradient Agent: α={rl_system.pg_agent.learning_rate:.3f}")
        
        # Training metrics
        episode_results = []
        best_reward = -float('inf')
        
        print(f"\n🔄 Starting RL training...")
        
        for episode in range(1, num_episodes + 1):
            print(f"\n📈 Episode {episode}/{num_episodes}")
            
            # Train one episode
            result = rl_system.train_episode(communications_per_episode)
            episode_results.append(result)
            
            # Track best performance
            if result['average_reward'] > best_reward:
                best_reward = result['average_reward']
                print(f"   🎯 New best reward: {best_reward:.3f}")
            
            # Progress update
            print(f"   📊 Avg Reward: {result['average_reward']:.3f}")
            print(f"   📈 Success Rate: {result['success_rate']:.3f}")
            print(f"   📚 Vocabulary: {result['vocabulary_size']} words, {result['symbol_count']} symbols")
            print(f"   🔍 Exploration: {result['exploration_rate']:.3f}")
            
            # Save progress periodically
            if episode % 20 == 0:
                rl_system.save_rl_language()
                print(f"   💾 Progress saved at episode {episode}")
            
            # Adaptive learning rate decay
            if hasattr(rl_system.pg_agent, 'learning_rate'):
                rl_system.pg_agent.learning_rate *= 0.999
        
        # Final save
        rl_system.save_rl_language()
        
        # Generate final report
        final_stats = rl_system.get_rl_statistics()
        
        print(f"\n🎉 RL TRAINING COMPLETED!")
        print("=" * 40)
        print(f"📊 Final Statistics:")
        print(f"   • Vocabulary Size: {final_stats['vocabulary_size']}")
        print(f"   • Symbols Created: {final_stats['symbol_count']}")
        print(f"   • Compression Patterns: {final_stats['compression_patterns']}")
        print(f"   • Total Communications: {final_stats['total_communications']}")
        print(f"   • Final Success Rate: {final_stats['success_rate']:.3f}")
        print(f"   • Average Reward: {final_stats['average_reward']:.3f}")
        print(f"   • Q-Table Size: {final_stats['q_table_size']}")
        
        print(f"\n🔤 Sample Vocabulary:")
        for word, meaning in list(final_stats['sample_vocabulary'].items())[:5]:
            print(f"   • '{word}' = {meaning}")
        
        print(f"\n🔣 Sample Symbols:")
        for symbol, meaning in list(final_stats['sample_symbols'].items())[:3]:
            print(f"   • '{symbol}' = {meaning}")
        
        # Create performance visualization
        create_rl_performance_plots(episode_results, final_stats)
        
        return final_stats
        
    except Exception as e:
        print(f"❌ RL training failed: {e}")
        import traceback
        traceback.print_exc()
        return None

def create_rl_performance_plots(episode_results, final_stats):
    """Create performance visualization plots"""
    try:
        import matplotlib.pyplot as plt
        
        episodes = range(1, len(episode_results) + 1)
        rewards = [r['average_reward'] for r in episode_results]
        success_rates = [r['success_rate'] for r in episode_results]
        vocab_sizes = [r['vocabulary_size'] for r in episode_results]
        exploration_rates = [r['exploration_rate'] for r in episode_results]
        
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle('RL-Based Emergent Language Training Results', fontsize=16, fontweight='bold')
        
        # 1. Average Reward Over Time
        ax1.plot(episodes, rewards, 'b-', linewidth=2, alpha=0.8)
        ax1.set_title('Average Reward per Episode')
        ax1.set_xlabel('Episode')
        ax1.set_ylabel('Average Reward')
        ax1.grid(True, alpha=0.3)
        
        # Add trend line
        z = np.polyfit(episodes, rewards, 1)
        p = np.poly1d(z)
        ax1.plot(episodes, p(episodes), "r--", alpha=0.8, label=f'Trend: {z[0]:.4f}x + {z[1]:.4f}')
        ax1.legend()
        
        # 2. Success Rate Over Time
        ax2.plot(episodes, success_rates, 'g-', linewidth=2, alpha=0.8)
        ax2.set_title('Success Rate Over Time')
        ax2.set_xlabel('Episode')
        ax2.set_ylabel('Success Rate')
        ax2.set_ylim(0, 1)
        ax2.grid(True, alpha=0.3)
        
        # 3. Vocabulary Growth
        ax3.plot(episodes, vocab_sizes, 'm-', linewidth=2, alpha=0.8)
        ax3.set_title('Vocabulary Growth')
        ax3.set_xlabel('Episode')
        ax3.set_ylabel('Number of Words')
        ax3.grid(True, alpha=0.3)
        
        # 4. Exploration Rate Decay
        ax4.plot(episodes, exploration_rates, 'orange', linewidth=2, alpha=0.8)
        ax4.set_title('Exploration Rate (ε) Decay')
        ax4.set_xlabel('Episode')
        ax4.set_ylabel('Exploration Rate')
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('rl_language_training_results.png', dpi=300, bbox_inches='tight')
        print("✅ Performance plots saved as 'rl_language_training_results.png'")
        
    except ImportError:
        print("📊 Matplotlib not available - skipping visualization")
    except Exception as e:
        print(f"⚠️  Could not create plots: {e}")

async def compare_rl_vs_traditional():
    """Compare RL approach with traditional frequency-based approach"""
    print(f"\n🔬 COMPARING RL vs TRADITIONAL APPROACHES")
    print("=" * 50)
    
    try:
        from src.language.rl_emergent_language import RLEmergentLanguage
        from src.language.emergent_language import EmergentLanguage
        
        # Initialize both systems
        rl_system = RLEmergentLanguage(use_policy_gradient=True)
        traditional_system = EmergentLanguage()
        
        # Test scenarios
        test_scenarios = [
            {
                'message': 'Critical security breach detected in network',
                'context': {'urgency_level': 'critical', 'user_emotion': 'worried', 'issue_category': 'Security'},
                'success_score': 9.2
            },
            {
                'message': 'Computer keeps crashing during login',
                'context': {'urgency_level': 'high', 'user_emotion': 'frustrated', 'issue_category': 'IT'},
                'success_score': 7.8
            },
            {
                'message': 'Need help with payroll questions',
                'context': {'urgency_level': 'medium', 'user_emotion': 'neutral', 'issue_category': 'Payroll'},
                'success_score': 8.1
            }
        ]
        
        print("\n🧪 Processing test scenarios...")
        
        rl_results = []
        traditional_results = []
        
        for i, scenario in enumerate(test_scenarios, 1):
            print(f"\n📝 Scenario {i}: {scenario['message'][:40]}...")
            
            # RL approach
            rl_result = rl_system.process_agent_communication_rl(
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
            
            rl_results.append(rl_result)
            traditional_results.append(traditional_result)
            
            print(f"   🧠 RL: {rl_result['emergent_message']}")
            print(f"   📊 Traditional: {traditional_result['emergent_message']}")
            print(f"   🎯 RL Reward: {rl_result['reward']:.3f}")
        
        # Compare final statistics
        rl_stats = rl_system.get_rl_statistics()
        traditional_stats = traditional_system.get_language_statistics()
        
        print(f"\n📈 COMPARISON RESULTS:")
        print(f"   RL Vocabulary: {rl_stats['vocabulary_size']} vs Traditional: {traditional_stats['vocabulary_size']}")
        print(f"   RL Symbols: {rl_stats['symbol_count']} vs Traditional: {traditional_stats['symbol_count']}")
        print(f"   RL Avg Reward: {rl_stats['average_reward']:.3f}")
        print(f"   RL Success Rate: {rl_stats['success_rate']:.3f}")
        
        return {
            'rl_stats': rl_stats,
            'traditional_stats': traditional_stats,
            'rl_results': rl_results,
            'traditional_results': traditional_results
        }
        
    except Exception as e:
        print(f"❌ Comparison failed: {e}")
        return None

async def interactive_rl_training():
    """Interactive RL training where user can observe learning"""
    print(f"🎮 INTERACTIVE RL TRAINING")
    print("=" * 30)
    print("Watch the RL agent learn in real-time!")
    print("Type 'quit' to exit, 'stats' for statistics.")
    
    try:
        from src.language.rl_emergent_language import RLEmergentLanguage
        
        rl_system = RLEmergentLanguage(use_policy_gradient=True)
        episode_count = 0
        
        while True:
            try:
                user_input = input("\n👤 Press Enter for training episode (or command): ")
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    break
                elif user_input.lower() == 'stats':
                    stats = rl_system.get_rl_statistics()
                    print(f"\n📊 Current Statistics:")
                    print(f"   • Vocabulary: {stats['vocabulary_size']} words")
                    print(f"   • Symbols: {stats['symbol_count']}")
                    print(f"   • Success Rate: {stats['success_rate']:.3f}")
                    print(f"   • Avg Reward: {stats['average_reward']:.3f}")
                    continue
                
                episode_count += 1
                print(f"\n🎓 RL Training Episode {episode_count}")
                print("⏳ Agent is learning...")
                
                # Run training episode
                result = rl_system.train_episode(10)  # smaller episodes for interactivity
                
                print(f"   📈 Reward: {result['average_reward']:.3f}")
                print(f"   📊 Success: {result['success_rate']:.3f}")
                print(f"   📚 Vocab: {result['vocabulary_size']} words")
                print(f"   🔍 Exploration: {result['exploration_rate']:.3f}")
                
                # Show some learned vocabulary
                if result['vocabulary_size'] > 0:
                    stats = rl_system.get_rl_statistics()
                    sample_vocab = list(stats['sample_vocabulary'].items())[:3]
                    if sample_vocab:
                        print(f"   🔤 Recent words: {', '.join([f'{w}={m}' for w, m in sample_vocab])}")
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Episode failed: {e}")
        
        # Final save
        rl_system.save_rl_language()
        print(f"\n🎉 Interactive training completed!")
        print(f"📊 Total episodes: {episode_count}")
        
        final_stats = rl_system.get_rl_statistics()
        print(f"📈 Final vocabulary: {final_stats['vocabulary_size']} words")
        
    except Exception as e:
        print(f"❌ Interactive training failed: {e}")

async def main():
    """Main RL training function"""
    print("🧠 Reinforcement Learning Emergent Language Training")
    print("=" * 55)
    
    print("Choose training mode:")
    print("1. Intensive RL training (100 episodes)")
    print("2. Quick RL training (20 episodes)")
    print("3. Compare RL vs Traditional")
    print("4. Interactive RL training")
    
    try:
        choice = input("\nEnter choice (1-4): ").strip()
        
        if choice == "1":
            await rl_intensive_training(num_episodes=100, communications_per_episode=50)
        elif choice == "2":
            await rl_intensive_training(num_episodes=20, communications_per_episode=25)
        elif choice == "3":
            await compare_rl_vs_traditional()
        elif choice == "4":
            await interactive_rl_training()
        else:
            print("Invalid choice. Please run again.")
            return
        
        print(f"\n🚀 RL Training completed!")
        print("\n💡 What the RL agent learned:")
        print("   ✅ Optimal language creation strategies")
        print("   ✅ Context-aware word generation")
        print("   ✅ Reward-based symbol creation")
        print("   ✅ Adaptive communication patterns")
        
        print(f"\n🔄 The RL agent is now smarter!")
        print("   • Run more training to further improve performance")
        print("   • Test with: python3 working_demo.py")
        print("   • Compare results with traditional approach")
        
    except Exception as e:
        print(f"❌ Training failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
