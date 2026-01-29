"""Configuration handling for Audio Translator."""

import os
from pathlib import Path
from typing import Dict, Any
import yaml


DEFAULT_CONFIG = {
    "lm_studio": {
        "base_url": "http://localhost:1234/v1",
        "model": "whisper-1",
        "timeout": 300,
    },
    "audio": {
        "temp_dir": "/tmp/audio-translator",
        "sample_rate": 16000,
        "format": "wav",
    },
}


class Config:
    """Configuration manager."""

    def __init__(self, config_path: str = None):
        """Initialize config from file or defaults.
        
        Args:
            config_path: Path to YAML config file. If None, uses default config.
        """
        self.data = DEFAULT_CONFIG.copy()
        
        if config_path and Path(config_path).exists():
            with open(config_path, "r") as f:
                user_config = yaml.safe_load(f)
                if user_config:
                    self._merge_config(user_config)
        
        # Ensure temp dir exists
        temp_dir = Path(self.data["audio"]["temp_dir"])
        temp_dir.mkdir(parents=True, exist_ok=True)
    
    def _merge_config(self, user_config: Dict[str, Any]):
        """Merge user config into defaults."""
        for key, value in user_config.items():
            if key in self.data and isinstance(value, dict):
                self.data[key].update(value)
            else:
                self.data[key] = value
    
    def get(self, key: str, default=None):
        """Get config value by dot-notation key.
        
        Example:
            config.get("lm_studio.base_url")
        """
        keys = key.split(".")
        value = self.data
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
        return value if value is not None else default
    
    def set(self, key: str, value: Any):
        """Set config value by dot-notation key."""
        keys = key.split(".")
        target = self.data
        for k in keys[:-1]:
            if k not in target:
                target[k] = {}
            target = target[k]
        target[keys[-1]] = value
