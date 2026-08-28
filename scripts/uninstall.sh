#!/usr/bin/env bash
set -euo pipefail

fail() {
    printf 'cpath uninstall: %s\n' "$1" >&2
    exit 1
}

[[ -n "${HOME:-}" && "$HOME" = /* ]] || fail "HOME must be an absolute path"
command -v python3 >/dev/null 2>&1 || fail "Python 3 is required"

purge_config=false
case "${1:-}" in
    "") ;;
    --purge-config) purge_config=true ;;
    *) fail "unknown option: $1" ;;
esac

readonly BIN_DIR="${CPATH_BIN_DIR:-$HOME/.local/bin}"
readonly DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
readonly CONFIG_HOME="${XDG_CONFIG_HOME:-$HOME/.config}"
readonly CACHE_HOME="${XDG_CACHE_HOME:-$HOME/.cache}"
readonly APP_DIR="$DATA_HOME/cpath"
readonly COMMAND_PATH="$BIN_DIR/cpath"
readonly BASH_ALIASES="$HOME/.bash_aliases"

python3 - "$BASH_ALIASES" <<'PY'
from pathlib import Path
import sys
import tempfile

begin = "# >>> cpath shell integration >>>"
end = "# <<< cpath shell integration <<<"
path = Path(sys.argv[1])
if not path.exists():
    raise SystemExit(0)

original = path.read_text(encoding="utf-8")
lines = original.splitlines(keepends=True)
begin_indexes = [index for index, line in enumerate(lines) if line.rstrip("\r\n") == begin]
end_indexes = [index for index, line in enumerate(lines) if line.rstrip("\r\n") == end]
if len(begin_indexes) != len(end_indexes) or len(begin_indexes) > 1:
    raise SystemExit("cpath uninstall: malformed or duplicate integration markers in ~/.bash_aliases")
if not begin_indexes:
    raise SystemExit(0)
if begin_indexes[0] >= end_indexes[0]:
    raise SystemExit("cpath uninstall: malformed integration markers in ~/.bash_aliases")

updated = "".join(lines[: begin_indexes[0]] + lines[end_indexes[0] + 1 :])
with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as handle:
    handle.write(updated)
    temporary_path = Path(handle.name)
temporary_path.chmod(path.stat().st_mode)
temporary_path.replace(path)
PY

if [[ -L "$COMMAND_PATH" && "$(readlink -- "$COMMAND_PATH")" == "$APP_DIR/cpath" ]]; then
    rm -f -- "$COMMAND_PATH"
elif [[ -e "$COMMAND_PATH" || -L "$COMMAND_PATH" ]]; then
    printf 'cpath uninstall: preserving unmanaged %s\n' "$COMMAND_PATH" >&2
fi

rm -f -- \
    "$APP_DIR/cpath" \
    "$APP_DIR/uninstall" \
    "$APP_DIR/shell/bash/cpath.bash" \
    "$APP_DIR/src/cpath/__init__.py" \
    "$APP_DIR/src/cpath/__main__.py" \
    "$APP_DIR/src/cpath/cli.py" \
    "$APP_DIR/src/cpath/resolver.py"
rmdir -- "$APP_DIR/shell/bash" "$APP_DIR/shell" 2>/dev/null || true
rmdir -- "$APP_DIR/src/cpath" "$APP_DIR/src" 2>/dev/null || true
rmdir -- "$APP_DIR" 2>/dev/null || true
rmdir -- "$CACHE_HOME/cpath" 2>/dev/null || true

if $purge_config; then
    rmdir -- "$CONFIG_HOME/cpath" 2>/dev/null || \
        printf 'cpath uninstall: config retained because it is not empty: %s\n' "$CONFIG_HOME/cpath" >&2
else
    printf 'CPath configuration retained at %s\n' "$CONFIG_HOME/cpath"
fi

printf 'CPath uninstalled successfully.\n'
