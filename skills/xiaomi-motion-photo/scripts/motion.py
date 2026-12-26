"""Batch pack short, finished MP4s as Xiaomi-compatible JPEG motion photos."""

import argparse
import io
from pathlib import Path
import re
import shutil
import struct
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from PIL import Image


def run(ff, *args):
    result = subprocess.run(
        [ff, "-hide_banner", "-nostdin", "-v", "error", "-xerror", *map(str, args)],
        capture_output=True,
    )
    if result.returncode:
        raise ValueError(result.stderr.decode("utf8", "replace")[-1000:])
    return result.stdout


def inspect(ff, path):
    meta = subprocess.run(
        [ff, "-hide_banner", "-nostdin", "-i", str(path)], capture_output=True
    ).stderr.decode("utf8", "replace")
    return (
        (
            "Video: h264 " in meta
            and "yuv420p(" in meta
            or "Video: h264 " in meta
            and "yuv420p," in meta
        ),
        "Audio:" in meta,
        "displaymatrix:" in meta,
    )


def mute(ff, src, dst):
    h264, audio, rotated = inspect(ff, src)
    if h264 and not rotated and not audio and src.suffix.lower() == ".mp4":
        return src
    codec = (
        ["-c:v", "copy"]
        if h264 and not rotated
        else [
            "-vf",
            "scale=trunc(iw/2)*2:trunc(ih/2)*2,format=yuv420p",
            "-c:v",
            "libx264",
            "-crf",
            "16",
            "-preset",
            "fast",
            "-fps_mode",
            "passthrough",
        ]
    )
    run(
        ff,
        "-i",
        src,
        "-map",
        "0:v:0",
        *codec,
        "-an",
        "-map_metadata",
        "-1",
        "-map_chapters",
        "-1",
        "-movflags",
        "+faststart",
        dst,
    )
    return dst


