"""
Knowledge Graph interface using Neo4j.
This module provides the core functionality for interacting with the Neo4j knowledge graph.
"""

from .graph_manager import KnowledgeGraphManager

# Global knowledge graph manager instance
kg_manager = KnowledgeGraphManager()

__all__ = [ "kg_manager"]
