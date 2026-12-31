#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Run the program of this week: a quick bake of the lightmap.
#
# BRIEF:
# Blender runs bake_light.py with no window. The script bakes
# a small lightmap and exports the level into the out/ folder.
# Give the word figs to render the figures of the week instead.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# Stop at the first failed command
set -euo pipefail

# Folder of this week, where the Python files live
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"

# Blender, the program that runs the Python scripts
BLENDER="/Applications/Blender.app/Contents/MacOS/Blender"

# Render the figures and stop, if asked to
if [ "${1:-}" = "figs" ]; then
    "$BLENDER" --background --python light_figs.py
    exit 0
fi

# Bake the quick lightmap: 1024 pixels a side, 16 samples
"$BLENDER" --background --python bake_light.py -- 1024 16
echo "Baked: out/assets/lightmap.png"
