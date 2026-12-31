# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the finished game of the book, which lives in ../engine.
#
# BRIEF:
# make        builds the engine next door by running its Makefile.
# make map    prints the module map of the engine's source files.
# make clean  removes the engine program that was built.
#
# AUTHOR: Kevin Thomas
# CREATION DATE: December 30, 2026
# UPDATE DATE: December 30, 2026
# =============================================================

# The folder that holds the finished game
ENGINE := ../engine

# Build the engine by default
all:
	$(MAKE) -C $(ENGINE)

# Print the module map, read from the engine's real source files
map:
	python3 module_map.py $(ENGINE)

# Remove the engine program that was built
clean:
	$(MAKE) -C $(ENGINE) clean

# Mark the rules that do not make a file of their own name
.PHONY: all map clean
