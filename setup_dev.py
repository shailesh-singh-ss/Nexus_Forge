#!/usr/bin/env python3
"""
Development setup script for Nexus Forge.
This script helps set up the development environment.
"""
import os
import sys
import subprocess
from pathlib import Path


def run_command(command, description):
    """Run a command and handle errors."""
    print(f"📦 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return None


def check_requirements():
    """Check if required tools are installed."""
    print("🔍 Checking requirements...")
    
    # Check Python version
    if sys.version_info < (3, 12):
        print("❌ Python 3.12+ is required")
        return False
    print("✅ Python version OK")
    
    # Check uv
    try:
        subprocess.run(["uv", "--version"], check=True, capture_output=True)
        print("✅ uv package manager found")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ uv package manager not found. Install from: https://github.com/astral-sh/uv")
        return False
    
    return True


def setup_environment():
    """Set up the development environment."""
    print("\n🚀 Setting up Nexus Forge development environment...\n")
    
    if not check_requirements():
        print("\n❌ Requirements check failed. Please install missing dependencies.")
        return False
    
    # Install dependencies
    if not run_command("uv sync", "Installing Python dependencies"):
        return False
    
    # Check if .env exists
    if not Path(".env").exists():
        print("📋 Creating .env file from template...")
        try:
            with open(".env.example", "r") as template:
                content = template.read()
            with open(".env", "w") as env_file:
                env_file.write(content)
            print("✅ .env file created. Please update it with your API keys and database credentials.")
        except Exception as e:
            print(f"❌ Failed to create .env file: {e}")
    
    # Create required directories
    directories = [
        "uploads",
        "generated_images",
        "logs"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"📁 Created directory: {directory}")
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Update .env file with your API keys")
    print("2. Set up Neo4j database (local or AuraDB)")
    print("3. Run: uv run python main.py")
    print("4. Visit: http://localhost:8000/docs")
    
    return True


def main():
    """Main setup function."""
    print("🌟 Nexus Forge Development Setup")
    print("=" * 40)
    
    if setup_environment():
        print("\n✨ Ready to build amazing worlds! ✨")
    else:
        print("\n💥 Setup failed. Please check the errors above.")
        sys.exit(1)


if __name__ == "__main__":
    main()
