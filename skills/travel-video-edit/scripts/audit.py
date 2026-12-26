"""Read-only inventory or full FFmpeg decode audit. Pass a separate report path."""

import argparse, subprocess as sp, re
from pathlib import Path
from collections import Counter


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("media", type=Path)
    ap.add_argument("report", type=Path)
    ap.add_argument("--ffmpeg", default="ffmpeg")
    ap.add_argument("--frames", type=int)
    a = ap.parse_args()
    src = a.media.resolve(strict=True)
    dst = a.report.resolve()
    if dst.suffix != ".md" or dst == src or src in dst.parents:
        ap.error("请使用源目录外单独的 .md 报告文件")
    if src.is_dir():
        items = sorted(p for p in src.rglob("*") if p.is_file())
        counts = Counter(i.suffix.lower() for i in items)
        report = [
            "# 素材清单",
            "",
            *(f"- {n} 个 {k}" for k, n in counts.items()),
            "",
            "|相对路径|字节数|",
            "|---|---:|",
        ]
        report.extend(f"|{i.relative_to(src)}|{i.stat().st_size}|" for i in items)
        ok = True
    else:
        r = sp.run(
            [
                a.ffmpeg,
                "-hide_banner",
                "-nostats",
                "-xerror",
                "-i",
                str(src),
                "-map",
                "0:v:0",
                "-map",
                "0:a:0",
                "-af",
                "ebur128=peak=true:framelog=verbose",
                "-f",
                "null",
                "-",
            ],
            capture_output=True,
        )
        log = r.stderr.decode("utf8", "replace")
        nums = re.findall(r"frame= *(\d+)", log)
        ok = (
            r.returncode == 0
            and bool(nums)
            and (a.frames is None or int(nums[-1]) == a.frames)
        )
        report = [
            "# 导出检查",
            "",
            src.name,
            "",
            "全片解码与帧数检查通过" if ok else "请检查解码日志或帧数",
            "",
            f"文件大小为 {src.stat().st_size} 字节",
            "",
            "```",
            log[-16000:],
            "```",
        ]
        print(log[-900:])
    dst.write_text("\n".join(report) + "\n", "utf8")
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
