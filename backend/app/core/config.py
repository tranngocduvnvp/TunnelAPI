from pydantic_settings import BaseSettings
from typing import Dict

class Settings(BaseSettings):
    API_V1_STR: str = "/v1"
    PROJECT_NAME: str = "TunnelAPI"
    
    # Model Mapping
    MODEL_MAPPING: Dict[str, str] = {
        "gemini-3-pro": "Gemini 3 Pro",
        "gemini-3-pro-vision": "Gemini 3 Pro Vision",
        "gemini-3-pro-code": "Gemini 3 Pro Code"
    }
    
    # Cost Configuration
    COST_CONFIG: Dict[str, Dict[str, float]] = {
        "gemini-3-pro": {
            "input_cost_per_1k": 0.0015,
            "output_cost_per_1k": 0.002
        }
    }

    class Config:
        env_file = ".env"

settings = Settings()
