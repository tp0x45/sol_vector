#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if [ ! -f "dist/sol_vector" ]; then
    ./build.sh
fi

mkdir -p "$HOME/.local/bin"
mkdir -p "$HOME/.local/share/icons"
mkdir -p "$HOME/.local/share/applications"

cp "dist/sol_vector" "$HOME/.local/bin/sol_vector"
chmod +x "$HOME/.local/bin/sol_vector"

cat << 'EOF' > "$HOME/.local/share/icons/sol_vector.svg"
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">
  <rect width="128" height="128" rx="18" fill="#04080C"/>
  <polygon points="64,16 112,96 64,78 16,96" fill="none" stroke="#6EFFAF" stroke-width="5"/>
  <line x1="64" y1="16" x2="64" y2="78" stroke="#69E1FF" stroke-width="3"/>
</svg>
EOF

cat << EOF > "$HOME/.local/share/applications/sol_vector.desktop"
[Desktop Entry]
Type=Application
Name=Sol Vector
Comment=3D Wireframe Sol System Space Combat & Navigation Sim
Exec=$HOME/.local/bin/sol_vector
Icon=$HOME/.local/share/icons/sol_vector.svg
Terminal=false
Categories=Game;Simulation;
EOF

echo "Installed Sol Vector to $HOME/.local/bin/sol_vector and registered desktop launcher."
