
"""Load and validate restaurant client configuration."""

from pathlib import Path

import yaml


DEFAULT_CLIENT_CONFIG = (
    Path(__file__).resolve().parent.parent
    / "config"
    / "client.yaml"
)


def load_client_config(path=None):
    """Load a client YAML file and validate its required settings."""

    config_path = Path(path) if path else DEFAULT_CLIENT_CONFIG

    if not config_path.is_file():
        raise FileNotFoundError(
            f"Client configuration not found: {config_path}"
        )

    with config_path.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ValueError("Client configuration must be a YAML mapping.")

    required_fields = [
        "client_name",
        "business_type",
        "city",
        "language",
        "timezone",
        "contact_hours",
        "currency",
    ]

    for field in required_fields:
        value = config.get(field)

        if not isinstance(value, str) or not value.strip():
            raise ValueError(
                f"Missing or invalid client configuration field: {field}"
            )

        if "<" in value or ">" in value:
            raise ValueError(
                f"Replace the placeholder value for: {field}"
            )

    needs_approval = config.get("needs_approval", [])

    if not isinstance(needs_approval, list) or not all(
        isinstance(action, str) and action.strip()
        for action in needs_approval
    ):
        raise ValueError(
            "needs_approval must be a list of non-empty strings."
        )

    return config
