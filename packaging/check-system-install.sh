#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-or-later
set -e

check_system_install() {
    target="$1/usr/share/cinnamon/applets/$2"
    marker="$target/.cinnamon-quick-hub-$3"
    checker="$1/usr/bin/cinnamon-quick-hub-check"
    if [ -L "$target" ] || { [ -e "$target" ] && [ ! -f "$marker" ]; }; then
        echo "Conflicting Cinnamon Quick Hub installation at $target." >&2
        echo "Move the existing system copy out of the Cinnamon applets directory before installing." >&2
        return 1
    fi
    if [ -L "$checker" ] || { [ -e "$checker" ] && [ ! -f "$marker" ]; }; then
        echo "Conflicting executable at $checker." >&2
        echo "Move the existing command out of the way before installing." >&2
        return 1
    fi
}
