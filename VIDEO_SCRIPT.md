# 🎥 YouTube Video Script - Slurpp Sales AI Agent Demo

## Video Information
- **Target Length**: 5-8 minutes
- **Target Audience**: Course instructor, students, technical recruiters
- **Goal**: Demonstrate the 4-layer cognitive architecture and key features

---

## 📝 Script Outline

### Scene 1: Introduction (30 seconds)

**[Screen: Terminal with welcome banner]**

**Narration:**
> "Hello! Today I'm going to demonstrate my implementation of a multi-layered agentic AI system for the Slurpp Sales AI Agent assignment. This project showcases a complete cognitive architecture with 4 distinct layers: Perception, Memory, Decision, and Action, plus MCP integration for standardized tool interfaces."

**Visuals:**
- Show project folder structure
- Quick glimpse of GitHub repo README

---

### Scene 2: Architecture Overview (45 seconds)

**[Screen: Share ARCHITECTURE.md or diagram]**

**Narration:**
> "The system follows a cognitive architecture pattern where data flows through four specialized layers. First, the Perception layer understands user input and extracts entities. The Memory layer maintains conversation context. The Decision layer generates SQL queries using an LLM with context-awareness. Finally, the Action layer executes queries safely and returns results."

**Visuals:**
- Show architecture diagram
- Highlight each layer
- Show file structure (perception.py, memory.py, decision.py, action.py)

**On-screen text:**
```
👁️  Perception → 🧠 Memory → 🧭 Decision → 🎯 Action
```

---

### Scene 3: Pydantic Models (30 seconds)

**[Screen: Open models.py]**

**Narration:**
> "All data structures use Pydantic for type safety and validation. This ensures clean, validated data flows between layers and catches errors at runtime. For example, here's the PerceptionOutput model that structures extracted information from user queries."

**Visuals:**
- Scroll through models.py
- Highlight key models:
  - UserPreferences
  - PerceptionOutput
  - DecisionOutput
  - ActionResult

---

### Scene 4: User Preference Collection (45 seconds)

**[Screen: Run `python main.py`]**

**Narration:**
> "Before the agentic flow starts, the system collects user preferences. This is a key requirement - personalizing the agent's behavior based on user context. Let me enter some preferences now."

**Visuals:**
- Show preference collection:
  ```
  📍 Your preferred location: Bengaluru
  📊 Which channels: Online Delivery
  🗺️  Which regions: South
  📈 What metrics: total_sales, trends
  ```
- Show preferences being stored in memory

**On-screen text:**
```
✅ Requirement: Collect preferences BEFORE agentic flow
```

---

### Scene 5: Simple Query Demo (1 minute)

**[Screen: Agent running]**

**Narration:**
> "Let's start with a simple query. Watch how each cognitive layer processes the request step by step."

**Action:**
```
💬 Your question: What are the total sales by region?
```

**Narration (while showing output):**
> "The Perception layer extracts 'region' and 'total_sales' as key entities. The Memory layer retrieves any relevant context - in this case, none yet. The Decision layer generates SQL with reasoning, and the Action layer executes it safely, returning formatted results."

**Visuals:**
- Show each layer's output:
  ```
  👁️  [Perception Layer] Understanding input...
  🧠 [Memory Layer] Retrieving context...
  🧭 [Decision Layer] Deciding action...
       💭 Reasoning: User wants aggregated sales by region
       📝 SQL: SELECT region, SUM(sales_units)...
  🎯 [Action Layer] Executing...
  ```
- Highlight the generated SQL
- Show the results table

---

### Scene 6: Context-Aware Follow-up (1.5 minutes)

**[Screen: Continue in same session]**

**Narration:**
> "Now here's where it gets interesting - context-aware conversation. The system maintains memory of previous queries. Watch what happens when I ask a follow-up question."

**Action:**
```
💬 Your question: What about just the South region?
```

**Narration:**
> "Notice that the Memory layer now shows 'Found 1 relevant memories'. The Decision layer recognizes this as a follow-up query and builds on the previous SQL. It sets 'context_used' to true and modifies the query to filter for South region only. This demonstrates the conversation history working correctly."

