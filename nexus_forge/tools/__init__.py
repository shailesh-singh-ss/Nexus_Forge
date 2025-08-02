"""
Tool registry for easy access to various tools in Nexus Forge.
"""

from .tools import (
    KnowledgeGraphQueryTool,
    KnowledgeGraphWriteTool,
    ImageGenerationTool,
    WebSearchTool,
    ConsistencyCheckTool
)

# Tool registry for easy access
AVAILABLE_TOOLS = [
    KnowledgeGraphQueryTool(), # pyright: ignore[reportCallIssue]
    KnowledgeGraphWriteTool(), # pyright: ignore[reportCallIssue]
    ImageGenerationTool(), # pyright: ignore[reportCallIssue]
    WebSearchTool(), # pyright: ignore[reportCallIssue]
    ConsistencyCheckTool() # pyright: ignore[reportCallIssue]
]
