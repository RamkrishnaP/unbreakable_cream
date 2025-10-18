# 🤖 Slurpp Sales AI Agent - Cognitive Architecture Implementation

A sophisticated AI agent built with **4 cognitive layers** (Perception, Memory, Decision, Action) for intelligent sales data analysis, featuring **MCP (Model Context Protocol)** integration and **context-aware conversation**.

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                    User Interface                        │
└─────────────────────────────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────┐
│  👁️ PERCEPTION LAYER (perception.py)                    │
│  • Extracts entities and intent from user input         │
│  • Applies user preferences as context                  │
│  • Uses LLM for structured information extraction       │
└─────────────────────────────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────┐
│  🧠 MEMORY LAYER (memory.py)                            │
│  • Stores conversation history (short-term memory)      │
│  • Maintains user preferences (long-term memory)        │
│  • Provides context retrieval for decision-making       │
└─────────────────────────────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────┐
│  🧭 DECISION LAYER (decision.py)                        │
│  • Reasons about what action to take                    │
│  • Generates SQL queries using LLM                      │
│  • Implements context-aware query construction          │
└─────────────────────────────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────┐
│  🎯 ACTION LAYER (action.py)                            │
│  • Executes SQL queries against database                │
│  • Formats and presents results                         │
│  • Handles errors gracefully                            │
└─────────────────────────────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────┐
│  🔧 MCP SERVER (mcp_server.py)                          │
│  • Provides standardized tool interfaces                │
│  • Offers analytics tools (summaries, trends, etc.)     │
│  • Enables advanced data operations                     │
└─────────────────────────────────────────────────────────┘
```

## 📁 Project Structure

```
slurpp-sales-agent/
│
├── main.py                 # Main orchestration & agent loop
├── perception.py           # Perception cognitive layer
├── memory.py              # Memory cognitive layer
├── decision.py            # Decision-making cognitive layer
├── action.py              # Action execution layer
├── mcp_server.py          # MCP server implementation
├── models.py              # Pydantic data models
│
├── slurpp_sales.db        # SQLite database (generated separately)
├── .env                   # Environment variables (API keys)
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## 🚀 Features

### Core Capabilities
- ✅ **4-Layer Cognitive Architecture**: Modular design with clear separation of concerns
- ✅ **Context-Aware Conversations**: Maintains conversation history for follow-up questions
- ✅ **User Preference Personalization**: Collects and applies user preferences before starting
- ✅ **MCP Integration**: Standardized tool interfaces for extensibility
- ✅ **Type-Safe with Pydantic**: All data structures validated at runtime
- ✅ **Comprehensive Logging**: Debug and trace agent behavior easily

### Cognitive Layer Details

#### 1. 👁️ Perception Layer (`perception.py`)
- **Purpose**: Understand and structure user input
- **Key Functions**:
  - `extract_facts()`: Extracts entities (channel, region, metric, etc.)
  - `analyze_query_complexity()`: Determines if query is simple/medium/complex
- **Pydantic Models**: `PerceptionOutput`

#### 2. 🧠 Memory Layer (`memory.py`)
- **Purpose**: Store and retrieve contextual information
- **Key Functions**:
  - `store_fact()`: Save important facts with importance weights
  - `add_conversation_turn()`: Track conversation history
  - `get_context_string()`: Format history for LLM prompts
  - `recall()`: Retrieve relevant memories for current query
- **Pydantic Models**: `MemoryItem`, `ConversationTurn`, `UserPreferences`

#### 3. 🧭 Decision Layer (`decision.py`)
- **Purpose**: Decide what action to take based on perception and memory
- **Key Functions**:
  - `decide()`: Main reasoning engine
  - `_get_sql_from_llm()`: Generate SQL queries using LLM
  - `_needs_clarification()`: Detect ambiguous queries
- **Pydantic Models**: `DecisionOutput`, `LLMResponse`

#### 4. 🎯 Action Layer (`action.py`)
- **Purpose**: Execute decisions and interact with external systems
- **Key Functions**:
  - `execute()`: Execute decided actions
  - `_execute_query()`: Run SQL queries safely
  - `summarize_results()`: Create concise result summaries
- **Pydantic Models**: `ActionResult`

#### 5. 🔧 MCP Server (`mcp_server.py`)
- **Purpose**: Provide standardized tools following Model Context Protocol
- **Available Tools**:
  - `query_sales_data`: Direct SQL querying
  - `get_sales_summary`: Aggregated statistics
  - `get_top_performers`: Top channels/regions by sales
  - `analyze_trends`: Time-series trend analysis
- **Pydantic Models**: `MCPToolCall`, `MCPToolResponse`

## 🛠️ Setup & Installation

### Prerequisites
- Python 3.8+
- Google Gemini API key
- SQLite database with sales data

