"""
Test configuration and fixtures for Nexus Forge tests.
"""
import pytest
from fastapi.testclient import TestClient
from nexus_forge.backend.main import app

@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)

@pytest.fixture
def auth_headers():
    """Create authentication headers for testing."""
    # In a real test environment, you'd generate a proper test token
    return {"Authorization": "Bearer test-token"}

@pytest.fixture
def sample_world_request():
    """Sample world-building request for testing."""
    return {
        "prompt": "Create a mystical forest inhabited by ancient tree spirits",
        "session_id": "test-session-001"
    }
