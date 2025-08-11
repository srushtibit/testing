"""
Reinforcement Learning-based Emergent Language Development System.
Uses Q-learning and policy gradients to develop optimal communication strategies.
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
class LanguageAction:
    """Represents a language action (word creation, symbol use, etc.)"""
    action_type: str  # 'create_word', 'use_word', 'create_symbol', 'compress'
    concept: str
    representation: str
    context: Dict[str, Any]


@dataclass
class CommunicationState:
    """Represents the current state of communication"""
    concepts: List[str]
    urgency_level: str
    emotion: str
    category: str
    existing_vocabulary: Dict[str, str]
    communication_history: List[Dict]
    success_rate: float


class QLearningLanguageAgent:
    """Q-Learning agent for emergent language development"""
    
    def __init__(self, learning_rate=0.1, discount_factor=0.95, epsilon=0.1):
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.epsilon = epsilon  # exploration rate
        
        # Q-table: state -> action -> Q-value
        self.q_table = defaultdict(lambda: defaultdict(float))
        
        # Action space
        self.actions = [
            'create_word', 'use_existing_word', 'create_symbol', 
            'use_existing_symbol', 'compress_phrase', 'no_action'
        ]
        
        # Experience replay buffer
        self.experience_buffer = deque(maxlen=10000)
        
        # Performance tracking
        self.episode_rewards = []
        self.success_rates = []
        
    def get_state_key(self, state: CommunicationState) -> str:
        """Convert state to string key for Q-table"""
        return f"{state.urgency_level}_{state.emotion}_{state.category}_{len(state.existing_vocabulary)}_{state.success_rate:.1f}"
    
    def choose_action(self, state: CommunicationState, concept: str) -> str:
        """Choose action using epsilon-greedy policy"""
        state_key = self.get_state_key(state)
        
        # Exploration vs exploitation
        if random.random() < self.epsilon:
            return random.choice(self.actions)
        
        # Choose best action based on Q-values
        q_values = self.q_table[state_key]
        if not q_values:
            return random.choice(self.actions)
        
        return max(q_values.items(), key=lambda x: x[1])[0]
    
    def update_q_value(self, state: CommunicationState, action: str, reward: float, 
                      next_state: CommunicationState):
        """Update Q-value using Q-learning update rule"""
        state_key = self.get_state_key(state)
        next_state_key = self.get_state_key(next_state)
        
        # Q-learning update: Q(s,a) = Q(s,a) + α[r + γ*max(Q(s',a')) - Q(s,a)]
        current_q = self.q_table[state_key][action]
        next_max_q = max(self.q_table[next_state_key].values()) if self.q_table[next_state_key] else 0
        
        new_q = current_q + self.learning_rate * (reward + self.discount_factor * next_max_q - current_q)
        self.q_table[state_key][action] = new_q
        
        # Store experience for replay
        self.experience_buffer.append({
            'state': state_key,
            'action': action,
            'reward': reward,
            'next_state': next_state_key
        })
    
    def experience_replay(self, batch_size=32):
        """Perform experience replay to improve learning"""
        if len(self.experience_buffer) < batch_size:
            return
        
        batch = random.sample(self.experience_buffer, batch_size)
        for experience in batch:
            state_key = experience['state']
            action = experience['action']
            reward = experience['reward']
            next_state_key = experience['next_state']
            
            current_q = self.q_table[state_key][action]
            next_max_q = max(self.q_table[next_state_key].values()) if self.q_table[next_state_key] else 0
            
            new_q = current_q + self.learning_rate * (reward + self.discount_factor * next_max_q - current_q)
            self.q_table[state_key][action] = new_q


class PolicyGradientLanguageAgent:
    """Policy gradient agent for more complex language strategies"""
    
    def __init__(self, learning_rate=0.01):
        self.learning_rate = learning_rate
        
        # Simple neural network weights (can be expanded)
        self.state_dim = 10  # state features
        self.action_dim = 6  # number of actions
        
        # Initialize weights randomly
        self.weights = np.random.randn(self.state_dim, self.action_dim) * 0.1
        self.bias = np.zeros(self.action_dim)
        
        # Experience storage
        self.states = []
        self.actions = []
        self.rewards = []
        
    def state_to_vector(self, state: CommunicationState) -> np.ndarray:
        """Convert state to feature vector"""
        features = np.zeros(self.state_dim)
        
        # Encode urgency (0-3)
        urgency_map = {'low': 0, 'medium': 1, 'high': 2, 'critical': 3}
        features[0] = urgency_map.get(state.urgency_level, 0) / 3.0
        
        # Encode emotion (0-5)
        emotion_map = {'neutral': 0, 'calm': 1, 'worried': 2, 'frustrated': 3, 'angry': 4, 'confused': 5}
        features[1] = emotion_map.get(state.emotion, 0) / 5.0
        
        # Encode category
        category_map = {'IT': 0, 'HR': 1, 'Payroll': 2, 'Security': 3, 'General': 4}
        features[2] = category_map.get(state.category, 0) / 4.0
        
        # Vocabulary size (normalized)
        features[3] = min(len(state.existing_vocabulary) / 100.0, 1.0)
        
        # Success rate
        features[4] = state.success_rate
        
        # Number of concepts
        features[5] = min(len(state.concepts) / 10.0, 1.0)
        
        # Communication history length
        features[6] = min(len(state.communication_history) / 50.0, 1.0)
        
        # Recent success trend (last 5 communications)
        recent_scores = [comm.get('score', 0) for comm in state.communication_history[-5:]]
        features[7] = np.mean(recent_scores) / 10.0 if recent_scores else 0
        
        # Concept diversity
        unique_concepts = len(set(state.concepts))
        features[8] = min(unique_concepts / 20.0, 1.0)
        
        # Time-based feature (could represent learning progress)
        features[9] = min(len(state.communication_history) / 1000.0, 1.0)
        
        return features
    
    def get_action_probabilities(self, state: CommunicationState) -> np.ndarray:
        """Get action probabilities using softmax policy"""
        state_vector = self.state_to_vector(state)
        logits = np.dot(state_vector, self.weights) + self.bias
        
        # Softmax
        exp_logits = np.exp(logits - np.max(logits))  # numerical stability
        probabilities = exp_logits / np.sum(exp_logits)
        
        return probabilities
    
    def choose_action(self, state: CommunicationState) -> int:
        """Choose action based on policy"""
        probabilities = self.get_action_probabilities(state)
        action = np.random.choice(len(probabilities), p=probabilities)
        
        # Store for training
        self.states.append(self.state_to_vector(state))
        self.actions.append(action)
        
        return action
    
    def update_policy(self, rewards: List[float]):
        """Update policy using REINFORCE algorithm"""
        if not self.states:
            return
        
        # Calculate discounted rewards
        discounted_rewards = []
        running_reward = 0
        for reward in reversed(rewards):
            running_reward = reward + 0.99 * running_reward
            discounted_rewards.insert(0, running_reward)
        
        # Normalize rewards
        discounted_rewards = np.array(discounted_rewards)
        discounted_rewards = (discounted_rewards - np.mean(discounted_rewards)) / (np.std(discounted_rewards) + 1e-8)
        
        # Update weights
        for i, (state, action, reward) in enumerate(zip(self.states, self.actions, discounted_rewards)):
            # Calculate gradients
            probabilities = self.get_action_probabilities_from_vector(state)
            
            # Policy gradient
            grad_log_prob = np.zeros_like(probabilities)
            grad_log_prob[action] = 1.0 / probabilities[action]
            
            # Update weights
            self.weights += self.learning_rate * reward * np.outer(state, grad_log_prob)
            self.bias += self.learning_rate * reward * grad_log_prob
        
        # Clear episode data
        self.states = []
        self.actions = []
        self.rewards = []
    
    def get_action_probabilities_from_vector(self, state_vector: np.ndarray) -> np.ndarray:
        """Get action probabilities from state vector"""
        logits = np.dot(state_vector, self.weights) + self.bias
        exp_logits = np.exp(logits - np.max(logits))
        return exp_logits / np.sum(exp_logits)


class RLEmergentLanguage:
    """Main RL-based emergent language system"""
    
    def __init__(self, use_policy_gradient=True):
        self.language_path = Path(settings.knowledge_base_path) / "language"
        self.language_path.mkdir(exist_ok=True)
        
        # Language components
        self.vocabulary = {}
        self.reverse_vocabulary = {}
        self.symbol_meanings = {}
        self.compression_patterns = {}
        
        # RL agents
        self.q_agent = QLearningLanguageAgent()
        self.pg_agent = PolicyGradientLanguageAgent() if use_policy_gradient else None
        self.use_policy_gradient = use_policy_gradient
        
        # Communication history
        self.communication_history = []
        self.concept_frequency = defaultdict(int)
        
        # Performance tracking
        self.episode_rewards = []
        self.success_rates = []
        
        # Load existing language
        self._load_existing_language()
        
        logger.info("RL-based emergent language system initialized")
    
    def _load_existing_language(self):
        """Load existing language from disk"""
        try:
            vocab_file = self.language_path / "rl_vocabulary.json"
            if vocab_file.exists():
                with open(vocab_file, 'r') as f:
                    data = json.load(f)
                    self.vocabulary = data.get('vocabulary', {})
                    self.symbol_meanings = data.get('symbols', {})
                    self.compression_patterns = data.get('compression', {})
                
                self.reverse_vocabulary = {v: k for k, v in self.vocabulary.items()}
                logger.info(f"Loaded RL vocabulary: {len(self.vocabulary)} words, {len(self.symbol_meanings)} symbols")
        except Exception as e:
            logger.warning(f"Could not load existing RL language: {e}")

    def process_agent_communication_rl(self, sender: str, receiver: str,
                                     message: str, context: Dict[str, Any],
                                     success_score: float) -> Dict[str, Any]:
        """Process communication using RL approach"""

        # Extract concepts
        concepts = self._extract_concepts(message, context)

        # Update concept frequency
        for concept in concepts:
            self.concept_frequency[concept] += 1

        # Create current state
        current_state = CommunicationState(
            concepts=concepts,
            urgency_level=context.get('urgency_level', 'medium'),
            emotion=context.get('user_emotion', 'neutral'),
            category=context.get('issue_category', 'general'),
            existing_vocabulary=self.vocabulary.copy(),
            communication_history=self.communication_history[-10:],  # last 10
            success_rate=self._calculate_recent_success_rate()
        )

        # Process each concept with RL
        language_actions = []
        total_reward = 0

        for concept in concepts:
            if self.use_policy_gradient and self.pg_agent:
                action_idx = self.pg_agent.choose_action(current_state)
                action = self.q_agent.actions[action_idx]
            else:
                action = self.q_agent.choose_action(current_state, concept)

            # Execute action and get reward
            language_action, reward = self._execute_language_action(
                action, concept, current_state, success_score
            )

            if language_action:
                language_actions.append(language_action)
                total_reward += reward

                # Update Q-learning agent
                next_state = self._create_next_state(current_state, language_action)
                self.q_agent.update_q_value(current_state, action, reward, next_state)
                current_state = next_state

        # Store communication record
        comm_record = {
            'sender': sender,
            'receiver': receiver,
            'message': message,
            'concepts': concepts,
            'context': context,
            'score': success_score,
            'language_actions': [vars(action) for action in language_actions],
            'total_reward': total_reward,
            'timestamp': datetime.now().isoformat()
        }

        self.communication_history.append(comm_record)

        # Update policy gradient agent if used
        if self.use_policy_gradient and self.pg_agent:
            self.pg_agent.rewards.append(total_reward)

        # Generate emergent message
        emergent_message = self._generate_emergent_communication_rl(
            sender, receiver, message, concepts, context, language_actions
        )

        # Perform experience replay periodically
        if len(self.communication_history) % 10 == 0:
            self.q_agent.experience_replay()

        return {
            'original_message': message,
            'emergent_message': emergent_message,
            'language_actions': language_actions,
            'reward': total_reward,
            'concepts': concepts,
            'rl_state': vars(current_state)
        }

    def _calculate_recent_success_rate(self) -> float:
        """Calculate success rate from recent communications"""
        if not self.communication_history:
            return 0.5  # neutral starting point

        recent_scores = [comm['score'] for comm in self.communication_history[-20:]]
        return sum(score >= 7.0 for score in recent_scores) / len(recent_scores)

    def _execute_language_action(self, action: str, concept: str,
                               state: CommunicationState, success_score: float) -> Tuple[Optional[LanguageAction], float]:
        """Execute a language action and return reward"""

        if action == 'create_word':
            return self._create_word_action(concept, state, success_score)
        elif action == 'use_existing_word':
            return self._use_existing_word_action(concept, state, success_score)
        elif action == 'create_symbol':
            return self._create_symbol_action(concept, state, success_score)
        elif action == 'use_existing_symbol':
            return self._use_existing_symbol_action(concept, state, success_score)
        elif action == 'compress_phrase':
            return self._compress_phrase_action(concept, state, success_score)
        else:  # no_action
            return None, 0.0

    def _create_word_action(self, concept: str, state: CommunicationState,
                          success_score: float) -> Tuple[Optional[LanguageAction], float]:
        """Create a new word for a concept"""

        # Check if word already exists
        if concept in self.reverse_vocabulary:
            return None, -0.1  # small penalty for redundant action

        # Calculate reward based on concept frequency and success
        frequency_bonus = min(self.concept_frequency[concept] / 10.0, 1.0)
        success_bonus = (success_score - 5.0) / 5.0  # normalize to [-1, 1]
        urgency_bonus = {'low': 0.1, 'medium': 0.2, 'high': 0.4, 'critical': 0.6}[state.urgency_level]

        base_reward = 0.5 + frequency_bonus * 0.3 + success_bonus * 0.4 + urgency_bonus * 0.2

        # Generate word
        new_word = self._generate_word_rl(concept)
        self.vocabulary[new_word] = concept
        self.reverse_vocabulary[concept] = new_word

        action = LanguageAction(
            action_type='create_word',
            concept=concept,
            representation=new_word,
            context={'frequency': self.concept_frequency[concept], 'success_score': success_score}
        )

        logger.info(f"RL created word: '{new_word}' = {concept} (reward: {base_reward:.3f})")
        return action, base_reward

    def _use_existing_word_action(self, concept: str, state: CommunicationState,
                                success_score: float) -> Tuple[Optional[LanguageAction], float]:
        """Use an existing word"""

        if concept not in self.reverse_vocabulary:
            return None, -0.2  # penalty for trying to use non-existent word

        word = self.reverse_vocabulary[concept]

        # Reward for efficient reuse
        reuse_bonus = 0.3
        success_bonus = (success_score - 5.0) / 10.0

        reward = reuse_bonus + success_bonus

        action = LanguageAction(
            action_type='use_existing_word',
            concept=concept,
            representation=word,
            context={'success_score': success_score}
        )

        return action, reward

    def _create_symbol_action(self, concept: str, state: CommunicationState,
                            success_score: float) -> Tuple[Optional[LanguageAction], float]:
        """Create a symbol for high-frequency concepts"""

        # Only create symbols for very successful communications
        if success_score < 8.0:
            return None, -0.1

        # Check if symbol already exists
        if concept in self.symbol_meanings.values():
            return None, -0.1

        # High frequency requirement for symbols
        if self.concept_frequency[concept] < 15:
            return None, 0.0  # neutral, not ready yet

        symbol = self._generate_symbol_rl(concept)
        self.symbol_meanings[symbol] = concept

        # High reward for creating useful symbols
        frequency_bonus = min(self.concept_frequency[concept] / 20.0, 1.0)
        success_bonus = (success_score - 8.0) / 2.0
        reward = 0.8 + frequency_bonus * 0.3 + success_bonus * 0.2

        action = LanguageAction(
            action_type='create_symbol',
            concept=concept,
            representation=symbol,
            context={'frequency': self.concept_frequency[concept], 'success_score': success_score}
        )

        logger.info(f"RL created symbol: '{symbol}' = {concept} (reward: {reward:.3f})")
        return action, reward

    def _use_existing_symbol_action(self, concept: str, state: CommunicationState,
                                  success_score: float) -> Tuple[Optional[LanguageAction], float]:
        """Use an existing symbol"""

        symbol = None
        for sym, meaning in self.symbol_meanings.items():
            if meaning == concept:
                symbol = sym
                break

        if not symbol:
            return None, -0.2

        # Reward efficient symbol usage
        reward = 0.4 + (success_score - 5.0) / 10.0

        action = LanguageAction(
            action_type='use_existing_symbol',
            concept=concept,
            representation=symbol,
            context={'success_score': success_score}
        )

        return action, reward

    def _compress_phrase_action(self, concept: str, state: CommunicationState,
                              success_score: float) -> Tuple[Optional[LanguageAction], float]:
        """Create compression for common phrases"""

        if success_score < 7.5:
            return None, -0.1

        # Simple compression logic (can be enhanced)
        if len(concept.split()) < 3:
            return None, 0.0  # not worth compressing

        compressed = self._generate_compression_rl(concept)
        self.compression_patterns[concept] = compressed

        reward = 0.6 + (success_score - 7.5) / 5.0

        action = LanguageAction(
            action_type='compress_phrase',
            concept=concept,
            representation=compressed,
            context={'success_score': success_score}
        )

        return action, reward

    def _create_next_state(self, current_state: CommunicationState,
                         action: LanguageAction) -> CommunicationState:
        """Create next state after action"""

        # Update vocabulary in state
        new_vocab = current_state.existing_vocabulary.copy()
        if action.action_type == 'create_word':
            new_vocab[action.representation] = action.concept

        # Create new state
        next_state = CommunicationState(
            concepts=current_state.concepts,
            urgency_level=current_state.urgency_level,
            emotion=current_state.emotion,
            category=current_state.category,
            existing_vocabulary=new_vocab,
            communication_history=current_state.communication_history,
            success_rate=current_state.success_rate
        )

        return next_state

    def _generate_emergent_communication_rl(self, sender: str, receiver: str,
                                          message: str, concepts: List[str],
                                          context: Dict[str, Any],
                                          actions: List[LanguageAction]) -> str:
        """Generate emergent communication using RL-created language elements"""

        emergent_parts = []

        # Use language elements created by RL actions
        for action in actions:
            if action.action_type in ['create_word', 'use_existing_word']:
                emergent_parts.append(f"[{action.representation}]")
            elif action.action_type in ['create_symbol', 'use_existing_symbol']:
                emergent_parts.append(f"{{{action.representation}}}")
            elif action.action_type == 'compress_phrase':
                emergent_parts.append(f"<{action.representation}>")

        if emergent_parts:
            emergent_message = f"{sender}->{receiver}: {' '.join(emergent_parts)}"
        else:
            emergent_message = f"{sender}->{receiver}: [learning...]"

        return emergent_message

    def train_episode(self, num_communications: int = 50) -> Dict[str, Any]:
        """Train the RL agents for one episode"""

        episode_rewards = []
        episode_actions = []

        # Generate training scenarios
        scenarios = self._generate_training_scenarios(num_communications)

        for i, scenario in enumerate(scenarios):
            # Process communication with RL
            result = self.process_agent_communication_rl(
                sender="Agent1",
                receiver="Agent2",
                message=scenario['message'],
                context=scenario['context'],
                success_score=scenario['success_score']
            )

            episode_rewards.append(result['reward'])
            episode_actions.extend(result['language_actions'])

            # Decay exploration rate
            if hasattr(self.q_agent, 'epsilon'):
                self.q_agent.epsilon = max(0.01, self.q_agent.epsilon * 0.995)

        # Update policy gradient agent
        if self.use_policy_gradient and self.pg_agent and self.pg_agent.rewards:
            self.pg_agent.update_policy(self.pg_agent.rewards)

        # Track performance
        avg_reward = np.mean(episode_rewards)
        self.episode_rewards.append(avg_reward)

        # Calculate success rate
        recent_success_rate = self._calculate_recent_success_rate()
        self.success_rates.append(recent_success_rate)

        logger.info(f"RL Episode completed: avg_reward={avg_reward:.3f}, success_rate={recent_success_rate:.3f}")

        return {
            'average_reward': avg_reward,
            'total_actions': len(episode_actions),
            'success_rate': recent_success_rate,
            'vocabulary_size': len(self.vocabulary),
            'symbol_count': len(self.symbol_meanings),
            'exploration_rate': getattr(self.q_agent, 'epsilon', 0)
        }

    def _generate_training_scenarios(self, num_scenarios: int) -> List[Dict[str, Any]]:
        """Generate diverse training scenarios"""

        scenarios = []

        # Base scenario templates
        templates = [
            {
                'message': 'My computer keeps crashing when I try to login',
                'context': {'urgency_level': 'high', 'user_emotion': 'frustrated', 'issue_category': 'IT'},
                'base_score': 7.5
            },
            {
                'message': 'I need help with my payroll information',
                'context': {'urgency_level': 'medium', 'user_emotion': 'neutral', 'issue_category': 'Payroll'},
                'base_score': 8.0
            },
            {
                'message': 'Security breach detected in our network',
                'context': {'urgency_level': 'critical', 'user_emotion': 'worried', 'issue_category': 'Security'},
                'base_score': 9.0
            },
            {
                'message': 'Where can I find the employee handbook?',
                'context': {'urgency_level': 'low', 'user_emotion': 'neutral', 'issue_category': 'General'},
                'base_score': 7.0
            },
            {
                'message': 'My password is not working and I cannot access email',
                'context': {'urgency_level': 'high', 'user_emotion': 'frustrated', 'issue_category': 'IT'},
                'base_score': 8.2
            }
        ]

        for i in range(num_scenarios):
            template = random.choice(templates)

            # Add some variation to the score
            score_variation = random.uniform(-1.0, 1.0)
            success_score = max(5.0, min(10.0, template['base_score'] + score_variation))

            scenarios.append({
                'message': template['message'],
                'context': template['context'].copy(),
                'success_score': success_score
            })

        return scenarios

    def _extract_concepts(self, message: str, context: Dict[str, Any]) -> List[str]:
        """Extract concepts from message and context"""
        concepts = []

        # Context-based concepts
        if context.get('issue_category'):
            concepts.append(f"category:{context['issue_category']}")
        if context.get('urgency_level'):
            concepts.append(f"urgency:{context['urgency_level']}")
        if context.get('user_emotion'):
            concepts.append(f"emotion:{context['user_emotion']}")

        # Message-based concepts
        message_lower = message.lower()

        # Technical terms
        tech_terms = ['computer', 'software', 'network', 'password', 'login', 'crash', 'slow', 'error', 'security', 'breach']
        for term in tech_terms:
            if term in message_lower:
                concepts.append(f"tech:{term}")

        # Action terms
        action_terms = ['help', 'fix', 'resolve', 'escalate', 'search', 'find', 'check', 'access']
        for term in action_terms:
            if term in message_lower:
                concepts.append(f"action:{term}")

        # Emotional terms
        emotion_terms = ['frustrated', 'urgent', 'worried', 'calm', 'angry', 'confused']
        for term in emotion_terms:
            if term in message_lower:
                concepts.append(f"feeling:{term}")

        return concepts

    def _generate_word_rl(self, concept: str) -> str:
        """Generate word using RL-optimized approach"""
        # Use hash for consistency but add RL-based improvements
        concept_hash = hashlib.md5(concept.encode()).hexdigest()[:4]

        # Choose generation strategy based on concept type
        if concept.startswith('tech:'):
            return self._generate_tech_word(concept, concept_hash)
        elif concept.startswith('emotion:'):
            return self._generate_emotion_word(concept, concept_hash)
        elif concept.startswith('urgency:'):
            return self._generate_urgency_word(concept, concept_hash)
        else:
            return self._generate_generic_word(concept, concept_hash)

    def _generate_tech_word(self, concept: str, hash_seed: str) -> str:
        """Generate technical word"""
        random.seed(hash_seed)
        prefixes = ['tek', 'sys', 'net', 'com', 'dig']
        suffixes = ['i', 'o', 'a', 'x', 'y']
        return random.choice(prefixes) + random.choice(suffixes)

    def _generate_emotion_word(self, concept: str, hash_seed: str) -> str:
        """Generate emotion word"""
        random.seed(hash_seed)
        prefixes = ['fel', 'emo', 'sen', 'moo', 'vib']
        suffixes = ['a', 'u', 'i', 'e', 'o']
        return random.choice(prefixes) + random.choice(suffixes)

    def _generate_urgency_word(self, concept: str, hash_seed: str) -> str:
        """Generate urgency word"""
        random.seed(hash_seed)
        prefixes = ['pri', 'urg', 'cri', 'imp', 'rus']
        suffixes = ['t', 'x', 'z', 'k', 'p']
        return random.choice(prefixes) + random.choice(suffixes)

    def _generate_generic_word(self, concept: str, hash_seed: str) -> str:
        """Generate generic word"""
        random.seed(hash_seed)
        vowels = 'aeiou'
        consonants = 'bcdfghjklmnpqrstvwxyz'

        word = ''
        for i in range(random.randint(3, 5)):
            if i % 2 == 0:
                word += random.choice(consonants)
            else:
                word += random.choice(vowels)

        return word

    def _generate_symbol_rl(self, concept: str) -> str:
        """Generate symbol using RL approach"""
        # More sophisticated symbol generation
        if concept.startswith('tech:'):
            return f"T{abs(hash(concept)) % 10}"
        elif concept.startswith('emotion:'):
            return f"E{abs(hash(concept)) % 10}"
        elif concept.startswith('urgency:'):
            return f"U{abs(hash(concept)) % 10}"
        else:
            return f"#{abs(hash(concept)) % 100:02d}"

    def _generate_compression_rl(self, phrase: str) -> str:
        """Generate compression for phrases"""
        words = phrase.split()
        if len(words) >= 3:
            # Take first letter of each word
            return ''.join(word[0].upper() for word in words[:3])
        return phrase[:3].upper()

    def save_rl_language(self):
        """Save RL-learned language to disk"""
        try:
            vocab_file = self.language_path / "rl_vocabulary.json"

            data = {
                'vocabulary': self.vocabulary,
                'symbols': self.symbol_meanings,
                'compression': self.compression_patterns,
                'q_table': dict(self.q_agent.q_table),
                'episode_rewards': self.episode_rewards[-100:],  # last 100
                'success_rates': self.success_rates[-100:],
                'concept_frequency': dict(self.concept_frequency)
            }

            with open(vocab_file, 'w') as f:
                json.dump(data, f, indent=2)

            logger.info(f"RL language saved: {len(self.vocabulary)} words, {len(self.symbol_meanings)} symbols")

        except Exception as e:
            logger.error(f"Failed to save RL language: {e}")

    def get_rl_statistics(self) -> Dict[str, Any]:
        """Get comprehensive RL training statistics"""

        return {
            'vocabulary_size': len(self.vocabulary),
            'symbol_count': len(self.symbol_meanings),
            'compression_patterns': len(self.compression_patterns),
            'total_communications': len(self.communication_history),
            'average_reward': np.mean(self.episode_rewards[-10:]) if self.episode_rewards else 0,
            'success_rate': self.success_rates[-1] if self.success_rates else 0,
            'exploration_rate': getattr(self.q_agent, 'epsilon', 0),
            'q_table_size': len(self.q_agent.q_table),
            'experience_buffer_size': len(self.q_agent.experience_buffer),
            'most_frequent_concepts': dict(Counter(self.concept_frequency).most_common(10)),
            'sample_vocabulary': dict(list(self.vocabulary.items())[:10]),
            'sample_symbols': dict(list(self.symbol_meanings.items())[:5]),
            'recent_performance_trend': self.episode_rewards[-5:] if len(self.episode_rewards) >= 5 else self.episode_rewards
        }
