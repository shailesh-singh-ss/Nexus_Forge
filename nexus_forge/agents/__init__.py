"""
Agent system initialization and management.
"""
from .base import BaseAgent, ReactAgent, PlanExecuteAgent
from .specialists import (
    OrchestratorAgent,
    LoreMasterAgent,
    ConsistencyGuardianAgent,
    CharacterArchitectAgent,
    VisualizerAgent,
    UserInteractionAgent,
    AGENT_REGISTRY,
    create_agent
)

__all__ = [
    "BaseAgent",
    "ReactAgent", 
    "PlanExecuteAgent",
    "OrchestratorAgent",
    "LoreMasterAgent",
    "ConsistencyGuardianAgent",
    "CharacterArchitectAgent",
    "VisualizerAgent",
    "UserInteractionAgent",
    "AGENT_REGISTRY",
    "create_agent"
]