**Visuals:**
- Highlight memory retrieval message
- Show decision reasoning mentioning "follow-up"
- Show modified SQL with WHERE clause
- Compare with previous query

**On-screen text:**
```
✅ Context-Aware: Builds on previous conversation
```

---

### Scene 7: User Preference Integration (1 minute)

**[Screen: Continue in same session]**

**Narration:**
> "Let's see user preferences in action. I'll ask about online sales without specifying the channel."

**Action:**
```
💬 Your question: Show me weekly sales trends
```

**Narration:**
> "The Perception layer automatically applies my preferred channel 'Online Delivery' from the preferences we set earlier. This personalization happens seamlessly - the system remembers what I care about and filters data accordingly."

**Visuals:**
- Show query being processed
- Highlight preference being applied in decision reasoning
- Show filtered results

**On-screen text:**
```
✅ Personalization: Uses stored preferences automatically
```

---

### Scene 8: Special Commands (30 seconds)

**[Screen: Agent interface]**

**Narration:**
> "The system includes several utility commands. 'history' shows the conversation context, 'prefs' displays stored preferences, 'tools' lists available MCP tools, and 'clear' resets the conversation."

**Action:**
```
💬 Your question: history
```

**Visuals:**
- Show conversation history output
- Briefly show 'tools' command
- Show MCP tools list

---

### Scene 9: MCP Server Demonstration (1 minute)

**[Screen: Open mcp_server.py briefly, then back to agent]**

**Narration:**
> "The MCP Server provides standardized tool interfaces following the Model Context Protocol. It offers tools like get_sales_summary, get_top_performers, and analyze_trends. Each tool has a clear schema and handler. This makes the system extensible - new tools can be added without modifying core agent logic."

**Visuals:**
- Show MCP server code structure
- Show registered tools in code
- Demonstrate a tool (if time permits)

**On-screen text:**
```
✅ MCP: Standardized tool interfaces
```

---

### Scene 10: Prompt Test Compliance (45 seconds)

**[Screen: Open decision.py, show prompt]**

**Narration:**
> "The system implements the exact prompt structure from the assignment requirements. The prompt includes database schema, conversation history, context-aware guidelines, and requires JSON-formatted responses with specific fields: thought, reasoning_type, context_used, and sql_query. The fallback mechanism handles unclear queries by returning error messages."

**Visuals:**
- Scroll through the prompt in decision.py
- Highlight key sections:
  - Schema
  - Context history
  - JSON format example
  - Fallback mechanism

**On-screen text:**
```
✅ Prompt Test: Follows assignment requirements exactly
```

---

### Scene 11: Code Structure Tour (1 minute)

**[Screen: VS Code or file explorer]**

**Narration:**
> "Let's quickly tour the modular code structure. Each cognitive layer is in its own file with clear responsibilities. The models file contains all Pydantic schemas. The MCP server is separate. The main file orchestrates everything. This modularity makes the code testable, maintainable, and extensible."

**Visuals:**
- Show file structure
- Open each file briefly:
  - perception.py
  - memory.py
  - decision.py
  - action.py
  - models.py
  - mcp_server.py
  - main.py

**On-screen text:**
```
Files:
✅ 4 Cognitive Layers (separate files)
✅ Pydantic Models
✅ MCP Server
✅ Main Orchestrator
```

---

### Scene 12: Testing (30 seconds)

**[Screen: Run `pytest test_agent.py -v`]**

**Narration:**
> "The system includes comprehensive unit tests for each layer. Tests verify Pydantic model validation, memory operations, and integration between layers. All tests are passing."

**Visuals:**
- Show test execution
- Green checkmarks for passing tests
- Brief code peek at test_agent.py

---

### Scene 13: Documentation (30 seconds)

**[Screen: Show README.md in GitHub or browser]**

**Narration:**
> "The project includes extensive documentation: a detailed README with setup instructions and examples, an ARCHITECTURE document explaining design decisions, a SETUP guide for installation, and a CONTRIBUTING guide for future developers."

**Visuals:**
- Scroll through README
- Show table of contents
- Highlight key sections
- Show GitHub repository layout

