#!/usr/bin/env bash
set -euo pipefail

readonly BEGIN_MARKER="# >>> cpath shell integration >>>"
readonly END_MARKER="# <<< cpath shell integration <<<"

fail() {
    printf 'cpath install: %s\n' "$1" >&2
    exit 1
}

[[ -n "${HOME:-}" && "$HOME" = /* ]] || fail "HOME must be an absolute path"
command -v python3 >/dev/null 2>&1 || fail "Python 3.10 or newer is required"
python3 -c 'import sys; raise SystemExit(sys.version_info < (3, 10))' \
    || fail "Python 3.10 or newer is required"

readonly SOURCE_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
readonly BIN_DIR="${CPATH_BIN_DIR:-$HOME/.local/bin}"
readonly DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
readonly CONFIG_HOME="${XDG_CONFIG_HOME:-$HOME/.config}"
readonly CACHE_HOME="${XDG_CACHE_HOME:-$HOME/.cache}"
readonly APP_DIR="$DATA_HOME/cpath"
readonly CORE_DIR="$APP_DIR/src/cpath"
readonly BRIDGE_DIR="$APP_DIR/shell/bash"
readonly COMMAND_PATH="$BIN_DIR/cpath"
readonly BASH_ALIASES="$HOME/.bash_aliases"

if [[ -e "$COMMAND_PATH" || -L "$COMMAND_PATH" ]]; then
    if [[ ! -L "$COMMAND_PATH" || "$(readlink -- "$COMMAND_PATH")" != "$APP_DIR/cpath" ]]; then
        fail "$COMMAND_PATH already exists and is not managed by CPath"
    fi
fi

python3 - "$BASH_ALIASES" <<'PY'
from pathlib import Path
import sys

begin = "# >>> cpath shell integration >>>"
end = "# <<< cpath shell integration <<<"
path = Path(sys.argv[1])
if not path.exists():
    raise SystemExit(0)

lines = path.read_text(encoding="utf-8").splitlines()
begin_indexes = [index for index, line in enumerate(lines) if line == begin]
end_indexes = [index for index, line in enumerate(lines) if line == end]
if len(begin_indexes) != len(end_indexes) or len(begin_indexes) > 1:
    raise SystemExit("cpath install: malformed or duplicate integration markers in ~/.bash_aliases")
if begin_indexes and begin_indexes[0] >= end_indexes[0]:
    raise SystemExit("cpath install: malformed integration markers in ~/.bash_aliases")
PY

install -d -- "$BIN_DIR" "$CORE_DIR" "$BRIDGE_DIR"
install -d -- "$CONFIG_HOME/cpath" "$CACHE_HOME/cpath"
install -m 755 -- "$SOURCE_ROOT/cpath" "$APP_DIR/cpath"
install -m 755 -- "$SOURCE_ROOT/scripts/uninstall.sh" "$APP_DIR/uninstall"
install -m 644 -- "$SOURCE_ROOT"/src/cpath/*.py "$CORE_DIR/"
install -m 644 -- "$SOURCE_ROOT/shell/bash/cpath.bash" "$BRIDGE_DIR/cpath.bash"
ln -sfn -- "$APP_DIR/cpath" "$COMMAND_PATH"

python3 - "$BASH_ALIASES" "$BRIDGE_DIR/cpath.bash" <<'PY'
from pathlib import Path
import shlex
import sys
import tempfile

begin = "# >>> cpath shell integration >>>"
end = "# <<< cpath shell integration <<<"
path = Path(sys.argv[1])
bridge = sys.argv[2]
original = path.read_text(encoding="utf-8") if path.exists() else ""
lines = original.splitlines(keepends=True)
begin_indexes = [index for index, line in enumerate(lines) if line.rstrip("\r\n") == begin]
end_indexes = [index for index, line in enumerate(lines) if line.rstrip("\r\n") == end]

if len(begin_indexes) != len(end_indexes) or len(begin_indexes) > 1:
    raise SystemExit("cpath install: malformed or duplicate integration markers in ~/.bash_aliases")
if begin_indexes and begin_indexes[0] >= end_indexes[0]:
    raise SystemExit("cpath install: malformed integration markers in ~/.bash_aliases")

block = (
    f"{begin}\n"
    f"[ -r {shlex.quote(bridge)} ] && source {shlex.quote(bridge)}\n"
    f"{end}\n"
)
if begin_indexes:
    updated = "".join(lines[: begin_indexes[0]]) + block + "".join(lines[end_indexes[0] + 1 :])
else:
    separator = "" if not original or original.endswith("\n") else "\n"
    updated = original + separator + block

path.parent.mkdir(parents=True, exist_ok=True)
with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as handle:
    handle.write(updated)
    temporary_path = Path(handle.name)
temporary_path.chmod(path.stat().st_mode if path.exists() else 0o644)
temporary_path.replace(path)
PY

if [[ ":$PATH:" != *":$BIN_DIR:"* ]]; then
    printf 'cpath install: warning: add %s to PATH\n' "$BIN_DIR" >&2
fi

printf 'CPath installed successfully.\n'
printf 'Reload Bash or run: source %q\n' "$BASH_ALIASES"
