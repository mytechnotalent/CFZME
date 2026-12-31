#!/usr/bin/env python3
"""Print the low and high edge of a box on each axis: a first Python program.

Run it from the ``WEEK013`` folder::

    python3 first.py
"""

from __future__ import annotations

from pathlib import Path

#: The folder this script lives in.
HERE: Path = Path(__file__).resolve().parent

#: The center and the size of one box, as x, y, z in meters.
CENTER: tuple[float, float, float] = (0.0, -0.125, 0.0)
SIZE: tuple[float, float, float] = (8.0, 0.25, 8.0)


def half(length: float) -> float:
    """Return half of a length.

    Args:
        length: The length to halve, in meters.

    Returns:
        Half of the length, in meters.
    """
    return length / 2.0


def main() -> None:
    """Print the script's folder, then the box's two edges on each axis.

    Returns:
        None.
    """
    print(f"This script lives in {HERE.name}")
    for k in range(3):
        low = CENTER[k] - half(SIZE[k])
        high = CENTER[k] + half(SIZE[k])
        print(f"axis {k}: low {low} high {high}")


if __name__ == "__main__":
    main()
