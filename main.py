"""Wordless Standoff: Robot Vacuum vs. One Stubborn Sock (make.fun entry).

Draws one wordless western-duel picture with the standard library only
and writes it to /output/entry.png: a round robot vacuum in a cowboy
hat faces one lone upright sock across a living-room rug at high noon,
brush bristles hovering like a gunslinger's hand, dust puffs and a dust
bunny between them. No text anywhere in the picture.

The scene is rasterised at 2x and box-downsampled to 1024x1024 for
smooth edges, then PNG-encoded by hand (zlib), so the program runs
offline and deterministically anywhere Python 3 runs.
"""

import math
import struct
import zlib
from pathlib import Path

S = 2            # supersampling factor
W = H = 1024     # final picture size


class Canvas:
    def __init__(self):
        self.w, self.h = W * S, H * S
        self.px = bytearray(self.w * self.h * 3)

    def _span(self, y, x0, x1, rgb):
        if y < 0 or y >= self.h:
            return
        x0, x1 = max(0, x0), min(self.w - 1, x1)
        if x1 < x0:
            return
        row = y * self.w * 3
        self.px[row + x0 * 3:row + (x1 + 1) * 3] = bytes(rgb) * (x1 - x0 + 1)

    def rect(self, x, y, w, h, rgb):
        for yy in range(int(y * S), int((y + h) * S)):
            self._span(yy, int(x * S), int((x + w) * S) - 1, rgb)

    def ellipse(self, cx, cy, rx, ry, rgb):
        for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
            t = ((yy / S - cy) / ry) ** 2
            if t >= 1:
                continue
            dx = rx * math.sqrt(1 - t)
            self._span(yy, int((cx - dx) * S), int((cx + dx) * S), rgb)

    def circle(self, cx, cy, r, rgb):
        self.ellipse(cx, cy, r, r, rgb)

    def polygon(self, pts, rgb):
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
            y = yy / S
            nodes = []
            for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
                if (y1 <= y < y2) or (y2 <= y < y1):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for a, b in zip(nodes[::2], nodes[1::2]):
                self._span(yy, int(a * S), int(b * S), rgb)

    def line(self, x1, y1, x2, y2, thick, rgb):
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * S))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, thick / 2, rgb)

    def downsample(self):
        out = bytearray(W * H * 3)
        sw = self.w * 3
        for y in range(H):
            r0, r1 = (2 * y) * sw, (2 * y + 1) * sw
            for x in range(W):
                i, j = r0 + 6 * x, r1 + 6 * x
                o = (y * W + x) * 3
                for c in range(3):
                    out[o + c] = (self.px[i + c] + self.px[i + 3 + c]
                                  + self.px[j + c] + self.px[j + 3 + c]) // 4
        return bytes(out)


