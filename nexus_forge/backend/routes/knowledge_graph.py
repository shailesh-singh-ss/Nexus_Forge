"""
Knowledge Graph routes for Nexus Forge.
Direct access to knowledge graph operations for advanced users.
"""
import logging
from typing import Dict, Any, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status

from nexus_forge.knowledge_graph import kg_manager
from nexus_forge.models import KGNode, KGRelationship, NodeType, RelationType
from nexus_forge.backend.routes.auth import get_current_user

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/summary")
async def get_world_summary(
    limit: int = 50,
    current_user: dict = Depends(get_current_user)
):
    """Get a summary of the knowledge graph."""
    try:
        summary = kg_manager.get_world_summary(limit)
        return {"summary": summary}
    except Exception as e:
        logger.error(f"Failed to get world summary: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get world summary: {str(e)}"
        )


@router.post("/query")
async def execute_query(
    request: Dict[str, Any],
    current_user: dict = Depends(get_current_user)
):
    """Execute a custom Cypher query."""
    try:
        query = request.get("query", "")
        parameters = request.get("parameters", {})
        
        if not query:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Query is required"
            )
        
        # Basic safety check - prevent destructive operations
        dangerous_keywords = ["DELETE", "DROP", "REMOVE", "SET", "CREATE", "MERGE"]
        if any(keyword in query.upper() for keyword in dangerous_keywords):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Destructive operations not allowed through this endpoint"
            )
        
        results = kg_manager.execute_query(query, parameters)
        return {"results": results, "query": query}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Query execution failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Query execution failed: {str(e)}"
        )


@router.get("/nodes/{node_name}")
async def get_node_by_name(
    node_name: str,
    node_type: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """Get a node by name."""
    try:
        node_type_enum = NodeType(node_type) if node_type else None
        nodes = kg_manager.find_nodes_by_name(node_name, node_type_enum)
        return {"nodes": nodes}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid node type: {node_type}"
        )
    except Exception as e:
        logger.error(f"Failed to get node: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get node: {str(e)}"
        )


@router.get("/nodes/{node_id}/relationships")
async def get_node_relationships(
    node_id: str,
    direction: str = "both",
    current_user: dict = Depends(get_current_user)
):
    """Get relationships for a node."""
    try:
        if direction not in ["incoming", "outgoing", "both"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Direction must be 'incoming', 'outgoing', or 'both'"
            )
        
        relationships = kg_manager.get_node_relationships(node_id, direction)
        return {"relationships": relationships, "node_id": node_id, "direction": direction}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get relationships: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get relationships: {str(e)}"
        )


@router.post("/search")
async def search_nodes(
    request: Dict[str, Any],
    current_user: dict = Depends(get_current_user)
):
    """Search for nodes by properties."""
    try:
        node_type = request.get("node_type")
        properties = request.get("properties", {})
        
        if not node_type:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="node_type is required"
            )
        
        try:
            node_type_enum = NodeType(node_type)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid node type: {node_type}"
            )
        
        results = kg_manager.search_by_properties(node_type_enum, properties)
        return {"results": results, "search_criteria": {"node_type": node_type, "properties": properties}}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Search failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Search failed: {str(e)}"
        )


@router.get("/stats")
async def get_graph_stats(current_user: dict = Depends(get_current_user)):
    """Get knowledge graph statistics."""
    try:
        stats = {
            "total_nodes": kg_manager.execute_query("MATCH (n) RETURN count(n) as count")[0]["count"],
            "total_relationships": kg_manager.execute_query("MATCH ()-[r]->() RETURN count(r) as count")[0]["count"],
            "node_distribution": kg_manager.execute_query(
                "MATCH (n) RETURN labels(n)[0] as label, count(n) as count ORDER BY count DESC"
            ),
            "relationship_distribution": kg_manager.execute_query(
                "MATCH ()-[r]->() RETURN type(r) as type, count(r) as count ORDER BY count DESC"
            )
        }
        return {"stats": stats}
    except Exception as e:
        logger.error(f"Failed to get graph stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get graph stats: {str(e)}"
        )


@router.post("/validate-relationship")
async def validate_relationship(
    request: Dict[str, Any],
    current_user: dict = Depends(get_current_user)
):
    """Check if a relationship would create conflicts."""
    try:
        start_node = request.get("start_node")
        end_node = request.get("end_node")
        relationship_type = request.get("relationship_type")
        
        if not all([start_node, end_node, relationship_type]):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="start_node, end_node, and relationship_type are required"
            )

        if not isinstance(start_node, str) or not isinstance(end_node, str) or not isinstance(relationship_type, str):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="start_node, end_node, and relationship_type must be strings"
            )
        
        try:
            rel_type_enum = RelationType(relationship_type)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid relationship type: {relationship_type}"
            )
        
        # Check if relationship already exists
        exists = kg_manager.check_relationship_exists(start_node, end_node, rel_type_enum)
        
        # Find potential conflicts
        conflicts = kg_manager.find_conflicting_relationships(start_node, rel_type_enum)
        
        return {
            "relationship_exists": exists,
            "conflicts": conflicts,
            "is_valid": not exists and len(conflicts) == 0,
            "validation_details": {
                "start_node": start_node,
                "end_node": end_node,
                "relationship_type": relationship_type
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Relationship validation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Relationship validation failed: {str(e)}"
        )
