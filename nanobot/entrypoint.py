#!/usr/bin/env python3
"""Entrypoint for nanobot Docker deployment.

Resolves environment variables into the config at runtime, then launches nanobot gateway.
"""

import json
import os
import sys


def resolve_config() -> str:
    """Read config.json, inject env var values, and write a resolved config."""
    config_path = os.path.join(os.path.dirname(__file__), "config.json")
    resolved_path = os.path.join(os.path.dirname(__file__), "config.resolved.json")

    with open(config_path, "r") as f:
        config = json.load(f)

    # Inject LLM provider config from environment
    llm_api_key = os.environ.get("LLM_API_KEY", "")
    llm_api_base = os.environ.get("LLM_API_BASE_URL", "")
    llm_api_model = os.environ.get("LLM_API_MODEL", "")

    if "providers" not in config:
        config["providers"] = {}

    config["providers"]["custom"] = {
        "apiKey": llm_api_key,
        "apiBase": llm_api_base,
        "extraHeaders": None,
    }

    # Set default model if not already set
    if "agents" in config and "defaults" in config["agents"]:
        if llm_api_model and "model" not in config["agents"]["defaults"]:
            config["agents"]["defaults"]["model"] = llm_api_model

    # Inject gateway config
    gateway_host = os.environ.get("NANOBOT_GATEWAY_CONTAINER_ADDRESS", "0.0.0.0")
    gateway_port = os.environ.get("NANOBOT_GATEWAY_CONTAINER_PORT", "8765")

    if "gateway" not in config:
        config["gateway"] = {}
    config["gateway"]["host"] = gateway_host
    config["gateway"]["port"] = int(gateway_port)

    # Inject webchat channel config
    webchat_host = os.environ.get("NANOBOT_WEBCHAT_CONTAINER_ADDRESS", "0.0.0.0")
    webchat_port = os.environ.get("NANOBOT_WEBCHAT_CONTAINER_PORT", "8766")
    access_key = os.environ.get("NANOBOT_ACCESS_KEY", "")

    if "channels" not in config:
        config["channels"] = {}

    config["channels"]["webchat"] = {
        "enabled": True,
        "host": webchat_host,
        "port": int(webchat_port),
        "accessKey": access_key,
        "allowFrom": ["*"],
    }

    # Inject MCP server environment variables
    lms_backend_url = os.environ.get("NANOBOT_LMS_BACKEND_URL", "")
    lms_api_key = os.environ.get("NANOBOT_LMS_API_KEY", "")

    if "tools" not in config:
        config["tools"] = {}
    if "mcpServers" not in config["tools"]:
        config["tools"]["mcpServers"] = {}

    # Use Python from venv to run MCP server directly (uv not available in final image)
    config["tools"]["mcpServers"]["lms"] = {
        "command": "/app/nanobot/.venv/bin/python",
        "args": ["-m", "mcp_lms"],
        "env": {
            "NANOBOT_LMS_BACKEND_URL": lms_backend_url,
            "NANOBOT_LMS_API_KEY": lms_api_key,
        },
    }

    # Write resolved config
    with open(resolved_path, "w") as f:
        json.dump(config, f, indent=2)

    return resolved_path


def main():
    """Resolve config and launch nanobot gateway."""
    resolved_config = resolve_config()
    workspace = os.path.join(os.path.dirname(__file__), "workspace")

    # Ensure workspace exists
    os.makedirs(workspace, exist_ok=True)

    # Launch nanobot gateway
    os.execvp(
        "nanobot",
        ["nanobot", "gateway", "--config", resolved_config, "--workspace", workspace],
    )


if __name__ == "__main__":
    main()
