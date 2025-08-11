"""
Emergent Language Development System for Multi-Agent Communication.
This system enables agents to develop their own vocabulary, symbols, and communication patterns.
"""

import json
import random
import string
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional, Any
from collections import defaultdict, Counter
from datetime import datetime
import hashlib
from src.utils.logging_config import logger
from src.config import settings



class EmergentLanguage:
    """
    System for developing emergent communication language between agents.
    
    Agents will:
    - Create new words/symbols for frequently discussed concepts
    - Develop shorthand for common interaction patterns
    - Evolve their own grammar and syntax
    - Create domain-specific vocabularies
    - Compress successful communication patterns into symbols
    """
    
    def __init__(self):
        self.language_path = Path(settings.knowledge_base_path) / "language"
        self.language_path.mkdir(exist_ok=True)
        
        # Core language components
        self.vocabulary = {}  # word -> meaning mapping
        self.reverse_vocabulary = {}  # meaning -> word mapping
        self.grammar_rules = {}  # syntax patterns
        self.symbol_meanings = {}  # symbols -> concepts
        self.compression_patterns = {}  # long phrases -> short symbols
        
        # Language evolution tracking
        self.word_usage_frequency = defaultdict(int)
        self.concept_frequency = defaultdict(int)
        self.successful_communications = []
        self.failed_communications = []
        
        # Language generation parameters
        self.min_concept_frequency = 3  # How often concept appears before getting a word
        self.compression_threshold = 5  # How often phrase appears before compression
        self.symbol_alphabet = string.ascii_lowercase + string.digits
        
        self._load_existing_language()
    
    def _load_existing_language(self):
        """Load existing language from disk."""
        try:
            vocab_file = self.language_path / "vocabulary.json"
            grammar_file = self.language_path / "grammar.json"
            
            if vocab_file.exists():
                with open(vocab_file, 'r') as f:
                    data = json.load(f)
                    self.vocabulary = data.get('vocabulary', {})
                    self.symbol_meanings = data.get('symbols', {})
                    self.compression_patterns = data.get('compression', {})
                    self.word_usage_frequency = defaultdict(int, data.get('usage', {}))
                
                # Build reverse vocabulary
                self.reverse_vocabulary = {v: k for k, v in self.vocabulary.items()}
                
                logger.info(f"Loaded {len(self.vocabulary)} words, {len(self.symbol_meanings)} symbols")
            
            if grammar_file.exists():
                with open(grammar_file, 'r') as f:
                    self.grammar_rules = json.load(f)
                logger.info(f"Loaded {len(self.grammar_rules)} grammar rules")
                
        except Exception as e:
            logger.error(f"Error loading language: {e}")
    
    def process_agent_communication(self, sender: str, receiver: str, 
                                  message: str, context: Dict[str, Any], 
                                  success_score: float) -> Dict[str, Any]:
        """
        Process communication between agents to develop language.
        
        Args:
            sender: Agent sending the message
            receiver: Agent receiving the message
            message: The communication content
            context: Context of the communication (issue type, urgency, etc.)
            success_score: How successful the communication was (0-10)
        """
        
        # Extract concepts from the communication
        concepts = self._extract_concepts(message, context)
        
        # Track concept frequency
        for concept in concepts:
            self.concept_frequency[concept] += 1
        
        # Record communication success/failure
        comm_record = {
            'sender': sender,
            'receiver': receiver,
            'message': message,
            'concepts': concepts,
            'context': context,
            'score': success_score,
            'timestamp': datetime.now().isoformat()
        }
        
        if success_score >= 7.0:
            self.successful_communications.append(comm_record)
        else:
            self.failed_communications.append(comm_record)
        
        # Develop new language elements
        new_words = self._develop_vocabulary(concepts)
        new_symbols = self._develop_symbols(message, concepts, success_score)
        compressed_patterns = self._develop_compression(message, success_score)
        
        # Generate emergent communication for this interaction
        emergent_message = self._generate_emergent_communication(
            sender, receiver, message, concepts, context
        )
        
        return {
            'original_message': message,
            'emergent_message': emergent_message,
            'new_words': new_words,
            'new_symbols': new_symbols,
            'compressed_patterns': compressed_patterns,
            'concepts_identified': concepts
        }
    
    def _extract_concepts(self, message: str, context: Dict[str, Any]) -> List[str]:
        """Extract key concepts from a message."""
        concepts = []
        
        # Extract from context
        if context.get('issue_category'):
            concepts.append(f"category:{context['issue_category']}")
        if context.get('urgency_level'):
            concepts.append(f"urgency:{context['urgency_level']}")
        if context.get('user_emotion'):
            concepts.append(f"emotion:{context['user_emotion']}")
        
        # Extract key terms from message
        message_lower = message.lower()
        
        # Technical concepts
        tech_terms = ['computer', 'software', 'network', 'password', 'login', 'crash', 'slow', 'error']
        for term in tech_terms:
            if term in message_lower:
                concepts.append(f"tech:{term}")
        
        # Action concepts
        action_terms = ['help', 'fix', 'resolve', 'escalate', 'search', 'find', 'check']
        for term in action_terms:
            if term in message_lower:
                concepts.append(f"action:{term}")
        
        # Emotional concepts
        emotion_terms = ['frustrated', 'urgent', 'worried', 'calm', 'angry', 'confused']
        for term in emotion_terms:
            if term in message_lower:
                concepts.append(f"feeling:{term}")
        
        return concepts
    
    def _develop_vocabulary(self, concepts: List[str]) -> List[Dict[str, str]]:
        """Develop new vocabulary words for frequently used concepts."""
        new_words = []
        
        for concept in concepts:
            # Check if concept appears frequently enough to get its own word
            if (self.concept_frequency[concept] >= self.min_concept_frequency and 
                concept not in self.reverse_vocabulary):
                
                # Generate a new word for this concept
                new_word = self._generate_word(concept)
                
                # Add to vocabulary
                self.vocabulary[new_word] = concept
                self.reverse_vocabulary[concept] = new_word
                
                new_words.append({
                    'word': new_word,
                    'meaning': concept,
                    'frequency': self.concept_frequency[concept]
                })
                
                logger.info(f"New word created: '{new_word}' = {concept}")
        
        return new_words
    
    def _generate_word(self, concept: str) -> str:
        """Generate a new word for a concept."""
        # Create word based on concept hash and some randomness
        concept_hash = hashlib.md5(concept.encode()).hexdigest()[:4]
        
        # Different word generation strategies
        strategies = [
            self._generate_syllabic_word,
            self._generate_abbreviated_word,
            self._generate_phonetic_word
        ]
        
        strategy = random.choice(strategies)
        return strategy(concept, concept_hash)
    
    def _generate_syllabic_word(self, concept: str, hash_seed: str) -> str:
        """Generate a syllabic word (like 'techi' for tech concepts)."""
        vowels = 'aeiou'
        consonants = 'bcdfghjklmnpqrstvwxyz'
        
        # Use hash to make it deterministic but varied
        random.seed(hash_seed)
        
        word = ""
        length = random.randint(3, 6)
        
        for i in range(length):
            if i % 2 == 0:
                word += random.choice(consonants)
            else:
                word += random.choice(vowels)
        
        return word
    
    def _generate_abbreviated_word(self, concept: str, hash_seed: str) -> str:
        """Generate abbreviated word (like 'urghi' for urgent:high)."""
        parts = concept.split(':')
        if len(parts) >= 2:
            # Take first 2-3 letters of each part
            abbrev = parts[0][:2] + parts[1][:2]
            return abbrev + random.choice('aeiou')
        else:
            return concept[:4] + random.choice('aeiou')
    
    def _generate_phonetic_word(self, concept: str, hash_seed: str) -> str:
        """Generate phonetic-style word."""
        phonemes = ['ka', 'te', 'ri', 'mo', 'na', 'su', 'lo', 'pi', 'da', 'fu']
        random.seed(hash_seed)
        
        return random.choice(phonemes) + random.choice(phonemes)
    
    def _develop_symbols(self, message: str, concepts: List[str], 
                        success_score: float) -> List[Dict[str, str]]:
        """Develop symbolic representations for concepts."""
        new_symbols = []
        
        if success_score >= 8.0:  # Only create symbols for very successful communications
            for concept in concepts:
                if (self.concept_frequency[concept] >= self.min_concept_frequency * 2 and
                    concept not in self.symbol_meanings.values()):
                    
                    # Generate a symbol
                    symbol = self._generate_symbol(concept)
                    self.symbol_meanings[symbol] = concept
                    
                    new_symbols.append({
                        'symbol': symbol,
                        'meaning': concept,
                        'frequency': self.concept_frequency[concept]
                    })
                    
                    logger.info(f"New symbol created: '{symbol}' = {concept}")
        
        return new_symbols
    
    def _generate_symbol(self, concept: str) -> str:
        """Generate a symbolic representation."""
        # Different symbol types
        symbol_types = [
            self._generate_letter_symbol,
            self._generate_number_symbol,
            self._generate_mixed_symbol
        ]
        
        symbol_type = random.choice(symbol_types)
        return symbol_type(concept)
    
    def _generate_letter_symbol(self, concept: str) -> str:
        """Generate letter-based symbol like 'TH' for tech:high."""
        parts = concept.split(':')
        if len(parts) >= 2:
            return parts[0][0].upper() + parts[1][0].upper()
        else:
            return concept[:2].upper()
    
    def _generate_number_symbol(self, concept: str) -> str:
        """Generate number-based symbol."""
        concept_hash = abs(hash(concept)) % 100
        return f"#{concept_hash:02d}"
    
    def _generate_mixed_symbol(self, concept: str) -> str:
        """Generate mixed symbol."""
        letter = concept[0].upper()
        number = abs(hash(concept)) % 10
        return f"{letter}{number}"
    
    def _develop_compression(self, message: str, success_score: float) -> List[Dict[str, str]]:
        """Develop compression patterns for frequently used phrases."""
        compressed = []
        
        if success_score >= 7.5:
            # Look for phrases that could be compressed
            words = message.split()
            
            # Check for common phrases (3-5 words)
            for length in range(3, 6):
                for i in range(len(words) - length + 1):
                    phrase = ' '.join(words[i:i+length])
                    phrase_key = phrase.lower()
                    
                    # Track phrase frequency
                    if phrase_key not in self.compression_patterns:
                        # First time seeing this phrase
                        continue
                    
                    # If phrase appears frequently, create compression
                    if phrase_key not in self.compression_patterns:
                        self.compression_patterns[phrase_key] = {
                            'count': 1,
                            'compressed': None
                        }
                    else:
                        self.compression_patterns[phrase_key]['count'] += 1
                        
                        if (self.compression_patterns[phrase_key]['count'] >= self.compression_threshold and
                            self.compression_patterns[phrase_key]['compressed'] is None):
                            
                            # Create compressed version
                            compressed_form = self._compress_phrase(phrase)
                            self.compression_patterns[phrase_key]['compressed'] = compressed_form
                            
                            compressed.append({
                                'original': phrase,
                                'compressed': compressed_form,
                                'frequency': self.compression_patterns[phrase_key]['count']
                            })
                            
                            logger.info(f"New compression: '{phrase}' -> '{compressed_form}'")
        
        return compressed
    
    def _compress_phrase(self, phrase: str) -> str:
        """Compress a phrase into a shorter form."""
        words = phrase.split()
        
        # Strategy 1: Take first letter of each word
        if len(words) <= 4:
            return ''.join(word[0].upper() for word in words)
        
        # Strategy 2: Take first 2 letters of first and last word
        if len(words) > 4:
            return words[0][:2].upper() + words[-1][:2].upper()
        
        return phrase[:4].upper()
    
    def _generate_emergent_communication(self, sender: str, receiver: str, 
                                       message: str, concepts: List[str], 
                                       context: Dict[str, Any]) -> str:
        """Generate emergent communication using developed language."""
        
        emergent_parts = []
        
        # Use developed vocabulary
        for concept in concepts:
            if concept in self.reverse_vocabulary:
                word = self.reverse_vocabulary[concept]
                emergent_parts.append(f"[{word}]")
                self.word_usage_frequency[word] += 1
        
        # Use symbols
        for concept in concepts:
            for symbol, meaning in self.symbol_meanings.items():
                if meaning == concept:
                    emergent_parts.append(f"{{{symbol}}}")
        
        # Use compression patterns
        message_lower = message.lower()
        for phrase, data in self.compression_patterns.items():
            if data['compressed'] and phrase in message_lower:
                emergent_parts.append(f"<{data['compressed']}>")
        
        # Create emergent message
        if emergent_parts:
            emergent_message = f"{sender}->{receiver}: {' '.join(emergent_parts)}"
        else:
            emergent_message = f"{sender}->{receiver}: [developing...]"
        
        return emergent_message
    
    def get_language_statistics(self) -> Dict[str, Any]:
        """Get comprehensive language development statistics."""
        
        return {
            'vocabulary_size': len(self.vocabulary),
            'symbol_count': len(self.symbol_meanings),
            'compression_patterns': len([p for p in self.compression_patterns.values() if p.get('compressed')]),
            'total_concepts': len(self.concept_frequency),
            'most_frequent_concepts': dict(Counter(self.concept_frequency).most_common(10)),
            'most_used_words': dict(Counter(self.word_usage_frequency).most_common(10)),
            'successful_communications': len(self.successful_communications),
            'failed_communications': len(self.failed_communications),
            'language_evolution_events': len(self.vocabulary) + len(self.symbol_meanings),
            'sample_vocabulary': dict(list(self.vocabulary.items())[:10]),
            'sample_symbols': dict(list(self.symbol_meanings.items())[:5])
        }
    
    def translate_to_emergent(self, message: str, context: Dict[str, Any]) -> str:
        """Translate a regular message to emergent language."""
        concepts = self._extract_concepts(message, context)
        
        translated_parts = []
        remaining_message = message.lower()
        
        # Replace with vocabulary words
        for concept in concepts:
            if concept in self.reverse_vocabulary:
                word = self.reverse_vocabulary[concept]
                translated_parts.append(f"[{word}]")
        
        # Replace with symbols
        for concept in concepts:
            for symbol, meaning in self.symbol_meanings.items():
                if meaning == concept:
                    translated_parts.append(f"{{{symbol}}}")
        
        # Apply compression
        for phrase, data in self.compression_patterns.items():
            if data['compressed'] and phrase in remaining_message:
                remaining_message = remaining_message.replace(phrase, f"<{data['compressed']}>")
        
        if translated_parts:
            return f"{' '.join(translated_parts)} | {remaining_message}"
        else:
            return remaining_message
    
    def save_language(self):
        """Save the developed language to disk."""
        try:
            vocab_data = {
                'vocabulary': self.vocabulary,
                'symbols': self.symbol_meanings,
                'compression': self.compression_patterns,
                'usage': dict(self.word_usage_frequency)
            }
            
            vocab_file = self.language_path / "vocabulary.json"
            with open(vocab_file, 'w') as f:
                json.dump(vocab_data, f, indent=2)
            
            grammar_file = self.language_path / "grammar.json"
            with open(grammar_file, 'w') as f:
                json.dump(self.grammar_rules, f, indent=2)
            
            logger.info("Language saved successfully")
            
        except Exception as e:
            logger.error(f"Error saving language: {e}")
