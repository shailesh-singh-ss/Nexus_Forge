"""
Nexus Forge - AI-Powered Collaborative World-Building Environment
Main entry point for running the application locally.
"""
import uvicorn
from nexus_forge.backend.main import app


def main():
    """Run the Nexus Forge application."""
    print("🚀 Starting Nexus Forge - AI-Powered World-Building Environment")
    print("📖 Documentation: http://localhost:8000/docs")
    print("🔗 API: http://localhost:8000/api/v1")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )


if __name__ == "__main__":
    main()
