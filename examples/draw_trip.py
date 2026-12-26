"""Draw three original 4-second scenes using Pillow and FFmpeg."""

from PIL import Image, ImageDraw, ImageColor
import random
import argparse
from math import sin, cos, pi, exp
from pathlib import Path
import subprocess as sp

S = 2
W = 400 * S


def col(s):
    return ImageColor.getrgb("#" + s)


def mix(a, b, t):
    return tuple(round(i * (1 - t) + j * t) for i, j in zip(col(a), col(b)))


def setup(im):
    global d
    d = ImageDraw.Draw(im, "RGBA")


def c(v):
    return col(v) if type(v) == str else v


def xy(p):
    return tuple(round(x * S) for x in p)


def rect(x, y, w, h, f, r=0):
    d.rounded_rectangle(xy((x, y, x + w, y + h)), r * S, fill=c(f))


def circ(x, y, r, f, k=1):
    d.ellipse(xy((x - r, y - r * k, x + r, y + r * k)), fill=c(f))


def line(p, f, w=1):
    d.line([xy(x) for x in p], fill=c(f), width=max(1, round(S * w)), joint="curve")


def poly(p, f):
    d.polygon([xy(x) for x in p], fill=c(f))


def grad(stops):
    im = Image.new("RGB", (W, W))
    setup(im)
    for (y0, a), (y1, b) in zip(stops, stops[1:]):
        for i in range(y0 * S, y1 * S):
            d.line([(0, i), (W, i)], fill=mix(a, b, (i - y0 * S) / ((y1 - y0) * S)))
    return im


R = random.Random(133)
u = R.uniform


def cloud(x, y, w, high="fffdf3", low="bde5ee"):
    for j in range(100):
        a = u(-0.5, 0.5)
        r = u(0.018, 0.105) * w * (1 - abs(a) * 1.2)
        xx = x + w * a
        yy = y - w * (0.15 * cos((a + 0.06) * 3.3) ** 4 + u(-0.015, 0.055))
        circ(xx, yy, r, low)
        circ(xx - r * 0.15, yy - r * 0.26, r * 0.88, high)
    for j in range(26):
        f = u(-0.62, 0.62) * w
        rect(x + f, y + u(-0.03, 0.04) * w, u(0.04, 0.27) * w, u(0.6, 2.2), high)


def hills(y, f, phase, amp=25):
    pts = [
        (
            x,
            y
            + amp
            * (
                0.65 * sin(x / 73 + phase)
                + 0.26 * sin(x / 30 + phase)
                + 0.11 * sin(x / 9)
            )
            + u(-1.4, 1.4),
        )
        for x in range(-3, 405, 2)
    ]
    poly(pts + [(405, 400), (-3, 400)], f)


def trees(x, y, r, colors):
    for i in range(95):
        a = u(0, pi * 2)
        s = r * u(0, 1)
        circ(x + s * cos(a), y + s * sin(a) * 0.8, u(0.07, 0.29) * r, R.choice(colors))


