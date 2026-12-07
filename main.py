#!/usr/bin/env python3
"""make.fun entry program for "Astral Age Sprint: One Minute of Star Magic".

The graded program: copy this entry's own judge sheet (keyframes.jpg,
eight stills of video.mp4 made with the bounty page's exact commands) to
the grader's output folder as entry.png, and print that path.

Standard library only. No network, no randomness, no clock: two runs
produce the same file, byte for byte.
"""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    src = os.path.join(HERE, "keyframes.jpg")
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    print(dst)


if __name__ == "__main__":
    main()
