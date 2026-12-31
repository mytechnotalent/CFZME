# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Run the program of this week: a quick bake of the lightmap.
#
# BRIEF:
# make        bakes a small lightmap into out/ with Blender.
# make figs   renders the figures of the week into img/.
# make clean  removes everything that the bake wrote.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# Blender, run with no window
BLENDER := /Applications/Blender.app/Contents/MacOS/Blender --background

# The lightmap's size in pixels and the Cycles samples for the bake
SIZE := 1024
SAMPLES := 16

# Bake the lightmap by default
all: bake

# Run the real pipeline at low quality; every file lands in out/
bake:
	$(BLENDER) --python bake_light.py -- $(SIZE) $(SAMPLES)

# Render the figures of the week
figs:
	$(BLENDER) --python light_figs.py

# Remove everything that the bake wrote
clean:
	rm -rf out

# Mark the rules that do not make a file of their own name
.PHONY: all bake figs clean
