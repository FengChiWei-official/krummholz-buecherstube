"""tools/py.sh: resolve the interpreter that actually works, never guess.

The failure it exists for: `python3` is the bare system interpreter (no pytest,
sometimes no `tomllib`), while the real one is a venv, a conda env or a uv build.
"""

from __future__ import annotations

import os
import subprocess
import sys

from conftest import REPO

PY = REPO / "tools" / "py.sh"


def run_py(*args: str, env: dict | None = None):
    return subprocess.run([str(PY), *args], capture_output=True, text=True,
                          env=dict(os.environ, **(env or {})), cwd=str(REPO))


def test_show_names_an_executable_interpreter():
    proc = run_py("--show")
    assert proc.returncode == 0, proc.stderr
    path = proc.stdout.splitlines()[0]
    assert os.path.isabs(path) and os.access(path, os.X_OK)
    assert "Python 3." in proc.stdout


def test_it_runs_code_with_the_resolved_interpreter():
    proc = run_py("-c", "import sys; print(sys.executable)")
    assert proc.returncode == 0, proc.stderr
    assert os.access(proc.stdout.strip(), os.X_OK)


def test_vault_python_override_wins():
    target = sys.executable
    proc = run_py("--show", env={"VAULT_PYTHON": target})
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.splitlines()[0] == target
    assert "$VAULT_PYTHON" in proc.stdout


def test_a_broken_override_is_an_error_not_a_fallthrough():
    proc = run_py("--show", env={"VAULT_PYTHON": "/nonexistent/python3"})
    assert proc.returncode == 2
    assert "$VAULT_PYTHON=/nonexistent/python3" in proc.stderr


def test_a_pytest_run_gets_a_pytest():
    """pytest is supplied (uv) when the resolved interpreter lacks it."""
    proc = run_py("-m", "pytest", "--version")
    assert proc.returncode == 0, proc.stderr
    assert "pytest" in proc.stdout
