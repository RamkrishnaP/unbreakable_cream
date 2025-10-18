"""
Demo Script: Showcases the agent's capabilities with pre-defined queries.
Perfect for demonstrations and understanding the system's behavior.
"""

import os
import time
from main import SlurppSalesAgent
from models import UserPreferences
import logging

logging.basicConfig(level=logging.WARNING)  # Reduce noise for demo


class DemoRunner:
    """Runs automated demos of the agent's capabilities."""

    def __init__(self):
        self.agent = None

    def setup(self):
        """Setup the agent with demo preferences."""
        print("\n" + "=" * 70)
        print("🎬 SLURPP SALES AI AGENT - INTERACTIVE DEMO")
        print("=" * 70)
        print("\nThis demo will showcase the agent's cognitive architecture")
        print("by running through various query scenarios.\n")

        input("Press Enter to start the demo...")

        # Create agent
        self.agent = SlurppSalesAgent()

        # Set demo preferences (no user input required)
        demo_prefs = UserPreferences(
            location="Bengaluru",
            preferred_channels=["Online Delivery"],
            preferred_regions=["South"],
            favorite_metrics=["total_sales", "trends"],
            timezone="Asia/Kolkata",
        )

        self.agent.user_preferences = demo_prefs
        self.agent.memory.set_user_preferences(demo_prefs)

        # Initialize layers
        from perception import PerceptionLayer
        from decision import DecisionLayer
        from action import ActionLayer

        self.agent.perception = PerceptionLayer(self.agent.model, demo_prefs)
        self.agent.decision = DecisionLayer(
            self.agent.model,
            self.agent.action.db_path if hasattr(self.agent, "action") else "",
        )
        self.agent.action = ActionLayer(
            os.path.join(os.path.dirname(__file__), "slurpp_sales.db")
        )

        print("\n✅ Agent initialized with demo preferences:")
        print(f"   Location: {demo_prefs.location}")
        print(f"   Preferred Channels: {', '.join(demo_prefs.preferred_channels)}")
        print(f"   Preferred Regions: {', '.join(demo_prefs.preferred_regions)}")

    def run_demo_query(self, query: str, description: str, pause: int = 2):
        """Run a single demo query with explanation."""
        print("\n" + "─" * 70)
        print(f"📝 Demo Scenario: {description}")
        print("─" * 70)
        print(f'\n💬 Query: "{query}"')
        print()

        time.sleep(pause)

        try:
            self.agent.process_query(query)
        except Exception as e:
            print(f"\n❌ Error in demo: {e}")

        print(f"\n{'─' * 70}")
        input("\nPress Enter to continue to next demo...")

    def run_full_demo(self):
        """Run the complete demo sequence."""
        self.setup()

        demos = [
            {
                "query": "What are the total sales by region?",
                "description": "Simple Aggregation - Testing basic SQL generation",
                "pause": 1,
            },
            {
                "query": "What about just the South region?",
                "description": "Context-Aware Follow-up - Using conversation history",
                "pause": 1,
            },
            {
                "query": "Show me the top 5 performing channels",
                "description": "Ranking Query - Testing ORDER BY and LIMIT",
                "pause": 1,
            },
            {
                "query": "How is online delivery performing?",
                "description": "Using User Preferences - Automatically applies preferred channel",
                "pause": 1,
            },
            {
                "query": "Give me weekly sales trends",
                "description": "Time-Series Analysis - Testing date grouping",
                "pause": 1,
            },
            {
                "query": "Compare sales between retail and online",
                "description": "Comparison Query - Multi-channel analysis",
                "pause": 1,
            },
            {
                "query": "What's the average sales per location in Bengaluru?",
                "description": "Location-Specific + Aggregation - Using preference location",
                "pause": 1,
            },
        ]

        print("\n" + "=" * 70)
        print(f"🎯 Running {len(demos)} demo scenarios...")
        print("=" * 70)

        for i, demo in enumerate(demos, 1):
            print(f"\n\n{'=' * 70}")
            print(f"Demo {i}/{len(demos)}")
            print(f"{'=' * 70}")

            self.run_demo_query(
                query=demo["query"],
                description=demo["description"],
                pause=demo.get("pause", 2),
            )

        # Final summary
        print("\n\n" + "=" * 70)
        print("🎉 DEMO COMPLETE!")
        print("=" * 70)
        print("\n📊 Demo Summary:")
        print(f"   • Queries processed: {len(demos)}")
        print(
            f"   • Conversation turns in memory: {len(self.agent.memory.conversation_history)}"
        )
        print(f"   • Facts stored: {len(self.agent.memory.facts)}")

        print("\n💡 What you saw:")
        print("   ✅ Perception Layer - Extracting entities and intent")
        print("   ✅ Memory Layer - Maintaining conversation context")
        print("   ✅ Decision Layer - Generating context-aware SQL")
        print("   ✅ Action Layer - Executing queries safely")
        print("   ✅ User Preferences - Personalizing responses")

        print("\n📚 Next Steps:")
        print("   • Run 'python main.py' for interactive mode")
        print("   • Check 'history' command to see conversation context")
        print("   • Try your own queries!")
        print("   • Review the code to understand each layer")

        print("\n" + "=" * 70)

    def interactive_menu(self):
        """Show interactive menu for demo options."""
        print("\n" + "=" * 70)
        print("🎬 DEMO MENU")
        print("=" * 70)
        print("\nChoose a demo mode:")
        print("  1. Full automated demo (all scenarios)")
        print("  2. Single query demo (choose your own)")
        print("  3. Layer-by-layer walkthrough")
        print("  4. Exit to main agent")
        print()

        choice = input("Enter your choice (1-4): ").strip()

        if choice == "1":
            self.run_full_demo()
        elif choice == "2":
            self.custom_query_demo()
        elif choice == "3":
            self.layer_walkthrough()
        elif choice == "4":
            print("\n🚀 Starting main agent...")
            return False
        else:
            print("Invalid choice. Please try again.")
            return self.interactive_menu()

        return True

    def custom_query_demo(self):
        """Run a single custom query as demo."""
        self.setup()
        print("\n" + "─" * 70)
        query = input("Enter your demo query: ").strip()
        if query:
            self.run_demo_query(query, "Custom Query Demo", pause=0)

        print("\n" + "=" * 70)
        again = input("Run another query? (y/N): ").strip().lower()
        if again == "y":
            self.custom_query_demo()

    def layer_walkthrough(self):
        """Detailed walkthrough of each cognitive layer."""
        self.setup()

        print("\n" + "=" * 70)
        print("🧠 COGNITIVE LAYERS WALKTHROUGH")
        print("=" * 70)

        query = "What are the total sales in South region?"

        print(f'\nWe\'ll process this query: "{query}"')
        print("and examine each layer in detail.\n")

        input("Press Enter to start...")

        # Layer 1: Perception
        print("\n" + "─" * 70)
        print("LAYER 1: 👁️  PERCEPTION")
        print("─" * 70)
        print("This layer extracts structured information from user input.")
        print("\nProcessing...")

        perception = self.agent.perception.extract_facts(query)
        print(f"\nExtracted Information:")
        print(f"  • Task: {perception.task}")
        print(f"  • Region: {perception.region}")
        print(f"  • Metric: {perception.metric}")
        print(f"  • Extracted Entities: {perception.extracted_entities}")

        input("\nPress Enter for next layer...")

        # Layer 2: Memory
        print("\n" + "─" * 70)
        print("LAYER 2: 🧠 MEMORY")
        print("─" * 70)
        print("This layer stores facts and retrieves relevant context.")

        print(f"\nCurrent memory state:")
        print(f"  • Conversation turns: {len(self.agent.memory.conversation_history)}")
        print(f"  • Stored facts: {len(self.agent.memory.facts)}")
        print(f"  • User preferences: {self.agent.user_preferences.location}")

        context = self.agent.memory.get_context_string()
        print(f"\nContext for decision-making:")
        print(f"{context[:200]}..." if len(context) > 200 else context)

        input("\nPress Enter for next layer...")

        # Layer 3: Decision
        print("\n" + "─" * 70)
        print("LAYER 3: 🧭 DECISION")
        print("─" * 70)
        print("This layer decides what action to take and generates SQL.")

        print("\nReasoning about the query...")
        decision = self.agent.decision.decide(perception, self.agent.memory, query)

        print(f"\nDecision Output:")
        print(f"  • Action Type: {decision.action_type}")
        print(f"  • Confidence: {decision.confidence:.2f}")
        print(f"  • Reasoning: {decision.reasoning}")
        print(f"\nGenerated SQL:")
        print(f"  {decision.sql_query}")

        input("\nPress Enter for next layer...")

        # Layer 4: Action
        print("\n" + "─" * 70)
        print("LAYER 4: 🎯 ACTION")
        print("─" * 70)
        print("This layer executes the decision and returns results.")

        print("\nExecuting SQL query...")
        action_result = self.agent.action.execute(decision)

        if action_result.success:
            print(f"\n✅ Success!")
            print(f"  • Execution time: {action_result.execution_time:.3f}s")
            print(f"\n{action_result.message}")
        else:
            print(f"\n❌ Error: {action_result.error}")

        # Update memory
        result_summary = self.agent.action.summarize_results(action_result.data)
        self.agent.memory.add_conversation_turn(
            question=query, sql_query=decision.sql_query, result_summary=result_summary
        )

        print("\n" + "=" * 70)
        print("✅ WALKTHROUGH COMPLETE!")
        print("=" * 70)
        print("\nYou've seen how each layer processes information:")
        print("  Perception → Memory → Decision → Action")
        print("\nThis modular design makes the system:")
        print("  • Easy to understand and debug")
        print("  • Simple to test each component")
        print("  • Flexible to extend with new capabilities")
        print("\n" + "=" * 70)


def main():
    """Main demo entry point."""
    print("\n🎬 Welcome to the Slurpp Sales AI Agent Demo!\n")

    demo = DemoRunner()

    print("This demo will help you understand how the agent works.")
    print("\nOptions:")
    print("  • Full demo: See all capabilities automatically")
    print("  • Interactive: Choose what to explore")
    print()

    choice = input("Run full demo? (Y/n): ").strip().lower()

    if choice in ["", "y", "yes"]:
        demo.run_full_demo()
    else:
        demo.interactive_menu()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Demo interrupted. Goodbye!")
    except Exception as e:
        print(f"\n❌ Demo error: {e}")
        print("Please ensure the database exists and .env is configured.")
