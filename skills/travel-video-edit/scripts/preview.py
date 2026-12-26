"""Make a size-bounded JPEG contact sheet from local still images."""

import argparse
import math
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("images", nargs="+", type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--edge", type=int, default=800)
    ap.add_argument("--kib", type=int, default=150)
    args = ap.parse_args()
    if not 1 <= len(args.images) <= 12:
        ap.error("Choose 1 to 12 images per sheet.")
    if not (160 <= args.edge <= 1600 and 8 <= args.kib <= 500):
        ap.error("Use an edge of 160 to 1600 pixels and a limit of 8 to 500 KiB.")
    if args.out.suffix.lower() not in {".jpg", ".jpeg"} or args.out.exists():
        ap.error("Choose a new .jpg file in the project directory.")
    cols = math.ceil(math.sqrt(len(args.images)))
    rows = math.ceil(len(args.images) / cols)
    w = args.edge // cols
    h = w if cols == 1 else round(w * 0.72)
    canvas = Image.new("RGB", (cols * w, rows * h), "#19232a")
    draw = ImageDraw.Draw(canvas)
    for j, path in enumerate(args.images):
        with Image.open(path) as img:
            img.draft("RGB", (w, h))
            thumb = ImageOps.exif_transpose(img).convert("RGB")
            thumb.thumbnail((w - 2, h - 2), Image.Resampling.LANCZOS)
        x, y = j % cols * w, j // cols * h
        canvas.paste(thumb, (x + (w - thumb.width) // 2, y + (h - thumb.height) // 2))
        if len(args.images) > 1:
            draw.text(
                (x + 3, y + 2),
                str(j + 1),
                fill="white",
                stroke_fill="black",
                stroke_width=2,
            )
    if cols == 1:
        canvas = thumb
    for quality in (87, 76, 65, 54, 43, 38, 33, 30):
        data = BytesIO()
        canvas.save(data, "JPEG", optimize=True, quality=quality)
        if data.tell() <= 1024 * args.kib:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            with args.out.open("xb") as f:
                f.write(data.getvalue())
            print(
                f"{canvas.width}x{canvas.height}, {data.tell()} bytes, {len(args.images)} images"
            )
            return
        if quality <= 65:
            canvas.thumbnail((int(canvas.width * 0.75), int(canvas.height * 0.75)))
    ap.error("Reduce the number of inputs or the preview size.")


if __name__ == "__main__":
    main()
