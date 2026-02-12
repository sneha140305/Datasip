"""
Configuration management for DataSip
Loads environment variables from .env file
"""
import os
from dotenv import load_dotenv

# Load .env file from current directory
load_dotenv()

# Get API key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# API Configuration
API_TITLE = os.getenv("API_TITLE", "DataSip")
API_VERSION = os.getenv("API_VERSION", "2.0")
DEBUG = os.getenv("DEBUG", "False").lower() == "true"

# Server Configuration
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))

# Validate API key
if not GEMINI_API_KEY:
    print("⚠️ WARNING: GEMINI_API_KEY not found in .env file!")
    print("   Create backend/.env with: GEMINI_API_KEY=your-key-here")
