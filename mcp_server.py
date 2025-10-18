"""
MCP Server: Model Context Protocol server for tool integration.
Provides tools for database querying and analytics.
"""

import logging
from typing import Any, Dict, List
from models import MCPToolCall, MCPToolResponse
import sqlite3
import pandas as pd

logger = logging.getLogger(__name__)


class MCPServer:
    """
    MCP Server implementation providing tools for the agent.
    Follows Model Context Protocol for standardized tool interfaces.
    """

    def __init__(self, db_path: str):
        self.db_path = db_path
        self.tools = self._register_tools()
        logger.info(f"MCP Server initialized with {len(self.tools)} tools")

    def _register_tools(self) -> Dict[str, Dict[str, Any]]:
        """Register available tools with their schemas."""
        return {
            "query_sales_data": {
                "description": "Query sales database with SQL",
                "parameters": {
                    "sql_query": "string - SQL SELECT query to execute",
                },
                "handler": self.query_sales_data,
            },
            "get_sales_summary": {
                "description": "Get summary statistics for sales data",
                "parameters": {
                    "channel": "optional string - Sales channel filter",
                    "region": "optional string - Region filter",
                    "start_date": "optional string - Start date (YYYY-MM-DD)",
                    "end_date": "optional string - End date (YYYY-MM-DD)",
                },
                "handler": self.get_sales_summary,
            },
            "get_top_performers": {
                "description": "Get top performing channels/regions",
                "parameters": {
                    "metric": "string - 'channel' or 'region'",
                    "limit": "optional int - Number of top performers (default 5)",
                },
                "handler": self.get_top_performers,
            },
            "analyze_trends": {
                "description": "Analyze sales trends over time",
                "parameters": {
                    "grouping": "string - 'week', 'month', or 'quarter'",
                    "channel": "optional string - Filter by channel",
                    "region": "optional string - Filter by region",
                },
                "handler": self.analyze_trends,
            },
        }

    def list_tools(self) -> List[Dict[str, Any]]:
        """List all available tools."""
        return [
            {
                "name": name,
                "description": tool["description"],
                "parameters": tool["parameters"],
            }
            for name, tool in self.tools.items()
        ]

    def call_tool(self, tool_call: MCPToolCall) -> MCPToolResponse:
        """
        Execute a tool call.

        Args:
            tool_call: MCPToolCall with tool name and arguments

        Returns:
            MCPToolResponse with results
        """
        tool_name = tool_call.tool_name

        if tool_name not in self.tools:
            logger.error(f"Unknown tool: {tool_name}")
            return MCPToolResponse(
                tool_name=tool_name,
                result=None,
                success=False,
                error_message=f"Tool '{tool_name}' not found",
            )

        try:
            handler = self.tools[tool_name]["handler"]
            result = handler(**tool_call.arguments)

            return MCPToolResponse(tool_name=tool_name, result=result, success=True)

        except Exception as e:
            logger.error(f"Error executing tool {tool_name}: {e}")
            return MCPToolResponse(
                tool_name=tool_name, result=None, success=False, error_message=str(e)
            )

    # Tool Handlers

    def query_sales_data(self, sql_query: str) -> Dict[str, Any]:
        """Execute a SQL query on the sales database."""
        logger.info(f"Executing SQL query via MCP: {sql_query[:50]}...")

        if not sql_query.strip().upper().startswith("SELECT"):
            raise ValueError("Only SELECT queries are allowed")

        try:
            conn = sqlite3.connect(self.db_path)
            df = pd.read_sql_query(sql_query, conn)
            conn.close()

            return {
                "rows": df.to_dict("records"),
                "columns": list(df.columns),
                "row_count": len(df),
            }
        except sqlite3.Error as e:
            raise ValueError(f"Database error: {str(e)}")

    def get_sales_summary(
        self,
        channel: str = None,
        region: str = None,
        start_date: str = None,
        end_date: str = None,
    ) -> Dict[str, Any]:
        """Get summary statistics for sales data with optional filters."""
        logger.info(f"Getting sales summary: channel={channel}, region={region}")

        query = "SELECT SUM(sales_units) as total_sales, AVG(sales_units) as avg_sales, COUNT(*) as record_count FROM weekly_sales WHERE 1=1"
        params = []

        if channel:
            query += " AND channel = ?"
            params.append(channel)
        if region:
            query += " AND region = ?"
            params.append(region)
        if start_date:
            query += " AND week_start_date >= ?"
            params.append(start_date)
        if end_date:
            query += " AND week_start_date <= ?"
            params.append(end_date)

        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(query, params)
            result = cursor.fetchone()
            conn.close()

            return {
                "total_sales": result[0] or 0,
                "average_sales": result[1] or 0,
                "record_count": result[2] or 0,
                "filters": {
                    "channel": channel,
                    "region": region,
                    "start_date": start_date,
                    "end_date": end_date,
                },
            }
        except sqlite3.Error as e:
            raise ValueError(f"Database error: {str(e)}")

    def get_top_performers(self, metric: str, limit: int = 5) -> Dict[str, Any]:
        """Get top performing channels or regions."""
        logger.info(f"Getting top {limit} performers by {metric}")

        if metric not in ["channel", "region"]:
            raise ValueError("Metric must be 'channel' or 'region'")

        query = f"""
        SELECT {metric}, SUM(sales_units) as total_sales
        FROM weekly_sales
        GROUP BY {metric}
        ORDER BY total_sales DESC
        LIMIT ?
        """

        try:
            conn = sqlite3.connect(self.db_path)
            df = pd.read_sql_query(query, conn, params=(limit,))
            conn.close()

            return {
                "metric": metric,
                "top_performers": df.to_dict("records"),
                "count": len(df),
            }
        except sqlite3.Error as e:
            raise ValueError(f"Database error: {str(e)}")

    def analyze_trends(
        self, grouping: str, channel: str = None, region: str = None
    ) -> Dict[str, Any]:
        """Analyze sales trends over time."""
        logger.info(
            f"Analyzing trends: grouping={grouping}, channel={channel}, region={region}"
        )

        if grouping == "week":
            date_format = "%Y-W%W"
        elif grouping == "month":
            date_format = "%Y-%m"
        elif grouping == "quarter":
            date_format = "%Y-Q"
        else:
            raise ValueError("Grouping must be 'week', 'month', or 'quarter'")

        query = f"""
        SELECT strftime('{date_format}', week_start_date) as period,
               SUM(sales_units) as total_sales
        FROM weekly_sales
        WHERE 1=1
        """

        params = []
        if channel:
            query += " AND channel = ?"
            params.append(channel)
        if region:
            query += " AND region = ?"
            params.append(region)

        query += " GROUP BY period ORDER BY period"

        try:
            conn = sqlite3.connect(self.db_path)
            df = pd.read_sql_query(query, conn, params=params if params else None)
            conn.close()

            return {
                "grouping": grouping,
                "trends": df.to_dict("records"),
                "period_count": len(df),
                "filters": {"channel": channel, "region": region},
            }
        except sqlite3.Error as e:
            raise ValueError(f"Database error: {str(e)}")
