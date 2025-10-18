"""
Unit tests for the Slurpp Sales Agent.
Demonstrates testing each cognitive layer independently.
"""

import pytest
from models import (
    UserPreferences,
    PerceptionOutput,
    MemoryItem,
    ConversationTurn,
    DecisionOutput,
    ActionResult,
)
from memory import MemoryLayer


class TestPydanticModels:
    """Test Pydantic model validation."""

    def test_user_preferences_validation(self):
        """Test UserPreferences model."""
        prefs = UserPreferences(
            location="Bengaluru",
            preferred_channels=["Online Delivery"],
            preferred_regions=["South"],
            favorite_metrics=["total_sales"],
        )
        assert prefs.location == "Bengaluru"
        assert len(prefs.preferred_channels) == 1

    def test_perception_output_defaults(self):
        """Test PerceptionOutput with minimal data."""
        output = PerceptionOutput(task="query")
        assert output.task == "query"
        assert output.person is None
        assert isinstance(output.extracted_entities, dict)

    def test_memory_item_importance_validation(self):
        """Test MemoryItem importance bounds."""
        # Valid importance
        item = MemoryItem(fact="Test fact", importance=0.5)
        assert item.importance == 0.5

        # Should raise validation error for out of bounds
        with pytest.raises(ValueError):
            MemoryItem(fact="Test", importance=1.5)

    def test_decision_output_serialization(self):
        """Test DecisionOutput JSON serialization."""
        decision = DecisionOutput(
            action_type="query",
            sql_query="SELECT * FROM test",
            reasoning="Test reasoning",
            confidence=0.9,
        )
        json_str = decision.model_dump_json()
        assert "query" in json_str
        assert "0.9" in json_str


class TestMemoryLayer:
    """Test Memory Layer functionality."""

    def setup_method(self):
        """Setup for each test."""
        self.memory = MemoryLayer(max_turns=3)

    def test_store_and_recall_facts(self):
        """Test fact storage and retrieval."""
        self.memory.store_fact("Apple was mentioned", importance=0.8)
        self.memory.store_fact("Banana is yellow", importance=0.6)

        # Recall facts related to "Apple"
        relevant = self.memory.recall("Apple", top_k=1)
        assert len(relevant) > 0
        assert "Apple" in relevant[0].fact

    def test_conversation_history_limit(self):
        """Test that conversation history respects max_turns."""
        for i in range(5):
            self.memory.add_conversation_turn(
                question=f"Question {i}",
                sql_query=f"SELECT {i}",
                result_summary=f"Result {i}",
            )

        # Should only keep last 3 turns
        assert len(self.memory.conversation_history) == 3
        assert self.memory.conversation_history[0].question == "Question 2"

    def test_get_context_string(self):
        """Test context string formatting."""
        self.memory.add_conversation_turn(
            question="What are sales?",
            sql_query="SELECT SUM(sales)",
            result_summary="100 units",
        )

        context = self.memory.get_context_string()
        assert "What are sales?" in context
        assert "SELECT SUM(sales)" in context

    def test_clear_conversation(self):
        """Test clearing conversation history."""
        self.memory.add_conversation_turn(
            question="Test", sql_query="SELECT 1", result_summary="Result"
        )
        assert len(self.memory.conversation_history) == 1

        self.memory.clear_conversation()
        assert len(self.memory.conversation_history) == 0

    def test_export_import_memory(self):
        """Test memory persistence."""
        # Add some data
        self.memory.store_fact("Important fact", importance=0.9)
        self.memory.add_conversation_turn(
            question="Test question", sql_query="SELECT *", result_summary="Results"
        )

        # Export
        exported = self.memory.export_memory()
        assert "facts" in exported
        assert "conversation_history" in exported

        # Import to new memory
        new_memory = MemoryLayer()
        new_memory.import_memory(exported)

        assert len(new_memory.facts) == 1
        assert len(new_memory.conversation_history) == 1
        assert new_memory.facts[0].fact == "Important fact"


class TestActionLayer:
    """Test Action Layer (requires database)."""

    @pytest.mark.skipif(
        not __import__("os").path.exists("slurpp_sales.db"), reason="Database not found"
    )
    def test_query_validation(self):
        """Test that only SELECT queries are allowed."""
        from action import ActionLayer

        action = ActionLayer("slurpp_sales.db")

        # Should reject non-SELECT queries
        result = action._execute_query("DROP TABLE test")
        assert not result.success
        assert "SELECT" in result.message


def test_full_pipeline_integration():
    """
    Integration test showing how all layers work together.
    This is a demonstration, not a full test.
    """
    from models import UserPreferences

    # 1. User preferences (before agent starts)
    prefs = UserPreferences(
        location="Bengaluru",
        preferred_channels=["Online Delivery"],
        preferred_regions=["South"],
    )

    # 2. Perception would extract entities
    perception = PerceptionOutput(
        task="query", channel="Online Delivery", region="South", metric="sales"
    )

    # 3. Memory stores context
    memory = MemoryLayer()
    memory.set_user_preferences(prefs)

    # 4. Decision makes a plan
    decision = DecisionOutput(
        action_type="query",
        sql_query="SELECT region, SUM(sales_units) FROM weekly_sales WHERE region='South' GROUP BY region",
        reasoning="User asking about South region sales",
        confidence=0.9,
    )

    # 5. Action would execute (skipped in this test)

    # Verify the pipeline is coherent
    assert perception.region == prefs.preferred_regions[0]
    assert "South" in decision.sql_query
    assert memory.user_preferences.location == "Bengaluru"

    print("✅ Pipeline integration test passed!")


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])
