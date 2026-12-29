
"""Optional Langfuse tracing helpers for the agent."""

import os

from dotenv import load_dotenv

# Load local configuration before checking tracing credentials.
load_dotenv()


def get_langfuse_handler():
    """Return a Langfuse callback handler when credentials are configured."""
    public_key = os.getenv("LANGFUSE_PUBLIC_KEY")
    secret_key = os.getenv("LANGFUSE_SECRET_KEY")

    if not public_key or not secret_key:
        return None

    from langfuse.langchain import CallbackHandler

    return CallbackHandler()


def add_langfuse_callback(config: dict) -> dict:
    """Attach Langfuse tracing to a graph invocation when configured."""
    handler = get_langfuse_handler()

    if handler is None:
        return config

    updated_config = dict(config)
    callbacks = list(updated_config.get("callbacks", []))
    callbacks.append(handler)
    updated_config["callbacks"] = callbacks

    return updated_config
