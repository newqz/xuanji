"""
玄机系统配置管理
兼容Python 3.6版本
"""
from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """系统配置类"""
    
    # 基础配置
    APP_NAME: str = "玄机"
    APP_VERSION: str = "0.4.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "production"
    
    # API服务
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # 安全
    SECRET_KEY: str = Field(default="change-me-in-production")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    
    # 数据库
    DATABASE_URL: str = Field(default="sqlite:///./xuanji.db")
    
    # Redis
    REDIS_URL: str = Field(default="redis://localhost:6379/0")
    REDIS_PASSWORD: Optional[str] = None
    
    # Amazon SP-API
    # 注意: 自2023年10月2日起，SP-API不再需要AWS IAM或AWS Signature V4
    # 只需要LWA (Login with Amazon)凭证
    AMAZON_CLIENT_ID: Optional[str] = None
    AMAZON_CLIENT_SECRET: Optional[str] = None
    AMAZON_REFRESH_TOKEN: Optional[str] = None
    
    # SP-API 重试配置
    SP_API_RETRY_MAX_RETRIES: int = 3
    SP_API_RETRY_BASE_DELAY: float = 1.0
    SP_API_TIMEOUT: int = 30
    
    # AWS凭证 (已废弃，保留用于向后兼容)
    # 自2023年10月2日起不再需要
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    AWS_REGION: str = "us-east-1"
    
    # Shopify
    SHOPIFY_SHOP_URL: Optional[str] = None
    SHOPIFY_ACCESS_TOKEN: Optional[str] = None
    SHOPIFY_API_KEY: Optional[str] = None
    SHOPIFY_API_SECRET: Optional[str] = None
    SHOPIFY_WEBHOOK_SECRET: Optional[str] = None  # 用于验证Webhook签名
    
    # TikTok
    TIKTOK_APP_KEY: Optional[str] = None
    TIKTOK_APP_SECRET: Optional[str] = None
    
    # 日志
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    
    # 监控
    ENABLE_METRICS: bool = True
    METRICS_PORT: int = 9090
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
    
    @property
    def is_development(self) -> bool:
        return self.ENVIRONMENT == "development"
    
    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"


@lru_cache()
def get_settings() -> Settings:
    """获取配置单例"""
    return Settings()


# 全局配置实例
settings = get_settings()
