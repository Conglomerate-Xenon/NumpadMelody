#!/bin/sh
set -eu
cd "$(dirname "$(readlink -f "$0")")"
if ! python3 -c 'import tkinter, sqlite3' 2>/dev/null; then
    echo "Python 3, SQLite and Tkinter are required. See README.md." >&2
    exit 1
fi
exec python3 -B game.py
