"""
REINFORCE-based Emergent Language Development System.
Uses the REINFORCE policy gradient algorithm for optimal language learning.
"""

import numpy as np
import json
import random
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any
from collections import defaultdict, deque
from datetime import datetime
import hashlib
from dataclasses import dataclass
from src.utils.logging_config import logger
from src.config import settings


@dataclass
class Episode:
    """Stores one complete episode for REINFORCE training"""
    states: List[np.ndarray]
    actions: List[int]
    rewards: List[float]
    log_probs: List[float]


class REINFORCELanguageAgent:
    """REINFORCE agent for emergent language development"""
    
    def __init__(self, state_dim=12, action_dim=6, learning_rate=0.01, gamma=0.99):
        self.state_dim = state_dim
        self.action_dim = action_dim
        self.learning_rate = learning_rate
        self.gamma = gamma  # discount factor
        
        # Neural network parameters (simple linear model)
        self.W = np.random.randn(state_dim, action_dim) * 0.1
        self.b = np.zeros(action_dim)
        
        # Episode storage
        self.current_episode = Episode([], [], [], [])
        self.completed_episodes = []
        
        # Performance tracking
        self.episode_returns = []
        self.policy_losses = []
        
        # Action mapping
        self.actions = [
            'create_word',        # 0
            'use_existing_word',  # 1
            'create_symbol',      # 2
            'use_existing_symbol', # 3
            'compress_phrase',    # 4
            'no_action'          # 5
        ]
        
        logger.info(f"REINFORCE agent initialized: {state_dim}→{action_dim}, α={learning_rate}, γ={gamma}")
    
    def state_to_features(self, communication_context: Dict[str, Any]) -> np.ndarray:
        """Convert communication context to feature vector"""
        features = np.zeros(self.state_dim)
        
        # Urgency encoding (0-1)
        urgency_map = {'low': 0.25, 'medium': 0.5, 'high': 0.75, 'critical': 1.0}
        features[0] = urgency_map.get(communication_context.get('urgency_level', 'medium'), 0.5)
        
        # Emotion encoding (0-1)
        emotion_map = {'neutral': 0.2, 'calm': 0.3, 'worried': 0.6, 'frustrated': 0.8, 'angry': 1.0}
        features[1] = emotion_map.get(communication_context.get('user_emotion', 'neutral'), 0.2)
        
        # Category encoding (one-hot-ish)
        category = communication_context.get('issue_category', 'General')
        category_map = {'IT': 0.2, 'Security': 0.4, 'HR': 0.6, 'Payroll': 0.8, 'General': 1.0}
        features[2] = category_map.get(category, 1.0)
        
        # Vocabulary size (normalized)
        vocab_size = communication_context.get('vocabulary_size', 0)
        features[3] = min(vocab_size / 50.0, 1.0)  # normalize to 0-1
        
        # Success rate
        features[4] = communication_context.get('success_rate', 0.5)
        
        # Concept frequency (how often this concept appears)
        concept_freq = communication_context.get('concept_frequency', 1)
        features[5] = min(concept_freq / 20.0, 1.0)
        
        # Communication success score (normalized)
        success_score = communication_context.get('success_score', 5.0)
        features[6] = (success_score - 5.0) / 5.0  # normalize to 0-1
        
        # Time of day effect (could influence urgency perception)
        hour = datetime.now().hour
        features[7] = hour / 24.0
        
        # Concept type encoding
        concept = communication_context.get('concept', '')
        if concept.startswith('tech:'):
            features[8] = 1.0
        elif concept.startswith('emotion:'):
            features[9] = 1.0
        elif concept.startswith('urgency:'):
            features[10] = 1.0
        
        # Episode progress (how far into training we are)
        episode_num = len(self.completed_episodes)
        features[11] = min(episode_num / 1000.0, 1.0)
        
        return features
    
    def get_action_probabilities(self, state: np.ndarray) -> np.ndarray:
        """Compute action probabilities using softmax policy"""
        logits = np.dot(state, self.W) + self.b
        
        # Numerical stability
        logits = logits - np.max(logits)
        exp_logits = np.exp(logits)
        probabilities = exp_logits / np.sum(exp_logits)
        
        return probabilities
    
    def select_action(self, state: np.ndarray) -> Tuple[int, float]:
        """Select action using policy and return action + log probability"""
        probabilities = self.get_action_probabilities(state)
        
        # Sample action from probability distribution
        action = np.random.choice(self.action_dim, p=probabilities)
        
        # Calculate log probability for REINFORCE update
        log_prob = np.log(probabilities[action] + 1e-8)  # avoid log(0)
        
        return action, log_prob
    
    def store_transition(self, state: np.ndarray, action: int, reward: float, log_prob: float):
        """Store transition in current episode"""
        self.current_episode.states.append(state)
        self.current_episode.actions.append(action)
        self.current_episode.rewards.append(reward)
        self.current_episode.log_probs.append(log_prob)
    
    def finish_episode(self):
        """Complete current episode and prepare for REINFORCE update"""
        if not self.current_episode.states:
            return
        
        # Calculate discounted returns (G_t)
        returns = self._calculate_returns(self.current_episode.rewards)
        
        # Store completed episode
        episode_data = {
            'states': self.current_episode.states.copy(),
            'actions': self.current_episode.actions.copy(),
            'returns': returns,
            'log_probs': self.current_episode.log_probs.copy(),
            'total_return': sum(self.current_episode.rewards)
        }
        
        self.completed_episodes.append(episode_data)
        self.episode_returns.append(sum(self.current_episode.rewards))
        
        # Clear current episode
        self.current_episode = Episode([], [], [], [])
        
        logger.info(f"Episode {len(self.completed_episodes)} completed, return: {episode_data['total_return']:.3f}")
    
    def _calculate_returns(self, rewards: List[float]) -> List[float]:
        """Calculate discounted returns G_t = r_t + γ*r_{t+1} + γ²*r_{t+2} + ..."""
        returns = []
        G = 0
        
        # Calculate returns backwards (more efficient)
        for reward in reversed(rewards):
            G = reward + self.gamma * G
            returns.insert(0, G)
        
        return returns
    
    def update_policy(self):
        """Update policy using REINFORCE algorithm"""
        if not self.completed_episodes:
            return
        
        # Use the most recent episode for update
        episode = self.completed_episodes[-1]
        
        states = np.array(episode['states'])
        returns = np.array(episode['returns'])
        log_probs = np.array(episode['log_probs'])
        
        # Normalize returns (baseline subtraction)
        if len(returns) > 1:
            returns = (returns - np.mean(returns)) / (np.std(returns) + 1e-8)
        
        # REINFORCE policy gradient update
        policy_loss = 0
        
        for i, (state, G, log_prob) in enumerate(zip(states, returns, log_probs)):
            # Policy gradient: ∇θ J(θ) = E[G_t * ∇θ log π(a_t|s_t)]
            
            # Get current action probabilities
            probabilities = self.get_action_probabilities(state)
            action = episode['actions'][i]
            
            # Calculate gradients
            grad_log_prob = np.zeros(self.action_dim)
            grad_log_prob[action] = 1.0 / probabilities[action]
            
            # Update weights: θ = θ + α * G_t * ∇θ log π(a_t|s_t)
            self.W += self.learning_rate * G * np.outer(state, grad_log_prob)
            self.b += self.learning_rate * G * grad_log_prob
            
            # Track policy loss for monitoring
            policy_loss += -G * log_prob
        
        self.policy_losses.append(policy_loss / len(states))
        
        logger.info(f"REINFORCE update completed, policy loss: {self.policy_losses[-1]:.4f}")
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get performance statistics"""
        if not self.episode_returns:
            return {'episodes': 0, 'avg_return': 0, 'policy_loss': 0}
        
        recent_returns = self.episode_returns[-10:]  # last 10 episodes
        recent_losses = self.policy_losses[-10:] if self.policy_losses else [0]
        
        return {
            'episodes_completed': len(self.completed_episodes),
            'average_return': np.mean(recent_returns),
            'return_std': np.std(recent_returns),
            'best_return': max(self.episode_returns),
            'recent_trend': np.mean(recent_returns[-5:]) - np.mean(recent_returns[-10:-5]) if len(recent_returns) >= 10 else 0,
            'policy_loss': np.mean(recent_losses),
            'learning_rate': self.learning_rate
        }


class REINFORCEEmergentLanguage:
    """Main REINFORCE-based emergent language system"""
    
    def __init__(self, learning_rate=0.01, gamma=0.99):
        self.language_path = Path(settings.knowledge_base_path) / "language"
        self.language_path.mkdir(exist_ok=True)
        
        # Language components
        self.vocabulary = {}
        self.reverse_vocabulary = {}
        self.symbol_meanings = {}
        self.compression_patterns = {}
        
        # REINFORCE agent
        self.agent = REINFORCELanguageAgent(
            state_dim=12, 
            action_dim=6, 
            learning_rate=learning_rate, 
            gamma=gamma
        )
        
        # Training state
        self.concept_frequency = defaultdict(int)
        self.communication_history = []
        self.current_episode_rewards = []
        
        # Load existing language
        self._load_existing_language()
        
        logger.info("REINFORCE-based emergent language system initialized")
    
    def _load_existing_language(self):
        """Load existing language from disk"""
        try:
            vocab_file = self.language_path / "reinforce_vocabulary.json"
            if vocab_file.exists():
                with open(vocab_file, 'r') as f:
                    data = json.load(f)
                    self.vocabulary = data.get('vocabulary', {})
                    self.symbol_meanings = data.get('symbols', {})
                    self.compression_patterns = data.get('compression', {})
                
                self.reverse_vocabulary = {v: k for k, v in self.vocabulary.items()}
                logger.info(f"Loaded REINFORCE vocabulary: {len(self.vocabulary)} words, {len(self.symbol_meanings)} symbols")
        except Exception as e:
            logger.warning(f"Could not load existing REINFORCE language: {e}")
    
    def process_communication_reinforce(self, sender: str, receiver: str, 
                                      message: str, context: Dict[str, Any], 
                                      success_score: float) -> Dict[str, Any]:
        """Process communication using REINFORCE learning"""
        
        # Extract concepts
        concepts = self._extract_concepts(message, context)
        
        # Update concept frequency
        for concept in concepts:
            self.concept_frequency[concept] += 1
        
        # Process each concept with REINFORCE
        episode_actions = []
        episode_rewards = []
        
        for concept in concepts:
            # Create state representation
            communication_context = {
                'urgency_level': context.get('urgency_level', 'medium'),
                'user_emotion': context.get('user_emotion', 'neutral'),
                'issue_category': context.get('issue_category', 'General'),
                'vocabulary_size': len(self.vocabulary),
                'success_rate': self._calculate_recent_success_rate(),
                'concept_frequency': self.concept_frequency[concept],
                'success_score': success_score,
                'concept': concept
            }
            
            state = self.agent.state_to_features(communication_context)
            
            # Select action using REINFORCE policy
            action_idx, log_prob = self.agent.select_action(state)
            action = self.agent.actions[action_idx]
            
            # Execute action and get reward
            language_result, reward = self._execute_language_action(
                action, concept, communication_context, success_score
            )
            
            # Store transition for REINFORCE
            self.agent.store_transition(state, action_idx, reward, log_prob)
            
            episode_actions.append({
                'action': action,
                'concept': concept,
                'reward': reward,
                'result': language_result
            })
            episode_rewards.append(reward)
        
        # Store communication record
        comm_record = {
            'sender': sender,
            'receiver': receiver,
            'message': message,
            'concepts': concepts,
            'context': context,
            'score': success_score,
            'actions': episode_actions,
            'total_reward': sum(episode_rewards),
            'timestamp': datetime.now().isoformat()
        }
        
        self.communication_history.append(comm_record)
        self.current_episode_rewards.extend(episode_rewards)
        
        # Generate emergent message
        emergent_message = self._generate_emergent_message(
            sender, receiver, message, concepts, episode_actions
        )
        
        return {
            'original_message': message,
            'emergent_message': emergent_message,
            'actions': episode_actions,
            'total_reward': sum(episode_rewards),
            'concepts': concepts
        }

    def finish_episode_and_update(self):
        """Complete episode and update REINFORCE policy"""
        self.agent.finish_episode()
        self.agent.update_policy()
        self.current_episode_rewards = []

    def _calculate_recent_success_rate(self) -> float:
        """Calculate success rate from recent communications"""
        if not self.communication_history:
            return 0.5

        recent_scores = [comm['score'] for comm in self.communication_history[-20:]]
        return sum(score >= 7.0 for score in recent_scores) / len(recent_scores)

    def _execute_language_action(self, action: str, concept: str,
                               context: Dict[str, Any], success_score: float) -> Tuple[Optional[str], float]:
        """Execute language action and return result + reward"""

        if action == 'create_word':
            return self._create_word_reinforce(concept, context, success_score)
        elif action == 'use_existing_word':
            return self._use_existing_word_reinforce(concept, context, success_score)
        elif action == 'create_symbol':
            return self._create_symbol_reinforce(concept, context, success_score)
        elif action == 'use_existing_symbol':
            return self._use_existing_symbol_reinforce(concept, context, success_score)
        elif action == 'compress_phrase':
            return self._compress_phrase_reinforce(concept, context, success_score)
        else:  # no_action
            return None, 0.0

    def _create_word_reinforce(self, concept: str, context: Dict[str, Any],
                             success_score: float) -> Tuple[Optional[str], float]:
        """Create word with REINFORCE-optimized reward"""

        if concept in self.reverse_vocabulary:
            return None, -0.2  # penalty for redundant action

        # REINFORCE reward calculation
        base_reward = 0.3

        # Success-based reward (main signal)
        success_reward = (success_score - 5.0) / 5.0  # [-1, 1]

        # Frequency-based reward (encourage learning frequent concepts)
        freq_reward = min(context['concept_frequency'] / 10.0, 0.5)

        # Urgency-based reward (prioritize critical issues)
        urgency_rewards = {'low': 0.1, 'medium': 0.2, 'high': 0.4, 'critical': 0.6}
        urgency_reward = urgency_rewards.get(context['urgency_level'], 0.2)

        # Context appropriateness reward
        context_reward = 0.0
        if context['issue_category'] == 'Security' and success_score >= 8.0:
            context_reward = 0.3  # bonus for security words in successful contexts
        elif context['user_emotion'] in ['frustrated', 'angry'] and success_score >= 7.0:
            context_reward = 0.2  # bonus for emotion words in successful contexts

        total_reward = base_reward + success_reward * 0.4 + freq_reward * 0.2 + urgency_reward * 0.2 + context_reward * 0.2

        # Generate and store word
        new_word = self._generate_word_reinforce(concept)
        self.vocabulary[new_word] = concept
        self.reverse_vocabulary[concept] = new_word

        logger.info(f"REINFORCE created word: '{new_word}' = {concept} (reward: {total_reward:.3f})")
        return new_word, total_reward

    def _use_existing_word_reinforce(self, concept: str, context: Dict[str, Any],
                                   success_score: float) -> Tuple[Optional[str], float]:
        """Use existing word with efficiency reward"""

        if concept not in self.reverse_vocabulary:
            return None, -0.3  # penalty for trying to use non-existent word

        word = self.reverse_vocabulary[concept]

        # Reward efficient reuse
        efficiency_reward = 0.4
        success_bonus = (success_score - 5.0) / 10.0

        total_reward = efficiency_reward + success_bonus

        return word, total_reward

    def _create_symbol_reinforce(self, concept: str, context: Dict[str, Any],
                               success_score: float) -> Tuple[Optional[str], float]:
        """Create symbol with high-performance reward"""

        # Only create symbols for high-performance communications
        if success_score < 8.0:
            return None, -0.1

        if concept in self.symbol_meanings.values():
            return None, -0.1

        # High frequency requirement
        if context['concept_frequency'] < 15:
            return None, 0.0

        symbol = self._generate_symbol_reinforce(concept)
        self.symbol_meanings[symbol] = concept

        # High reward for creating valuable symbols
        base_reward = 0.8
        freq_bonus = min(context['concept_frequency'] / 20.0, 0.3)
        success_bonus = (success_score - 8.0) / 2.0

        total_reward = base_reward + freq_bonus + success_bonus

        logger.info(f"REINFORCE created symbol: '{symbol}' = {concept} (reward: {total_reward:.3f})")
        return symbol, total_reward

    def _use_existing_symbol_reinforce(self, concept: str, context: Dict[str, Any],
                                     success_score: float) -> Tuple[Optional[str], float]:
        """Use existing symbol"""

        symbol = None
        for sym, meaning in self.symbol_meanings.items():
            if meaning == concept:
                symbol = sym
                break

        if not symbol:
            return None, -0.2

        reward = 0.5 + (success_score - 5.0) / 10.0
        return symbol, reward

    def _compress_phrase_reinforce(self, concept: str, context: Dict[str, Any],
                                 success_score: float) -> Tuple[Optional[str], float]:
        """Create compression pattern"""

        if success_score < 7.5 or len(concept.split()) < 3:
            return None, -0.1

        compressed = self._generate_compression_reinforce(concept)
        self.compression_patterns[concept] = compressed

        reward = 0.6 + (success_score - 7.5) / 5.0
        return compressed, reward

    def _extract_concepts(self, message: str, context: Dict[str, Any]) -> List[str]:
        """Extract concepts from message and context"""
        concepts = []

        # Context concepts
        if context.get('issue_category'):
            concepts.append(f"category:{context['issue_category']}")
        if context.get('urgency_level'):
            concepts.append(f"urgency:{context['urgency_level']}")
        if context.get('user_emotion'):
            concepts.append(f"emotion:{context['user_emotion']}")

        # Message concepts
        message_lower = message.lower()

        tech_terms = ['computer', 'software', 'network', 'password', 'login', 'crash', 'security', 'breach']
        for term in tech_terms:
            if term in message_lower:
                concepts.append(f"tech:{term}")

        action_terms = ['help', 'fix', 'resolve', 'escalate', 'search', 'access']
        for term in action_terms:
            if term in message_lower:
                concepts.append(f"action:{term}")

        emotion_terms = ['frustrated', 'urgent', 'worried', 'angry', 'confused']
        for term in emotion_terms:
            if term in message_lower:
                concepts.append(f"feeling:{term}")

        return concepts

    def _generate_word_reinforce(self, concept: str) -> str:
        """Generate word using REINFORCE-optimized approach"""
        concept_hash = hashlib.md5(concept.encode()).hexdigest()[:4]
        random.seed(concept_hash)

        if concept.startswith('tech:'):
            prefixes = ['tek', 'sys', 'net', 'dig', 'com']
            suffixes = ['i', 'o', 'x', 'a']
        elif concept.startswith('emotion:'):
            prefixes = ['fel', 'emo', 'sen', 'vib']
            suffixes = ['a', 'u', 'i', 'e']
        elif concept.startswith('urgency:'):
            prefixes = ['pri', 'urg', 'cri', 'imp']
            suffixes = ['t', 'x', 'z', 'k']
        else:
            prefixes = ['gen', 'com', 'bas', 'std']
            suffixes = ['a', 'i', 'o', 'u']

        return random.choice(prefixes) + random.choice(suffixes)

    def _generate_symbol_reinforce(self, concept: str) -> str:
        """Generate symbol for concept"""
        if concept.startswith('tech:'):
            return f"T{abs(hash(concept)) % 10}"
        elif concept.startswith('emotion:'):
            return f"E{abs(hash(concept)) % 10}"
        elif concept.startswith('urgency:'):
            return f"U{abs(hash(concept)) % 10}"
        else:
            return f"#{abs(hash(concept)) % 100:02d}"

    def _generate_compression_reinforce(self, phrase: str) -> str:
        """Generate compression for phrase"""
        words = phrase.split()
        return ''.join(word[0].upper() for word in words[:3])

    def _generate_emergent_message(self, sender: str, receiver: str,
                                 message: str, concepts: List[str],
                                 actions: List[Dict]) -> str:
        """Generate emergent message using REINFORCE results"""

        emergent_parts = []

        for action in actions:
            if action['result']:
                if action['action'] in ['create_word', 'use_existing_word']:
                    emergent_parts.append(f"[{action['result']}]")
                elif action['action'] in ['create_symbol', 'use_existing_symbol']:
                    emergent_parts.append(f"{{{action['result']}}}")
                elif action['action'] == 'compress_phrase':
                    emergent_parts.append(f"<{action['result']}>")

        if emergent_parts:
            return f"{sender}->{receiver}: {' '.join(emergent_parts)}"
        else:
            return f"{sender}->{receiver}: [learning...]"

    def save_reinforce_language(self):
        """Save REINFORCE-learned language"""
        try:
            vocab_file = self.language_path / "reinforce_vocabulary.json"

            # Get agent stats
            agent_stats = self.agent.get_performance_stats()

            data = {
                'vocabulary': self.vocabulary,
                'symbols': self.symbol_meanings,
                'compression': self.compression_patterns,
                'concept_frequency': dict(self.concept_frequency),
                'agent_stats': agent_stats,
                'episode_returns': self.agent.episode_returns[-50:],  # last 50
                'policy_losses': self.agent.policy_losses[-50:],
                'weights': self.agent.W.tolist(),
                'bias': self.agent.b.tolist()
            }

            with open(vocab_file, 'w') as f:
                json.dump(data, f, indent=2)

            logger.info(f"REINFORCE language saved: {len(self.vocabulary)} words, {len(self.symbol_meanings)} symbols")

        except Exception as e:
            logger.error(f"Failed to save REINFORCE language: {e}")

    def get_reinforce_statistics(self) -> Dict[str, Any]:
        """Get comprehensive REINFORCE statistics"""

        agent_stats = self.agent.get_performance_stats()

        return {
            'vocabulary_size': len(self.vocabulary),
            'symbol_count': len(self.symbol_meanings),
            'compression_patterns': len(self.compression_patterns),
            'total_communications': len(self.communication_history),
            'episodes_completed': agent_stats['episodes_completed'],
            'average_return': agent_stats['average_return'],
            'best_return': agent_stats.get('best_return', 0),
            'policy_loss': agent_stats['policy_loss'],
            'learning_rate': agent_stats['learning_rate'],
            'performance_trend': agent_stats.get('recent_trend', 0),
            'most_frequent_concepts': dict(sorted(self.concept_frequency.items(), key=lambda x: x[1], reverse=True)[:10]),
            'sample_vocabulary': dict(list(self.vocabulary.items())[:10]),
            'sample_symbols': dict(list(self.symbol_meanings.items())[:5])
        }
