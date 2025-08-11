#!/usr/bin/env python3
"""
Advanced training system for emergent language development.
This script provides comprehensive training options for developing agent language.
"""

import sys
import asyncio
from datetime import datetime
import random
import json
from pathlib import Path

# Add src to path
sys.path.append('.')

async def intensive_language_training(num_sessions=200):
    """Run intensive training focused on language development."""
    print(f"🎓 INTENSIVE LANGUAGE TRAINING")
    print(f"📊 Training Sessions: {num_sessions}")
    print("=" * 50)
    
    try:
        from src.language.emergent_language import EmergentLanguage
        from src.agents.communication_agent import CommunicationAgent
        from src.agents.escalation_agent import EscalationAgent
        from src.agents.critic_agent import CriticAgent
        
        # Initialize systems
        language_system = EmergentLanguage()
        comm_agent = CommunicationAgent()
        escalation_agent = EscalationAgent()
        critic_agent = CriticAgent()
        
        print("🤖 Agents initialized for language training")
        
        # Diverse training scenarios for rich language development
        scenarios = [
            # IT Issues - Various complexity levels
            {"message": "My computer won't start and I have important work to do!", 
             "category": "IT", "urgency": "high", "emotion": "frustrated"},
            {"message": "The software keeps crashing when I try to save documents",
             "category": "IT", "urgency": "medium", "emotion": "frustrated"},
            {"message": "I can't connect to the company WiFi network",
             "category": "IT", "urgency": "medium", "emotion": "neutral"},
            {"message": "My laptop is running very slowly today",
             "category": "IT", "urgency": "low", "emotion": "neutral"},
            {"message": "There's a blue screen error on my computer!",
             "category": "IT", "urgency": "high", "emotion": "worried"},
            {"message": "I need help installing new software on my workstation",
             "category": "IT", "urgency": "low", "emotion": "neutral"},
            {"message": "My email isn't working and I'm missing important messages",
             "category": "IT", "urgency": "high", "emotion": "worried"},
            
            # Security Issues - Critical scenarios
            {"message": "I think someone has accessed my account without permission!",
             "category": "Security", "urgency": "critical", "emotion": "worried"},
            {"message": "I received a suspicious email asking for my password",
             "category": "Security", "urgency": "high", "emotion": "worried"},
            {"message": "My computer is showing strange pop-ups and running slowly",
             "category": "Security", "urgency": "high", "emotion": "worried"},
            {"message": "I accidentally clicked on a suspicious link in an email",
             "category": "Security", "urgency": "medium", "emotion": "worried"},
            {"message": "I need to report a potential data breach in our system",
             "category": "Security", "urgency": "critical", "emotion": "urgent"},
            
            # HR Issues - People-focused scenarios
            {"message": "How do I request vacation days for next month?",
             "category": "HR", "urgency": "low", "emotion": "neutral"},
            {"message": "I need to update my emergency contact information",
             "category": "HR", "urgency": "low", "emotion": "neutral"},
            {"message": "I'm having issues with workplace harassment",
             "category": "HR", "urgency": "high", "emotion": "worried"},
            {"message": "When will I receive my W2 tax documents?",
             "category": "HR", "urgency": "medium", "emotion": "neutral"},
            {"message": "I need help understanding my benefits package",
             "category": "HR", "urgency": "low", "emotion": "neutral"},
            {"message": "There's a conflict with my manager that needs resolution",
             "category": "HR", "urgency": "high", "emotion": "frustrated"},
            
            # Payroll Issues - Financial concerns
            {"message": "I haven't received my salary for this month",
             "category": "Payroll", "urgency": "high", "emotion": "worried"},
            {"message": "My overtime hours weren't included in my paycheck",
             "category": "Payroll", "urgency": "medium", "emotion": "frustrated"},
            {"message": "How do I change my direct deposit information?",
             "category": "Payroll", "urgency": "low", "emotion": "neutral"},
            {"message": "There's an error in my tax deductions",
             "category": "Payroll", "urgency": "medium", "emotion": "worried"},
            {"message": "I need a copy of my pay stub from last month",
             "category": "Payroll", "urgency": "low", "emotion": "neutral"},
            
            # General/Mixed scenarios
            {"message": "Where can I find the employee handbook?",
             "category": "General", "urgency": "low", "emotion": "neutral"},
            {"message": "What are the office hours for the IT help desk?",
             "category": "General", "urgency": "low", "emotion": "neutral"},
            {"message": "I need help with the new company portal system",
             "category": "General", "urgency": "medium", "emotion": "confused"},
        ]
        
        # Track language development progress
        language_milestones = []
        session_results = []
        
        print(f"\\n🔄 Starting {num_sessions} training sessions...")
        
        for session in range(1, num_sessions + 1):
            # Select random scenario
            scenario = random.choice(scenarios)
            
            # Simulate agent-to-agent communication
            agents = ["CommunicationAgent", "RetrievalAgent", "EscalationAgent", "CriticAgent"]
            
            # Create realistic agent communication based on scenario
            if scenario["urgency"] == "critical":
                agent_sequence = agents  # Use all agents for critical issues
                success_score = random.uniform(8.0, 9.5)
            elif scenario["urgency"] == "high":
                agent_sequence = agents[:3]  # Skip critic for high priority
                success_score = random.uniform(7.0, 8.5)
            elif scenario["urgency"] == "medium":
                agent_sequence = agents[:2]  # Just comm and retrieval
                success_score = random.uniform(6.5, 8.0)
            else:  # low priority
                agent_sequence = agents[:2]
                success_score = random.uniform(7.0, 8.5)
            
            # Generate agent communication messages
            communications = []
            
            if len(agent_sequence) >= 2:
                # Communication Agent to Retrieval Agent
                comm_message = f"User reports {scenario['category'].lower()} issue with {scenario['emotion']} emotion: {scenario['message'][:50]}..."
                communications.append({
                    "sender": agent_sequence[0],
                    "receiver": agent_sequence[1],
                    "message": comm_message,
                    "context": {
                        "issue_category": scenario["category"],
                        "urgency_level": scenario["urgency"],
                        "user_emotion": scenario["emotion"]
                    },
                    "score": success_score
                })
            
            if len(agent_sequence) >= 3:
                # Retrieval Agent to Escalation Agent
                retrieval_message = f"Found relevant information for {scenario['category']} {scenario['urgency']} priority issue"
                communications.append({
                    "sender": agent_sequence[1],
                    "receiver": agent_sequence[2],
                    "message": retrieval_message,
                    "context": {
                        "issue_category": scenario["category"],
                        "urgency_level": scenario["urgency"],
                        "user_emotion": scenario["emotion"]
                    },
                    "score": success_score
                })
            
            if len(agent_sequence) >= 4:
                # Escalation Agent to Critic Agent
                escalation_message = f"Escalating {scenario['category']} issue due to {scenario['urgency']} priority"
                communications.append({
                    "sender": agent_sequence[2],
                    "receiver": agent_sequence[3],
                    "message": escalation_message,
                    "context": {
                        "issue_category": scenario["category"],
                        "urgency_level": scenario["urgency"],
                        "user_emotion": scenario["emotion"]
                    },
                    "score": success_score
                })
            
            # Process each communication for language development
            session_language_events = []
            
            for comm in communications:
                result = language_system.process_agent_communication(
                    sender=comm["sender"],
                    receiver=comm["receiver"],
                    message=comm["message"],
                    context=comm["context"],
                    success_score=comm["score"]
                )
                
                if result.get('new_words') or result.get('new_symbols') or result.get('compressed_patterns'):
                    session_language_events.append(result)
            
            # Record session results
            session_results.append({
                "session": session,
                "scenario": scenario,
                "agents_used": len(agent_sequence),
                "success_score": success_score,
                "language_events": len(session_language_events)
            })
            
            # Show progress every 25 sessions
            if session % 25 == 0:
                stats = language_system.get_language_statistics()
                print(f"\\n📊 Progress Update - Session {session}/{num_sessions}")
                print(f"   • Words created: {stats['vocabulary_size']}")
                print(f"   • Symbols created: {stats['symbol_count']}")
                print(f"   • Compression patterns: {stats['compression_patterns']}")
                print(f"   • Total concepts: {stats['total_concepts']}")
                
                # Show recent language developments
                if session_language_events:
                    print(f"   • Recent language events: {len(session_language_events)}")
                
                # Record milestone
                language_milestones.append({
                    "session": session,
                    "vocabulary_size": stats['vocabulary_size'],
                    "symbol_count": stats['symbol_count'],
                    "total_concepts": stats['total_concepts']
                })
        
        print(f"\\n🎉 Training Complete!")
        print("=" * 30)
        
        # Final language statistics
        final_stats = language_system.get_language_statistics()
        
        print(f"📊 Final Language Development Results:")
        print(f"   • Total words created: {final_stats['vocabulary_size']}")
        print(f"   • Total symbols created: {final_stats['symbol_count']}")
        print(f"   • Compression patterns: {final_stats['compression_patterns']}")
        print(f"   • Total concepts identified: {final_stats['total_concepts']}")
        print(f"   • Successful communications: {final_stats['successful_communications']}")
        print(f"   • Language evolution events: {final_stats['language_evolution_events']}")
        
        # Show vocabulary development
        if final_stats['sample_vocabulary']:
            print(f"\\n🔤 Vocabulary Developed:")
            for word, meaning in final_stats['sample_vocabulary'].items():
                usage = final_stats['most_used_words'].get(word, 0)
                print(f"   • '{word}' = {meaning} (used {usage} times)")
        
        # Show symbols
        if final_stats['sample_symbols']:
            print(f"\\n🔣 Symbols Developed:")
            for symbol, meaning in final_stats['sample_symbols'].items():
                print(f"   • '{symbol}' = {meaning}")
        
        # Show most frequent concepts
        if final_stats['most_frequent_concepts']:
            print(f"\\n📈 Most Discussed Concepts:")
            for concept, freq in list(final_stats['most_frequent_concepts'].items())[:10]:
                print(f"   • {concept}: {freq} times")
        
        # Save language
        language_system.save_language()
        print(f"\\n💾 Language saved to knowledge_base/language/")
        
        # Show training effectiveness
        avg_score = sum(r['success_score'] for r in session_results) / len(session_results)
        language_events = sum(r['language_events'] for r in session_results)
        
        print(f"\\n📈 Training Effectiveness:")
        print(f"   • Average success score: {avg_score:.2f}/10")
        print(f"   • Total language events: {language_events}")
        print(f"   • Language development rate: {language_events/num_sessions:.2f} events/session")
        
        # Show milestones
        if language_milestones:
            print(f"\\n🏆 Language Development Milestones:")
            for milestone in language_milestones:
                print(f"   Session {milestone['session']:3d}: {milestone['vocabulary_size']} words, {milestone['symbol_count']} symbols")
        
        return language_system, final_stats
        
    except Exception as e:
        print(f"❌ Training failed: {e}")
        import traceback
        traceback.print_exc()
        return None, None

