#!/usr/bin/env python3
"""
Configuration settings for the WhatsApp Chat to Press Notes Generator
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).parent

# API Configuration
API_TITLE = "WhatsApp Chat to Press Notes Generator"
API_DESCRIPTION = "Convert WhatsApp chat exports into professional press notes using AI"
API_VERSION = "1.0.0"

# OpenAI Configuration
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4")
OPENAI_TEMPERATURE = float(os.getenv("OPENAI_TEMPERATURE", "0.7"))
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# File paths
UPLOAD_DIR = BASE_DIR / "uploads"
GENERATED_NOTES_DIR = BASE_DIR / "generated_notes"
MEDIA_MATCHED_DIR = BASE_DIR / "media_matched"
MEDIA_DIR = BASE_DIR / "data" / "Media"

# Create directories if they don't exist
UPLOAD_DIR.mkdir(exist_ok=True)
GENERATED_NOTES_DIR.mkdir(exist_ok=True)
MEDIA_MATCHED_DIR.mkdir(exist_ok=True)

# Processing settings
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
SUPPORTED_FORMATS = [".txt"]

# Language settings
DEFAULT_LANGUAGE = "telugu"
BOILERPLATE_TEXT = "ప్రజలకు సమాచారం అందించడమే మా లక్ష్యం."

# Session settings
SESSION_TIMEOUT = 3600  # 1 hour in seconds 