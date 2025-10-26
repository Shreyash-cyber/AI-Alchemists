from pydantic_settings import BaseSettings
from typing import List, Optional
import os


class Settings(BaseSettings):
    # API Configuration
    api_title: str = "AI Alchemist - MSP Security Co-Pilot"
    api_version: str = "1.0.0"
    debug: bool = True
    
    # Security
    secret_key: str = "ai-alchemist-super-secret-key-2024"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Database
    database_url: str = "postgresql://postgres:postgres@localhost:5432/ai_alchemist"
    database_pool_size: int = 20
    database_max_overflow: int = 10
    
    # CORS
    allowed_origins: List[str] = [
        "http://localhost:5173",
        "http://localhost:5174", 
        "http://127.0.0.1:5173"
    ]
    
    # AI Services
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    google_api_key: Optional[str] = None
    groq_api_key: Optional[str] = None
    
    # Cloud Services
    redis_url: Optional[str] = None
    resend_api_key: Optional[str] = None
    aws_access_key_id: Optional[str] = None
    aws_secret_access_key: Optional[str] = None
    aws_bucket_name: str = "ai-alchemist-reports"
    aws_region: str = "us-east-1"
    
    # Vector Database
    pinecone_api_key: Optional[str] = None
    pinecone_environment: str = "gcp-starter"
    qdrant_url: str = "http://localhost:6333"
    use_pinecone: bool = False  # Set to True to use Pinecone, False for Qdrant
    
    # Demo Data
    demo_clients: List[dict] = [
        {"id": 1, "name": "HealthCare Co", "domain": "healthcare.com", "status": "active"},
        {"id": 2, "name": "Retail Inc", "domain": "retail.com", "status": "active"},
        {"id": 3, "name": "TechStartup", "domain": "techstartup.com", "status": "active"},
        {"id": 4, "name": "Finance Corp", "domain": "finance.com", "status": "active"},
        {"id": 5, "name": "Manufacturing Ltd", "domain": "manufacturing.com", "status": "active"}
    ]
    
    # ML Thresholds
    ml_thresholds: dict = {
        "critical_confidence": 0.9,
        "high_confidence": 0.7,
        "medium_confidence": 0.5,
        "low_confidence": 0.3
    }
    
    # Alert Limits
    alert_limits: dict = {
        "max_alerts_per_hour": 100,
        "max_critical_per_day": 50,
        "notification_cooldown": 300  # 5 minutes
    }
    
    class Config:
        env_file = ".env"


settings = Settings()
