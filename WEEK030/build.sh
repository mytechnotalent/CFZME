#!/bin/bash
# =============================================================
# FILE: build.sh
#
# DESCRIPTION:
# Build the finished game of the book, which lives in ../engine.
#
# BRIEF:
# This week adds no program of its own. The script steps into
# the engine folder next door and runs the engine's own build
# script. Give the word run to start the game after it is built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# Stop at the first failed command
set -euo pipefail

# Folder of this week, and the engine folder beside it
HERE="$(cd "$(dirname "$0")" && pwd)"
ENGINE="$HERE/../engine"

# Hand the work, and the word run if it was given, to the engine's script
"$ENGINE/build.sh" "${1:-}"
