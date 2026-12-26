"""Extract a fixed ROI from a short user-supplied shot into numbered, aligned RGBA layers."""

import argparse, json, shutil, subprocess
from pathlib import Path
import numpy as np
from PIL import Image
import onnxruntime as ort


def matte(net, im):
    w, h = im.size
    ratio = 1024 / max(w, h)
    ww, hh = max(1, round(w * ratio)), max(1, round(h * ratio))
    x, y = (1024 - ww) // 2, (1024 - hh) // 2
    inp = np.zeros((1, 3, 1024, 1024), np.float32)
    resized = im.resize((ww, hh), Image.Resampling.BILINEAR)
    inp[0, :, y : y + hh, x : x + ww] = (
        np.asarray(resized, dtype=np.float32).transpose(2, 0, 1) / 255.0
    )
    mask = net.run(None, {net.get_inputs()[0].name: inp})[0]
    if (
        mask.shape != (1, 1, 1024, 1024)
        or not np.isfinite(mask).all()
        or mask.min() < -0.001
        or mask.max() > 1.001
    ):
        raise ValueError("Expected an alpha probability map of shape 1x1x1024x1024")
    return Image.fromarray(
        np.rint(np.clip(mask[0, 0, y : y + hh, x : x + ww], 0, 1) * 255).astype(
            np.uint8
        )
    ).resize((w, h), Image.Resampling.BILINEAR)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("--model", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument(
        "--roi",
        type=int,
        nargs=4,
        required=True,
        metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"),
    )
    p.add_argument("--start", type=int, default=0)
    p.add_argument("--end", type=int, required=True, help="exclusive source frame")
    p.add_argument(
        "--ffmpeg",
        default=shutil.which("ffmpeg") or str(Path.cwd() / "制作" / "ffmpeg.exe"),
    )
    p.add_argument("--cpu", action="store_true")
    a = p.parse_args()
    l, t, r, b = a.roi
    w, h = r - l, b - t
    if min(l, t, a.start) < 0 or min(w, h) <= 0 or a.end <= a.start or a.out.exists():
        p.error("Use a valid rectangle, nonempty frame range, and a fresh folder")
    options = ort.SessionOptions()
    options.intra_op_num_threads = 6
    options.enable_mem_pattern = False
    providers = ["CPUExecutionProvider"]
    if not a.cpu and "DmlExecutionProvider" in ort.get_available_providers():
        providers.insert(0, "DmlExecutionProvider")
    net = ort.InferenceSession(str(a.model), sess_options=options, providers=providers)
    vf = f"trim=start_frame={a.start}:end_frame={a.end},format=rgb24,crop={w}:{h}:{l}:{t}:exact=1"
    cmd = [
        a.ffmpeg,
        "-nostdin",
        "-v",
        "error",
        "-xerror",
        "-i",
        str(a.video),
        "-map",
        "0:v:0",
        "-vf",
        vf,
        "-fps_mode",
        "passthrough",
        "-f",
        "rawvideo",
        "-",
    ]
    a.out.mkdir(parents=True)
    last, mask = None, None
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        try:
            for j in range(a.end - a.start):
                data = proc.stdout.read(w * h * 3)
                if len(data) != w * h * 3:
                    raise ValueError(
                        f"Frame {j + a.start} unavailable; check end index and ROI"
                    )
                im = Image.frombytes("RGB", (w, h), data)
                # Exact held frames reuse alpha. Never blend moving edges blindly.
                if data != last:
                    mask = matte(net, im)
                im.putalpha(mask)
                im.save(a.out / f"{j:06d}.png", compress_level=2)
                last = data
            if proc.wait():
                raise ValueError("Decoding failed")
        finally:
            if proc.poll() is None:
                proc.terminate()
    info = {
        "source": a.video.name,
        "start": a.start,
        "end_exclusive": a.end,
        "roi": a.roi,
    }
    (a.out / "frames.json").write_text(
        json.dumps(info, ensure_ascii=False, indent=2), encoding="utf8"
    )
    print(a.end - a.start, "frames exported", a.out)


if __name__ == "__main__":
    main()
