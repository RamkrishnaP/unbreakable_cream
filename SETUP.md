# 🚀 Detailed Setup Guide - Slurpp Sales AI Agent

This guide will walk you through setting up the Slurpp Sales AI Agent from scratch.

## ⚙️ Prerequisites

Before you begin, ensure you have:

1. **Python 3.8 or higher**
   ```bash
   python --version  # Should show 3.8+
   ```

2. **pip (Python package installer)**
   ```bash
   pip --version
   ```

3. **Google Gemini API Key**
   - Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Sign in with your Google account
   - Click "Create API Key"
   - Copy the key (you'll need it in step 4)

4. **Git (optional, for cloning)**
   ```bash
   git --version
   ```

## 📥 Installation Steps

### Step 1: Get the Code

**Option A: Clone from GitHub**
```bash
git clone https://github.com/yourusername/slurpp-sales-agent.git
cd slurpp-sales-agent
```

**Option B: Download ZIP**
- Download the ZIP file from GitHub
- Extract it
- Navigate to the folder:
  ```bash
  cd slurpp-sales-agent
  ```

### Step 2: Create Virtual Environment (Recommended)

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**On Windows:**
```cmd
python -m venv venv
venv\Scripts\activate
```

You should see `(venv)` in your terminal prompt.

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- `google-generativeai` - Gemini API client
- `pandas` - Data manipulation
- `python-dotenv` - Environment variable management
- `pydantic` - Data validation
- Additional development tools

### Step 4: Configure Environment Variables

1. **Copy the example environment file:**
   ```bash
   cp .env.example .env
   ```

2. **Edit `.env` file:**
   ```bash
   # On macOS/Linux
   nano .env

   # On Windows
   notepad .env
   ```

3. **Add your Gemini API key:**
   ```env
   GOOGLE_API_KEY=AIzaSy...your_actual_api_key_here...
   ```

4. **Save and close the file**
   - In nano: `Ctrl+X`, then `Y`, then `Enter`
   - In notepad: `File > Save`

### Step 5: Generate Sample Data

Run the data generation script to create the database:

```bash
python generate_data.py
```

You should see output like:
```
INFO - Starting data generation...
INFO - Database and schema created
INFO - Generated 6240 sales records
INFO - Total records: 6240
INFO - Sales by region:
  South: 1,458,230 units
  North: 1,398,450 units
  ...
✅ Data generation complete!
```

This creates `slurpp_sales.db` with one year of sample sales data.

### Step 6: Verify Installation

Run a quick test:

```bash
python test_agent.py
```

If all tests pass, you're ready to go! ✅

## 🎮 Running the Agent

### Start the Interactive Agent

```bash
python main.py
```

### First Run - Setting Preferences

The agent will ask for your preferences:

```
📍 Your preferred location: Bengaluru
📊 Which channels are you most interested in?: Online Delivery
🗺️  Which regions are you most interested in?: South
📈 What metrics do you care about most?: total_sales, trends
```

> **Tip:** You can press Enter to skip any question!

### Try Some Queries

1. **Simple aggregation:**
   ```
   💬 Your question: What are the total sales by region?
   ```

2. **Follow-up question:**
   ```
   💬 Your question: What about just the South region?
   ```

3. **Time-based analysis:**
   ```
   💬 Your question: Show me weekly sales trends
   ```

4. **Using preferences:**
   ```
   💬 Your question: How is online delivery performing?
   ```
   (It automatically uses your preferred channel!)

## 🔧 Troubleshooting

### Issue: "GOOGLE_API_KEY not found"

**Solution:** Check your `.env` file:
```bash
cat .env  # On macOS/Linux
type .env  # On Windows
```

Make sure it contains:
```env
GOOGLE_API_KEY=your_actual_key
```

### Issue: "Database file not found"

**Solution:** Run the data generator:
```bash
python generate_data.py
```

### Issue: "ModuleNotFoundError: No module named 'X'"

**Solution:** Install dependencies again:
```bash
pip install -r requirements.txt
```

Make sure you're in the virtual environment (you should see `(venv)` in your prompt).

### Issue: API Rate Limiting

**Solution:** The free tier of Gemini API has limits. If you hit them:
1. Wait a few minutes
2. Consider upgrading to a paid tier
3. Reduce query frequency

### Issue: "JSON decode error"

**Solution:** This can happen if the LLM returns malformed JSON. The agent should handle this gracefully with a fallback. If it persists:
1. Check your API key is valid
2. Try a different model in `main.py`:
   ```python
   self.model = genai.GenerativeModel('gemini-pro')  # Try different model
   ```

## 📊 Understanding the Output

When you ask a question, you'll see the cognitive pipeline in action:

```
────────────────────────────────────────────────────────────
🧠 Processing through cognitive layers...
────────────────────────────────────────────────────────────

👁️  [Perception Layer] Understanding input...
🧠 [Memory Layer] Retrieving context...
   Found 1 relevant memories
🧭 [Decision Layer] Deciding action...
   💭 Reasoning: User wants aggregated sales by region
   📝 Generated SQL: SELECT region, SUM(sales_units) AS total_sales...
🎯 [Action Layer] Executing...

────────────────────────────────────────────────────────────
✅ Success!
⏱️  Execution time: 0.042s

Found 4 result(s)
────────────────────────────────────────────────────────────
region    total_sales
South     1458230
North     1398450
West      1256340
East      1127210
────────────────────────────────────────────────────────────
```

## 🎯 Next Steps

1. **Explore the code**: Start with `main.py` and trace through the layers
2. **Add custom tools**: Extend `mcp_server.py` with your own tools
3. **Modify preferences**: Try different preference combinations
4. **Test edge cases**: Ask ambiguous questions to see how it handles them
5. **Extend the schema**: Add more tables to the database

## 📚 Advanced Configuration

### Custom Model Selection

Edit `main.py`:
```python
self.model = genai.GenerativeModel('gemini-2.0-flash-exp')  # Current
# OR
self.model = genai.GenerativeModel('gemini-pro')  # Alternative
```

### Adjust Memory Size

Edit `main.py`:
```python
MAX_HISTORY_TURNS = 5  # Change to keep more/less history
```

### Enable Debug Logging

Edit `main.py`:
```python
logging.basicConfig(
    level=logging.DEBUG,  # Changed from INFO
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

## 🐛 Debugging Tips

1. **Check logs**: The agent logs extensively. Look for ERROR or WARNING messages.

2. **Use debug mode**: Set logging to DEBUG to see detailed execution flow.

3. **Test layers independently**: Use `test_agent.py` to test each layer.

4. **Inspect database**: Use SQLite tools to verify data:
   ```bash
   sqlite3 slurpp_sales.db
   sqlite> SELECT * FROM weekly_sales LIMIT 5;
   ```

5. **Check Pydantic validation**: Validation errors will show exactly what's wrong with your data structures.

## 💡 Pro Tips

- **Use `history` command** to see what context the agent is using
- **Clear conversation** with `clear` if you want to start fresh
- **Check available tools** with `tools` to see what MCP capabilities exist
- **Press Ctrl+C** for emergency exit (better than closing terminal)
- **Keep your API key secure** - never commit `.env` to Git!

## ✅ Verification Checklist

Before reporting issues, verify:

- [ ] Python 3.8+ installed
- [ ] Virtual environment activated
- [ ] All dependencies installed (`pip list` shows required packages)
- [ ] `.env` file exists with valid API key
- [ ] `slurpp_sales.db` exists
- [ ] Tests pass (`python test_agent.py`)
- [ ] Can run `python main.py` without errors

## 🆘 Getting Help

If you're still stuck:

1. Check the error message carefully
2. Search for the error in the documentation
3. Review `README.md` for additional context
4. Check if the issue is with the API (visit Google AI Studio status page)
5. Create an issue on GitHub with:
   - Your Python version
   - Full error message
   - Steps to reproduce
   - What you've tried

---

Happy coding! 🚀
