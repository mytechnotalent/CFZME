#!/usr/bin/env python3
"""Draw the loudness of one of the game's sound files as text.

A WAV file is a long list of numbers called samples. This script reads every
sample of one of the files in ``engine/assets/sounds``, cuts the list into
equal slices, finds the loudest sample in each slice, and draws one column of
``#`` marks per slice. The outline you get is called the envelope of the sound.

Run it from the ``WEEK023`` folder with the name of a sound::

    python3 wave_plot.py step

It only reads the file. It changes nothing and it plays nothing.
"""

from __future__ import annotations

import struct
import sys
import wave
from pathlib import Path

#: The folder that holds the game's sound files.
SOUNDS: Path = Path(__file__).resolve().parent.parent / "engine" / "assets" / "sounds"
#: How many columns wide the picture is.
COLUMNS: int = 64
#: How many rows tall the picture is.
ROWS: int = 8
#: The largest value a 16-bit sample can hold.
FULL: int = 32767


def read_samples(path: Path) -> tuple[list[int], int]:
    """Read every sample of a mono 16-bit WAV.

    Args:
        path: The WAV file to read.

    Returns:
        The samples as signed ints, and the sample rate.
    """
    with wave.open(str(path), "rb") as wav:
        frames = wav.getnframes()
        data = list(struct.unpack(f"<{frames}h", wav.readframes(frames)))
        return data, wav.getframerate()


def envelope(data: list[int], columns: int) -> list[int]:
    """Find the loudest sample in each of a number of equal slices.

    Args:
        data: The samples to scan.
        columns: How many slices to cut the samples into.

    Returns:
        The largest absolute sample value of each slice, in order.
    """
    size = len(data) // columns
    return [max(abs(s) for s in data[i * size : (i + 1) * size]) for i in range(columns)]


def draw(peaks: list[int], rows: int) -> list[str]:
    """Turn a list of peaks into rows of text, the top row first.

    Args:
        peaks: The loudest value of each column, from 0 to FULL.
        rows: How many rows tall to draw.

    Returns:
        One string per row; a ``#`` where the column reaches that row.
    """
    lines = []
    for row in range(rows, 0, -1):
        floor = FULL * (row - 1) / rows
        marks = "".join("#" if peak > floor else " " for peak in peaks)
        lines.append(f"{round(FULL * row / rows):6d} |{marks}|")
    return lines


def report(name: str) -> None:
    """Print the facts and the envelope of one sound file.

    Args:
        name: The name of the sound, without ``.wav``.

    Returns:
        None.
    """
    data, rate = read_samples(SOUNDS / f"{name}.wav")
    seconds = len(data) / rate
    print(f"{name}.wav: {len(data)} samples at {rate} Hz = {seconds:.3f} s")
    print(f"loudest sample: {max(abs(s) for s in data)} of {FULL}")
    print("\n".join(draw(envelope(data, COLUMNS), ROWS)))
    print(f"       0 s{' ' * (COLUMNS - 12)}{seconds:.3f} s")


def main() -> None:
    """Plot the sound named on the command line, or the footstep.

    Returns:
        None.
    """
    report(sys.argv[1] if len(sys.argv) > 1 else "step")


if __name__ == "__main__":
    main()
