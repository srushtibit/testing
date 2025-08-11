#!/usr/bin/env python3
"""
Comprehensive analysis of the emergent language developed by your agents.
This script provides detailed insights into the language evolution and usage patterns.
"""

import sys
import json
from pathlib import Path
from collections import Counter
from datetime import datetime

# Add src to path
sys.path.append('.')

def analyze_current_language():
    """Analyze the current state of the emergent language."""
    print("🔍 COMPREHENSIVE LANGUAGE ANALYSIS")
    print("=" * 50)
    
    # Load language data
    language_path = Path("knowledge_base/language")
    vocab_file = language_path / "vocabulary.json"
    
    if not vocab_file.exists():
        print("❌ No language data found. Run training first:")
        print("   python3 demonstrate_emergent_language.py")
        return
    
    with open(vocab_file, 'r') as f:
        language_data = json.load(f)
    
    vocabulary = language_data.get('vocabulary', {})
    symbols = language_data.get('symbols', {})
    compression = language_data.get('compression', {})
    usage = language_data.get('usage', {})
    
    print(f"📊 LANGUAGE STATISTICS")
    print(f"   • Vocabulary size: {len(vocabulary)} words")
    print(f"   • Symbols created: {len(symbols)} symbols")
    print(f"   • Compression patterns: {len(compression)} patterns")
    print(f"   • Total language elements: {len(vocabulary) + len(symbols) + len(compression)}")
    
    # Analyze vocabulary
    print(f"\n🔤 VOCABULARY ANALYSIS")
    print("-" * 25)
    
    if vocabulary:
        # Group by concept type
        concept_groups = {}
        for word, meaning in vocabulary.items():
            if ':' in meaning:
                category, concept = meaning.split(':', 1)
                if category not in concept_groups:
                    concept_groups[category] = []
                concept_groups[category].append((word, concept, usage.get(word, 0)))
            else:
                if 'other' not in concept_groups:
                    concept_groups['other'] = []
                concept_groups['other'].append((word, meaning, usage.get(word, 0)))
        
        for category, words in concept_groups.items():
            print(f"\n   📂 {category.upper()} CONCEPTS:")
            words.sort(key=lambda x: x[2], reverse=True)  # Sort by usage
            for word, concept, use_count in words:
                print(f"      • '{word}' = {concept} (used {use_count} times)")
    
    # Analyze symbols
    if symbols:
        print(f"\n🔣 SYMBOL ANALYSIS")
        print("-" * 20)
        for symbol, meaning in symbols.items():
            print(f"   • '{symbol}' = {meaning}")
    
    # Analyze usage patterns
    if usage:
        print(f"\n📈 USAGE PATTERNS")
        print("-" * 20)
        
        total_usage = sum(usage.values())
        most_used = sorted(usage.items(), key=lambda x: x[1], reverse=True)
        
        print(f"   Total word usage: {total_usage}")
        print(f"   Most frequently used words:")
        for word, count in most_used[:5]:
            percentage = (count / total_usage) * 100
            meaning = vocabulary.get(word, 'unknown')
            print(f"      • '{word}' ({meaning}): {count} times ({percentage:.1f}%)")
    
    return language_data

def demonstrate_language_translation():
    """Show how regular messages get translated to emergent language."""
    print(f"\n🔄 LANGUAGE TRANSLATION EXAMPLES")
    print("-" * 35)
    
    try:
        from src.language.emergent_language import EmergentLanguage
        
        language_system = EmergentLanguage()
        
        # Test messages
        test_cases = [
            {
                "message": "User has computer startup problem and is frustrated",
                "context": {"issue_category": "IT", "urgency_level": "high", "user_emotion": "frustrated"}
            },
            {
                "message": "Need to escalate security password issue immediately",
                "context": {"issue_category": "Security", "urgency_level": "critical", "user_emotion": "worried"}
            },
            {
                "message": "Found network troubleshooting information for user",
                "context": {"issue_category": "IT", "urgency_level": "medium", "user_emotion": "neutral"}
            },
            {
                "message": "Computer software installation failed with error",
                "context": {"issue_category": "IT", "urgency_level": "medium", "user_emotion": "frustrated"}
            }
        ]
        
        print("🔄 Translation Examples:")
        for i, test in enumerate(test_cases, 1):
            translated = language_system.translate_to_emergent(test["message"], test["context"])
            
            print(f"\n   {i}. Original Message:")
            print(f"      \"{test['message']}\"")
            print(f"      Context: {test['context']['issue_category']}:{test['context']['urgency_level']}:{test['context']['user_emotion']}")
            print(f"      Emergent Translation:")
            print(f"      \"{translated}\"")
            
            # Calculate compression ratio
            original_length = len(test["message"])
            translated_length = len(translated)
            if translated_length < original_length:
                compression = ((original_length - translated_length) / original_length) * 100
                print(f"      📊 Compression: {compression:.1f}% shorter")
    
    except Exception as e:
        print(f"❌ Translation demo failed: {e}")

