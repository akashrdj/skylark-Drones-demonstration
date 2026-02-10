"""
Configuration management for Drone Operations Coordinator
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Application configuration"""
    
    # Google Sheets Configuration
    GOOGLE_CREDENTIALS_FILE = os.getenv('GOOGLE_SHEETS_CREDENTIALS_FILE', 'credentials.json')
    PILOT_ROSTER_SHEET_ID = os.getenv('PILOT_ROSTER_SHEET_ID', '')
    DRONE_FLEET_SHEET_ID = os.getenv('DRONE_FLEET_SHEET_ID', '')
    MISSIONS_SHEET_ID = os.getenv('MISSIONS_SHEET_ID', '')
    
    # Sheet names (can be customized)
    PILOT_ROSTER_SHEET_NAME = os.getenv('PILOT_ROSTER_SHEET_NAME', 'Sheet1')
    DRONE_FLEET_SHEET_NAME = os.getenv('DRONE_FLEET_SHEET_NAME', 'Sheet1')
    MISSIONS_SHEET_NAME = os.getenv('MISSIONS_SHEET_NAME', 'Sheet1')
    
    # Google Gemini Configuration
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
    GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-2.5-flash')  # Latest lite model with better compatibility
    
    # Cache settings (seconds)
    SHEETS_CACHE_TTL = 30
    
    # Agent settings
    AGENT_MAX_ITERATIONS = 10
    AGENT_VERBOSE = True
    
    @classmethod
    def validate(cls):
        """Validate required configuration"""
        errors = []
        
        if not cls.GEMINI_API_KEY:
            errors.append("GEMINI_API_KEY is required")
        
        if not cls.PILOT_ROSTER_SHEET_ID:
            errors.append("PILOT_ROSTER_SHEET_ID is required")
            
        if not cls.DRONE_FLEET_SHEET_ID:
            errors.append("DRONE_FLEET_SHEET_ID is required")
            
        if not cls.MISSIONS_SHEET_ID:
            errors.append("MISSIONS_SHEET_ID is required")
        
        if not os.path.exists(cls.GOOGLE_CREDENTIALS_FILE):
            errors.append(f"Google credentials file not found: {cls.GOOGLE_CREDENTIALS_FILE}")
        
        return errors
