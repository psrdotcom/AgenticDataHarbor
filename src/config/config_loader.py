"""Configuration loader for DBMigration application."""

import os
import yaml
from pathlib import Path
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings
from dotenv import load_dotenv


class GoogleCloudConfig(BaseModel):
    """Google Cloud configuration."""
    project_id: str
    region: str = "us-central1"
    vertex_ai_location: str = "us-central1"


class ModelConfig(BaseModel):
    """Model configuration."""
    model_name: str = "gemini-1.5-pro"
    temperature: float = 0.7
    max_output_tokens: int = 8192
    top_p: float = 0.95
    top_k: int = 40


class AgentConfig(BaseModel):
    """Individual agent configuration."""
    name: str
    model: str
    temperature: float
    system_instruction: str


class DatabaseConfig(BaseModel):
    """Database connection configuration."""
    host: str
    port: int
    user: str
    password: str


class OracleDatabaseConfig(DatabaseConfig):
    """Oracle-specific database configuration."""
    service_name: str
    encoding: str = "UTF-8"


class PostgreSQLDatabaseConfig(DatabaseConfig):
    """PostgreSQL-specific database configuration."""
    database: str


class MigrationConfig(BaseModel):
    """Migration settings."""
    batch_size: int = 1000
    max_workers: int = 4
    enable_validation: bool = True
    validation_sample_size: int = 100
    retry_attempts: int = 3
    retry_delay: int = 2


class LoggingConfig(BaseModel):
    """Logging configuration."""
    level: str = "INFO"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    file: str = "logs/migration.log"
    console: bool = True


class FeatureFlags(BaseModel):
    """Feature flags."""
    enable_llm_routing: bool = True
    enable_natural_language: bool = True
    enable_parallel_migration: bool = True
    enable_incremental_migration: bool = False


class AppConfig(BaseSettings):
    """Main application configuration."""
    
    # Load environment variables
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
    
    # Environment variables
    google_cloud_project: Optional[str] = Field(None, alias="GOOGLE_CLOUD_PROJECT")
    google_cloud_region: str = Field("us-central1", alias="GOOGLE_CLOUD_REGION")
    vertex_ai_location: str = Field("us-central1", alias="VERTEX_AI_LOCATION")
    gemini_model: str = Field("gemini-1.5-pro", alias="GEMINI_MODEL")
    
    oracle_host: str = Field("localhost", alias="ORACLE_HOST")
    oracle_port: int = Field(1521, alias="ORACLE_PORT")
    oracle_service_name: str = Field("XE", alias="ORACLE_SERVICE_NAME")
    oracle_user: Optional[str] = Field(None, alias="ORACLE_USER")
    oracle_password: Optional[str] = Field(None, alias="ORACLE_PASSWORD")
    
    postgres_host: str = Field("localhost", alias="POSTGRES_HOST")
    postgres_port: int = Field(5432, alias="POSTGRES_PORT")
    postgres_db: str = Field("migrated_db", alias="POSTGRES_DB")
    postgres_user: Optional[str] = Field(None, alias="POSTGRES_USER")
    postgres_password: Optional[str] = Field(None, alias="POSTGRES_PASSWORD")
    
    batch_size: int = Field(1000, alias="BATCH_SIZE")
    max_workers: int = Field(4, alias="MAX_WORKERS")
    enable_validation: bool = Field(True, alias="ENABLE_VALIDATION")
    
    log_level: str = Field("INFO", alias="LOG_LEVEL")
    log_file: str = Field("logs/migration.log", alias="LOG_FILE")


