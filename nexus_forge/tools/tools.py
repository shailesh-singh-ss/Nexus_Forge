"""
Tools for AI agents to interact with the knowledge graph and external services.
"""
import json
import logging
import requests
from typing import Dict, List, Any, Optional
from datetime import datetime

from langchain.tools import BaseTool
from pydantic import BaseModel, Field

from nexus_forge.knowledge_graph import kg_manager
from nexus_forge.models import KGNode, KGRelationship, NodeType, RelationType
from nexus_forge.config import settings

logger = logging.getLogger(__name__)


class KnowledgeGraphQueryInput(BaseModel):
    """Input for knowledge graph query tool."""
    query: str = Field(description="Cypher query to execute against the knowledge graph")
    parameters: Optional[Dict[str, Any]] = Field(default=None, description="Query parameters")


class KnowledgeGraphWriteInput(BaseModel):
    """Input for knowledge graph write tool."""
    nodes: List[Dict[str, Any]] = Field(description="List of nodes to create")
    relationships: List[Dict[str, Any]] = Field(description="List of relationships to create")


class ImageGenerationInput(BaseModel):
    """Input for image generation tool."""
    prompt: str = Field(description="Text prompt for image generation")
    style: str = Field(default="fantasy concept art", description="Art style specification")
    size: str = Field(default="1024x1024", description="Image dimensions")


class WebSearchInput(BaseModel):
    """Input for web search tool."""
    query: str = Field(description="Search query")
    num_results: int = Field(default=5, description="Number of results to return")


class KnowledgeGraphQueryTool(BaseTool):
    """Tool for querying the knowledge graph."""
    
    name = "knowledge_graph_query"
    description = """
    Execute Cypher queries against the Neo4j knowledge graph to retrieve information.
    Use this tool to search for existing entities, relationships, and validate consistency.
    
    Example queries:
    - MATCH (c:Character {name: 'Gandalf'}) RETURN c
    - MATCH (c:Character)-[r:MEMBER_OF]->(f:Faction) RETURN c.name, f.name
    - MATCH (l:Location) WHERE l.climate = 'desert' RETURN l.name
    """
    args_schema = KnowledgeGraphQueryInput
    
    def _run(self, query: str, parameters: Optional[Dict[str, Any]] = None) -> str:
        """Execute the query and return results as JSON string."""
        try:
            results = kg_manager.execute_query(query, parameters)
            return json.dumps(results, indent=2, default=str)
        except Exception as e:
            logger.error(f"Knowledge graph query failed: {e}")
            return f"Error executing query: {str(e)}"


class KnowledgeGraphWriteTool(BaseTool):
    """Tool for writing to the knowledge graph."""
    
    name = "knowledge_graph_write"
    description = """
    Create new nodes and relationships in the knowledge graph.
    Use this tool to add new entities and connections to the world model.
    
    Nodes should have: label (Character/Faction/Location/Event/Item/Concept), name, and properties.
    Relationships should have: start_node, end_node, relationship_type, and properties.
    """
    args_schema = KnowledgeGraphWriteInput
    
    def _run(self, nodes: List[Dict[str, Any]], relationships: List[Dict[str, Any]]) -> str:
        """Create nodes and relationships."""
        try:
            created_nodes = []
            node_id_map = {}
            
            # Create nodes first
            for node_data in nodes:
                node = KGNode(
                    label=NodeType(node_data["label"]),
                    name=node_data["name"],
                    properties={**node_data.get("properties", {}), "created_at": datetime.now().isoformat()}
                )
                node_id = kg_manager.create_node(node)
                created_nodes.append({"name": node.name, "id": node_id})
                node_id_map[node.name] = node_id
            
            # Create relationships
            created_relationships = []
            for rel_data in relationships:
                # Resolve node references
                start_node = node_id_map.get(rel_data["start_node"], rel_data["start_node"])
                end_node = node_id_map.get(rel_data["end_node"], rel_data["end_node"])
                
                relationship = KGRelationship(
                    start_node=start_node,
                    end_node=end_node,
                    relationship_type=RelationType(rel_data["relationship_type"]),
                    properties=rel_data.get("properties", {})
                )
                kg_manager.create_relationship(relationship)
                created_relationships.append({
                    "type": relationship.relationship_type.value,
                    "start": start_node,
                    "end": end_node
                })
            
            result = {
                "nodes_created": created_nodes,
                "relationships_created": created_relationships,
                "success": True
            }
            return json.dumps(result, indent=2)
            
        except Exception as e:
            logger.error(f"Knowledge graph write failed: {e}")
            return f"Error writing to knowledge graph: {str(e)}"


