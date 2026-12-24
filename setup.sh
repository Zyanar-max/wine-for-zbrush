#!/bin/sh
# Opens the setup window (the same as double-clicking "Install Wine for ZBrush").
exec python3 "$(dirname "$(realpath "$0")")/setup.py" "$@"
