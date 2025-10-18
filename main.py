"""
Main Agent Orchestration: Integrates all cognitive layers.
Implements the complete agentic workflow with MCP support.
"""

import os
import logging
import google.generativeai as genai
from dotenv import load_dotenv
from pathlib import Path

# Import cognitive layers
from perception import PerceptionLayer
from memory import MemoryLayer
from decision import DecisionLayer
from action import ActionLayer
from mcp_server import MCPServer
from models import UserPreferences

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Configuration
DB_FILE_PATH = os.path.join(os.path.dirname(__file__), "slurpp_sales.db")
MAX_HISTORY_TURNS = 5

# Database Schema
SCHEMA = """
CREATE TABLE weekly_sales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    week_start_date TEXT NOT NULL, -- Format 'YYYY-MM-DD'
    channel TEXT NOT NULL,         -- e.g., 'Retail Store', 'Online Delivery', 'Kiosk/Cart'
    location TEXT NOT NULL,        -- e.g., 'New Delhi', 'Bengaluru'
    region TEXT NOT NULL,          -- e.g., 'North', 'South', 'West', 'East'
    sales_units INTEGER NOT NULL
);
"""


class SlurppSalesAgent:
    """
    Multi-layered agentic system for sales data analysis.
    Implements: Perception → Memory → Decision → Action architecture.
    """

    def __init__(self):
        self.perception: PerceptionLayer = None
        self.memory: MemoryLayer = None
        self.decision: DecisionLayer = None
        self.action: ActionLayer = None
        self.mcp: MCPServer = None
        self.model = None
        self.user_preferences: UserPreferences = None

        self._initialize()

    def _initialize(self):
        """Initialize all components of the agent."""
        logger.info("Initializing Slurpp Sales Agent...")

        # Load environment variables
        load_dotenv()

        # Setup Gemini API
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment variables")

        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel("gemini-2.0-flash-exp")

        # Check database exists
        if not os.path.exists(DB_FILE_PATH):
            raise FileNotFoundError(
                f"Database file '{DB_FILE_PATH}' not found. "
                "Please run 'generate_data.py' first."
            )

        # Initialize MCP Server
        self.mcp = MCPServer(DB_FILE_PATH)

        # Initialize Memory Layer
        self.memory = MemoryLayer(max_turns=MAX_HISTORY_TURNS)

        logger.info("Agent initialization complete")

    def collect_user_preferences(self) -> UserPreferences:
        """
        Collect user preferences before starting the agentic flow.
        This personalizes the agent's behavior.
        """
        print("\n" + "=" * 60)
        print("🎯 Welcome to Slurpp Sales AI Assistant!")
        print("=" * 60)
        print("\nBefore we begin, let me learn about your preferences...")
        print("(Press Enter to skip any question)\n")

        # Collect preferences
        location = (
            input("📍 Your preferred location (e.g., Bengaluru, Delhi): ").strip()
            or None
        )

        print("\n📊 Available channels: Retail Store, Online Delivery, Kiosk/Cart")
        channels_input = input(
            "Which channels are you most interested in? (comma-separated): "
        ).strip()
        preferred_channels = (
            [c.strip() for c in channels_input.split(",")] if channels_input else []
        )

        print("\n🗺️  Available regions: North, South, East, West")
        regions_input = input(
            "Which regions are you most interested in? (comma-separated): "
        ).strip()
        preferred_regions = (
            [r.strip() for r in regions_input.split(",")] if regions_input else []
        )

        print("\n📈 Common metrics: total_sales, trends, comparisons, top_performers")
        metrics_input = input(
            "What metrics do you care about most? (comma-separated): "
        ).strip()
        favorite_metrics = (
            [m.strip() for m in metrics_input.split(",")] if metrics_input else []
        )

        # Create UserPreferences object
        prefs = UserPreferences(
            location=location,
            preferred_channels=preferred_channels,
            preferred_regions=preferred_regions,
            favorite_metrics=favorite_metrics,
            timezone="Asia/Kolkata",  # Default for Indian users
        )

        print("\n✅ Preferences saved!")
        print(f"\nYour profile: {prefs.model_dump()}\n")

        return prefs

    def start(self):
        """Start the interactive agent session."""
        # Collect user preferences FIRST
        self.user_preferences = self.collect_user_preferences()

        # Store preferences in memory
        self.memory.set_user_preferences(self.user_preferences)

        # Initialize Perception Layer with user preferences
        self.perception = PerceptionLayer(self.model, self.user_preferences)

        # Initialize Decision Layer
        self.decision = DecisionLayer(self.model, SCHEMA)

        # Initialize Action Layer
        self.action = ActionLayer(DB_FILE_PATH)

        # Store initial facts about user preferences
        if self.user_preferences.location:
            self.memory.store_fact(
                f"User is located in {self.user_preferences.location}",
                importance=0.9,
                source="user_preferences",
            )

        if self.user_preferences.preferred_channels:
            self.memory.store_fact(
                f"User prefers channels: {', '.join(self.user_preferences.preferred_channels)}",
                importance=0.8,
                source="user_preferences",
            )

        # Print welcome and instructions
        print("=" * 60)
        print("🤖 Agent initialized with your preferences!")
        print("=" * 60)
        print("\n💡 Features:")
        print("  • Context-aware follow-up questions")
        print("  • Personalized based on your preferences")
        print("  • MCP-powered tools for advanced analytics")
        print("\n📝 Commands:")
        print("  • 'exit' or 'quit' - End session")
        print("  • 'clear' - Reset conversation history")
        print("  • 'history' - View conversation context")
        print("  • 'prefs' - View your preferences")
        print("  • 'tools' - List available MCP tools")
        print()

        # Main interaction loop
        self.run_loop()

    def run_loop(self):
        """Main interaction loop implementing the cognitive pipeline."""
        while True:
            try:
                user_input = input("\n💬 Your question: ").strip()

                # Handle special commands
                if user_input.lower() in ["exit", "quit"]:
                    print(
                        "\n👋 Goodbye! Thank you for using Slurpp Sales AI Assistant."
                    )
                    break

                if user_input.lower() == "clear":
                    self.memory.clear_conversation()
                    print("\n🗑️  Conversation history cleared.")
                    continue

                if user_input.lower() == "history":
                    print("\n📜 Conversation History:")
                    print(self.memory.get_context_string())
                    continue

                if user_input.lower() == "prefs":
                    print("\n⚙️  Your Preferences:")
                    print(self.user_preferences.model_dump_json(indent=2))
                    continue

                if user_input.lower() == "tools":
                    print("\n🔧 Available MCP Tools:")
                    for tool in self.mcp.list_tools():
                        print(f"\n  • {tool['name']}")
                        print(f"    {tool['description']}")
                        print(f"    Parameters: {tool['parameters']}")
                    continue

                if not user_input:
                    print("Please enter a question.")
                    continue

                # Execute cognitive pipeline
                self.process_query(user_input)

            except KeyboardInterrupt:
                print("\n\n👋 Session interrupted. Goodbye!")
                break
            except Exception as e:
                logger.error(f"Error in main loop: {e}", exc_info=True)
                print(f"\n❌ An error occurred: {e}")

    def process_query(self, user_input: str):
        """
        Process a user query through the cognitive pipeline.

        Pipeline: Perception → Memory → Decision → Action
        """
        print(f"\n{'─' * 60}")
        print("🧠 Processing through cognitive layers...")
        print(f"{'─' * 60}")

        # LAYER 1: PERCEPTION
        print("\n👁️  [Perception Layer] Understanding input...")
        perception = self.perception.extract_facts(user_input)
        logger.info(f"Perception: {perception.model_dump()}")

        # LAYER 2: MEMORY (Context Retrieval)
        print("🧠 [Memory Layer] Retrieving context...")
        relevant_facts = self.memory.recall(user_input)
        if relevant_facts:
            print(f"   Found {len(relevant_facts)} relevant memories")

        # LAYER 3: DECISION
        print("🧭 [Decision Layer] Deciding action...")
        decision = self.decision.decide(perception, self.memory, user_input)
        logger.info(f"Decision: {decision.model_dump()}")
        print(f"   💭 Reasoning: {decision.reasoning}")

        if decision.sql_query:
            print(f"   📝 Generated SQL: {decision.sql_query}")

        # LAYER 4: ACTION
        print("🎯 [Action Layer] Executing...")
        action_result = self.action.execute(decision)

        # Display results
        print(f"\n{'─' * 60}")
        if action_result.success:
            print("✅ Success!")
            if action_result.execution_time:
                print(f"⏱️  Execution time: {action_result.execution_time:.3f}s")
            print(f"\n{action_result.message}")
        else:
            print("❌ Error")
            print(f"\n{action_result.message}")
            if action_result.error:
                logger.error(f"Action error: {action_result.error}")
        print(f"{'─' * 60}")

        # Update memory with this interaction
        if action_result.success and action_result.data is not None:
            result_summary = self.action.summarize_results(action_result.data)
        else:
            result_summary = action_result.message

        self.memory.add_conversation_turn(
            question=user_input,
            sql_query=decision.sql_query,
            result_summary=result_summary,
            context_used=decision.reasoning.lower().find("context") != -1,
        )


def main():
    """Main entry point."""
    try:
        agent = SlurppSalesAgent()
        agent.start()
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        print(f"\n❌ Fatal error: {e}")
        print("Please check the logs for details.")


if __name__ == "__main__":
    main()
