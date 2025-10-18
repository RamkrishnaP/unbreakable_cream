# 🏗️ System Architecture - Slurpp Sales AI Agent

This document provides a deep dive into the architectural design of the Slurpp Sales AI Agent.

## 📐 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                           │
│                    (Command Line Interface)                       │
└─────────────────────────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                      MAIN ORCHESTRATOR                           │
│                        (main.py)                                 │
│  • Manages cognitive pipeline flow                              │
│  • Coordinates between layers                                   │
│  • Handles user session and preferences                         │
└─────────────────────────────────────────────────────────────────┘
                                 │
                    ┌────────────┴────────────┐
                    ▼                         ▼
┌──────────────────────────────┐  ┌──────────────────────────────┐
│   COGNITIVE LAYERS (4)       │  │     SUPPORTING SYSTEMS       │
│                              │  │                              │
│  1. Perception Layer   👁️   │  │  • Pydantic Models          │
│  2. Memory Layer       🧠    │  │  • MCP Server               │
│  3. Decision Layer     🧭    │  │  • Logging System           │
│  4. Action Layer       🎯    │  │  • Database (SQLite)        │
└──────────────────────────────┘  └──────────────────────────────┘
```

## 🧩 Component Breakdown

### 1. Cognitive Layers

#### 👁️ Perception Layer (`perception.py`)

**Responsibility**: Input Understanding

**Input**: Raw user text query
**Output**: Structured `PerceptionOutput` object

**Key Operations**:
1. Entity Extraction (channel, region, location, metric)
2. Intent Classification (query, analyze, compare, etc.)
3. Context Application (user preferences)
4. Complexity Assessment (simple/medium/complex)

**Data Flow**:
```
User Query → LLM Extraction → JSON Parsing → Pydantic Validation → PerceptionOutput
```

**Example**:
```python
Input: "What are online sales in South?"
Output: PerceptionOutput(
    task="query",
    channel="Online Delivery",
    region="South",
    metric="sales"
)
```

---

#### 🧠 Memory Layer (`memory.py`)

**Responsibility**: Context Management

**Components**:
- **Short-term Memory**: Conversation history (last N turns)
- **Long-term Memory**: User preferences, important facts
- **Working Memory**: Current context for decision-making

**Key Operations**:
1. Store conversation turns
2. Recall relevant context
3. Format history for LLM prompts
4. Manage memory persistence

**Memory Structure**:
```
MemoryLayer
├── conversation_history: List[ConversationTurn]
│   ├── question
│   ├── sql_query
│   ├── result_summary
│   └── timestamp
├── facts: List[MemoryItem]
│   ├── fact
│   ├── importance (0.0-1.0)
│   └── source
└── user_preferences: UserPreferences
    ├── location
    ├── preferred_channels
    ├── preferred_regions
    └── favorite_metrics
```

**Context Retrieval Algorithm**:
```python
def recall(query: str, top_k: int = 3):
    1. Tokenize query into keywords
    2. For each fact in memory:
        a. Calculate keyword overlap
        b. Weight by importance score
    3. Sort by relevance score
    4. Return top_k relevant facts
