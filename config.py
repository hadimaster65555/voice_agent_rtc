"""Configuration module for the Call Center AI application."""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError(
        "OPENAI_API_KEY environment variable is required. "
        "Please set it in your .env file or environment."
    )

# Application Settings
MODE = os.getenv("MODE", "")
PORT = int(os.getenv("PORT", "7860"))
HOST = os.getenv("HOST", "0.0.0.0")

# Audio Settings
INPUT_SAMPLE_RATE = 24000
OUTPUT_SAMPLE_RATE = 24000

# OpenAI Realtime API Settings
OPENAI_MODEL = "gpt-4o-mini-realtime-preview-2024-12-17"
WHISPER_MODEL = "whisper-1"