def get_timeline(ff, src):
    # Read frame presentation times, even with variable frame rate.
    result = subprocess.run(
        [
            ff,
            "-hide_banner",
            "-nostdin",
            "-v",
            "info",
            "-xerror",
            "-i",
            str(src),
            "-map",
            "0:v:0",
            "-vf",
            "scale=64:36,showinfo",
            "-an",
            "-fps_mode",
            "passthrough",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
    )
    log = result.stderr.decode("utf8", "replace")
    pts = [float(t) for t in re.findall(r"\bpts_time:\s*([-+0-9.eE]+)", log)]
    if result.returncode or len(pts) < 2:
        raise ValueError("Need decodable motion video. " + log[-550:])
    return pts


def marker(b):
    return b"\xff\xe1" + struct.pack(">H", len(b) + 2) + b


def exif_blob(width, height):
    def tag(k, t, v):
        return struct.pack("<HHII", k, t, 1, v)

    x = tag(0x112, 3, 1) + tag(0x8769, 4, 50) + tag(0x8897, 1, 1)
    y = tag(0x8897, 1, 1) + tag(0xA002, 4, width) + tag(0xA003, 4, height)
    return marker(
        b"Exif\0\0II*\x00\x08\x00\x00\x00\x03\x00"
        + x
        + bytes(4)
        + b"\x03\x00"
        + y
        + bytes(4)
    )


def pack(photo, video, time):
    n = len(video)
    xml = f'''<x:xmpmeta xmlns:x="adobe:ns:meta/">
<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
<rdf:Description rdf:about="" xmlns:GCamera="http://ns.google.com/photos/1.0/camera/" xmlns:Container="http://ns.google.com/photos/1.0/container/" xmlns:Item="http://ns.google.com/photos/1.0/container/item/"
 GCamera:MotionPhoto="1" GCamera:MotionPhotoVersion="1" GCamera:MotionPhotoPresentationTimestampUs="{time}" GCamera:MicroVideo="1" GCamera:MicroVideoVersion="1" GCamera:MicroVideoOffset="{n}" GCamera:MicroVideoPresentationTimestampUs="{time}">
<Container:Directory><rdf:Seq>
<rdf:li rdf:parseType="Resource"><Container:Item Item:Mime="image/jpeg" Item:Semantic="Primary" Item:Length="0" Item:Padding="0"/></rdf:li>
<rdf:li rdf:parseType="Resource"><Container:Item Item:Mime="video/mp4" Item:Semantic="MotionPhoto" Item:Length="{n}" Item:Padding="0"/></rdf:li>
</rdf:Seq></Container:Directory></rdf:Description></rdf:RDF></x:xmpmeta>'''
    b = io.BytesIO()
    photo.save(b, "JPEG", quality=97, subsampling=0)
    raw = b.getvalue()
    a = 4 + int.from_bytes(raw[4:6], "big")
    return (
        raw[:a]
        + exif_blob(*photo.size)
        + marker(b"http://ns.adobe.com/xap/1.0/\0" + xml.encode())
        + raw[a:]
        + video
    )


def verify(ff, jpg, source, ts, check, size):
    raw = jpg.read_bytes()
    with Image.open(jpg) as im:
        im.load()
        ex = im.getexif()
        if (
            im.size != size
            or ex.get(0x8897) != b"\x01"
            or ex.get_ifd(0x8769).get(0x8897) != b"\x01"
        ):
            raise ValueError("Bad cover or motion marker")
    xml = ET.fromstring(raw[raw.index(b"<x:xmpmeta") : raw.index(b"</x:xmpmeta>") + 12])
    tag = xml.find(".//{*}Description").attrib
    g = "{http://ns.google.com/photos/1.0/camera/}"
    n = int(tag[g + "MicroVideoOffset"])
    length = int(
        xml.findall(".//{*}Item")[-1].attrib[
            "{http://ns.google.com/photos/1.0/container/item/}Length"
        ]
    )
    if (
        n != length
        or raw[-n - 2 : -n] != b"\xff\xd9"
        or raw[-n:] != source.read_bytes()
        or int(tag[g + "MotionPhotoPresentationTimestampUs"]) != ts
    ):
        raise ValueError("JPEG/XMP/MP4 did not round-trip")
    check.write_bytes(raw[-n:])
    if inspect(ff, check)[:2] != (True, False):
        raise ValueError("Expected silent H.264")
    run(ff, "-i", check, "-map", "0:v:0", "-f", "null", "-")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("files", type=Path, nargs="+", help="Input videos, in page order")
    p.add_argument("--out", required=True, type=Path, help="New output folder")
    p.add_argument(
        "--frames",
        help="Comma-separated zero-based cover frames in input order. Default: middle.",
    )
    p.add_argument(
        "--ffmpeg",
        default=shutil.which("ffmpeg") or str(Path.cwd() / "制作" / "ffmpeg.exe"),
    )
    args = p.parse_args()
    if not shutil.which(args.ffmpeg):
        p.error("Pass --ffmpeg with the path to FFmpeg 6 or newer")
    if not all(f.is_file() for f in args.files):
        p.error("Input missing")
    covers = [int(x) for x in args.frames.split(",")] if args.frames else None
    if covers and len(covers) != len(args.files):
        p.error("Supply one frame index per input")
    out = args.out.resolve()
    archive = out.parent / (out.name + ".zip")
    if archive.exists() or out.exists():
        p.error("Choose a new output name. Original files are never overwritten.")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as td:
        tmp = Path(td)
        photos = tmp / "photos"
        photos.mkdir()
        for i, f in enumerate(args.files):
            video = mute(args.ffmpeg, f.resolve(), tmp / f"v{i}.mp4")
            pts = get_timeline(args.ffmpeg, video)
            index = covers[i] if covers else len(pts) // 2
            if not 0 <= index < len(pts):
                p.error(f"{f.name} has {len(pts)} frames, got index {index}")
            ts = round((pts[index] - pts[0]) * 1000000)
            cover = Image.open(
                io.BytesIO(
                    run(
                        args.ffmpeg,
                        "-i",
                        video,
                        "-map",
                        "0:v:0",
                        "-vf",
                        f"select=eq(n\\,{index})",
                        "-frames:v",
                        "1",
                        "-c:v",
                        "png",
                        "-f",
                        "image2pipe",
                        "-",
                    )
                )
            )
            stem = re.sub(r"^\d+[_ -]+", "", f.stem) or f.stem
            jpg = photos / f"MVIMG_{i + 1:02d}_{stem}.jpg"
            jpg.write_bytes(pack(cover, video.read_bytes(), ts))
            verify(args.ffmpeg, jpg, video, ts, tmp / f"check{i}.mp4", cover.size)
            print(
                f"{jpg.name} | {cover.width}x{cover.height} | {len(pts)} frames | cover #{index} @{ts / 1e6:.3f}s | OK"
            )
        zpath = tmp / "archive.zip"
        with zipfile.ZipFile(zpath, "w") as z:
            for jpg in sorted(photos.glob("*.jpg")):
                z.write(jpg, jpg.name)
        with zipfile.ZipFile(zpath) as z:
            if len(z.namelist()) != len(args.files) or z.testzip() is not None:
                raise ValueError("Archive validation failed")
        photos.rename(out)
        zpath.rename(archive)
    print(archive)


if __name__ == "__main__":
    main()
