#!/usr/bin/env python3
"""Map chosen musical cues to the nearest displayed frame. No media is modified."""
import argparse
import csv
import sys
from bisect import bisect_left
from fractions import Fraction
from pathlib import Path


def number(value):
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise argparse.ArgumentTypeError("请输入有效数字或分数") from exc


def load_pts(path):
    # One presentation timestamp in seconds per line, relative to project zero.
    values = [Fraction(t.strip()) for t in path.read_text(encoding="utf-8-sig").splitlines()
              if t.strip()]
    if not values or any(a >= b for a, b in zip(values, values[1:])):
        raise ValueError("PTS 文件不能为空，时间必须严格递增")
    return values


def locate(t, fps=None, pts=None):
    if pts is None:
        frame = round(t * fps)
        return frame, frame / fps
    if not pts[0] <= t <= pts[-1]:
        raise ValueError("落点超出提供的 PTS 范围")
    i = bisect_left(pts, t)
    if i and pts[i] - t >= t - pts[i-1]:
        i -= 1
    return i, pts[i]


def plan(marks, start, bpm=None, fps=None, pts=None):
    if (fps is None) == (pts is None):
        raise ValueError("请提供帧率或实际 PTS，二选一")
    if start < 0 or (fps is not None and fps <= 0) or (bpm is not None and bpm <= 0):
        raise ValueError("起点须非负，帧率和 BPM 须为正")
    rows = []
    for mark in marks:
        if mark < 0:
            raise ValueError("落点须非负")
        # Convert from the absolute beat every time. Never add rounded shot lengths.
        t = start + (mark * 60 / bpm if bpm is not None else mark)
        frame, actual = locate(t, fps, pts)
        if rows and frame <= rows[-1][1]:
            raise ValueError("落点必须递增且不能挤在同一帧")
        rows.append((str(mark), frame, f"{float(t):.6f}", f"{float(actual):.6f}",
                     f"{float(1000 * (actual-t)):+.3f}"))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    grid = ap.add_mutually_exclusive_group(required=True)
    grid.add_argument("--fps", type=number, help="恒定输出帧率，如 30000/1001")
    grid.add_argument("--pts", type=Path, help="输出时间线逐帧显示时刻，一行一个秒数")
    ap.add_argument("--start", type=number, default=Fraction(0), help="段落起点秒数")
    ap.add_argument("--bpm", type=number, help="固定速度。省略时 marks 按秒解释")
    ap.add_argument("--marks", nargs="+", type=number, required=True,
                    help="相对起点的拍数或秒数，从 0 开始，支持分数")
    args = ap.parse_args()
    try:
        times = load_pts(args.pts) if args.pts else None
        rows = plan(args.marks, args.start, args.bpm, args.fps, times)
    except (OSError, ValueError, ZeroDivisionError) as error:
        ap.error(str(error))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["beat" if args.bpm else "seconds", "frame_0", "target_s", "actual_s", "error_ms"])
    writer.writerows(rows)


if __name__ == "__main__":
    main()