class ConfigLoader:
    """Loads and manages application configuration."""
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize configuration loader.
        
        Args:
            config_path: Path to YAML configuration file. Defaults to config/config.yaml
        """
        # Load environment variables
        load_dotenv()
        
        # Set default config path
        if config_path is None:
            config_path = Path(__file__).parent.parent.parent / "config" / "config.yaml"
        
        self.config_path = Path(config_path)
        self._yaml_config: Dict[str, Any] = {}
        self._app_config: Optional[AppConfig] = None
        
        # Load configurations
        self._load_yaml_config()
        self._load_app_config()
    
    def _load_yaml_config(self) -> None:
        """Load YAML configuration file."""
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                self._yaml_config = yaml.safe_load(f) or {}
        else:
            print(f"Warning: Config file not found at {self.config_path}")
            self._yaml_config = {}
    
    def _load_app_config(self) -> None:
        """Load application configuration from environment."""
        self._app_config = AppConfig()
    
    def _substitute_env_vars(self, value: Any) -> Any:
        """Substitute environment variables in configuration values.
        
        Args:
            value: Configuration value (can be string, dict, list, etc.)
            
        Returns:
            Value with environment variables substituted
        """
        if isinstance(value, str):
            # Handle ${VAR:default} syntax
            if value.startswith("${") and value.endswith("}"):
                var_expr = value[2:-1]
                if ":" in var_expr:
                    var_name, default = var_expr.split(":", 1)
                    return os.getenv(var_name, default)
                else:
                    return os.getenv(var_expr, value)
            return value
        elif isinstance(value, dict):
            return {k: self._substitute_env_vars(v) for k, v in value.items()}
        elif isinstance(value, list):
            return [self._substitute_env_vars(item) for item in value]
        return value
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by key.
        
        Args:
            key: Configuration key (supports dot notation, e.g., 'agents.schema_agent')
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self._yaml_config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return self._substitute_env_vars(value)
    
    def get_google_cloud_config(self) -> GoogleCloudConfig:
        """Get Google Cloud configuration."""
        return GoogleCloudConfig(
            project_id=self._app_config.google_cloud_project or "",
            region=self._app_config.google_cloud_region,
            vertex_ai_location=self._app_config.vertex_ai_location
        )
    
    def get_model_config(self) -> ModelConfig:
        """Get model configuration."""
        model_config = self.get('models.gemini', {})
        return ModelConfig(
            model_name=self._app_config.gemini_model,
            temperature=model_config.get('temperature', 0.7),
            max_output_tokens=model_config.get('max_output_tokens', 8192),
            top_p=model_config.get('top_p', 0.95),
            top_k=model_config.get('top_k', 40)
        )
    
    def get_agent_config(self, agent_name: str) -> Optional[AgentConfig]:
        """Get configuration for a specific agent.
        
        Args:
            agent_name: Name of the agent (e.g., 'schema_agent')
            
        Returns:
            Agent configuration or None if not found
        """
        agent_config = self.get(f'agents.{agent_name}')
        if agent_config:
            return AgentConfig(**agent_config)
        return None
    
    def get_oracle_config(self) -> OracleDatabaseConfig:
        """Get Oracle database configuration."""
        return OracleDatabaseConfig(
            host=self._app_config.oracle_host,
            port=self._app_config.oracle_port,
            service_name=self._app_config.oracle_service_name,
            user=self._app_config.oracle_user or "",
            password=self._app_config.oracle_password or "",
            encoding="UTF-8"
        )
    
    def get_postgresql_config(self) -> PostgreSQLDatabaseConfig:
        """Get PostgreSQL database configuration."""
        return PostgreSQLDatabaseConfig(
            host=self._app_config.postgres_host,
            port=self._app_config.postgres_port,
            database=self._app_config.postgres_db,
            user=self._app_config.postgres_user or "",
            password=self._app_config.postgres_password or ""
        )
    
    def get_migration_config(self) -> MigrationConfig:
        """Get migration configuration."""
        migration_config = self.get('migration', {})
        return MigrationConfig(
            batch_size=self._app_config.batch_size,
            max_workers=self._app_config.max_workers,
            enable_validation=self._app_config.enable_validation,
            validation_sample_size=migration_config.get('validation_sample_size', 100),
            retry_attempts=migration_config.get('retry_attempts', 3),
            retry_delay=migration_config.get('retry_delay', 2)
        )
    
    def get_logging_config(self) -> LoggingConfig:
        """Get logging configuration."""
        logging_config = self.get('logging', {})
        return LoggingConfig(
            level=self._app_config.log_level,
            format=logging_config.get('format', '%(asctime)s - %(name)s - %(levelname)s - %(message)s'),
            file=self._app_config.log_file,
            console=logging_config.get('console', True)
        )
    
    def get_feature_flags(self) -> FeatureFlags:
        """Get feature flags."""
        features = self.get('features', {})
        return FeatureFlags(**features)


# Global configuration instance
_config_loader: Optional[ConfigLoader] = None


def get_config(config_path: Optional[str] = None) -> ConfigLoader:
    """Get global configuration instance.
    
    Args:
        config_path: Optional path to configuration file
        
    Returns:
        ConfigLoader instance
    """
    global _config_loader
    if _config_loader is None:
        _config_loader = ConfigLoader(config_path)
    return _config_loader