def sea():
    im = grad(
        [
            (0, "2583c7"),
            (133, "8addf1"),
            (222, "ffeece"),
            (223, "427fa3"),
            (300, "43cbd2"),
            (400, "e4edcf"),
        ]
    )
    cloud(75, 145, 210)
    cloud(267, 128, 247)
    cloud(370, 160, 102)
    cloud(-15, 80, 121)
    for j in range(18):
        rect(u(0, 400), u(171, 196), u(15, 78), 0.8, "fffce8")
    poly([(-20, 224), (0, 209), (82, 143), (95, 143), (145, 196), (207, 224)], "80b3ce")
    poly(
        [
            (52, 169),
            (82, 143),
            (95, 143),
            (125, 174),
            (100, 161),
            (105, 173),
            (88, 156),
            (79, 174),
            (81, 158),
        ],
        "eff5ee",
    )
    for j in range(4):
        x = 252 + 13 * j
        y = 77 - 10 * sin(j)
        line([(x - 4, y - 2), (x, y), (x + 4, y - 3)], "30719a", 0.9)
    for j in range(3):
        end = 143 - j * 31
        poly(
            [
                (x, 191 + j * 9 + x * 0.15 + sin(x / 10) * 3 + u(-1, 1))
                for x in range(-2, end)
            ]
            + [(end, 223), (0, 223)],
            ["6eabc1", "44849d", "245c74"][j],
        )
    for j in range(570):
        rect(
            u(-10, 400),
            u(223, 304),
            u(1, 20),
            u(0.3, 1.15),
            R.choice([(244, 255, 251, 125), (11, 99, 160, 80)]),
        )
    for x, y, s in [(258, 249, 1), (186, 238, 0.55)]:
        poly(
            [
                (x - 12 * s, y),
                (x + 9 * s, y),
                (x + 5 * s, y + 3 * s),
                (x - 9 * s, y + 3 * s),
            ],
            "154460",
        )
        poly([(x - 8 * s, y - 2), (x, y - 25 * s), (x, y - 2)], "fff7d9")
        poly([(x + 2, y - 2), (x + 2, y - 18 * s), (x + 9 * s, y - 2)], "ffe0ad")
    rect(0, 295, 400, 105, "555c65")
    for y in [294, 301, 319, 323, 342, 354]:
        rect(0, y, 400, 2, "e4cec1")
    for i in range(200):
        rect(u(0, 400), u(307, 375), u(3, 9), 1, "383d46")
    for y in [6, 27, 52, 118]:
        line(
            [(x, y + sin(x / 138) * 19 + 0.12 * x) for x in range(-10, 415, 5)],
            "274057",
            1,
        )
    rect(353, 0, 6, 302, "25405a")
    rect(351, 0, 1.5, 300, "65819a")
    for y in [55, 88, 116]:
        rect(328, y, 46, 3, "1c364e")
    return im


def seaside(t, im):
    setup(im)
    for i in range(55):
        x = (i * 61 + 0.9 * t * 9) % 410
        y = 227 + i * 43 % 62
        z = 2 + sin(2 * pi * (2 * t + i * 0.41)) * 2
        rect(x, y, 2 * z, 0.85, "ffffe6")
    for j in range(2):
        x = 418 - t * 1008 + j * 293
        rect(x + 8, 282, 270, 28, "172c40", 4)
        for a in (28, 48, 230, 250):
            circ(x + a, 307, 10, "102637")
        rect(x + 16, 190, 262, 11, "466072", 5)
        for a in [45, 141, 224]:
            rect(x + a, 185, 42, 7, "c4c9bb", 3)
        rect(x, 198, 289, 96, "0c625b", 8)
        rect(x, 207, 289, 56, "ffeab7", 3)
        for a in [9, 54, 91, 128, 165, 202, 247]:
            rect(x + a, 213, 31, 42, "374149", 3)
            rect(x + a + 2, 215, 27, 37, "447e92", 2)
            poly([(x + a + 2, 215), (x + a + 29, 215), (x + a + 2, 240)], "9ad5da")
            rect(x + a + 2, 244, 27, 8, "265a71")
            rect(x + a, 224, 31, 1.5, "303f47")
        for a in [51, 199]:
            line(
                [(x + a, 287), (x + a, 210), (x + a + 37, 210), (x + a + 37, 287)],
                "154444",
                1.4,
            )
            rect(x + a + 1, 284, 36, 4, "7e9693")
        rect(x + 1, 270, 286, 2, "fcba50")
        rect(x + 2, 291, 284, 3, "153e43")
        if not j:
            circ(x + 10, 278, 5, "ffefad")
            rect(x + 14, 202, 18, 3, "e3b768")
    for y in (331, 347):
        rect(0, y, 400, 4, "233447")
    for x in range(0, 420, 66):
        rect(x, 325, 5, 54, "152e42")
    rect(60, 73, 11, 298, "202f3e")
    for y in range(79, 355, 22):
        poly([(60, y), (71, y + 6), (71, y + 17), (60, y + 11)], "ffc542")
    for k in [-1, 1]:
        line([(65 - 34 * k, 62), (65 + 34 * k, 135)], "18283b", 14)
        for a in [-0.95, 0, 0.92]:
            line(
                [
                    (65 + 34 * k * (a - 0.21), 99 + 36 * (a - 0.21)),
                    (65 + 34 * k * (a + 0.21), 99 + 36 * (a + 0.21)),
                ],
                "ffcc53",
                11,
            )
    rect(25, 147, 80, 8, "182737")
    for k in [0, 1]:
        x = 44 + 43 * k
        circ(x, 151, 19, "152d3a")
        circ(x, 151, 13, "071926")
        circ(x, 151, 10, "ff473a" if (int(t * 8) + k) % 2 else "5e3136")
        rect(x - 17, 132, 34, 6, "1b3548", 2)
    R.seed(719)
    for i in range(55):
        x = u(-9, 409)
        y = 372 + sin(x / 74) * 16 + u(-8, 12)
        trees(x, y, 17, ["164e4a", "217058", "7b9e48", "3d8e53"])
        circ(x, y - 8, 3.4, "ffd24c")
    rect(0, 381, 401, 19, "184948")
    return im


