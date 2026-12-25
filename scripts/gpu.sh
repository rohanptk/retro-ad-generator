#!/usr/bin/env bash
# The one door for heavy work: bash scripts/gpu.sh <command...>     also: gpu.sh status | stop
# Plugged in: runs here, one job at a time. On battery: runs on Google Colab and brings the results back. Details: scripts/heavy.py
[ -n "$HEAVY" ] && exec "$@"      # already inside a heavy job
root="$(cd "$(dirname "$0")/.." && pwd -W)"
export GIT_BASH="$(cygpath -w "$BASH")" MSYS_NO_PATHCONV=1 PYTHONIOENCODING=utf-8
exec "$root/.venv-colab-cli/Scripts/python.exe" "$root/scripts/heavy.py" "$@"
