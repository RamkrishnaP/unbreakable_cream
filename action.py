"""
Action Layer: Executes decisions by interacting with external systems.
Handles SQL query execution, response formatting, and error handling.
"""

import logging
import sqlite3
import pandas as pd
import time
from typing import Optional
from models import DecisionOutput, ActionResult

logger = logging.getLogger(__name__)


class ActionLayer:
    """
    Executes actions determined by the decision layer.
    Interacts with databases, APIs, and external systems.
    """

    def __init__(self, db_path: str):
        self.db_path = db_path
        logger.info(f"Action Layer initialized with database: {db_path}")

    def execute(self, decision: DecisionOutput) -> ActionResult:
        """
        Execute the decided action.

        Args:
            decision: DecisionOutput from decision layer

        Returns:
            ActionResult with execution outcome
        """
        logger.info(f"Executing action type: {decision.action_type}")

        if decision.action_type == "query":
            return self._execute_query(decision.sql_query)

        elif decision.action_type == "error":
            return ActionResult(
                success=False, message=decision.message, error=decision.message
            )

        elif decision.action_type == "clarify":
            return ActionResult(success=True, message=decision.message, data=None)

        elif decision.action_type == "respond":
            return ActionResult(
                success=True, message=decision.message or "Request processed", data=None
            )

        else:
            return ActionResult(
                success=False,
                message=f"Unknown action type: {decision.action_type}",
                error="Invalid action type",
            )

    def _execute_query(self, sql_query: Optional[str]) -> ActionResult:
        """
        Execute SQL query against the database.

        Args:
            sql_query: SQL query string

        Returns:
            ActionResult with query results
        """
        if not sql_query:
            return ActionResult(
                success=False,
                message="No SQL query provided",
                error="Missing SQL query",
            )

        # Safety check - only allow SELECT queries
        if not sql_query.strip().upper().startswith("SELECT"):
            logger.warning(f"Blocked non-SELECT query: {sql_query}")
            return ActionResult(
                success=False,
                message="Only SELECT queries are allowed for security reasons",
                error="Non-SELECT query attempted",
            )

        logger.info(f"Executing SQL: {sql_query}")
        start_time = time.time()

        try:
            conn = sqlite3.connect(self.db_path)
            df = pd.read_sql_query(sql_query, conn)
            conn.close()

            execution_time = time.time() - start_time

            if df.empty:
                return ActionResult(
                    success=True,
                    data=df,
                    message="Query executed successfully but returned no results",
                    execution_time=execution_time,
                )

            # Format results for display
            result_str = self._format_results(df)

            return ActionResult(
                success=True, data=df, message=result_str, execution_time=execution_time
            )

        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
            return ActionResult(
                success=False, message=f"Database error occurred", error=str(e)
            )

        except Exception as e:
            logger.error(f"Unexpected error during query execution: {e}")
            return ActionResult(
                success=False, message="An unexpected error occurred", error=str(e)
            )

    def _format_results(self, df: pd.DataFrame) -> str:
        """
        Format query results for user-friendly display.

        Args:
            df: pandas DataFrame with results

        Returns:
            Formatted string representation
        """
        row_count = len(df)
        col_count = len(df.columns)

        result_parts = [f"Found {row_count} result(s)\n"]
        result_parts.append("─" * 60)
        result_parts.append(df.to_string(index=False))
        result_parts.append("─" * 60)

        return "\n".join(result_parts)

    def summarize_results(self, df: Optional[pd.DataFrame]) -> str:
        """
        Create a concise summary of query results for memory storage.

        Args:
            df: Query results DataFrame

        Returns:
            Summary string
        """
        if df is None or df.empty:
            return "No results found."

        row_count = len(df)
        col_count = len(df.columns)

        # For small results, include actual data
        if row_count <= 3:
            return f"{row_count} row(s) returned: {df.to_dict('records')}"

        # For larger results, provide summary statistics
        summary_parts = [f"{row_count} rows, {col_count} columns"]
        summary_parts.append(f"Columns: {', '.join(df.columns)}")

        # Add sample of first row for numeric columns
        if row_count > 0:
            summary_parts.append(f"Sample (first row): {df.iloc[0].to_dict()}")

        return "; ".join(summary_parts)

    def execute_tool_action(self, tool_name: str, **kwargs) -> ActionResult:
        """
        Execute MCP tool actions.
        Placeholder for MCP tool integration.

        Args:
            tool_name: Name of the tool to execute
            **kwargs: Tool arguments

        Returns:
            ActionResult with tool execution outcome
        """
        logger.info(f"Executing tool: {tool_name} with args: {kwargs}")

        # This will be expanded with actual MCP tool implementations
        return ActionResult(
            success=True,
            message=f"Tool {tool_name} executed",
            data={"tool": tool_name, "args": kwargs},
        )