def shrine():
    R.seed(27)
    im = grad([(0, "2a7e81"), (113, "a8dca2"), (220, "fff1ad"), (400, "658445")])
    for i in range(78):
        x = u(-20, 420)
        w = u(1, 6)
        line(
            [(x, 250), (x + u(-30, 30), -20)],
            R.choice(["619977", "548c76", "8ec38a", "429281"]),
            w,
        )
    for i in range(156):
        x = u(-15, 415)
        y = u(0, 240)
        if abs(x - 202) < 88 and y > 110:
            continue
        trees(x, y, u(9, 24), ["4d9668", "8db85a", "b9ce61", "4caa87", "9ac268"])
    for i in range(14):
        x = R.choice([u(-20, 112), u(310, 420)])
        line(
            [(x, 279), (x + u(-30, 22), -30)],
            R.choice(["163e48", "215b54", "40745c"]),
            u(5, 20),
        )
    for j in range(80):
        x = u(-25, 435)
        y = u(0, 285)
        if y > 70 and abs(x - 200) < 115:
            continue
        trees(x, y, u(20, 43), ["103d3a", "106152", "175753", "277752", "528f47"])
    rect(0, 237, 400, 165, "1c5147")
    for k in range(15):
        y = 237 + k * 4 + 0.56 * k * k
        w = 52 + k * 7.9
        rect(200 - w, y, 2 * w, 6 + 1.12 * k, "53696a")
        rect(200 - w, y, 2 * w, 2 + 0.24 * k, "bcc297")
        for _ in range(10):
            x = u(-w, w)
            rect(
                200 + x, y, u(2, 15), 1 + u(1, 4), "ffe19c" if abs(x) < 27 else "90a577"
            )
    for x, side in [(130, -1), (270, 1)]:
        poly(
            [
                (x - 10, 130),
                (x + 10, 130),
                (x + side * 5 + 13, 254),
                (x + side * 5 - 13, 254),
            ],
            "972c1b",
        )
        line([(x + 5, 133), (x + side * 5 + 5, 249)], "ed4b1e", 10)
        line([(x + 9, 132), (x + side * 5 + 11, 247)], "ff8d38", 2)
        rect(x + side * 5 - 14, 228, 28, 26, "163035")
        rect(x + side * 5 - 17, 250, 34, 5, "aaa079")
    rect(96, 158, 208, 11, "e44c1e")
    rect(96, 168, 208, 4, "9c311c")
    rect(191, 125, 18, 39, "bd3419")
    rect(188, 138, 24, 22, "f7ba57")
    rect(190, 140, 20, 18, "223436")
    for j in range(3):
        rect(198, 142 + j * 5, 4, 3, "ffce80")
    for y, k, w, f in [
        (120, 118, 15, "df4d1e"),
        (116, 125, 8, "253736"),
        (114, 128, 3, "546549"),
    ]:
        line(
            [
                (x, y + 9 - 17 * ((x - 200) / 123) ** 2)
                for x in range(200 - k, 200 + k + 1)
            ],
            f,
            w,
        )
    for i in range(65):
        x = u(-10, 420)
        y = u(0, 104)
        if abs(x - 200) > 108 or y < 42:
            trees(x, y, u(8, 29), ["183b39", "28714d", "6d9e45", "a4ba49"])
    for j in range(95):
        y = u(235, 408)
        x = 200 + R.choice([-1, 1]) * u(94 + 0.35 * (y - 235), 220)
        trees(x, y, u(9, 26), ["1a6651", "105444", "083836", "74a542", "327d4a"])
    for x in (68, 335):
        rect(x - 6, 232, 12, 68, "345454")
        rect(x - 2, 232, 7, 68, "59736a")
        rect(x - 16, 231, 32, 30, "27393d")
        rect(x - 12, 234, 24, 22, "ffc762")
        rect(x - 1, 232, 2, 26, "734433")
        rect(x - 14, 244, 27, 2, "734433")
        poly([(x - 26, 231), (x, 211), (x + 26, 231)], "153137")
        rect(x - 26, 230, 52, 4, "375751")
        rect(x - 21, 259, 42, 6, "203d3f")
        circ(x, 212, 5, "456353")
        rect(x - 14, 296, 28, 10, "203d3f")
    for i in range(30):
        x = R.choice([u(-5, 75), u(310, 400)])
        y = u(304, 395)
        for j in range(35):
            a = u(0, 6.28)
            r = 17 * u(0, 1)
            circ(
                x + r * cos(a),
                y + r * sin(a),
                u(1, 4),
                R.choice(["586fa8", "7388cc", "9fb9f4", "cca2d5", "b6deeb"]),
            )
    for j in range(4):
        x = 140 + j * 50
        poly(
            [(x, -10), (x + u(3, 28), -10), (x - 108, 384), (x - 151, 380)],
            (255, 250, 170, 23),
        )
    return im