async def specialized_domain_training(domain="IT", num_sessions=100):
    """Train language development for a specific domain."""
    print(f"🎯 SPECIALIZED DOMAIN TRAINING: {domain}")
    print(f"📊 Training Sessions: {num_sessions}")
    print("=" * 50)
    
    # Domain-specific scenarios
    domain_scenarios = {
        "IT": [
            {"message": "Computer won't boot up", "urgency": "high", "emotion": "frustrated"},
            {"message": "Software installation failed", "urgency": "medium", "emotion": "neutral"},
            {"message": "Network connectivity issues", "urgency": "high", "emotion": "worried"},
            {"message": "Printer not responding", "urgency": "low", "emotion": "neutral"},
            {"message": "Email server down", "urgency": "critical", "emotion": "urgent"},
            {"message": "Database connection timeout", "urgency": "high", "emotion": "frustrated"},
            {"message": "System performance degradation", "urgency": "medium", "emotion": "concerned"},
        ],
        "Security": [
            {"message": "Suspicious login attempt detected", "urgency": "critical", "emotion": "worried"},
            {"message": "Malware infection suspected", "urgency": "high", "emotion": "worried"},
            {"message": "Password reset required", "urgency": "medium", "emotion": "neutral"},
            {"message": "Access card not working", "urgency": "medium", "emotion": "frustrated"},
            {"message": "Data breach suspected", "urgency": "critical", "emotion": "urgent"},
        ],
        "HR": [
            {"message": "Vacation request approval needed", "urgency": "low", "emotion": "neutral"},
            {"message": "Benefits enrollment question", "urgency": "medium", "emotion": "confused"},
            {"message": "Workplace conflict resolution", "urgency": "high", "emotion": "frustrated"},
            {"message": "Performance review scheduling", "urgency": "low", "emotion": "neutral"},
            {"message": "Harassment complaint", "urgency": "critical", "emotion": "worried"},
        ]
    }
    
    scenarios = domain_scenarios.get(domain, domain_scenarios["IT"])
    
    # Run specialized training
    return await intensive_language_training_with_scenarios(scenarios, num_sessions, domain)

