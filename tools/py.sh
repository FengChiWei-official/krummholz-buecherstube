#!/bin/sh
# tools/py.sh — the vault's Python: find the interpreter that actually works
# here, then run it. `python3` is often the bare system interpreter (no pytest,
# sometimes too old for `tomllib`), while the real one is a venv, an activated
# conda/mamba env, or a uv-managed build. Never guess which — ask this script.
#
#   tools/py.sh --show                 # which interpreter, and why that one
#   tools/py.sh tools/vault.py check   # run the tools
#   tools/py.sh -m pytest -q           # run the suite (pytest supplied via uv
#                                      # when the resolved interpreter lacks it)
#
# Resolution ladder — first candidate that imports `tomllib` (the tools need
# 3.11+; a 3.9 without it is a trap, not an interpreter):
#   1  $VAULT_PYTHON                  explicit override; broken = exit 2
#   2  .venv/bin/python | venv/bin/python
#   3  $CONDA_PREFIX/bin/python       an activated conda / mamba / micromamba env
#   4  python3, python                first one on PATH that works
#   5  uv-managed build               `uv python find`, then `uv run --python 3`
#
# pytest is required only when an argument mentions it. If the resolved
# interpreter cannot import pytest, the run happens in an ephemeral
# `uv run --with pytest` env instead; with no uv installed the script prints the
# exact install command and exits 2 — it never silently runs the wrong Python.
#
# Exit codes: whatever the interpreter exits; 2 = no usable interpreter.

set -u

root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd) || exit 2
label=
base=

probe() {  # probe INTERPRETER — 3.11+ and stdlib-complete enough for the tools
    [ -n "$1" ] && [ -x "$1" ] || return 1
    "$1" -c 'import tomllib' >/dev/null 2>&1
}

has_pytest() {
    "$1" -c 'import pytest' >/dev/null 2>&1
}

need_pytest=0
for arg in "$@"; do
    case $arg in
        *pytest*) need_pytest=1 ;;
    esac
done

# 1. explicit override — a broken one is an error, not a hint to keep looking
if [ -n "${VAULT_PYTHON:-}" ]; then
    if probe "$VAULT_PYTHON"; then
        base=$VAULT_PYTHON label='$VAULT_PYTHON'
    else
        printf 'tools/py.sh: $VAULT_PYTHON=%s is not an executable Python 3.11+\n' \
            "$VAULT_PYTHON" >&2
        printf '  fix it, or unset it and let the ladder pick\n' >&2
        exit 2
    fi
fi

# 2–4. repo venv, activated conda env, PATH
if [ -z "$base" ]; then
    conda_python=
    [ -n "${CONDA_PREFIX:-}" ] && conda_python="$CONDA_PREFIX/bin/python"
    for candidate in "$root/.venv/bin/python" "$root/venv/bin/python" "$conda_python" \
                     "$(command -v python3 2>/dev/null)" "$(command -v python 2>/dev/null)"; do
        [ -n "$candidate" ] || continue
        if probe "$candidate"; then
            base=$candidate
            case $candidate in
                "$root/.venv/bin/python"|"$root/venv/bin/python") label="repo venv" ;;
                "$conda_python") label='$CONDA_PREFIX (conda env)' ;;
                *) label="PATH $(basename "$candidate")" ;;
            esac
            break
        fi
    done
fi

# 5. last resort: whatever uv can find or provision
if [ -z "$base" ] && command -v uv >/dev/null 2>&1; then
    candidate=$(uv python find 2>/dev/null) || candidate=
    if probe "$candidate"; then
        base=$candidate label='uv python find'
    fi
fi

if [ -z "$base" ]; then
    printf 'tools/py.sh: no usable Python 3.11+ found\n' >&2
    printf '  install one:  uv python install 3.12   (or activate your conda env)\n' >&2
    printf '  or point at it:  VAULT_PYTHON=/path/to/python tools/py.sh --show\n' >&2
    exit 2
fi

runner=
if [ "$need_pytest" = 1 ] && ! has_pytest "$base"; then
    if command -v uv >/dev/null 2>&1; then
        runner='uv run --with pytest'
    else
        printf 'tools/py.sh: %s cannot import pytest and uv is not installed\n' "$base" >&2
        printf '  install pytest into it:  %s -m pip install pytest\n' "$base" >&2
        printf '  or install uv:           https://docs.astral.sh/uv/\n' >&2
        exit 2
    fi
fi

if [ "${1:-}" = "--show" ]; then
    pytest_note='pytest: present'
    has_pytest "$base" || pytest_note='pytest: missing → uv run --with pytest'
    printf '%s\n  ← %s | %s | %s\n' "$base" "$label" \
        "$("$base" -c 'import sys; print("Python " + ".".join(map(str, sys.version_info[:3])))')" \
        "$pytest_note"
    printf '  run:  tools/py.sh -m pytest -q\n'
    exit 0
fi

[ -n "$runner" ] || exec "$base" "$@"
# shellcheck disable=SC2086  # the runner is a fixed two-word prefix
exec $runner --quiet --no-project --python "$base" python "$@"
