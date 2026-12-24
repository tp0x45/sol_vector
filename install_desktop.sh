#!/usr/bin/env bash
set -e
APP_DIR="$(cd "$(dirname "$0")" && pwd)"
DESKTOP_FILE="$HOME/.local/share/applications/sol-vector.desktop"
mkdir -p "$(dirname "$DESKTOP_FILE")"

EXEC_CMD="$APP_DIR/dist/sol_vector"
if [ ! -x "$EXEC_CMD" ]; then
  EXEC_CMD="$APP_DIR/.venv/bin/python $APP_DIR/main.py"
fi

cat > "$DESKTOP_FILE" <<EOF
[Desktop Entry]
Type=Application
Name=Sol Vector
Comment=Retro 3D Space Flight & Combat Simulator
Exec=$EXEC_CMD
Path=$APP_DIR
Icon=$APP_DIR/assets/icon.png
Terminal=false
Categories=Game;Simulation;
EOF

chmod +x "$DESKTOP_FILE"
echo "Installed launcher: $DESKTOP_FILE"
