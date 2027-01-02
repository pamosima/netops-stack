"""The server must not listen on the network with an empty or publicly known token."""

import os
import subprocess
import sys

import pytest


def start(token, host="0.0.0.0"):
    env = {**os.environ, "MCP_HOST": host, "MCP_API_TOKEN": token}
    return subprocess.run(
        [sys.executable, "-c", "import netops_mcp_server.server"], env=env, capture_output=True, text=True
    )


@pytest.mark.parametrize("token", ["", "change-me-if-exposed", "# Required when MCP_HOST is not loopback"])
def test_unsafe_tokens_are_refused(token):
    result = start(token)
    assert result.returncode != 0
    assert "MCP_API_TOKEN" in result.stderr


def test_random_token_is_accepted():
    assert start("4f0c1d7a9be2").returncode == 0


def test_loopback_needs_no_token():
    assert start("", "127.0.0.1").returncode == 0