def analyze_language_evolution():
    """Analyze how the language has evolved over time."""
    print(f"\n🧬 LANGUAGE EVOLUTION ANALYSIS")
    print("-" * 35)
    
    # Load current language
    vocab_file = Path("knowledge_base/language/vocabulary.json")
    if not vocab_file.exists():
        print("No language data available for evolution analysis")
        return
    
    with open(vocab_file, 'r') as f:
        language_data = json.load(f)
    
    vocabulary = language_data.get('vocabulary', {})
    usage = language_data.get('usage', {})
    
    if not vocabulary:
        print("No vocabulary data available")
        return
    
    print("📊 Evolution Insights:")
    
    # Analyze word creation patterns
    word_types = {
        'category': [],
        'urgency': [],
        'emotion': [],
        'tech': [],
        'action': [],
        'other': []
    }
    
    for word, meaning in vocabulary.items():
        if ':' in meaning:
            category, concept = meaning.split(':', 1)
            if category in word_types:
                word_types[category].append((word, concept, usage.get(word, 0)))
            else:
                word_types['other'].append((word, meaning, usage.get(word, 0)))
    
    print(f"\n   🎯 Concept Coverage:")
    for category, words in word_types.items():
        if words:
            avg_usage = sum(w[2] for w in words) / len(words)
            print(f"      • {category.capitalize()}: {len(words)} words (avg usage: {avg_usage:.1f})")
    
    # Identify most successful words
    if usage:
        successful_words = [(word, count) for word, count in usage.items() if count >= 5]
        print(f"\n   🏆 Most Successful Words (5+ uses):")
        for word, count in sorted(successful_words, key=lambda x: x[1], reverse=True):
            meaning = vocabulary.get(word, 'unknown')
            print(f"      • '{word}' = {meaning} ({count} uses)")
    
    # Analyze language efficiency
    total_concepts = len(vocabulary)
    total_usage = sum(usage.values()) if usage else 0
    
    if total_usage > 0:
        efficiency = total_usage / total_concepts
        print(f"\n   📈 Language Efficiency:")
        print(f"      • Average word usage: {efficiency:.1f} times per word")
        print(f"      • Total communications: {total_usage}")
        print(f"      • Vocabulary utilization: {(len([w for w in usage.values() if w > 0]) / len(vocabulary)) * 100:.1f}%")

def suggest_next_training():
    """Suggest next steps for language development."""
    print(f"\n🚀 NEXT TRAINING RECOMMENDATIONS")
    print("-" * 35)
    
    # Load current language
    vocab_file = Path("knowledge_base/language/vocabulary.json")
    if vocab_file.exists():
        with open(vocab_file, 'r') as f:
            language_data = json.load(f)
        
        vocabulary = language_data.get('vocabulary', {})
        symbols = language_data.get('symbols', {})
        usage = language_data.get('usage', {})
        
        vocab_size = len(vocabulary)
        symbol_count = len(symbols)
        total_usage = sum(usage.values()) if usage else 0
        
        print("📊 Current Status Assessment:")
        print(f"   • Vocabulary: {vocab_size} words")
        print(f"   • Symbols: {symbol_count} symbols")
        print(f"   • Total usage: {total_usage} communications")
        
        # Provide recommendations based on current state
        print(f"\n💡 Recommendations:")
        
        if vocab_size < 10:
            print("   🎯 BEGINNER LEVEL - Focus on basic vocabulary")
            print("      • Run: python3 train_protocols.py (50-100 sessions)")
            print("      • Goal: Develop 10-15 core words")
            print("      • Focus: IT, HR, Security basic concepts")
        
        elif vocab_size < 25:
            print("   🎯 INTERMEDIATE LEVEL - Expand domain coverage")
            print("      • Run: python3 advanced_language_training.py (100-200 sessions)")
            print("      • Goal: Develop specialized vocabularies")
            print("      • Focus: Domain-specific training (IT, Security, HR)")
        
        else:
            print("   🎯 ADVANCED LEVEL - Refine and optimize")
            print("      • Run: python3 advanced_language_training.py (200+ sessions)")
            print("      • Goal: Develop compression patterns and grammar")
            print("      • Focus: Efficiency and specialized dialects")
        
        if symbol_count < 3:
            print("   🔣 Symbol Development Needed")
            print("      • Run more high-success training sessions")
            print("      • Focus on frequently used concepts")
        
        if total_usage < 50:
            print("   📈 Usage Development Needed")
            print("      • Run continuous training to increase word usage")
            print("      • Focus on consistent concept reinforcement")
        
        # Specific training commands
        print(f"\n🔧 Specific Training Commands:")
        print("   # Quick vocabulary expansion:")
        print("   echo -e '1\\n100' | python3 train_protocols.py")
        print()
        print("   # Domain-specific training:")
        print("   python3 advanced_language_training.py  # Choose option 3")
        print()
        print("   # Interactive custom training:")
        print("   python3 advanced_language_training.py  # Choose option 4")
    
    else:
        print("❌ No language data found.")
        print("🚀 Start with basic training:")
        print("   python3 demonstrate_emergent_language.py")

def main():
    """Main analysis function."""
    print("🧠 EMERGENT LANGUAGE ANALYSIS REPORT")
    print("=" * 45)
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Analyze current language state
    language_data = analyze_current_language()
    
    if language_data:
        # Show translation examples
        demonstrate_language_translation()
        
        # Analyze evolution
        analyze_language_evolution()
        
        # Suggest next steps
        suggest_next_training()
        
        print(f"\n🎉 SUMMARY")
        print("=" * 15)
        vocab_size = len(language_data.get('vocabulary', {}))
        symbol_count = len(language_data.get('symbols', {}))
        
        if vocab_size > 0:
            print(f"✅ Your agents have developed their own language!")
            print(f"✅ {vocab_size} words and {symbol_count} symbols created")
            print(f"✅ Language is actively being used in communications")
            print(f"✅ System is ready for advanced training")
            
            print(f"\n🔮 Future Possibilities:")
            print("   • Domain-specific dialects (IT vs HR vs Security)")
            print("   • Grammar pattern emergence")
            print("   • Phrase compression and shorthand")
            print("   • Context-aware vocabulary selection")
            print("   • Cross-agent language standardization")
        else:
            print("⚠️  No language development detected")
            print("💡 Run training to see language emerge!")
    
    else:
        print("\n🚀 Ready to start language development!")
        print("   Run: python3 demonstrate_emergent_language.py")

if __name__ == "__main__":
    main()
