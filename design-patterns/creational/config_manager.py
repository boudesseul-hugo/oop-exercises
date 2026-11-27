"""Singleton pattern: the configuration file is read once and shared."""

import json
import threading
from copy import deepcopy
from pathlib import Path
from typing import Any

DEFAULT_PATH = Path(__file__).with_name("config.json")
_CONSTRUCTOR_KEY = object()


class ConfigManager:
    _instance: "ConfigManager | None" = None
    _lock = threading.Lock()

    def __init__(self, path: Path, key: object = None) -> None:
        if key is not _CONSTRUCTOR_KEY:
            raise TypeError("use ConfigManager.get_instance()")
        with open(path, encoding="utf-8") as file:
            self._data: dict = json.load(file)

    @classmethod
    def get_instance(cls, path: Path | str = DEFAULT_PATH) -> "ConfigManager":
        """Return the shared instance. `path` only matters on the first call."""
        if cls._instance is None:
            with cls._lock:  # two threads must not both create it
                if cls._instance is None:
                    cls._instance = cls(Path(path), _CONSTRUCTOR_KEY)
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """Forget the instance, so tests can load their own configuration."""
        with cls._lock:
            cls._instance = None

    def get(self, key: str) -> Any:
        """Read a nested value with a dotted key, e.g. "database.host"."""
        value: Any = self._data
        for part in key.split("."):
            if not isinstance(value, dict) or part not in value:
                raise KeyError(f"missing configuration key: {key}")
            value = value[part]
        # A copy, so that callers cannot change the shared configuration.
        return deepcopy(value)


# The four services of the original code -----------------------------------
def connect_database() -> None:
    config = ConfigManager.get_instance()
    host, port = config.get("database.host"), config.get("database.port")
    print(f"Connecting to database at {host}:{port}")


def send_email(to: str, subject: str) -> None:
    config = ConfigManager.get_instance()
    sender = config.get("email.sender")
    smtp_host = config.get("email.smtp_host")
    print(f"Sending email from {sender} via {smtp_host}")


def process_payment(amount: float) -> None:
    config = ConfigManager.get_instance()
    environment = config.get("payment.environment")
    print(f"Processing {amount}€ in {environment} mode")


def start_application() -> None:
    config = ConfigManager.get_instance()
    print(f"Starting {config.get('app.name')} (debug={config.get('app.debug')})")


def main() -> None:
    start_application()
    connect_database()
    send_email("user@test.com", "Welcome")
    process_payment(99.99)


if __name__ == "__main__":
    main()
