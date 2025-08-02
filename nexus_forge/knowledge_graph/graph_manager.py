"""
Knowledge Graph Manager for Nexus Forge
This module provides the core functionality for interacting with the Neo4j knowledge graph.
"""
import json
import logging
from typing import Dict, List, Optional, Any, Union
from neo4j import GraphDatabase, Driver
from neo4j.exceptions import ServiceUnavailable, AuthError

from nexus_forge.config import settings
from nexus_forge.models import KGNode, KGRelationship, NodeType, RelationType

logger = logging.getLogger(__name__)


class KnowledgeGraphManager:
    """Manages connections and operations with the Neo4j knowledge graph."""
    
    def __init__(self):
        self.driver: Optional[Driver] = None
        self._connect()
    
    def _connect(self) -> None:
        """Establish connection to Neo4j database."""
        try:
            self.driver = GraphDatabase.driver(
                settings.NEO4J_URI,
                auth=(settings.NEO4J_USERNAME, settings.NEO4J_PASSWORD)
            )
            # Test the connection
            with self.driver.session() as session:
                session.run("RETURN 1")
            logger.info("Successfully connected to Neo4j database")
        except (ServiceUnavailable, AuthError) as e:
            logger.error(f"Failed to connect to Neo4j: {e}")
            raise
    
    def close(self) -> None:
        """Close the database connection."""
        if self.driver:
            self.driver.close()
    
    def execute_query(self, query: str, parameters: Optional[Dict] = None) -> List[Dict]:
        """Execute a Cypher query and return results."""
        if not self.driver:
            raise RuntimeError("Database connection not established")
        
        try:
            with self.driver.session() as session:
                result = session.run(query, parameters or {})  # type: ignore[arg-type]
                return [record.data() for record in result]
        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            raise
    
    def create_node(self, node: KGNode) -> str:
        """Create a new node in the knowledge graph."""
        properties_str = ", ".join([f"{k}: ${k}" for k in node.properties.keys()])
        if properties_str:
            properties_str = f", {properties_str}"
        
        query = f"""
        CREATE (n:{node.label.value} {{name: $name{properties_str}}})
        RETURN elementId(n) as id
        """
        
        parameters = {"name": node.name, **node.properties}
        result = self.execute_query(query, parameters)
        
        if result:
            node_id = result[0]["id"]
            logger.info(f"Created {node.label.value} node: {node.name} with ID: {node_id}")
            return node_id
        else:
            raise RuntimeError(f"Failed to create node: {node.name}")
    
    def create_relationship(self, relationship: KGRelationship) -> None:
        """Create a relationship between two nodes."""
        properties_str = ""
        if relationship.properties:
            props = ", ".join([f"{k}: ${k}" for k in relationship.properties.keys()])
            properties_str = f" {{{props}}}"
        
        query = f"""
        MATCH (a), (b)
        WHERE elementId(a) = $start_node AND elementId(b) = $end_node
        CREATE (a)-[r:{relationship.relationship_type.value}{properties_str}]->(b)
        RETURN r
        """
        
        parameters = {
            "start_node": relationship.start_node,
            "end_node": relationship.end_node,
            **relationship.properties
        }
        
        result = self.execute_query(query, parameters)
        if result:
            logger.info(f"Created relationship: {relationship.relationship_type.value}")
        else:
            raise RuntimeError("Failed to create relationship")
    
    def find_nodes_by_name(self, name: str, node_type: Optional[NodeType] = None) -> List[Dict]:
        """Find nodes by name, optionally filtered by type."""
        if node_type:
            query = f"MATCH (n:{node_type.value}) WHERE n.name = $name RETURN n, elementId(n) as id"
        else:
            query = "MATCH (n) WHERE n.name = $name RETURN n, labels(n) as labels, elementId(n) as id"
        
        return self.execute_query(query, {"name": name})
    
    def get_node_relationships(self, node_id: str, direction: str = "both") -> List[Dict]:
        """Get all relationships for a node."""
        if direction == "outgoing":
            query = """
            MATCH (n)-[r]->(m)
            WHERE elementId(n) = $node_id
            RETURN type(r) as relationship_type, m.name as target_name, 
                   labels(m) as target_labels, elementId(m) as target_id, r as relationship
            """
        elif direction == "incoming":
            query = """
            MATCH (m)-[r]->(n)
            WHERE elementId(n) = $node_id
            RETURN type(r) as relationship_type, m.name as source_name, 
                   labels(m) as source_labels, elementId(m) as source_id, r as relationship
            """
        else:  # both
            query = """
            MATCH (n)-[r]-(m)
            WHERE elementId(n) = $node_id
            RETURN type(r) as relationship_type, m.name as connected_name, 
                   labels(m) as connected_labels, elementId(m) as connected_id, r as relationship,
                   CASE WHEN startNode(r) = n THEN 'outgoing' ELSE 'incoming' END as direction
            """
        
        return self.execute_query(query, {"node_id": node_id})
    
    def search_by_properties(self, node_type: NodeType, properties: Dict[str, Any]) -> List[Dict]:
        """Search for nodes by properties."""
        where_clauses = []
        parameters = {}
        
        for key, value in properties.items():
            param_name = f"prop_{key}"
            if isinstance(value, str):
                where_clauses.append(f"n.{key} CONTAINS ${param_name}")
            else:
                where_clauses.append(f"n.{key} = ${param_name}")
            parameters[param_name] = value
        
        where_clause = " AND ".join(where_clauses) if where_clauses else "TRUE"
        
        query = f"""
        MATCH (n:{node_type.value})
        WHERE {where_clause}
        RETURN n, elementId(n) as id
        """
        
        return self.execute_query(query, parameters)
    
    def get_world_summary(self, limit: int = 50) -> Dict[str, Any]:
        """Get a summary of the entire world model."""
        queries = {
            "total_nodes": "MATCH (n) RETURN count(n) as count",
            "total_relationships": "MATCH ()-[r]->() RETURN count(r) as count",
            "node_types": """
                MATCH (n) 
                RETURN labels(n) as label, count(n) as count 
                ORDER BY count DESC
            """,
            "recent_nodes": f"""
                MATCH (n) 
                WHERE exists(n.created_at)
                RETURN n.name as name, labels(n) as labels, n.created_at as created_at
                ORDER BY n.created_at DESC
                LIMIT {limit}
            """
        }
        
        summary = {}
        for key, query in queries.items():
            try:
                summary[key] = self.execute_query(query)
            except Exception as e:
                logger.error(f"Failed to execute summary query {key}: {e}")
                summary[key] = []
        
        return summary
    
    def check_relationship_exists(self, start_node: str, end_node: str, 
                                relationship_type: RelationType) -> bool:
        """Check if a specific relationship exists between two nodes."""
        query = f"""
        MATCH (a)-[r:{relationship_type.value}]->(b)
        WHERE elementId(a) = $start_node AND elementId(b) = $end_node
        RETURN count(r) > 0 as exists
        """
        
        result = self.execute_query(query, {
            "start_node": start_node,
            "end_node": end_node
        })
        
        return result[0]["exists"] if result else False
    
    def find_conflicting_relationships(self, node_id: str, 
                                     proposed_relationship: RelationType) -> List[Dict]:
        """Find relationships that would conflict with a proposed new relationship."""
        # Define conflicting relationship patterns
        conflicts = {
            RelationType.ALLIED_WITH: [RelationType.ENEMY_OF],
            RelationType.ENEMY_OF: [RelationType.ALLIED_WITH, RelationType.MEMBER_OF],
            RelationType.MEMBER_OF: [RelationType.ENEMY_OF]
        }
        
        conflicting_types = conflicts.get(proposed_relationship, [])
        if not conflicting_types:
            return []
        
        type_filters = " OR ".join([f"type(r) = '{t.value}'" for t in conflicting_types])
        
        query = f"""
        MATCH (n)-[r]-(m)
        WHERE elementId(n) = $node_id AND ({type_filters})
        RETURN type(r) as relationship_type, m.name as connected_name, 
               labels(m) as connected_labels, elementId(m) as connected_id
        """
        
        return self.execute_query(query, {"node_id": node_id})
    
    def initialize_schema(self) -> None:
        """Initialize the knowledge graph schema with constraints and indexes."""
        constraints = [
            "CREATE CONSTRAINT character_name_unique IF NOT EXISTS FOR (c:Character) REQUIRE c.name IS UNIQUE",
            "CREATE CONSTRAINT faction_name_unique IF NOT EXISTS FOR (f:Faction) REQUIRE f.name IS UNIQUE",
            "CREATE CONSTRAINT location_name_unique IF NOT EXISTS FOR (l:Location) REQUIRE l.name IS UNIQUE",
            "CREATE CONSTRAINT event_name_unique IF NOT EXISTS FOR (e:Event) REQUIRE e.name IS UNIQUE",
            "CREATE CONSTRAINT item_name_unique IF NOT EXISTS FOR (i:Item) REQUIRE i.name IS UNIQUE",
            "CREATE CONSTRAINT concept_name_unique IF NOT EXISTS FOR (c:Concept) REQUIRE c.name IS UNIQUE"
        ]
        
        indexes = [
            "CREATE INDEX character_name_index IF NOT EXISTS FOR (c:Character) ON (c.name)",
            "CREATE INDEX faction_name_index IF NOT EXISTS FOR (f:Faction) ON (f.name)",
            "CREATE INDEX location_name_index IF NOT EXISTS FOR (l:Location) ON (l.name)"
        ]
        
        for constraint in constraints:
            try:
                self.execute_query(constraint)
                logger.info(f"Applied constraint: {constraint}")
            except Exception as e:
                logger.warning(f"Constraint may already exist: {e}")
        
        for index in indexes:
            try:
                self.execute_query(index)
                logger.info(f"Applied index: {index}")
            except Exception as e:
                logger.warning(f"Index may already exist: {e}")



