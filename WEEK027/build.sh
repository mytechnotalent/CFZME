#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the program of this week: the game with a shotgun that fires.
#
# BRIEF:
# Clang compiles every C file of the week and links it with
# raylib and the macOS frameworks into one program, shoot.
# Give the word run to start the game after it is built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# Stop at the first failed command
set -euo pipefail

# Folder of this week, where the C files live
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"

# Every C file of the game as it stands this week
SOURCES="main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c weapon.c"

# The macOS frameworks that raylib needs
FRAMEWORKS="-framework Cocoa -framework IOKit -framework CoreVideo -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal"

# Compile and link the program
cc -std=c17 -Wall -Wextra -I../lib/include $SOURCES ../lib/libraylib.a $FRAMEWORKS -o shoot
echo "Built: shoot"

# Run the game if asked to
if [ "${1:-}" = "run" ]; then
    ./shoot
fi