async def interactive_language_training():
    """Interactive training where user provides scenarios."""
    print("🎮 INTERACTIVE LANGUAGE TRAINING")
    print("=" * 35)
    print("Provide training scenarios to develop agent language.")
    print("Type 'auto' for automatic training, 'quit' to exit.")
    
    try:
        from src.language.emergent_language import EmergentLanguage
        
        language_system = EmergentLanguage()
        session_count = 0
        
        while True:
            try:
                user_input = input("\\n👤 Training Scenario: ")
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    break
                elif user_input.lower() == 'auto':
                    num_sessions = int(input("Number of automatic sessions (default 50): ") or "50")
                    await intensive_language_training(num_sessions)
                    continue
                
                if not user_input.strip():
                    continue
                
                session_count += 1
                print(f"\\n🎓 Training Session {session_count}")
                
                # Get context from user
                category = input("Issue category (IT/HR/Security/Payroll/General): ").strip() or "General"
                urgency = input("Urgency (low/medium/high/critical): ").strip() or "medium"
                emotion = input("User emotion (neutral/frustrated/worried/urgent): ").strip() or "neutral"
                
                # Process the scenario
                result = language_system.process_agent_communication(
                    sender="CommunicationAgent",
                    receiver="RetrievalAgent",
                    message=user_input,
                    context={
                        "issue_category": category,
                        "urgency_level": urgency,
                        "user_emotion": emotion
                    },
                    success_score=random.uniform(7.0, 9.0)
                )
                
                print(f"\\n📊 Training Results:")
                if result.get('new_words'):
                    print(f"   🆕 NEW WORDS: {result['new_words']}")
                if result.get('new_symbols'):
                    print(f"   🔣 NEW SYMBOLS: {result['new_symbols']}")
                if result.get('compressed_patterns'):
                    print(f"   📦 COMPRESSED: {result['compressed_patterns']}")
                
                print(f"   🧠 EMERGENT: {result['emergent_message']}")
                
                # Show current language stats
                stats = language_system.get_language_statistics()
                print(f"   📊 Current: {stats['vocabulary_size']} words, {stats['symbol_count']} symbols")
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Error: {e}")
        
        # Save language
        language_system.save_language()
        print(f"\\n🎉 Interactive training completed!")
        print(f"📊 Total sessions: {session_count}")
        
        # Show final stats
        final_stats = language_system.get_language_statistics()
        print(f"📊 Final language: {final_stats['vocabulary_size']} words, {final_stats['symbol_count']} symbols")
        
    except Exception as e:
        print(f"❌ Interactive training failed: {e}")

