"""
Pydantic models for type-safe data structures across cognitive layers.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class UserPreferences(BaseModel):
    """User preferences collected before agentic flow starts."""

    location: Optional[str] = None
    preferred_channels: List[str] = Field(default_factory=list)
    preferred_regions: List[str] = Field(default_factory=list)
    favorite_metrics: List[str] = Field(default_factory=list)
    timezone: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "location": "Bengaluru",
                "preferred_channels": ["Online Delivery"],
                "preferred_regions": ["South"],
                "favorite_metrics": ["total_sales", "weekly_trends"],
                "timezone": "Asia/Kolkata",
            }
        }


class PerceptionOutput(BaseModel):
    """Output from the Perception Layer."""

    task: str
    person: Optional[str] = None
    event: Optional[str] = None
    time: Optional[str] = None
    channel: Optional[str] = None
    location: Optional[str] = None
    region: Optional[str] = None
    metric: Optional[str] = None
    extracted_entities: Dict[str, Any] = Field(default_factory=dict)
    timestamp: float = Field(default_factory=lambda: datetime.now().timestamp())


class MemoryItem(BaseModel):
    """Single memory item stored in the Memory Layer."""

    fact: str
    importance: float = Field(ge=0.0, le=1.0)
    source: Optional[str] = None
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())


class ConversationTurn(BaseModel):
    """Single conversation turn in history."""

    question: str
    sql_query: Optional[str] = None
    result_summary: str
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    context_used: bool = False


class LLMResponse(BaseModel):
    """Structured response from LLM."""

    thought: str
    reasoning_type: str
    context_used: bool = False
    sql_query: Optional[str] = None
    error: Optional[str] = None


class DecisionOutput(BaseModel):
    """Output from the Decision-Making Layer."""

    action_type: str  # "query", "respond", "clarify", "error"
    sql_query: Optional[str] = None
    message: Optional[str] = None
    requires_user_input: bool = False
    reasoning: str
    confidence: float = Field(ge=0.0, le=1.0, default=0.8)


class ActionResult(BaseModel):
    """Result from the Action Layer."""

    success: bool
    data: Optional[Any] = None
    message: str
    error: Optional[str] = None
    execution_time: Optional[float] = None


class QueryAnalysis(BaseModel):
    """Analysis of user query for MCP routing."""

    query_type: str  # "sales_data", "analytics", "general"
    entities: List[str] = Field(default_factory=list)
    requires_context: bool = False
    complexity: str = "simple"  # "simple", "medium", "complex"


class MCPToolCall(BaseModel):
    """MCP tool call structure."""

    tool_name: str
    arguments: Dict[str, Any]


class MCPToolResponse(BaseModel):
    """MCP tool response structure."""

    tool_name: str
    result: Any
    success: bool
    error_message: Optional[str] = None
