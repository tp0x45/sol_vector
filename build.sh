#!/usr/bin/env bash
set -e
source .venv/bin/activate
pyinstaller --noconfirm --onefile --windowed \
  --name sol_vector \
  --add-data "assets:assets" \
  main.py
echo "Build complete: dist/sol_vector"
