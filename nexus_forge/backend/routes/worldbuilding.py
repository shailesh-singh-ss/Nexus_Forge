"""
World-building routes for Nexus Forge.
This module handles the main world-building functionality and agent orchestration.
"""
import logging
from typing import Dict, Any, List
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials

from nexus_forge.models import WorldBuildingRequest, GeneratedContent, AgentResponse
from nexus_forge.agents import create_agent
from nexus_forge.backend.routes.auth import get_current_user

router = APIRouter()
logger = logging.getLogger(__name__)

# Store active sessions (in production, use Redis or database)
active_sessions: Dict[str, Dict[str, Any]] = {}


@router.post("/create", response_model=GeneratedContent)
async def create_world_content(
    request: WorldBuildingRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Main endpoint for world-building requests.
    This orchestrates the multi-agent system to fulfill user requests.
    """
    try:
        logger.info(f"Received world-building request: {request.prompt}")
        
        # Create session if needed
        session_id = request.session_id or f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        if session_id not in active_sessions:
            active_sessions[session_id] = {
                "user_id": current_user["id"],
                "created_at": datetime.now(),
                "messages": []
            }
        
        # Start with the Orchestrator Agent
        orchestrator = create_agent("orchestrator")
        
        # Execute the main task
        context = {
            "user_id": current_user["id"],
            "session_id": session_id,
            "world_id": request.world_id
        }
        
        orchestrator_response = orchestrator.execute_task(request.prompt, context)
        
        # For now, simulate a simple response
        # In a full implementation, this would coordinate multiple agents
        lore_master = create_agent("lore_master")
        lore_response = lore_master.execute_task(
            f"Create world-building content for: {request.prompt}",
            context
        )
        
        # Store the interaction
        active_sessions[session_id]["messages"].append({
            "timestamp": datetime.now(),
            "user_prompt": request.prompt,
            "response": lore_response.content
        })
        
        # Combine responses
        generated_content = GeneratedContent(
            text_content=lore_response.content,
            image_urls=[],  # TODO: Implement image generation
            knowledge_graph_updates={},  # TODO: Track KG updates
            agent_logs=orchestrator_response.reasoning_log + lore_response.reasoning_log
        )
        
        logger.info("World-building request completed successfully")
        return generated_content
        
    except Exception as e:
        logger.error(f"World-building request failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process world-building request: {str(e)}"
        )


@router.get("/sessions")
async def get_user_sessions(current_user: dict = Depends(get_current_user)):
    """Get all sessions for the current user."""
    user_sessions = {
        session_id: session_data
        for session_id, session_data in active_sessions.items()
        if session_data["user_id"] == current_user["id"]
    }
    return {"sessions": user_sessions}


@router.get("/sessions/{session_id}")
async def get_session(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get a specific session."""
    session = active_sessions.get(session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    if session["user_id"] != current_user["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    return {"session": session}


@router.post("/consistency-check")
async def check_consistency(
    request: Dict[str, Any],
    current_user: dict = Depends(get_current_user)
):
    """Check consistency of proposed world changes."""
    try:
        consistency_agent = create_agent("consistency_guardian")
        
        check_request = f"Check consistency for: {request.get('description', '')}"
        context = {
            "entity_name": request.get("entity_name", ""),
            "proposed_action": request.get("proposed_action", ""),
            "user_id": current_user["id"]
        }
        
        response = consistency_agent.execute_task(check_request, context)
        
        return {
            "is_valid": True,  # TODO: Parse actual response
            "conflicts": [],
            "suggestions": [],
            "details": response.content,
            "reasoning_log": response.reasoning_log
        }
        
    except Exception as e:
        logger.error(f"Consistency check failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Consistency check failed: {str(e)}"
        )


@router.post("/generate-character")
async def generate_character(
    request: Dict[str, Any],
    current_user: dict = Depends(get_current_user)
):
    """Generate a detailed character."""
    try:
        character_agent = create_agent("character_architect")
        
        character_request = f"Create a character: {request.get('description', '')}"
        context = {
            "world_context": request.get("world_context", {}),
            "user_id": current_user["id"]
        }
        
        response = character_agent.execute_task(character_request, context)
        
        return {
            "character_data": response.content,
            "nodes_created": response.nodes_created,
            "relationships_created": response.relationships_created,
            "reasoning_log": response.reasoning_log
        }
        
    except Exception as e:
        logger.error(f"Character generation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Character generation failed: {str(e)}"
        )


@router.post("/generate-image")
async def generate_image(
    request: Dict[str, Any],
    current_user: dict = Depends(get_current_user)
):
    """Generate visual content."""
    try:
        visualizer_agent = create_agent("visualizer")
        
        image_request = f"Create visual content: {request.get('description', '')}"
        context = {
            "style": request.get("style", "fantasy concept art"),
            "user_id": current_user["id"]
        }
        
        response = visualizer_agent.execute_task(image_request, context)
        
        return {
            "image_data": response.content,
            "image_urls": response.generated_images,
            "reasoning_log": response.reasoning_log
        }
        
    except Exception as e:
        logger.error(f"Image generation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Image generation failed: {str(e)}"
        )
