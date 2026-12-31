#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the program of this week from its three files.
#
# BRIEF:
# Clang compiles main.c and greeting.c and links them into one
# program called greeting that you can run. This does the same
# job as make, for a reader who would rather run a script.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# Stop at the first failed command
set -euo pipefail

# Folder of this week, the program, and its C files
HERE="$(cd "$(dirname "$0")" && pwd)"
PROGRAM="greeting"
SOURCES="main.c greeting.c"

# Compile every C file and link them into one program
cd "$HERE"
cc -std=c17 -Wall -Wextra $SOURCES -o "$PROGRAM"

# Say that the build worked
echo "Built: $PROGRAM"
