"""Communication protocol development system for agent-to-agent communication."""

import json
import pickle
from pathlib import Path
from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime, timedelta
import numpy as np
from collections import defaultdict
from src.utils.logging_config import logger
from src.config import settings
from src.language.emergent_language import EmergentLanguage


class CommunicationProtocol:
    """
    System for developing and evolving communication protocols between agents.
    
    This system enables agents to:
    - Develop their own communication shortcuts and patterns
    - Learn from successful interaction sequences
    - Evolve more efficient communication methods over time
    - Create domain-specific "languages" for different types of issues
    """
    
    def __init__(self):
        self.protocol_path = Path(settings.knowledge_base_path) / "protocols"
        self.protocol_path.mkdir(exist_ok=True)

        # Protocol storage
        self.protocols = {}
        self.protocol_performance = {}
        self.communication_patterns = defaultdict(list)
        self.agent_vocabularies = defaultdict(set)
        self.protocol_evolution_history = []

        # Emergent language system
        self.emergent_language = EmergentLanguage()

        # Learning parameters
        self.learning_rate = settings.protocol_learning_rate
        self.min_usage_threshold = 5  # Minimum uses before considering a protocol
        self.performance_threshold = 7.0  # Minimum score for successful protocols

        self._load_existing_protocols()
    
    def _load_existing_protocols(self):
        """Load existing protocols from disk."""
        protocol_file = self.protocol_path / "protocols.json"
        performance_file = self.protocol_path / "performance.json"
        
        try:
            if protocol_file.exists():
                with open(protocol_file, 'r') as f:
                    self.protocols = json.load(f)
                logger.info(f"Loaded {len(self.protocols)} existing protocols")
            
            if performance_file.exists():
                with open(performance_file, 'r') as f:
                    self.protocol_performance = json.load(f)
                logger.info(f"Loaded performance data for {len(self.protocol_performance)} protocols")
                
        except Exception as e:
            logger.error(f"Error loading protocols: {e}")
    
    def record_interaction(self, interaction_data: Dict[str, Any]):
        """Record an agent interaction for protocol learning."""
        
        # Extract key information
        agent_sequence = interaction_data.get("agent_interactions", [])
        interaction_score = interaction_data.get("interaction_score", 0)
        issue_category = interaction_data.get("issue_category", "general")
        urgency_level = interaction_data.get("urgency_level", "low")
        user_emotion = interaction_data.get("user_emotion", "neutral")
        escalated = interaction_data.get("escalated", False)
        retrieval_status = interaction_data.get("retrieval_status", "unknown")
        
        # Create protocol signature
        protocol_signature = self._create_protocol_signature(
            agent_sequence, issue_category, urgency_level, user_emotion
        )
        
        # Record communication pattern
        pattern = {
            "signature": protocol_signature,
            "sequence": agent_sequence,
            "score": interaction_score,
            "context": {
                "issue_category": issue_category,
                "urgency_level": urgency_level,
                "user_emotion": user_emotion,
                "escalated": escalated,
                "retrieval_status": retrieval_status
            },
            "timestamp": datetime.now().isoformat()
        }
        
        self.communication_patterns[protocol_signature].append(pattern)

        # Update protocol performance
        self._update_protocol_performance(protocol_signature, interaction_score, pattern)

        # Extract vocabulary from successful interactions
        if interaction_score >= self.performance_threshold:
            self._extract_vocabulary(interaction_data, agent_sequence)

        # Process emergent language development
        if len(agent_sequence) >= 2:
            sender = agent_sequence[0]
            receiver = agent_sequence[1]
            message = interaction_data.get("user_message", "")

            language_result = self.emergent_language.process_agent_communication(
                sender=sender,
                receiver=receiver,
                message=message,
                context=pattern["context"],
                success_score=interaction_score
            )

            # Log language development
            if language_result.get('new_words') or language_result.get('new_symbols'):
                logger.info(f"Language evolution: {language_result}")

        logger.debug(f"Recorded interaction with protocol: {protocol_signature}")
    
    def _create_protocol_signature(self, agent_sequence: List[str], 
                                 issue_category: str, urgency_level: str, 
                                 user_emotion: str) -> str:
        """Create a unique signature for a communication protocol."""
        sequence_str = "->".join(agent_sequence)
        context_str = f"{issue_category}:{urgency_level}:{user_emotion}"
        return f"{sequence_str}|{context_str}"
    
    def _update_protocol_performance(self, signature: str, score: float, pattern: Dict[str, Any]):
        """Update performance metrics for a protocol."""
        if signature not in self.protocol_performance:
            self.protocol_performance[signature] = {
                "usage_count": 0,
                "total_score": 0,
                "average_score": 0,
                "best_score": 0,
                "worst_score": 10,
                "recent_scores": [],
                "success_rate": 0,
                "created_at": datetime.now().isoformat(),
                "last_used": datetime.now().isoformat()
            }
        
        perf = self.protocol_performance[signature]
        perf["usage_count"] += 1
        perf["total_score"] += score
        perf["average_score"] = perf["total_score"] / perf["usage_count"]
        perf["best_score"] = max(perf["best_score"], score)
        perf["worst_score"] = min(perf["worst_score"], score)
        perf["last_used"] = datetime.now().isoformat()
        
        # Track recent scores (last 10)
        perf["recent_scores"].append(score)
        if len(perf["recent_scores"]) > 10:
            perf["recent_scores"] = perf["recent_scores"][-10:]
        
        # Calculate success rate (scores >= threshold)
        successful = sum(1 for s in perf["recent_scores"] if s >= self.performance_threshold)
        perf["success_rate"] = successful / len(perf["recent_scores"])
    
    def _extract_vocabulary(self, interaction_data: Dict[str, Any], agent_sequence: List[str]):
        """Extract vocabulary and communication patterns from successful interactions."""
        
        # Extract key terms from user message and responses
        user_message = interaction_data.get("user_message", "").lower()
        communication_response = interaction_data.get("communication_response", "").lower()
        
        # Simple keyword extraction (can be enhanced with NLP)
        keywords = set()
        
        # Extract from user message
        user_words = [word.strip(".,!?") for word in user_message.split() if len(word) > 3]
        keywords.update(user_words)
        
        # Extract from communication response
        response_words = [word.strip(".,!?") for word in communication_response.split() if len(word) > 3]
        keywords.update(response_words)
        
        # Add to agent vocabularies
        for agent in agent_sequence:
            self.agent_vocabularies[agent].update(keywords)
    
    def suggest_optimal_protocol(self, issue_category: str, urgency_level: str, 
                               user_emotion: str) -> Optional[Dict[str, Any]]:
        """Suggest the optimal communication protocol for given context."""
        
        # Find matching protocols
        matching_protocols = []
        
        for signature, patterns in self.communication_patterns.items():
            if signature in self.protocol_performance:
                perf = self.protocol_performance[signature]
                
                # Check if protocol matches context
                if self._protocol_matches_context(signature, issue_category, urgency_level, user_emotion):
                    if (perf["usage_count"] >= self.min_usage_threshold and 
                        perf["average_score"] >= self.performance_threshold):
                        
                        matching_protocols.append({
                            "signature": signature,
                            "performance": perf,
                            "recent_average": sum(perf["recent_scores"]) / len(perf["recent_scores"]) if perf["recent_scores"] else 0
                        })
        
        if not matching_protocols:
            return None
        
        # Sort by recent performance
        matching_protocols.sort(key=lambda x: x["recent_average"], reverse=True)
        
        best_protocol = matching_protocols[0]
        
        # Extract agent sequence from signature
        sequence_part = best_protocol["signature"].split("|")[0]
        agent_sequence = sequence_part.split("->")
        
        return {
            "recommended_sequence": agent_sequence,
            "expected_score": best_protocol["recent_average"],
            "confidence": best_protocol["performance"]["success_rate"],
            "usage_count": best_protocol["performance"]["usage_count"]
        }
    
    def _protocol_matches_context(self, signature: str, issue_category: str, 
                                urgency_level: str, user_emotion: str) -> bool:
        """Check if a protocol signature matches the given context."""
        try:
            _, context_part = signature.split("|")
            sig_category, sig_urgency, sig_emotion = context_part.split(":")
            
            # Exact match or general category
            category_match = (sig_category == issue_category or sig_category == "general")
            urgency_match = (sig_urgency == urgency_level or sig_urgency == "low")  # Default to low
            emotion_match = (sig_emotion == user_emotion or sig_emotion == "neutral")  # Default to neutral
            
            return category_match and urgency_match and emotion_match
            
        except ValueError:
            return False
    
    def evolve_protocols(self) -> Dict[str, Any]:
        """Evolve communication protocols based on performance data."""
        logger.info("Starting protocol evolution...")
        
        evolution_results = {
            "protocols_analyzed": len(self.protocol_performance),
            "protocols_evolved": 0,
            "new_protocols_created": 0,
            "deprecated_protocols": 0
        }
        
        # Analyze protocol performance
        for signature, perf in self.protocol_performance.items():
            if perf["usage_count"] >= self.min_usage_threshold:
                
                # Identify high-performing protocols
                if perf["average_score"] >= self.performance_threshold and perf["success_rate"] > 0.7:
                    self._promote_protocol(signature, perf)
                    evolution_results["protocols_evolved"] += 1
                
                # Identify low-performing protocols
                elif perf["average_score"] < 5.0 and perf["success_rate"] < 0.3:
                    self._deprecate_protocol(signature, perf)
                    evolution_results["deprecated_protocols"] += 1
        
        # Create new protocol variations
        new_protocols = self._create_protocol_variations()
        evolution_results["new_protocols_created"] = len(new_protocols)
        
        # Save evolved protocols
        self._save_protocols()
        
        # Record evolution event
        evolution_event = {
            "timestamp": datetime.now().isoformat(),
            "results": evolution_results,
            "total_protocols": len(self.protocols)
        }
        self.protocol_evolution_history.append(evolution_event)
        
        logger.info(f"Protocol evolution complete: {evolution_results}")
        return evolution_results
    
    def _promote_protocol(self, signature: str, performance: Dict[str, Any]):
        """Promote a high-performing protocol."""
        if signature not in self.protocols:
            self.protocols[signature] = {
                "status": "promoted",
                "promoted_at": datetime.now().isoformat(),
                "performance_snapshot": performance.copy()
            }
            logger.info(f"Promoted protocol: {signature}")
    
    def _deprecate_protocol(self, signature: str, performance: Dict[str, Any]):
        """Deprecate a low-performing protocol."""
        if signature in self.protocols:
            self.protocols[signature]["status"] = "deprecated"
            self.protocols[signature]["deprecated_at"] = datetime.now().isoformat()
            logger.info(f"Deprecated protocol: {signature}")
    
    def _create_protocol_variations(self) -> List[str]:
        """Create variations of successful protocols."""
        new_protocols = []
        
        # Find top-performing protocols
        top_protocols = sorted(
            [(sig, perf) for sig, perf in self.protocol_performance.items() 
             if perf["average_score"] >= self.performance_threshold],
            key=lambda x: x[1]["average_score"],
            reverse=True
        )[:5]  # Top 5 protocols
        
        for signature, perf in top_protocols:
            # Create variations by modifying context
            variations = self._generate_protocol_variations(signature)
            new_protocols.extend(variations)
        
        return new_protocols
    
    def _generate_protocol_variations(self, base_signature: str) -> List[str]:
        """Generate variations of a base protocol."""
        variations = []
        
        try:
            sequence_part, context_part = base_signature.split("|")
            category, urgency, emotion = context_part.split(":")
            
            # Create variations with different contexts
            urgency_levels = ["low", "medium", "high", "critical"]
            emotions = ["neutral", "frustrated", "worried", "urgent"]
            
            for new_urgency in urgency_levels:
                if new_urgency != urgency:
                    new_signature = f"{sequence_part}|{category}:{new_urgency}:{emotion}"
                    variations.append(new_signature)
            
            for new_emotion in emotions:
                if new_emotion != emotion:
                    new_signature = f"{sequence_part}|{category}:{urgency}:{new_emotion}"
                    variations.append(new_signature)
            
        except ValueError:
            pass
        
        return variations
    
    def _save_protocols(self):
        """Save protocols and performance data to disk."""
        try:
            protocol_file = self.protocol_path / "protocols.json"
            performance_file = self.protocol_path / "performance.json"
            
            with open(protocol_file, 'w') as f:
                json.dump(self.protocols, f, indent=2)
            
            with open(performance_file, 'w') as f:
                json.dump(self.protocol_performance, f, indent=2)
            
            logger.info("Protocols saved successfully")
            
        except Exception as e:
            logger.error(f"Error saving protocols: {e}")
    
    def get_protocol_statistics(self) -> Dict[str, Any]:
        """Get comprehensive protocol statistics."""
        
        if not self.protocol_performance:
            return {"status": "No protocols recorded yet"}
        
        # Calculate overall statistics
        all_scores = []
        usage_counts = []
        success_rates = []
        
        for perf in self.protocol_performance.values():
            if perf["usage_count"] >= self.min_usage_threshold:
                all_scores.append(perf["average_score"])
                usage_counts.append(perf["usage_count"])
                success_rates.append(perf["success_rate"])
        
        # Top performing protocols
        top_protocols = sorted(
            [(sig, perf) for sig, perf in self.protocol_performance.items()],
            key=lambda x: x[1]["average_score"],
            reverse=True
        )[:10]
        
        return {
            "total_protocols": len(self.protocol_performance),
            "active_protocols": len([p for p in self.protocol_performance.values() 
                                   if p["usage_count"] >= self.min_usage_threshold]),
            "average_score": sum(all_scores) / len(all_scores) if all_scores else 0,
            "average_usage": sum(usage_counts) / len(usage_counts) if usage_counts else 0,
            "average_success_rate": sum(success_rates) / len(success_rates) if success_rates else 0,
            "top_protocols": [
                {
                    "signature": sig,
                    "score": perf["average_score"],
                    "usage": perf["usage_count"],
                    "success_rate": perf["success_rate"]
                }
                for sig, perf in top_protocols
            ],
            "evolution_history": len(self.protocol_evolution_history),
            "agent_vocabularies": {agent: len(vocab) for agent, vocab in self.agent_vocabularies.items()}
        }