def draw():
    c = Canvas()
    wall, floor, wood = (246, 226, 188), (176, 118, 72), (150, 96, 56)
    # room: wall, floorboards, baseboard
    c.rect(0, 0, 1024, 650, wall)
    c.rect(0, 650, 1024, 374, floor)
    for i in range(6):
        c.rect(0, 690 + i * 58, 1024, 5, wood)
    c.rect(0, 632, 1024, 18, (255, 248, 232))
    # high-noon window with sun and a shaft of light onto the rug
    c.rect(392, 60, 240, 300, (120, 84, 52))
    c.rect(408, 76, 208, 268, (168, 216, 240))
    c.circle(512, 170, 52, (255, 214, 64))
    c.circle(512, 170, 66, (255, 232, 130))
    c.circle(512, 170, 52, (255, 214, 64))
    c.rect(504, 76, 16, 268, (120, 84, 52))
    c.rect(408, 202, 208, 14, (120, 84, 52))
    c.polygon([(408, 360), (616, 360), (760, 880), (264, 880)], (252, 236, 180))
    # the rug: concentric rings
    c.ellipse(512, 815, 452, 158, (178, 62, 54))
    c.ellipse(512, 815, 412, 138, (232, 190, 130))
    c.ellipse(512, 815, 368, 118, (150, 52, 48))
    c.ellipse(512, 815, 322, 98, (240, 214, 168))

    # ---- the sock, standing its ground on the right ----
    sock, sock_dark, stripe = (250, 246, 238), (214, 204, 188), (64, 110, 180)
    c.ellipse(748, 872, 105, 20, (120, 70, 60))            # long shadow
    outline = [(700, 464), (798, 464), (798, 766), (702, 828),
               (606, 846), (588, 792), (654, 736), (700, 694)]
    c.polygon(outline, (168, 156, 140))                     # outline pass
    c.polygon([(706, 470), (792, 470), (792, 760), (700, 820),
               (612, 838), (596, 796), (660, 742), (706, 700)], sock)
    c.polygon([(760, 470), (792, 470), (792, 760), (700, 820),
               (668, 828), (742, 742)], sock_dark)          # shaded side
    c.rect(700, 452, 98, 34, stripe)                        # cuff
    c.rect(700, 452, 98, 10, (220, 70, 60))
    c.ellipse(636, 812, 42, 26, stripe)                     # toe cap
    # determined face, glaring left
    c.circle(724, 566, 17, (255, 255, 255))
    c.circle(762, 566, 17, (255, 255, 255))
    c.circle(716, 568, 8, (30, 30, 36))
    c.circle(754, 568, 8, (30, 30, 36))
    c.line(704, 536, 740, 550, 11, (30, 30, 36))            # angled brows
    c.line(782, 536, 746, 550, 11, (30, 30, 36))
    c.line(724, 622, 766, 614, 9, (30, 30, 36))             # grim mouth
    c.circle(806, 540, 11, (120, 190, 235))                 # sweat drops
    c.polygon([(795, 542), (817, 542), (806, 512)], (120, 190, 235))
    c.circle(828, 596, 9, (120, 190, 235))
    # skinny arms akimbo, fists balled
    c.line(706, 640, 652, 700, 13, sock_dark)
    c.line(652, 700, 700, 736, 13, sock_dark)
    c.circle(700, 738, 16, sock_dark)
    c.line(792, 640, 848, 696, 13, sock_dark)
    c.line(848, 696, 800, 734, 13, sock_dark)
    c.circle(800, 736, 16, sock_dark)

    # ---- the robot vacuum, gunslinger on the left ----
    body, body_dark, trim = (38, 92, 104), (24, 62, 72), (240, 160, 48)
    c.ellipse(292, 878, 190, 24, (120, 70, 60))             # long shadow
    for dx, dy, r in [(-196, -26, 30), (-228, -58, 22), (-168, -66, 18)]:
        c.circle(292 + dx, 806 + dy, r, (226, 208, 178))    # dust puffs
    c.ellipse(292, 792, 182, 96, body_dark)                 # hull
    c.ellipse(292, 772, 182, 96, body)
    c.ellipse(292, 742, 128, 58, (52, 116, 128))            # top deck
    c.circle(292, 716, 34, body_dark)                       # lidar turret
    c.circle(292, 716, 34, body_dark)
    c.ellipse(292, 706, 34, 16, trim)
    c.circle(292, 704, 10, (30, 30, 36))
    c.ellipse(430, 786, 26, 40, (20, 44, 52))               # front bumper
    c.circle(452, 762, 9, (255, 80, 70))                    # sensor eye-light
    # angry eyes under the hat brim, locked on the sock
    c.circle(352, 742, 21, (255, 255, 255))
    c.circle(404, 742, 21, (255, 255, 255))
    c.circle(362, 744, 10, (30, 30, 36))
    c.circle(414, 744, 10, (30, 30, 36))
    c.line(326, 712, 372, 726, 13, (18, 40, 48))
    c.line(430, 712, 384, 726, 13, (18, 40, 48))
    # cowboy hat, tilted low
    c.ellipse(300, 688, 150, 30, (146, 96, 52))
    c.polygon([(222, 688), (248, 606), (356, 606), (382, 688)], (168, 112, 62))
    c.polygon([(222, 688), (248, 606), (282, 606), (268, 688)], (146, 96, 52))
    c.rect(232, 660, 140, 20, (96, 58, 34))
    # side brush hovering like a gunslinger's hand over the holster
    for ang in (-42, -18, 6, 30, 54):
        rad = math.radians(ang)
        c.line(452, 838, 452 + 88 * math.cos(rad), 838 + 88 * math.sin(rad),
               10, trim)
    c.circle(452, 838, 17, body_dark)

    # ---- dust bunny tumbleweed rolling between them ----
    for dx, dy, r in [(0, 0, 34), (-26, 10, 24), (26, 12, 22), (-8, -22, 22),
                      (16, -16, 18), (0, 20, 26)]:
        c.circle(520 + dx, 838 + dy, r, (196, 182, 164))
    for dx, dy, r in [(-12, -6, 14), (14, 8, 12), (2, -20, 10)]:
        c.circle(520 + dx, 838 + dy, r, (172, 156, 136))
    # gaze spark where their stares cross
    cx, cy = 548, 700
    c.polygon([(cx, cy - 34), (cx + 9, cy - 9), (cx + 34, cy), (cx + 9, cy + 9),
               (cx, cy + 34), (cx - 9, cy + 9), (cx - 34, cy), (cx - 9, cy - 9)],
              (255, 196, 48))
    c.circle(cx, cy, 8, (255, 240, 190))
    return c.downsample()


def png_bytes(rgb):
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3] for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def check_gate(data):
    """Fail loudly if the picture would miss the sealed gate: a whole
    PNG of at most 1 MiB and exactly 1024 by 1024 pixels."""
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise SystemExit("entry.png is not a PNG")
    if len(data) > 1_048_576:
        raise SystemExit(f"entry.png is {len(data)} bytes, over 1 MiB")
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    if (width, height) != (1024, 1024):
        raise SystemExit(f"entry.png is {width}x{height}, need 1024x1024")
    return data


def main():
    data = check_gate(png_bytes(draw()))
    target = Path("/output/entry.png")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    print(f"wrote {target} ({len(data)} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