def wood(t, im):
    setup(im)
    R.seed(77)
    for i in range(70):
        x = u(-25, 420)
        y = u(0, 400)
        z = u(0, 1)
        a = 2 * pi * t + z * 20
        x += sin(a) * u(9, 30)
        y += cos(a) * u(9, 27)
        r = 0.7 + z * 1.4
        circ(x, y, 3 * r, (255, 241, 128, 25))
        circ(x, y, r, (255, 247, 141, int(145 + 105 * sin(a))))
    for i in range(17):
        x = (u(0, 400) + t * 400 + 13 * sin(6.28 * t + i)) % 428 - 14
        y = (u(0, 400) + t * 400) % 425 - 12
        circ(x, y, 3.2, "ffdf7f", 0.22 + abs(sin(i + 12.56 * t)) * 0.45)
    return im


def city():
    R.seed(789)
    im = grad(
        [
            (0, "15183e"),
            (138, "46478a"),
            (228, "d47495"),
            (275, "ffb094"),
            (276, "324879"),
            (400, "0b183e"),
        ]
    )
    for j in range(180):
        x = u(0, 400)
        y = u(0, 202)
        circ(x, y, u(0.2, 1), R.choice(["fdd094", "aec9fa", "979ad4"]))
    for j in range(12):
        rect(u(-55, 400), u(157, 234), u(20, 135), u(0.5, 2.1), (248, 150, 160, 95))
    hills(233, "885572", 0.5, 15)
    hills(243, "473e6d", 2.7, 10)
    for row in range(2):
        for x in range(-6, 401, 10 if row == 0 else 19):
            h = u(28, 88) * (1 if x > 275 or x < 71 else 0.67) * (1 - row * 0.37)
            y = 273 - h
            w = u(12, 28)
            color = R.choice(
                ["2d2e55", "473757", "51355c"]
                if row == 0
                else ["1c2448", "222346", "0e1d3e"]
            )
            rect(x, y, w, h, color)
            rect(x + 3, y - 4, 8, 6, color)
            for xx in range(x + 3, x + int(w) - 2, 5):
                for yy in range(int(y) + 5, 271, 8):
                    if u(0, 1) > 0.4:
                        rect(
                            xx,
                            yy,
                            2,
                            2,
                            R.choice(["ffcf92", "86b2cc", "ffada7", "4b6298"]),
                        )
    for sign in [-1, 1]:
        line(
            [(311 + sign * x, 164 + 88 * (x / 15) ** 0.55) for x in range(16)],
            "f6775d",
            3,
        )
    line([(311, 127), (311, 205)], "ff995e", 2)
    for y, w in [(163, 5), (193, 10), (228, 18)]:
        rect(311 - w, y, 2 * w, 5, "ffe4a1")
    circ(311, 126, 2, "ff868a")
    rect(0, 271, 400, 29, "101c39")
    for j in range(14):
        x = j * 32
        rect(x, 288, 7, 34, "151a36")
    rect(0, 292, 400, 109, "192953")
    for j in range(1350):
        x = u(-2, 402)
        y = u(293, 400)
        rect(
            x,
            y,
            u(1, 13),
            u(0.4, 1.6),
            R.choice(["314373", "152042", "273564", "3a4675"]),
        )
    for x in range(0, 410, 32):
        rect(x, 278, 2, 16, "132139")
        circ(x, 276, 6, (255, 175, 81, 42))
        circ(x, 276, 2.5, "ffdb95")
        rect(x, 293, 8, 14, "141f3c")
    rect(0, 286, 400, 2, "e48e82")
    return im


