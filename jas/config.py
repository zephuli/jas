"""Configuration management for JAS."""

import os
from pathlib import Path
from typing import Any

try:
    import tomllib
except ImportError:
    import tomli as tomllib


class Config:
    """Configuration manager for JAS application."""

    def __init__(self, config_path: Path | None = None):
        """Initialize configuration.

        Args:
            config_path: Path to config file. Defaults to ~/.config/jas/config.toml
        """
        if config_path is None:
            config_path = Path.home() / ".config" / "jas" / "config.toml"

        self.config_path = config_path
        self._config: dict[str, Any] = {}
        self._load_config()

    def _load_config(self) -> None:
        """Load configuration from file, using defaults if file doesn't exist."""
        if self.config_path.exists():
            with open(self.config_path, "rb") as f:
                self._config = tomllib.load(f)
        else:
            # Use default configuration
            self._config = self._get_defaults()

    def _get_defaults(self) -> dict[str, Any]:
        """Get default configuration."""
        return {
            "database": {
                "path": str(Path.home() / ".local" / "share" / "jas" / "jas.db"),
            },
            "notes": {
                "directory": str(Path.home() / "jas-notes"),
                "editor": os.environ.get("EDITOR", "vim"),
            },
            "calendar": {
                "ical_sources": [],
                "sync_interval_minutes": 15,
            },
            "time_manager": {
                "session_duration_minutes": 30,
                "break_duration_minutes": 5,
                "meeting_warning_minutes": 10,
            },
            "notifications": {
                "enabled": True,
                "sound": True,
            },
        }

    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by dot-notation key.

        Args:
            key: Configuration key (e.g., 'database.path')
            default: Default value if key not found

        Returns:
            Configuration value
        """
        keys = key.split(".")
        value = self._config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    @property
    def database_path(self) -> Path:
        """Get database path."""
        path_str = self.get("database.path")
        return Path(path_str).expanduser()

    @property
    def notes_directory(self) -> Path:
        """Get notes directory path."""
        path_str = self.get("notes.directory")
        return Path(path_str).expanduser()

    @property
    def editor(self) -> str:
        """Get editor command."""
        return self.get("notes.editor", "vim")


# Global configuration instance
_config: Config | None = None


def get_config() -> Config:
    """Get global configuration instance."""
    global _config
    if _config is None:
        _config = Config()
    return _config