### Step 1: Clone and Navigate
```bash
git clone https://github.com/yourusername/slurpp-sales-agent.git
cd slurpp-sales-agent
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Configure Environment
Create a `.env` file in the project root:
```env
GOOGLE_API_KEY=your_gemini_api_key_here
```

### Step 4: Prepare Database
Ensure you have `slurpp_sales.db` in the project directory. If not, run your data generation script:
```bash
python generate_data.py  # Your existing data generation script
```

### Step 5: Run the Agent
```bash
python main.py
```

## 📋 requirements.txt

```txt
google-generativeai>=0.3.0
python-dotenv>=1.0.0
pandas>=2.0.0
pydantic>=2.0.0
```

## 🎯 Usage Examples

### Initial Setup - Collecting Preferences
When you first run the agent, it will ask for your preferences:

```
📍 Your preferred location: Bengaluru
📊 Which channels are you most interested in?: Online Delivery
🗺️  Which regions are you most interested in?: South
📈 What metrics do you care about most?: total_sales, trends
```

These preferences will personalize the agent's responses!

### Example Conversations

#### Simple Query
```
💬 Your question: What are the total sales by region?

[Perception Layer] Understanding input...
[Memory Layer] Retrieving context...
[Decision Layer] Deciding action...
   💭 Reasoning: User wants aggregated sales by region
   📝 Generated SQL: SELECT region, SUM(sales_units) AS total_sales FROM weekly_sales GROUP BY region ORDER BY total_sales DESC;
[Action Layer] Executing...

✅ Success!
Found 4 result(s)
────────────────────────────────────────────────────────────
region    total_sales
South     45230
North     42150
West      38920
East      36450
────────────────────────────────────────────────────────────
```

#### Context-Aware Follow-up
```
💬 Your question: What about just the South region?

[Perception Layer] Understanding input...
[Memory Layer] Retrieving context...
   Found 1 relevant memories
[Decision Layer] Deciding action...
   💭 Reasoning: Follow-up query focusing on South region from previous context
   📝 Generated SQL: SELECT region, SUM(sales_units) AS total_sales FROM weekly_sales WHERE region = 'South' GROUP BY region;
[Action Layer] Executing...

✅ Success!
...
```

#### Using User Preferences
```
💬 Your question: Show me online sales trends

[Perception Layer] Understanding input...
   (Automatically applies preferred channel: Online Delivery)
[Decision Layer] Deciding action...
   💭 Reasoning: User wants trends for their preferred channel
   📝 Generated SQL: SELECT week_start_date, SUM(sales_units) FROM weekly_sales WHERE channel = 'Online Delivery' GROUP BY week_start_date ORDER BY week_start_date;
```

### Special Commands
- `history` - View conversation history
- `clear` - Reset conversation context
- `prefs` - View your stored preferences
- `tools` - List available MCP tools
- `exit` / `quit` - End session

## 🧪 Testing the Prompt

The system includes the exact prompt test from your requirements. The Decision Layer's `_get_sql_from_llm()` method implements this prompt precisely, ensuring:

1. ✅ Context awareness from conversation history
2. ✅ Step-by-step reasoning
3. ✅ Reasoning type categorization
4. ✅ Query construction with self-checking
5. ✅ JSON-formatted responses
6. ✅ Fallback error handling

## 🏆 Key Design Decisions

### Why Pydantic?
- **Type Safety**: Catch errors at runtime with validation
- **Serialization**: Easy conversion to/from JSON for logging
- **Documentation**: Self-documenting code with type hints
- **IDE Support**: Better autocomplete and type checking

### Why MCP (Model Context Protocol)?
- **Standardization**: Consistent tool interfaces
- **Extensibility**: Easy to add new tools
- **Interoperability**: Can work with other MCP-compliant systems
- **Debugging**: Clear separation between tool logic and agent logic

### Why 4 Cognitive Layers?
- **Modularity**: Each layer has a single responsibility
- **Testability**: Easy to test each layer independently
- **Maintainability**: Clear code organization
- **Scalability**: Easy to extend or replace individual layers

## 🔍 Logging & Debugging

The system uses Python's `logging` module extensively. To see detailed logs:

```python
# In main.py, change logging level
logging.basicConfig(
    level=logging.DEBUG,  # Changed from INFO
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

Logs will show:
- Perception extractions
- Memory operations
- Decision reasoning
- SQL execution
- MCP tool calls

## 🚧 Future Enhancements

- [ ] Vector database integration for semantic memory
- [ ] Multi-agent architecture support
- [ ] Web interface with Streamlit/Gradio
- [ ] Advanced visualization generation
- [ ] Export conversation history to JSON/YAML
- [ ] Feedback loop for query refinement
- [ ] Integration with more MCP servers

## 📚 References

- [Anthropic - Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents)
- [Agent Recipes](https://www.agentrecipes.com/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [Model Context Protocol](https://modelcontextprotocol.io/)

## 📝 License

MIT License - feel free to use and modify!

## 👨‍💻 Author

Built with ❤️ for the Agentic AI course assignment

---

**Note**: This implementation demonstrates a production-ready agentic architecture with proper separation of concerns, type safety, and extensibility. Each cognitive layer can be tested, modified, or replaced independently.