**On-screen text:**
```
Documentation:
✅ README.md
✅ ARCHITECTURE.md
✅ SETUP.md
✅ CONTRIBUTING.md
```

---

### Scene 14: Key Features Summary (30 seconds)

**[Screen: Terminal or slides]**

**Narration:**
> "To summarize, this implementation includes all required features: Four modular cognitive layers, user preference collection before the flow starts, Pydantic for type-safe data structures, MCP server for tool interfaces, context-aware conversation with memory management, and the exact prompt structure from the assignment requirements."

**Visuals:**
- Show checklist:

```
✅ 4 Cognitive Layers (Perception, Memory, Decision, Action)
✅ User Preferences Collection (before flow)
✅ Pydantic Models (all I/O validated)
✅ MCP Server (standardized tools)
✅ Context-Aware Conversation
✅ Assignment Prompt Compliance
✅ Modular Architecture
✅ Comprehensive Testing
✅ Full Documentation
```

---

### Scene 15: Conclusion (30 seconds)

**[Screen: GitHub repo or terminal]**

**Narration:**
> "This agentic architecture demonstrates production-ready design principles with clear separation of concerns, type safety, and extensibility. The complete code, documentation, and demo scripts are available in the GitHub repository. Thank you for watching!"

**Visuals:**
- Show GitHub repo URL
- Show final terminal screen with agent ready
- Fade to black

**On-screen text:**
```
GitHub: [your-repo-url]
Documentation: README.md
Demo: python demo.py

Thank you! 🚀
```

---

## 📋 Filming Checklist

### Before Recording
- [ ] Clean terminal (clear history)
- [ ] Set terminal font size to 14-16pt
- [ ] Prepare sample database (run generate_data.py)
- [ ] Test all demo queries work
- [ ] Close unnecessary applications
- [ ] Check audio levels
- [ ] Prepare slide/diagram images if needed

### During Recording
- [ ] Speak clearly and at moderate pace
- [ ] Pause between sections
- [ ] Show visuals for at least 3 seconds each
- [ ] Zoom in on important code sections
- [ ] Use cursor/highlighting to guide viewers

### After Recording
- [ ] Add intro/outro cards
- [ ] Add timestamps in description
- [ ] Add on-screen annotations if needed
- [ ] Check audio quality
- [ ] Render at 1080p minimum

### Video Description Template

```
🤖 Slurpp Sales AI Agent - Cognitive Architecture Demo

This video demonstrates my implementation of a multi-layered AI agent for the [Course Name] assignment.

🏗️ Architecture:
• 4 Cognitive Layers (Perception, Memory, Decision, Action)
• Pydantic for type-safe data structures
• MCP Server for standardized tool interfaces
• Context-aware conversation with memory
• User preference personalization

⏱️ Timestamps:
0:00 Introduction
0:30 Architecture Overview
1:15 Pydantic Models
1:45 User Preference Collection
2:30 Simple Query Demo
3:30 Context-Aware Follow-up
5:00 User Preference Integration
6:00 MCP Server
6:45 Prompt Test Compliance
7:30 Code Structure
8:00 Testing
8:30 Documentation
9:00 Features Summary
9:30 Conclusion

🔗 Links:
GitHub Repository: [your-repo-url]
README: [link]
Documentation: [link]

📚 Technologies:
Python, Pydantic, Google Gemini API, SQLite, MCP

#AI #Agents #Python #LLM #Pydantic #MCP
```

---

## 🎬 Production Tips

1. **Screen Recording**: Use OBS Studio or QuickTime
2. **Audio**: Use a decent microphone, record in quiet environment
3. **Editing**: Use DaVinci Resolve (free) or iMovie
4. **Resolution**: 1920x1080 minimum
5. **Format**: MP4 (H.264)
6. **Length**: 5-10 minutes ideal
7. **Captions**: Auto-generate on YouTube

## ✅ Quality Checklist

- [ ] Audio is clear and audible
- [ ] Screen text is readable (font size 14+)
- [ ] No personal information visible
- [ ] Code is properly highlighted/zoomed
- [ ] Pacing is comfortable
- [ ] All features demonstrated
- [ ] Links in description work
- [ ] Video renders without errors

---

Good luck with your video! 🎥
