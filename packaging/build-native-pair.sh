#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-or-later
set -eu

format=$1
version=$2
output=$3
previous=$4

# Build a distinct lower version for the upgrade test. If the requested
# release is 0.0.0, use the two outputs in reverse order for that test.
fixture=0.0.0
if [ "$version" = "$fixture" ]; then
    fixture=0.0.1
fi
python3 packaging/build.py "$format" "$version" "$output"
python3 packaging/build.py "$format" "$fixture" "$previous"
