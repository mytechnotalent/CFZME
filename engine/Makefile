# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the cumulative demo engine for C From Zero (Mac Edition).
#
# BRIEF:
# make        builds the engine, linking raylib and the frameworks.
# make clean  removes the engine that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 29, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The engine program
PROGRAM := engine

# Compiler, warnings, and raylib headers (vendored once in ../lib)
CC := cc
CFLAGS := -std=c17 -Wall -Wextra -I../lib/include

# raylib and the macOS frameworks it needs
RAYLIB := ../lib/libraylib.a
FRAMEWORKS := -framework Cocoa -framework IOKit -framework CoreVideo \
              -framework CoreAudio -framework OpenGL -framework QuartzCore -framework Metal

# Every C file of the engine
SOURCES := main.c game.c world.c player.c door.c item.c sfx.c box.c drone.c weapon.c effects.c

# Build the engine by default
all: $(PROGRAM)

# Compile and link the engine with raylib and the frameworks
$(PROGRAM): $(SOURCES)
	$(CC) $(CFLAGS) $(SOURCES) $(RAYLIB) $(FRAMEWORKS) -o $@

# Remove the engine that was built
clean:
	rm -f $(PROGRAM)

# Mark the rules that do not make a file of their own name
.PHONY: all clean
