"""
Memory Layer: Stores and retrieves conversation history and facts.
Manages both short-term (conversation) and long-term (user preferences) memory.
"""

import logging
import json
from typing import List, Optional
from models import MemoryItem, ConversationTurn, UserPreferences
from datetime import datetime

logger = logging.getLogger(__name__)


class MemoryLayer:
    """
    Manages conversation history and contextual memory.
    Provides context-aware information retrieval for decision-making.
    """

    def __init__(self, max_turns: int = 5):
        self.facts: List[MemoryItem] = []
        self.conversation_history: List[ConversationTurn] = []
        self.max_turns = max_turns
        self.user_preferences: Optional[UserPreferences] = None
        logger.info(f"Memory Layer initialized with max_turns={max_turns}")

    def set_user_preferences(self, preferences: UserPreferences):
        """Store user preferences in long-term memory."""
        self.user_preferences = preferences
        logger.info(f"User preferences stored: {preferences.model_dump()}")

    def store_fact(self, fact: str, importance: float = 0.5, source: str = "user"):
        """
        Store a fact in memory with importance weighting.

        Args:
            fact: The fact to store
            importance: Importance score (0.0 to 1.0)
            source: Source of the fact (user, perception, action, etc.)
        """
        memory_item = MemoryItem(fact=fact, importance=importance, source=source)
        self.facts.append(memory_item)
        logger.debug(f"Stored fact: {fact[:50]}... (importance={importance})")

    def add_conversation_turn(
        self,
        question: str,
        sql_query: Optional[str],
        result_summary: str,
        context_used: bool = False,
    ):
        """
        Add a conversation turn to history.

        Args:
            question: User's question
            sql_query: Generated SQL query (if any)
            result_summary: Summary of results
            context_used: Whether previous context was used
        """
        turn = ConversationTurn(
            question=question,
            sql_query=sql_query,
            result_summary=result_summary,
            context_used=context_used,
        )

        self.conversation_history.append(turn)

        # Keep only last N turns
        if len(self.conversation_history) > self.max_turns:
            self.conversation_history = self.conversation_history[-self.max_turns :]

        logger.info(
            f"Added conversation turn. History size: {len(self.conversation_history)}"
        )

    def get_context_string(self) -> str:
        """
        Format conversation history for LLM prompt inclusion.

        Returns:
            Formatted string of conversation history
        """
        if not self.conversation_history:
            return "No previous conversation."

        context_parts = []
        for i, turn in enumerate(self.conversation_history, 1):
            context_parts.append(f"""
Turn {i}:
  User Question: {turn.question}
  Generated SQL: {turn.sql_query if turn.sql_query else "N/A"}
  Result Summary: {turn.result_summary}
  Context Used: {turn.context_used}
""")
        return "\n".join(context_parts)

    def recall(self, query: str, top_k: int = 3) -> List[MemoryItem]:
        """
        Retrieve relevant facts based on a query.
        Simple keyword-based matching for now.

        Args:
            query: Query string to match against
            top_k: Number of top facts to return

        Returns:
            List of relevant MemoryItems
        """
        if not self.facts:
            return []

        query_lower = query.lower()
        scored_facts = []

        for fact in self.facts:
            # Simple scoring based on keyword overlap and importance
            fact_lower = fact.fact.lower()
            overlap = sum(1 for word in query_lower.split() if word in fact_lower)
            score = overlap * fact.importance
            scored_facts.append((score, fact))

        # Sort by score and return top_k
        scored_facts.sort(reverse=True, key=lambda x: x[0])
        relevant_facts = [fact for score, fact in scored_facts[:top_k] if score > 0]

        logger.debug(f"Recalled {len(relevant_facts)} facts for query: {query[:30]}...")
        return relevant_facts

    def get_last_query(self) -> Optional[str]:
        """Get the last SQL query executed."""
        if not self.conversation_history:
            return None
        return self.conversation_history[-1].sql_query

    def get_last_result_summary(self) -> Optional[str]:
        """Get the last result summary."""
        if not self.conversation_history:
            return None
        return self.conversation_history[-1].result_summary

    def clear_conversation(self):
        """Clear conversation history."""
        self.conversation_history = []
        logger.info("Conversation history cleared")

    def clear_all(self):
        """Clear all memory including facts."""
        self.conversation_history = []
        self.facts = []
        logger.info("All memory cleared")

    def export_memory(self) -> dict:
        """Export memory to dictionary for persistence."""
        return {
            "facts": [fact.model_dump() for fact in self.facts],
            "conversation_history": [
                turn.model_dump() for turn in self.conversation_history
            ],
            "user_preferences": self.user_preferences.model_dump()
            if self.user_preferences
            else None,
        }

    def import_memory(self, memory_dict: dict):
        """Import memory from dictionary."""
        if "facts" in memory_dict:
            self.facts = [MemoryItem(**fact) for fact in memory_dict["facts"]]
        if "conversation_history" in memory_dict:
            self.conversation_history = [
                ConversationTurn(**turn) for turn in memory_dict["conversation_history"]
            ]
        if "user_preferences" in memory_dict and memory_dict["user_preferences"]:
            self.user_preferences = UserPreferences(**memory_dict["user_preferences"])
        logger.info("Memory imported from dictionary")
