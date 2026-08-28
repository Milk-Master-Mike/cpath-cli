# CPath Bash integration.
# Source this file from an interactive shell; installation is handled separately.

cpath() {
    local destination
    local status

    destination="$(command cpath "$@")"
    status=$?
    if ((status != 0)); then
        return "$status"
    fi

    builtin cd -- "$destination"
}
