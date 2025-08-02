"""
Test the knowledge graph functionality.
"""
import pytest
from nexus_forge.models import KGNode, KGRelationship, NodeType, RelationType

def test_node_creation():
    """Test creating KG nodes."""
    node = KGNode(
        label=NodeType.CHARACTER,
        name="Test Character",
        properties={"backstory": "A mysterious figure from the north"}
    )
    
    assert node.label == NodeType.CHARACTER
    assert node.name == "Test Character"
    assert "backstory" in node.properties

def test_relationship_creation():
    """Test creating KG relationships."""
    relationship = KGRelationship(
        start_node="node1",
        end_node="node2",
        relationship_type=RelationType.MEMBER_OF,
        properties={"since": "2023"}
    )
    
    assert relationship.relationship_type == RelationType.MEMBER_OF
    assert relationship.properties["since"] == "2023"

def test_node_types():
    """Test all node types are valid."""
    for node_type in NodeType:
        node = KGNode(
            label=node_type,
            name=f"Test {node_type.value}",
            properties={}
        )
        assert node.label == node_type

def test_relationship_types():
    """Test all relationship types are valid."""
    for rel_type in RelationType:
        relationship = KGRelationship(
            start_node="start",
            end_node="end",
            relationship_type=rel_type
        )
        assert relationship.relationship_type == rel_type