def night(t, im):
    setup(im)
    for j, (cx, cy, r, hue) in enumerate(
        [
            (155, 111, 84, (255, 183, 97)),
            (266, 68, 47, (243, 157, 208)),
            (65, 165, 38, (125, 235, 255)),
        ]
    ):
        R.seed(j)
        z = (t + 0.29 - j * 0.342) % 1
        if z < 0.16:
            y = 233 - (233 - cy) * z / 0.16
            line([(cx, y), (cx + 1, y + 19)], (*hue, 140), 1)
            circ(cx, y, 2, "fffabe")
        else:
            a = (z - 0.16) / 0.84
            for i in range(92):
                th = 2 * pi * (i + u(-0.18, 0.18)) / 92
                rr = u(0.82, 1) * r * (0.57 if i % 3 == 0 else 1)
                al = int(255 * max(0, 1 - a**2) * u(0.63, 1))

                def pos(k):
                    rad = rr * (1 - exp(-4 * k))
                    return (cx + rad * cos(th), cy + rad * sin(th) + 48 * k * k)

                for ii in range(6):
                    e = max(0, a - ii * 0.023)
                    line(
                        [pos(e), pos(max(0, e - 0.023))],
                        (*hue, int(al * (1 - ii / 6))),
                        0.85,
                    )
                x, y = pos(a)
                circ(
                    x,
                    y,
                    1 if i % 2 else 1.45,
                    (*(hue if i % 2 else (255, 249, 200)), al),
                )
    R.seed(955)
    for i in range(270):
        x = R.choice([64, 155, 266, 311, i % 13 * 32])
        y = u(294, 405)
        k = u(0, 6.28) + 4 * pi * t
        rect(
            x + u(-8, 8) + sin(k) * 6,
            y,
            u(1, 12),
            u(0.6, 1.6),
            (
                *R.choice([(240, 137, 108), (118, 154, 221), (255, 197, 165)]),
                int(113 + 99 * sin(k)),
            ),
        )
    for x in range(0, 420, 65):
        rect(x, 367, 6, 44, "0a122c")
    rect(0, 369, 400, 5, "101932")
    rect(0, 369, 400, 1, "925675")
    return im


def render(out, ff, preview=False):
    imgs = [sea(), shrine(), city()]
    stages = [seaside, wood, night]

    def triple(j):
        a = [
            fn(j / 96, im.copy()).resize((600, 600), Image.Resampling.LANCZOS)
            for fn, im in zip(stages, imgs)
        ]
        return a

    def grid(ims):
        big = Image.new("RGB", (1216, 400), "#fff8e9")
        for i, im in enumerate(ims):
            big.paste(im.resize((400, 400), Image.Resampling.LANCZOS), (408 * i, 0))
        return big

    grid(triple(15)).save(out / "poster.jpg", quality=95)
    if preview:
        return
    files = ["01_coast", "02_garden", "03_river"]
    procs = [
        sp.Popen(
            [
                ff,
                "-v",
                "error",
                "-y",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-s",
                "600x600",
                "-r",
                "24",
                "-i",
                "-",
                "-vf",
                "scale=out_color_matrix=bt709,format=yuv420p",
                "-colorspace",
                "bt709",
                "-c:v",
                "libx264",
                "-preset",
                "fast",
                "-threads",
                "3",
                "-crf",
                "16",
                "-movflags",
                "+faststart",
                out / (n + ".mp4"),
            ],
            stdin=sp.PIPE,
        )
        for n in files
    ]
    thumbs = []
    for j in range(96):
        ims = triple(j)
        for p, im in zip(procs, ims):
            p.stdin.write(im.tobytes())
        if j % 2 == 0:
            thumbs.append(grid(ims))
    for p in procs:
        p.stdin.close()
    for p in procs:
        p.wait()
        if p.returncode:
            raise RuntimeError("Video encoding failed")
    thumbs[0].save(
        out / "trip.webp",
        save_all=True,
        append_images=thumbs[1:],
        loop=0,
        quality=85,
        method=4,
        duration=[83, 84, 83] * 16,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("demo"))
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--poster-only", action="store_true")
    opts = parser.parse_args()
    opts.out.mkdir(parents=True, exist_ok=False)
    render(opts.out, opts.ffmpeg, opts.poster_only)
