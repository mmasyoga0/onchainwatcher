"""Configuration loader for OnchainWatcher."""

import os
from pathlib import Path
from typing import Optional

import yaml


class Config:
    """Application configuration."""

    def __init__(self, config_path: Optional[str] = None):
        self._config = {}
        if config_path and Path(config_path).exists():
            with open(config_path) as f:
                self._config = yaml.safe_load(f) or {}

    @property
    def rpc_url(self) -> str:
        return os.getenv(
            "RPC_URL",
            self._config.get("rpc_url", "https://eth.llamarpc.com")
        )

    @property
    def chain(self) -> str:
        return self._config.get("chain", "ethereum")

    @property
    def db_path(self) -> str:
        return self._config.get("db_path", "onchainwatcher.db")

    @property
    def model_provider(self) -> str:
        return os.getenv(
            "MODEL_PROVIDER",
            self._config.get("model_provider", "xiaomi")
        )

    @property
    def model_name(self) -> str:
        return os.getenv(
            "MODEL_NAME",
            self._config.get("model_name", "MiMo-VL-7B-RL")
        )

    @property
    def api_host(self) -> str:
        return self._config.get("api_host", "0.0.0.0")

    @property
    def api_port(self) -> int:
        return self._config.get("api_port", 8080)

    @property
    def whale_threshold(self) -> float:
        """Minimum % of supply to be considered a whale."""
        return self._config.get("whale_threshold", 1.0)
