import subprocess
import sys
from importlib.metadata import version
from pathlib import Path

import pytest


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    command = Path(sys.executable).with_name("docproof")
    return subprocess.run(
        [command, *args], capture_output=True, text=True, timeout=10, check=False
    )


@pytest.mark.parametrize("args", [(), ("--help",), ("-h",)])
def test_help_states_scope(args: tuple[str, ...]) -> None:
    result = run_cli(*args)
    assert result.returncode == 0
    assert "not implemented" in " ".join(result.stdout.split())
    assert "--version" in result.stdout
    assert not result.stderr


def test_installed_version() -> None:
    result = run_cli("--version")
    assert result.returncode == 0
    assert result.stdout.strip() == f"docproof {version('docproof')}"
    assert not result.stderr


@pytest.mark.parametrize("argument", ["inspect", "verify", "example.pdf", "--ver"])
def test_unsupported_requests(argument: str) -> None:
    result = run_cli(argument)
    assert result.returncode == 2
    assert "error:" in result.stderr
    assert not result.stdout