class ImageGenerationTool(BaseTool):
    """Tool for generating images using external API."""
    
    name = "generate_image"
    description = """
    Generate images from text descriptions using AI image generation.
    Use this tool to create concept art, character portraits, location visuals, etc.
    
    Provide detailed prompts for best results.
    """
    args_schema = ImageGenerationInput
    
    def _run(self, prompt: str, style: str = "fantasy concept art", size: str = "1024x1024") -> str:
        """Generate an image and return the URL."""
        try:
            # Using a placeholder for image generation - replace with actual API
            # For demonstration, we'll simulate the response
            full_prompt = f"{prompt}, {style}, high quality, detailed"
            
            # In a real implementation, you would call an actual image generation API here
            # For example, using Fireworks AI or Stable Diffusion API
            
            # Simulated response
            image_url = f"https://example.com/generated_image_{hash(full_prompt)}.png"
            
            logger.info(f"Generated image for prompt: {prompt}")
            return json.dumps({
                "image_url": image_url,
                "prompt": full_prompt,
                "size": size,
                "success": True
            })
            
        except Exception as e:
            logger.error(f"Image generation failed: {e}")
            return f"Error generating image: {str(e)}"


class WebSearchTool(BaseTool):
    """Tool for web search using SerpAPI."""
    
    name = "web_search"
    description = """
    Search the web for information to inspire world-building or fact-check details.
    Use this tool to research real-world inspiration, historical events, mythologies, etc.
    """
    args_schema = WebSearchInput
    
    def _run(self, query: str, num_results: int = 5) -> str:
        """Perform web search and return results."""
        try:
            # Placeholder for web search - replace with actual SerpAPI implementation
            # In a real implementation, you would use the SerpAPI
            
            # Simulated search results
            results = [
                {
                    "title": f"Search result {i+1} for '{query}'",
                    "snippet": f"This is a snippet of information related to {query}...",
                    "url": f"https://example.com/result_{i+1}"
                }
                for i in range(num_results)
            ]
            
            logger.info(f"Performed web search for: {query}")
            return json.dumps({
                "query": query,
                "results": results,
                "success": True
            }, indent=2)
            
        except Exception as e:
            logger.error(f"Web search failed: {e}")
            return f"Error performing web search: {str(e)}"


class ConsistencyCheckTool(BaseTool):
    """Tool for checking consistency against existing world rules."""
    
    name = "consistency_check"
    description = """
    Check if a proposed action or entity conflicts with existing world rules and relationships.
    Use this tool before making changes to ensure narrative consistency.
    """
    
    def _run(self, entity_name: str, proposed_action: str, context: str = "") -> str:
        """Check for consistency conflicts."""
        try:
            # Search for existing entities and rules
            query = """
            MATCH (n)
            WHERE n.name CONTAINS $entity_name OR $entity_name CONTAINS n.name
            OPTIONAL MATCH (n)-[r]-(related)
            RETURN n.name as name, labels(n) as labels, type(r) as relationship, related.name as related_name
            """
            
            results = kg_manager.execute_query(query, {"entity_name": entity_name})
            
            # Check for specific conflicts
            conflicts = []
            suggestions = []
            
            for result in results:
                if result.get("relationship") == "ENEMY_OF" and "ally" in proposed_action.lower():
                    conflicts.append(f"{entity_name} is already an enemy of {result['related_name']}")
                    suggestions.append(f"Consider resolving the conflict with {result['related_name']} first")
                
                if result.get("relationship") == "ALLIED_WITH" and "enemy" in proposed_action.lower():
                    conflicts.append(f"{entity_name} is already allied with {result['related_name']}")
                    suggestions.append(f"Consider breaking the alliance with {result['related_name']} first")
            
            # Check for concept/rule violations
            concept_query = """
            MATCH (c:Concept)
            WHERE c.rules IS NOT NULL
            RETURN c.name as concept_name, c.rules as rules
            """
            
            concept_results = kg_manager.execute_query(concept_query)
            
            for concept in concept_results:
                rules = concept.get("rules", "").lower()
                if "equivalent exchange" in rules and "from nothing" in proposed_action.lower():
                    conflicts.append(f"Violates the {concept['concept_name']} rule")
                    suggestions.append("Provide a material component or energy source")
            
            result = {
                "is_valid": len(conflicts) == 0,
                "conflicts": conflicts,
                "suggestions": suggestions,
                "existing_relationships": results
            }
            
            return json.dumps(result, indent=2)
            
        except Exception as e:
            logger.error(f"Consistency check failed: {e}")
            return f"Error checking consistency: {str(e)}"