```

---

#### 🧭 Decision Layer (`decision.py`)

**Responsibility**: Action Planning

**Input**: PerceptionOutput + Memory context
**Output**: DecisionOutput with action plan

**Decision Types**:
- `query`: Execute SQL query
- `clarify`: Ask for more information
- `respond`: Provide direct response
- `error`: Handle error condition

**LLM Prompt Structure**:
```
System Instructions
├── Database Schema
├── Conversation History
├── Context-Aware Guidelines
├── Output Format Requirements
└── Fallback Mechanisms
```

**Reasoning Process** (as per assignment requirements):
1. Analyze context from memory
2. Think step-by-step about user intent
3. Identify reasoning type (aggregation, filtering, etc.)
4. Construct SQL query
5. Self-check query validity
6. Format as JSON response

**JSON Response Schema**:
```json
{
  "thought": "Step-by-step reasoning",
  "reasoning_type": "Aggregation|Filtering|...",
  "context_used": true|false,
  "sql_query": "SELECT ...",
  "error": "Error message (if any)"
}
```

---

#### 🎯 Action Layer (`action.py`)

**Responsibility**: Execution

**Input**: DecisionOutput
**Output**: ActionResult with execution outcome

**Safety Mechanisms**:
1. **SQL Injection Prevention**: Only SELECT queries allowed
2. **Query Validation**: Syntax checking before execution
3. **Error Handling**: Graceful failure with user-friendly messages
4. **Result Formatting**: Pretty-printed output

**Execution Flow**:
```
DecisionOutput → Safety Check → Execute Query → Format Results → ActionResult
```

**Result Summarization**:
- Small results (≤3 rows): Full data
- Large results (>3 rows): Summary statistics
- Used for memory storage

---

### 2. Supporting Systems

#### 📝 Pydantic Models (`models.py`)

**Purpose**: Type-safe data structures

**Model Hierarchy**:
```
BaseModel (Pydantic)
├── UserPreferences
├── PerceptionOutput
├── MemoryItem
├── ConversationTurn
├── LLMResponse
├── DecisionOutput
├── ActionResult
├── QueryAnalysis
├── MCPToolCall
└── MCPToolResponse
```

**Benefits**:
- Runtime validation
- Automatic serialization/deserialization
- Type hints for IDE support
- Self-documenting code

**Example Validation**:
```python
# This will raise ValidationError
MemoryItem(fact="test", importance=1.5)  # importance must be 0.0-1.0

# This is valid
MemoryItem(fact="test", importance=0.8)
```

---

#### 🔧 MCP Server (`mcp_server.py`)

**Purpose**: Standardized tool interfaces

**Architecture**:
```
MCPServer
├── Tool Registry
│   ├── query_sales_data
│   ├── get_sales_summary
│   ├── get_top_performers
│   └── analyze_trends
├── Tool Schemas
└── Execution Handlers
```

**Tool Interface**:
```python
MCPToolCall(
    tool_name="get_sales_summary",
    arguments={"region": "South"}
)
↓
MCPToolResponse(
    tool_name="get_sales_summary",
    result={...},
    success=True
)
```

**Why MCP?**
- Standardization across AI systems
- Easy to add new tools
- Clear separation of concerns
- Testable in isolation

---

## 🔄 Data Flow Diagrams

### Complete Request Flow

```
User Input
    │
    ▼
┌─────────────────┐
│ Main.py         │ ◄── Orchestrator
└─────────────────┘
    │
    ▼
┌─────────────────┐
│ Perception      │ ◄── Extract entities
│ Layer           │
└─────────────────┘
    │
    ├──────► PerceptionOutput (Pydantic validated)
    │
    ▼
┌─────────────────┐
│ Memory Layer    │ ◄── Retrieve context
│                 │
└─────────────────┘
    │
    ├──────► Context String
    │
    ▼
┌─────────────────┐
│ Decision Layer  │ ◄── Generate SQL + Plan
│                 │
└─────────────────┘
    │
    ├──────► DecisionOutput (Pydantic validated)
    │
    ▼
┌─────────────────┐
│ Action Layer    │ ◄── Execute query
│                 │
└─────────────────┘
    │
    ├──────► ActionResult (Pydantic validated)
    │
    ▼
┌─────────────────┐
│ Memory Layer    │ ◄── Store result
│ (update)        │
└─────────────────┘
    │
    ▼
Display to User
```

### Context-Aware Follow-up Flow

```
First Query: "What are sales by region?"
    │
    ▼
[Perception + Decision + Action + Result]
    │
    ├──────► Stored in Memory
    │
Follow-up: "What about just South?"
    │
    ▼
Perception Layer
    │ (detects incomplete query)
    ▼
Memory Layer
    │ (retrieves previous query context)
    ▼
Decision Layer
    │ (builds on previous SQL)
    │ "context_used": true
    ▼
SQL: SELECT ... WHERE region='South'
```

## 🎨 Design Patterns

### 1. **Layer Pattern**
Each cognitive layer is independent and testable.

```python
class CognitiveLayer:
    def process(self, input_data) -> output_data:
        # Each layer has clear input/output
        pass