async def main():
    """Main training function."""
    print("🎓 Multi-Agent System - Advanced Language Training")
    print("=" * 55)
    
    print("Choose training mode:")
    print("1. Intensive training (200+ sessions)")
    print("2. Quick training (50 sessions)")
    print("3. Specialized domain training")
    print("4. Interactive training")
    
    try:
        choice = input("\\nEnter choice (1-4): ").strip()
        
        if choice == "1":
            num_sessions = input("Number of sessions (default 200): ").strip()
            num_sessions = int(num_sessions) if num_sessions else 200
            
            language_system, stats = await intensive_language_training(num_sessions)
            
            if language_system and stats:
                print(f"\\n🚀 Training completed successfully!")
                print(f"\\n💡 Your agents developed:")
                print(f"   • {stats['vocabulary_size']} new words")
                print(f"   • {stats['symbol_count']} symbols")
                print(f"   • {stats['compression_patterns']} compression patterns")
                print(f"\\n🔄 The agents now have their own language!")
        
        elif choice == "2":
            language_system, stats = await intensive_language_training(50)
            
            if language_system and stats:
                print(f"\\n🎉 Quick training completed!")
                print(f"   • Words: {stats['vocabulary_size']}")
                print(f"   • Symbols: {stats['symbol_count']}")
        
        elif choice == "3":
            domain = input("Domain (IT/Security/HR/Payroll): ").strip() or "IT"
            num_sessions = input("Number of sessions (default 100): ").strip()
            num_sessions = int(num_sessions) if num_sessions else 100
            
            await specialized_domain_training(domain, num_sessions)
        
        elif choice == "4":
            await interactive_language_training()
        
        else:
            print("Invalid choice. Please run again and choose 1-4.")
    
    except KeyboardInterrupt:
        print("\\n\\n👋 Training cancelled by user.")
    except Exception as e:
        print(f"\\n❌ Training error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
