#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the finished game engine of C from Zero (Mac Edition).
#
# BRIEF:
# Clang compiles every C file of the engine and links it with
# raylib and the macOS frameworks into one program, engine.
# Give the word run to start the game after it is built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# Stop at the first failed command
set -euo pipefail

# Folder of the engine, where the assets and shaders live
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"

# Every C file of the engine
SOURCES="main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c weapon.c effects.c"

# The macOS frameworks that raylib needs
FRAMEWORKS="-framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal"

# Compile and link the engine
cc -std=c17 -Wall -Wextra -I../lib/include $SOURCES ../lib/libraylib.a $FRAMEWORKS -o engine
echo "Built: engine"

# Run the game if asked to
if [ "${1:-}" = "run" ]; then
    ./engine
fi
