"""
Decision-Making Layer: Determines what action to take based on perception and memory.
Implements reasoning logic to decide between query execution, clarification, or error handling.
"""

import logging
import google.generativeai as genai
import json
from typing import Optional
from models import PerceptionOutput, DecisionOutput, LLMResponse
from memory import MemoryLayer

logger = logging.getLogger(__name__)


class DecisionLayer:
    """
    Decides what action to take based on current input and memory context.
    Uses LLM for complex reasoning and query generation.
    """

    def __init__(self, model: genai.GenerativeModel, schema: str):
        self.model = model
        self.schema = schema
        logger.info("Decision Layer initialized")

    def decide(
        self, perception: PerceptionOutput, memory: MemoryLayer, user_question: str
    ) -> DecisionOutput:
        """
        Make a decision on what action to take.

        Args:
            perception: Structured perception output
            memory: Memory layer instance
            user_question: Original user question

        Returns:
            DecisionOutput with action plan
        """
        logger.info(f"Making decision for task: {perception.task}")

        # Check if user is asking for help or unclear
        if self._needs_clarification(user_question, perception):
            return DecisionOutput(
                action_type="clarify",
                message="I'm not sure I understand. Could you please rephrase your question?",
                requires_user_input=True,
                reasoning="Query was ambiguous or unclear",
                confidence=0.3,
            )

        # Get context from memory
        context_string = memory.get_context_string()

        # Generate SQL query using LLM
        llm_response = self._get_sql_from_llm(user_question, context_string)

        if llm_response.error:
            return DecisionOutput(
                action_type="error",
                message=llm_response.error,
                requires_user_input=False,
                reasoning=llm_response.thought,
                confidence=0.9,
            )

        if llm_response.sql_query:
            return DecisionOutput(
                action_type="query",
                sql_query=llm_response.sql_query,
                reasoning=llm_response.thought,
                confidence=0.85,
            )

        # Fallback
        return DecisionOutput(
            action_type="respond",
            message="I couldn't generate a valid query for your request.",
            requires_user_input=False,
            reasoning="No valid SQL query could be constructed",
            confidence=0.5,
        )

    def _needs_clarification(
        self, user_input: str, perception: PerceptionOutput
    ) -> bool:
        """Determine if the query needs clarification."""
        if not user_input or len(user_input.strip()) < 3:
            return True

        # Check for very short, unclear queries
        stripped = user_input.strip().lower()

        # These are standalone unclear utterances
        unclear_standalone = ["?", "what?", "huh?", "help", "idk", "hmm"]
        if stripped in unclear_standalone:
            return True

        # If it's very short AND doesn't seem like a query
        if len(stripped.split()) <= 2 and perception.task == "error":
            return True

        return False

    def _get_sql_from_llm(self, user_question: str, context_string: str) -> LLMResponse:
        """
        Generate SQL query using LLM with context awareness.
        This is the core reasoning engine.
        """
        prompt = f"""
You are a data analyst assistant. Your task is to help users by converting their natural language questions into SQLite queries.
You must follow a strict reasoning process and respond in a specific JSON format.

### Database Schema:
{self.schema}

### Conversation History:
{context_string}

### Instructions:
1.  **Analyze Context**: Review the conversation history. Does the current question reference previous queries or results? (e.g., "What about the South region?" or "Show me more details")
2.  **Think Step-by-Step**: Analyze the user's question to understand the goal. Identify the key metrics, dimensions, and filters required.
3.  **Identify Reasoning Type**: Categorize the user's request (e.g., "Aggregation", "Filtering", "Time-Series", "Comparison", "Follow-up Query").
4.  **Construct the Query**: Based on your analysis, conversation history, and the database schema, build a valid SQLite query.
5.  **Self-Check**: Review your generated query. Does it correctly answer the user's question in context? Is it valid for the given schema? Does it use SQLite functions correctly (e.g., `strftime`)?
6.  **Format Output**: Provide your response as a single JSON object.

### Context-Aware Query Guidelines:
- If the user asks a follow-up question (e.g., "what about online?", "show me just the top 3"), use the previous query as a reference
- If the user asks for "more details" or "drill down", expand on the previous query
- If the user starts a completely new question, treat it independently
- Always indicate in your thought process if you're building on previous context

### Output Format Example:
```json
{{
  "thought": "The user wants to find the total sales for each region. I need to sum the `sales_units` and group the results by the `region` column. I should also order the results to show the highest sales first. The query looks correct.",
  "reasoning_type": "Aggregation",
  "context_used": false,
  "sql_query": "SELECT region, SUM(sales_units) AS total_sales FROM weekly_sales GROUP BY region ORDER BY total_sales DESC;"
}}
```

### Context-Aware Example:
Previous query showed sales by region. User now asks "What about just the South region?"
```json
{{
  "thought": "The user is asking for a follow-up on the previous regional sales query. They want to focus specifically on the South region. I'll modify the previous aggregation to filter for South region only.",
  "reasoning_type": "Follow-up Query - Filtering",
  "context_used": true,
  "sql_query": "SELECT region, SUM(sales_units) AS total_sales FROM weekly_sales WHERE region = 'South' GROUP BY region;"
}}
```

### Fallback Mechanism:
If the question is ambiguous, unclear, or cannot be answered with the provided schema, respond with an error message in the JSON format.
Example:
```json
{{
  "thought": "The user is asking about profit margins, but there is no profit or cost data in the schema. I cannot answer this question.",
  "error": "I'm sorry, I cannot answer questions about profit margins as the database only contains sales unit data.",
  "context_used": false
}}
```

### Current User Question:
{user_question}

### Your JSON Response:
"""

        try:
            response = self.model.generate_content(prompt)
            cleaned_response = (
                response.text.strip().replace("```json", "").replace("```", "")
            )
            llm_data = json.loads(cleaned_response)

            return LLMResponse(**llm_data)

        except json.JSONDecodeError as e:
            logger.error(f"Failed to decode LLM JSON response: {e}")
            logger.error(f"Raw response: {response.text}")
            return LLMResponse(
                thought="JSON parsing failed",
                reasoning_type="Error",
                error="Failed to parse LLM response",
            )
        except Exception as e:
            logger.error(f"Error calling LLM: {e}")
            return LLMResponse(
                thought=str(e), reasoning_type="Error", error=f"LLM error: {str(e)}"
            )
