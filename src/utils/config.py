"""Configuration management utilities."""

import os
from pathlib import Path
from typing import Any, Dict, Optional

import yaml
from dotenv import load_dotenv


class ConfigError(Exception):
    """Raised when configuration is invalid or missing."""
    pass


def load_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    """
    Load configuration from YAML file.

    Args:
        config_path: Path to config file. If None, uses default location.

    Returns:
        Configuration dictionary

    Raises:
        ConfigError: If config file not found or invalid
    """
    if config_path is None:
        # Default to config/config.yaml relative to project root
        project_root = Path(__file__).parent.parent.parent
        config_path = project_root / "config" / "config.yaml"
    else:
        config_path = Path(config_path)

    if not config_path.exists():
        raise ConfigError(f"Configuration file not found: {config_path}")

    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)

        if not isinstance(config, dict):
            raise ConfigError("Configuration file must contain a YAML dictionary")

        # Load environment variables
        _load_env_file()

        return config

    except yaml.YAMLError as e:
        raise ConfigError(f"Invalid YAML in configuration file: {e}")
    except Exception as e:
        raise ConfigError(f"Error loading configuration: {e}")


def _load_env_file() -> None:
    """Load environment variables from .env file if it exists."""
    project_root = Path(__file__).parent.parent.parent
    env_file = project_root / "config" / ".env"

    if env_file.exists():
        load_dotenv(env_file)
    else:
        # Try loading from project root as well
        env_file = project_root / ".env"
        if env_file.exists():
            load_dotenv(env_file)


def get_api_key(provider: str) -> str:
    """
    Get API key for specified provider from environment.

    Args:
        provider: Provider name ('openai' or 'google')

    Returns:
        API key string

    Raises:
        ConfigError: If API key not found
    """
    key_map = {
        'openai': 'OPENAI_API_KEY',
        'google': 'GOOGLE_API_KEY',
    }

    if provider not in key_map:
        raise ConfigError(f"Unknown provider: {provider}. Must be one of {list(key_map.keys())}")

    env_var = key_map[provider]
    api_key = os.getenv(env_var)

    if not api_key:
        raise ConfigError(
            f"API key not found. Please set {env_var} in your environment or .env file"
        )

    return api_key


def get_output_path(config: Dict[str, Any], filename: str) -> Path:
    """
    Get full path for output file.

    Args:
        config: Configuration dictionary
        filename: Name of output file

    Returns:
        Full path to output file
    """
    project_root = Path(__file__).parent.parent.parent
    output_dir = project_root / config.get('output', {}).get('base_dir', 'output')
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir / filename


def validate_config(config: Dict[str, Any]) -> None:
    """
    Validate configuration has required fields.

    Args:
        config: Configuration dictionary

    Raises:
        ConfigError: If configuration is invalid
    """
    required_sections = ['profile_generation', 'llm_analysis', 'clustering', 'output']

    for section in required_sections:
        if section not in config:
            raise ConfigError(f"Missing required configuration section: {section}")

    # Validate profile generation config
    pg_config = config['profile_generation']
    if 'primary_variables' not in pg_config or not pg_config['primary_variables']:
        raise ConfigError("profile_generation.primary_variables must be defined")

    # Validate LLM config
    llm_config = config['llm_analysis']
    if 'provider' not in llm_config:
        raise ConfigError("llm_analysis.provider must be defined")

    if llm_config['provider'] not in ['openai', 'google']:
        raise ConfigError("llm_analysis.provider must be 'openai' or 'google'")