```

### 2. **Strategy Pattern**
Different reasoning strategies in Decision Layer:
- Aggregation
- Filtering
- Time-series
- Comparison
- Follow-up

### 3. **Repository Pattern**
Memory Layer acts as repository for conversation data.

### 4. **Facade Pattern**
Main orchestrator provides simple interface to complex subsystems.

### 5. **Observer Pattern**
Logging system observes all layer operations.

## 🔐 Security Considerations

### SQL Injection Prevention
```python
# ✅ Safe - Only SELECT allowed
if not query.upper().startswith("SELECT"):
    raise SecurityError("Only SELECT queries allowed")

# ✅ Safe - Parameterized queries
cursor.execute("SELECT * FROM table WHERE id=?", (user_id,))

# ❌ Unsafe - Never done
cursor.execute(f"SELECT * FROM table WHERE id={user_input}")
```

### API Key Management
```python
# ✅ Good - Environment variables
api_key = os.getenv("GOOGLE_API_KEY")

# ❌ Bad - Hardcoded
api_key = "AIzaSy..."  # Never do this!
```

## 📊 Performance Characteristics

### Time Complexity

| Operation | Complexity | Notes |
|-----------|-----------|-------|
| Perception extraction | O(n) | n = input length, LLM call |
| Memory recall | O(m*k) | m = memory size, k = query keywords |
| Decision making | O(n) | LLM call |
| Action execution | O(r) | r = result set size |

### Space Complexity

| Component | Space | Limit |
|-----------|-------|-------|
| Conversation history | O(k) | k = max_turns (default 5) |
| Facts storage | O(n) | n = number of facts stored |
| Query results | O(r) | r = rows returned |

### Optimization Opportunities
1. **Vector Database**: Replace keyword-based memory recall with semantic search
2. **Caching**: Cache frequent queries
3. **Batch Processing**: Process multiple queries in parallel
4. **Streaming**: Stream large results instead of loading all at once

## 🧪 Testing Strategy

### Unit Tests
Each layer tested independently:
```python
def test_perception_extraction():
    perception = PerceptionLayer(model, prefs)
    output = perception.extract_facts("What are sales?")
    assert output.task == "query"

def test_memory_recall():
    memory = MemoryLayer()
    memory.store_fact("Apple mentioned")
    facts = memory.recall("Apple")
    assert len(facts) > 0
```

### Integration Tests
Test layer interactions:
```python
def test_full_pipeline():
    # Perception → Memory → Decision → Action
    perception_out = perception.extract_facts(query)
    decision_out = decision.decide(perception_out, memory)
    action_out = action.execute(decision_out)
    assert action_out.success
```

### End-to-End Tests
Test complete user scenarios:
```python
def test_context_aware_followup():
    agent.process("What are sales by region?")
    agent.process("What about South?")  # Should use context
    assert "South" in agent.memory.get_last_query()
```

## 🚀 Deployment Considerations

### Environment Setup
```bash
# Development
python main.py

# Production (with proper logging)
LOGLEVEL=WARNING python main.py

# Docker (future)
docker-compose up
```

### Scaling Options
1. **Horizontal**: Multiple agent instances with shared database
2. **Vertical**: Increase LLM tier for faster responses
3. **Caching**: Redis for frequent queries
4. **Load Balancing**: Distribute user sessions

## 📈 Future Extensions

### Planned Enhancements
1. **Multi-Agent System**: Specialized agents for different domains
2. **Vector Memory**: Semantic search with embeddings
3. **Web Interface**: Streamlit/Gradio UI
4. **Voice Interface**: Speech-to-text integration
5. **Advanced Analytics**: Visualization generation
6. **Multi-Modal**: Image understanding for charts
7. **Proactive Suggestions**: Recommend queries based on context

### Extension Points
- Add new tools to MCP Server
- Implement custom memory strategies
- Create domain-specific perception extractors
- Add new decision strategies
- Integrate external data sources

---

This architecture provides a solid foundation for building sophisticated AI agents that are:
- **Modular**: Each layer is independent
- **Testable**: Easy to verify correctness
- **Extensible**: Simple to add new capabilities
- **Maintainable**: Clear separation of concerns
- **Scalable**: Can grow with requirement
