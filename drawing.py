"""RigLab drawing layer: one painter API with Tk-canvas and Pillow back-ends, plus all part artwork."""
import colorsys
import math
import random

from PIL import Image, ImageDraw, ImageFont

from engine import (S, CX, CY, WORLD_W, WORLD_H, RAM_SLOTS, M2_SLOTS, SATA_SLOTS, can_install,
                    visible_slots, slot_accepts, mobo_layout, gpu_rect, dual_channel_slots)
from parts_data import SLOT_NAMES

FONT = "Segoe UI"
ACCENT, ACCENT_H = "#7c5cff", "#9a83ff"


def hexcol(h, s=0.75, v=1.0):
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, s, v)
    return "#%02x%02x%02x" % (int(r * 255), int(g * 255), int(b * 255))


def rgb(ctx, base, off=0.0):
    """Animated RGB colour while the PC is running, otherwise the static colour."""
    return hexcol(ctx.get("t", 0) * 0.3 + off) if ctx.get("running") else base


# ====================================================================== painters
class Painter:
    def __init__(self, s=1.0, ox=0.0, oy=0.0):
        self.s, self.ox, self.oy = s, ox, oy

    def X(self, x):
        return x * self.s + self.ox

    def Y(self, y):
        return y * self.s + self.oy

    def P(self, pts):
        return [self.X(v) if i % 2 == 0 else self.Y(v) for i, v in enumerate(pts)]


class TkPainter(Painter):
    def __init__(self, canvas, s=1.0, ox=0.0, oy=0.0):
        super().__init__(s, ox, oy)
        self.cv = canvas

    def rect(self, x1, y1, x2, y2, fill=None, outline=None, w=1, dash=None, r=0):
        a, b, c, d = self.X(x1), self.Y(y1), self.X(x2), self.Y(y2)
        kw = dict(fill=fill or "", outline=outline or "", width=max(0.5, w * self.s) if outline else 1)
        if dash:
            kw["dash"] = tuple(max(1, int(v * self.s)) for v in dash)
        r = min(r * self.s, abs(c - a) / 2, abs(d - b) / 2)
        if r > 1.5:
            pts = [a + r, b, c - r, b, c, b, c, b + r, c, d - r, c, d, c - r, d, a + r, d, a, d,
                   a, d - r, a, b + r, a, b]
            self.cv.create_polygon(*pts, smooth=True, **kw)
        else:
            self.cv.create_rectangle(a, b, c, d, **kw)

    def oval(self, x1, y1, x2, y2, fill=None, outline=None, w=1):
        self.cv.create_oval(self.X(x1), self.Y(y1), self.X(x2), self.Y(y2), fill=fill or "",
                            outline=outline or "", width=max(0.5, w * self.s) if outline else 1)

    def line(self, pts, fill="#fff", w=1, dash=None, round_caps=True):
        kw = dict(fill=fill, width=max(0.5, w * self.s), capstyle="round" if round_caps else "butt",
                  joinstyle="round")
        if dash:
            kw["dash"] = tuple(max(1, int(v * self.s)) for v in dash)
        self.cv.create_line(*self.P(pts), **kw)

    def poly(self, pts, fill=None, outline=None, w=1):
        self.cv.create_polygon(*self.P(pts), fill=fill or "", outline=outline or "",
                               width=max(0.5, w * self.s) if outline else 1)

    def text(self, x, y, s, fill="#fff", size=10, anchor="nw", bold=False):
        px = max(5, int(size * self.s))
        f = (FONT, -px, "bold") if bold else (FONT, -px)
        self.cv.create_text(self.X(x), self.Y(y), text=s, fill=fill, font=f, anchor=anchor)


class PilPainter(Painter):
    _cache = {}

    def __init__(self, img, s=1.0, ox=0.0, oy=0.0):
        super().__init__(s, ox, oy)
        self.img = img
        self.d = ImageDraw.Draw(img)

    def font(self, px, bold):
        key = (px, bold)
        if key not in self._cache:
            names = (["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"] if bold else
                     ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"])
            f = None
            for n in names:
                try:
                    f = ImageFont.truetype(n, px)
                    break
                except Exception:
                    continue
            if f is None:
                try:
                    f = ImageFont.load_default(px)
                except Exception:
                    f = ImageFont.load_default()
            self._cache[key] = f
        return self._cache[key]

    def _dashed(self, x1, y1, x2, y2, dash, fill, width):
        dl = math.hypot(x2 - x1, y2 - y1)
        if dl == 0:
            return
        on, off = dash[0] * self.s, (dash[1] if len(dash) > 1 else dash[0]) * self.s
        pos, ux, uy = 0.0, (x2 - x1) / dl, (y2 - y1) / dl
        while pos < dl:
            e = min(pos + on, dl)
            self.d.line([x1 + ux * pos, y1 + uy * pos, x1 + ux * e, y1 + uy * e], fill=fill, width=width)
            pos += on + off

    def rect(self, x1, y1, x2, y2, fill=None, outline=None, w=1, dash=None, r=0):
        a, b, c, d = self.X(x1), self.Y(y1), self.X(x2), self.Y(y2)
        if a > c:
            a, c = c, a
        if b > d:
            b, d = d, b
        wd = max(1, int(w * self.s))
        r = min(r * self.s, (c - a) / 2, (d - b) / 2)
        if dash and outline:
            if fill:
                self.d.rectangle([a, b, c, d], fill=fill)
            for seg in ((a, b, c, b), (c, b, c, d), (c, d, a, d), (a, d, a, b)):
                self._dashed(*seg, dash, outline, wd)
            return
        if r > 1.5:
            self.d.rounded_rectangle([a, b, c, d], radius=r, fill=fill or None, outline=outline or None, width=wd)
        else:
            self.d.rectangle([a, b, c, d], fill=fill or None, outline=outline or None, width=wd)

    def oval(self, x1, y1, x2, y2, fill=None, outline=None, w=1):
        self.d.ellipse([self.X(x1), self.Y(y1), self.X(x2), self.Y(y2)], fill=fill or None,
                       outline=outline or None, width=max(1, int(w * self.s)))

    def line(self, pts, fill="#fff", w=1, dash=None, round_caps=True):
        p = self.P(pts)
        wd = max(1, int(w * self.s))
        if dash:
            for i in range(0, len(p) - 2, 2):
                self._dashed(p[i], p[i + 1], p[i + 2], p[i + 3], dash, fill, wd)
            return
        self.d.line(p, fill=fill, width=wd, joint="curve")
        if round_caps and wd > 3:
            r = wd / 2
            for i in (0, len(p) - 2):
                self.d.ellipse([p[i] - r, p[i + 1] - r, p[i] + r, p[i + 1] + r], fill=fill)

    def poly(self, pts, fill=None, outline=None, w=1):
        p = self.P(pts)
        self.d.polygon(p, fill=fill or None)
        if outline:
            self.d.line(p + p[:2], fill=outline, width=max(1, int(w * self.s)), joint="curve")

    def text(self, x, y, s, fill="#fff", size=10, anchor="nw", bold=False):
        px = max(5, int(size * self.s))
        f = self.font(px, bold)
        x, y = self.X(x), self.Y(y)
        bx = self.d.textbbox((0, 0), s, font=f)
        tw, th = bx[2] - bx[0], bx[3] - bx[1]
        if "e" in anchor and anchor != "center":
            x -= tw
        elif anchor in ("center", "n", "s"):
            x -= tw / 2
        if anchor in ("center", "w", "e"):
            y -= th / 2
        elif anchor in ("sw", "se", "s"):
            y -= th
        self.d.text((x - bx[0], y - bx[1]), s, fill=fill, font=f)


# ====================================================================== small art helpers
def fan(p, cx, cy, r, ctx, ring="#2c3345", off=0.0):
    ang = ctx.get("angle", 0.45)
    p.rect(cx - r - 3, cy - r - 3, cx + r + 3, cy + r + 3, fill="#141720", outline="#2c3345", w=1, r=r * 0.3)
    p.oval(cx - r, cy - r, cx + r, cy + r, fill="#0b0d12", outline=rgb(ctx, ring, off), w=2)
    n = 7
    for i in range(n):
        a = ang + i * 2 * math.pi / n
        p.poly([cx, cy, cx + math.cos(a) * r * 0.92, cy + math.sin(a) * r * 0.92,
                cx + math.cos(a + 0.55) * r * 0.88, cy + math.sin(a + 0.55) * r * 0.88],
               fill="#3b4560", outline="#4d5a7e", w=0.4)
    p.oval(cx - r * 0.22, cy - r * 0.22, cx + r * 0.22, cy + r * 0.22, fill="#1a1e29", outline="#5b6788", w=1)


def _ctr(r):
    return (r[0] + r[2]) / 2, (r[1] + r[3]) / 2


# ====================================================================== parts
def draw_workbench(p, r):
    x1, y1, x2, y2 = r
    p.rect(x1, y1, x2, y2, fill="#101a17", outline="#27443a", w=3, r=16)
    p.rect(x1 + 10, y1 + 10, x2 - 10, y2 - 10, outline="#1d3b30", w=1, dash=(8, 6), r=10)
    for gx in range(int(x1) + 50, int(x2) - 20, 50):
        p.line([gx, y1 + 14, gx, y2 - 14], fill="#142620", w=1)
    for gy in range(int(y1) + 50, int(y2) - 20, 50):
        p.line([x1 + 14, gy, x2 - 14, gy], fill="#142620", w=1)
    p.text(x1 + 24, y2 - 26, "ANTI-STATIC WORK MAT", fill="#2e5d4b", size=11, bold=True)


def draw_case(p, part, r, ctx):
    x1, y1, x2, y2 = r
    p.rect(x1, y1, x2, y2, fill="#1c1f2a", outline="#3b4256", w=3, r=18)
    gx1, gy1, gx2, gy2 = x1 + 14, y1 + 14, x2 - 14, y2 - 14
    p.rect(gx1, gy1, gx2, gy2, fill="#0f121a", outline="#2a3040", w=2, r=10)
    for off, col, wd in ((140, "#151a26", 22), (200, "#131824", 9)):
        p.line([gx1 + off, gy2 - 6, gx1 + off + 170, gy2 - 176], fill=col, w=wd, round_caps=False)
    # shroud for the PSU
    p.rect(gx1, y2 - 108, gx2, gy2, fill="#0b0d13", outline="#2a3040", w=1, r=8)
    # fans
    n = part.get("fans", 2) if part else 2
    for i in range(n):
        fan(p, x2 - 52, y1 + 80 + i * 100, 32 if n > 2 else 34, ctx, off=i * 0.1)
    fan(p, x1 + 46, y1 + 84, 27, ctx, off=0.5)
    # feet
    p.rect(x1 + 40, y2, x1 + 100, y2 + 8, fill="#2a3040", r=3)
    p.rect(x2 - 100, y2, x2 - 40, y2 + 8, fill="#2a3040", r=3)
    if part:
        p.text(x2 - 24, y2 - 28, part["short"].upper(), fill="#566077", size=11, bold=True, anchor="e")


def draw_socket(p, socket, r, ctx):
    x1, y1, x2, y2 = r
    p.rect(x1 - 6, y1 - 6, x2 + 6, y2 + 6, fill="#161922", outline="#3d4357", w=2, r=5)
    p.rect(x1, y1, x2, y2, fill="#0d0f15", outline="#2c3345", w=1, r=3)
    n = 7
    for i in range(n):
        for j in range(n):
            px = x1 + 6 + i * (x2 - x1 - 12) / (n - 1)
            py = y1 + 6 + j * (y2 - y1 - 12) / (n - 1)
            p.oval(px - 1.4, py - 1.4, px + 1.4, py + 1.4, fill="#8f7a3a")
    p.poly([x1, y2, x1 + 9, y2, x1, y2 - 9], fill="#e0b64a")
    p.text((x1 + x2) / 2, y2 + 10, socket, fill="#6b7590", size=8, anchor="center", bold=True)


def draw_cpu(p, part, r, ctx=None):
    x1, y1, x2, y2 = r
    w = x2 - x1
    p.rect(x1, y1, x2, y2, fill="#c4c9d6", outline="#8d94a6", w=2, r=w * 0.1)
    p.rect(x1 + w * 0.08, y1 + w * 0.08, x2 - w * 0.08, y2 - w * 0.08, fill="#aeb4c3", outline="#d8dce6", w=1, r=w * 0.06)
    if part["socket"] == "AM5":                    # AM5 lids have capacitor cut-outs
        for t in (0.25, 0.5, 0.75):
            for (a, b) in ((x1 + w * t, y1 + 2), (x1 + w * t, y2 - 2), (x1 + 2, y1 + w * t), (x2 - 2, y1 + w * t)):
                p.oval(a - 2.2, b - 2.2, a + 2.2, b + 2.2, fill="#1c2030")
    p.poly([x1 + 2, y2 - 2, x1 + w * 0.2, y2 - 2, x1 + 2, y2 - w * 0.2], fill="#e0b64a")
    cx, cy = _ctr(r)
    p.text(cx, cy - w * 0.12, part["brand"].upper(), fill="#3a4156", size=max(6, w * 0.13), anchor="center", bold=True)
    p.text(cx, cy + w * 0.1, part["short"], fill="#2a3042", size=max(6, w * 0.14), anchor="center", bold=True)


def draw_ramslot(p, r, name, ctx, labels):
    x1, y1, x2, y2 = r
    p.rect(x1 - 1, y1, x2 + 1, y2, fill="#0c0e14", outline="#2a3040", w=1, r=2)
    p.rect(x1 - 3, y1 - 5, x2 + 3, y1 + 4, fill="#555d73", r=2)
    p.rect(x1 - 3, y2 - 4, x2 + 3, y2 + 5, fill="#555d73", r=2)
    if labels:
        p.text((x1 + x2) / 2, y2 + 16, name, fill="#6b7590", size=7, anchor="center", bold=True)


def draw_ram(p, part, r, ctx):
    x1, y1, x2, y2 = r
    w = x2 - x1
    d5 = part["type"] == "DDR5"
    body = "#6b4fe0" if d5 else "#2f6fcf"
    p.rect(x1, y1, x2, y2, fill="#14171f", outline="#2a3040", w=1, r=2)
    p.rect(x1 + 0.5, y1 + 6, x2 - 0.5, y2 - 14, fill=body, outline="#d8dcef", w=0.6, r=2)
    p.rect(x1 + 0.5, y1, x2 - 0.5, y1 + 6, fill=rgb(ctx, "#e8ecff", 0.0), r=2)
    for i in range(4):
        yy = y1 + 28 + i * (y2 - y1 - 70) / 3
        p.rect(x1 + w * 0.2, yy, x2 - w * 0.2, yy + 5, fill="#161922", r=1)
    p.rect(x1, y2 - 11, x2, y2, fill="#d8b04a")
    nx = x1 + w * (0.62 if d5 else 0.38)
    p.rect(nx - 0.6, y2 - 11, nx + 0.6, y2, fill="#0b0d12")
    p.text((x1 + x2) / 2, y1 + 17, str(part["gb"]), fill="#ffffff", size=max(6, w * 0.55), anchor="center", bold=True)


def draw_gpu(p, part, r, ctx):
    x1, y1, x2, y2 = r
    th = y2 - y1
    acc = part.get("accent", ACCENT)
    p.rect(x1, y1, x2, y2, fill="#232734", outline="#3d4560", w=2, r=8)
    p.rect(x1 + 6, y2 - 8, x2 - 6, y2 - 3, fill="#12151d", r=2)              # backplate edge
    p.rect(x1 + 6, y1 + 3, x2 - 6, y1 + 8, fill=rgb(ctx, acc, 0.3), r=2)       # accent strip
    n = 3 if (x2 - x1) > 290 * S * 0.9 else 2
    pad = th * 0.55
    span = (x2 - x1) - 70
    for i in range(n):
        cx = x1 + 40 + (i + 0.5) * span / n
        fan(p, cx, (y1 + y2) / 2 - 1, min(th * 0.36, span / n * 0.46), ctx, ring="#2c3345", off=0.1 * i)
    p.rect(x1 - 9, y1 + 4, x1, y2 - 4, fill="#8f97a9", outline="#5a6277", w=1)  # rear bracket
    for i in range(3):
        yy = y1 + 12 + i * (th - 28) / 2
        p.rect(x1 - 7, yy, x1 - 2, yy + 8, fill="#171a22")
    p.rect(x2 - 46, y2 - 1, x2 - 14, y2 + 8, fill="#f2c14e", outline="#8a6d1c", w=1, r=2)  # power plug
    p.text(x2 - 22, y1 + 14, f"{part['vram']}GB", fill="#9aa4bf", size=9, anchor="e", bold=True)


def draw_aio(p, part, r, ctx, rad=None):
    cx, cy = _ctr(r)
    k = (r[2] - r[0]) / 104.0
    if rad:                                                                   # radiator + tubes
        rx1, ry1, rx2, ry2 = rad
        p.rect(rx1, ry1, rx2, ry2, fill="#1a1d27", outline="#3b4256", w=1.5, r=3)
        for gx in range(int(rx1) + 6, int(rx2) - 4, 5):
            p.line([gx, ry1 + 3, gx, ry2 - 3], fill="#2a3040", w=1)
        nf = max(2, int(part["rad"] / 120))
        fw = (rx2 - rx1) / nf
        for i in range(nf):
            fan(p, rx1 + fw * (i + 0.5), (ry1 + ry2) / 2, (ry2 - ry1) * 0.36, ctx, off=0.1 * i)
        tx = rx1 + 18
        for dx in (0, 14):
            p.line([cx - 10 + dx * 0.4, cy - 18 * k, cx - 10 + dx * 0.4, ry2 + 6, tx + dx, ry2 + 6, tx + dx, ry2],
                   fill="#0a0b10", w=8)
            p.line([cx - 10 + dx * 0.4, cy - 18 * k, cx - 10 + dx * 0.4, ry2 + 6, tx + dx, ry2 + 6, tx + dx, ry2],
                   fill="#202533", w=4.5)
    p.rect(cx - 32 * k, cy - 32 * k, cx + 32 * k, cy + 32 * k, fill="#171a23", outline=rgb(ctx, ACCENT, 0.0), w=2, r=9 * k)
    p.oval(cx - 20 * k, cy - 20 * k, cx + 20 * k, cy + 20 * k, fill="#0d0f15", outline=rgb(ctx, ACCENT_H, 0.15), w=2.5)
    p.oval(cx - 9 * k, cy - 9 * k, cx + 9 * k, cy + 9 * k, fill=rgb(ctx, "#3a2f80", 0.3), outline="#c9bfff", w=1)


def draw_cooler(p, part, r, ctx, rad=None):
    x1, y1, x2, y2 = r
    cx, cy = _ctr(r)
    k = (x2 - x1) / 104.0
    kind = part["kind"]
    if kind == "aio":
        draw_aio(p, part, r, ctx, rad)
    elif kind == "stock":
        p.rect(cx - 44 * k, cy - 44 * k, cx + 44 * k, cy + 44 * k, fill="#1d212c", outline="#3b4256", w=2, r=10 * k)
        for i in range(28):
            a = i * 2 * math.pi / 28
            p.line([cx + math.cos(a) * 18 * k, cy + math.sin(a) * 18 * k, cx + math.cos(a) * 42 * k, cy + math.sin(a) * 42 * k],
                   fill="#2e3445", w=1.4)
        fan(p, cx, cy, 33 * k, ctx)
    elif kind == "tower":
        p.rect(cx - 52 * k, cy - 52 * k, cx + 52 * k, cy + 52 * k, fill="#8d95a8", outline="#c5cad8", w=1.5, r=4)
        for yy in range(int(cy - 50 * k), int(cy + 50 * k), 5):
            p.line([cx - 51 * k, yy, cx + 51 * k, yy], fill="#c5cad8", w=1.6, round_caps=False)
        fan(p, cx, cy, 38 * k, ctx)
    else:                                                                       # dual tower
        for sx in (-1, 1):
            xa = cx + sx * 54 * k
            p.rect(min(xa - 14 * k, xa + 14 * k), cy - 56 * k, max(xa - 14 * k, xa + 14 * k), cy + 56 * k,
                   fill="#8d95a8", outline="#c5cad8", w=1.2, r=3)
            for yy in range(int(cy - 54 * k), int(cy + 54 * k), 5):
                p.line([xa - 14 * k, yy, xa + 14 * k, yy], fill="#c5cad8", w=1.4, round_caps=False)
        p.rect(cx - 40 * k, cy - 52 * k, cx + 40 * k, cy + 52 * k, fill="#1b1e28", outline="#3b4256", w=1.5, r=4)
        fan(p, cx, cy, 30 * k, ctx)


def draw_storage(p, part, r, ctx):
    x1, y1, x2, y2 = r
    w, h = x2 - x1, y2 - y1
    kind = part["kind"]
    if kind == "nvme":
        p.rect(x1, y1, x2, y2, fill="#0e5a4a", outline="#1b8f77", w=1.2, r=2)
        for i in range(5):
            p.rect(x1 + 2 + i * 2.4, y1 + 2, x1 + 3.6 + i * 2.4, y2 - 2, fill="#d8b04a")
        p.rect(x1 + w * 0.28, y1 + h * 0.14, x1 + w * 0.5, y2 - h * 0.14, fill="#14161e", outline="#3b4256", w=0.6, r=1)
        p.rect(x1 + w * 0.56, y1 + h * 0.14, x1 + w * 0.76, y2 - h * 0.14, fill="#14161e", outline="#3b4256", w=0.6, r=1)
        p.rect(x1 + w * 0.8, y1 + h * 0.2, x1 + w * 0.92, y2 - h * 0.2, fill="#2a3040", r=1)
        p.oval(x2 - 5, (y1 + y2) / 2 - 3, x2 - 0.5, (y1 + y2) / 2 + 3, fill="#d9dde8", outline="#8d94a6", w=0.6)
        p.text(x1 + w * 0.4, y2 + 8, part["size"], fill="#7f8aa6", size=8, anchor="center", bold=True)
    elif kind == "ssd":
        p.rect(x1, y1, x2, y2, fill="#3a3f52", outline="#566077", w=1.5, r=4)
        p.rect(x1 + 8, y1 + 7, x2 - 24, y2 - 7, fill="#4a526b", outline="#6f7a97", w=1, r=3)
        p.text((x1 + x2 - 16) / 2, (y1 + y2) / 2, f"SSD {part['size']}", fill="#e6eaf7", size=h * 0.3, anchor="center", bold=True)
        p.rect(x2 - 16, y1 + 8, x2 - 4, y2 - 8, fill="#d8b04a", r=1)
    else:
        p.rect(x1, y1, x2, y2, fill="#2e323f", outline="#566077", w=1.5, r=4)
        p.oval(x1 + 8, y1 + 5, x1 + 8 + (h - 10), y2 - 5, fill="#1a1d27", outline="#8d94a6", w=1)
        p.oval(x1 + 8 + (h - 10) / 2 - 3, (y1 + y2) / 2 - 3, x1 + 8 + (h - 10) / 2 + 3, (y1 + y2) / 2 + 3, fill="#c5cad8")
        p.text(x1 + h + 8, (y1 + y2) / 2, f"HDD {part['size']}", fill="#c9d0e4", size=h * 0.28, anchor="w", bold=True)
        p.rect(x2 - 12, y1 + 8, x2 - 3, y2 - 8, fill="#d8b04a", r=1)


def draw_psu(p, part, r, ctx):
    x1, y1, x2, y2 = r
    h = y2 - y1
    sfx = part["form"] == "SFX"
    if sfx:
        x2 = x1 + (x2 - x1) * 0.72
    p.rect(x1, y1, x2, y2, fill="#242836", outline="#3b4256", w=2, r=6)
    cx = x1 + h * 0.52
    p.oval(cx - h * 0.4, y1 + h * 0.1, cx + h * 0.4, y2 - h * 0.1, fill="#10131a", outline="#3b4256", w=1.5)
    for rr in (0.12, 0.22, 0.32):
        p.oval(cx - h * rr, (y1 + y2) / 2 - h * rr, cx + h * rr, (y1 + y2) / 2 + h * rr, outline="#2b3144", w=1)
    p.line([cx - h * 0.38, (y1 + y2) / 2, cx + h * 0.38, (y1 + y2) / 2], fill="#2b3144", w=1)
    p.line([cx, y1 + h * 0.12, cx, y2 - h * 0.12], fill="#2b3144", w=1)
    p.text(x2 - 14, y1 + h * 0.34, f"{part['watts']}W", fill="#e6eaf7", size=h * 0.3, anchor="e", bold=True)
    p.text(x2 - 14, y1 + h * 0.68, part["eff"].upper(), fill="#d8b04a", size=h * 0.14, anchor="e", bold=True)


def draw_mobo(p, part, L, ctx, labels=True, empty=False):
    x1, y1, x2, y2 = L["rect"]
    k = L["k"]
    p.rect(x1, y1, x2, y2, fill="#0e2a2a", outline="#1f5a52", w=2, r=6)
    rnd = random.Random(7)
    for _ in range(28):                                                        # decorative traces
        a = (rnd.uniform(x1 + 10, x2 - 10), rnd.uniform(y1 + 10, y2 - 10))
        b = (a[0] + rnd.choice([-1, 1]) * rnd.uniform(20, 70), a[1])
        c = (b[0], b[1] + rnd.choice([-1, 1]) * rnd.uniform(20, 60))
        p.line([*a, *b, *c], fill="#133f3a", w=1.2)
    for (hx, hy) in L["holes"]:
        p.oval(hx - 4, hy - 4, hx + 4, hy + 4, fill="#c5cad8", outline="#7d8497", w=1)
    io = L["io"]
    p.rect(*io, fill="#8f97a9", outline="#5a6277", w=1, r=2)
    for i in range(4):
        yy = io[1] + 6 + i * (io[3] - io[1] - 12) / 3
        p.rect(io[0] + 4, yy, io[2] - 3, yy + 9, fill="#171a22")
    v = L["vrm"]
    p.rect(*v, fill="#2e3547", outline="#4a5470", w=1.2, r=4)
    for yy in range(int(v[1]) + 6, int(v[3]) - 3, 6):
        p.line([v[0] + 3, yy, v[2] - 3, yy], fill="#444e69", w=1.2, round_caps=False)
    if L["vrm_top"]:
        t = L["vrm_top"]
        p.rect(*t, fill="#2e3547", outline="#4a5470", w=1.2, r=3)
    c = L["chipset"]
    p.rect(*c, fill="#38405a", outline="#566077", w=1.5, r=4)
    for i in range(5):
        yy = c[1] + 6 + i * (c[3] - c[1] - 12) / 4
        p.line([c[0] + 5, yy, c[2] - 5, yy], fill="#4b5578", w=1.2, round_caps=False)
    sp = L["sata_ports"]
    for i in range(4):
        yy = sp[1] + i * (sp[3] - sp[1]) / 4
        p.rect(sp[0], yy, sp[2], yy + (sp[3] - sp[1]) / 4 - 3, fill="#12151c", outline="#3b4256", w=0.8)
    a = L["atx24"]
    p.rect(*a, fill="#e8e8ef", outline="#9aa0b4", w=1, r=2)
    for i in range(12):
        yy = a[1] + 4 + i * (a[3] - a[1] - 8) / 11.0
        p.line([a[0] + 3, yy, a[2] - 3, yy], fill="#6b7088", w=1)
    e = L["eps"]
    p.rect(*e, fill="#e8e8ef", outline="#9aa0b4", w=1, r=2)
    # PCIe x16 slot
    gy = L["gpu_y"] + 20 * 2.5 * S / 2 - 5
    p.rect(L["gpu_x"], gy, L["gpu_x"] + 130, gy + 10, fill="#0b0d12", outline="#566077", w=1, r=2)
    # M.2 sockets
    for r in L["m2"]:
        p.rect(r[0], r[1], r[2], r[3], fill="#0b2220", outline="#1f5a52", w=1)
        p.oval(r[2] - 4, (r[1] + r[3]) / 2 - 2.5, r[2] + 1, (r[1] + r[3]) / 2 + 2.5, fill="#c5cad8", outline="#7d8497", w=0.6)
    if labels:
        cx = (x1 + x2) / 2
        p.text(cx + 40 * k, y2 - 24, "RIG LAB", fill="#2a6b60", size=14, anchor="center", bold=True)
        p.text(*(e[0], e[1] - 3), "EPS 8-PIN", fill="#6b8f89", size=6.5, anchor="sw", bold=True)
        p.text((a[0] + a[2]) / 2, a[1] - 7, "24-PIN", fill="#6b8f89", size=6.5, anchor="center", bold=True)
        p.text((c[0] + c[2]) / 2, c[3] + 8, "CHIPSET", fill="#6b8f89", size=6.5, anchor="center", bold=True)
        p.text(sp[0] - 3, (sp[1] + sp[3]) / 2, "SATA", fill="#6b8f89", size=6.5, anchor="e", bold=True)
        p.text(L["gpu_x"] + 135, gy + 5, "PCIe x16", fill="#6b8f89", size=6.5, anchor="w", bold=True)


def draw_cables(p, G, build, ctx):
    rects, L = G["rects"], G["L"]
    psu = rects["psu"]
    if not build.has("psu") or not build.has("mobo"):
        return

    def cable(pts, col):
        p.line(pts, fill="#08090d", w=9)
        p.line(pts, fill=col, w=5.5)

    a = L["atx24"]
    cable([psu[2] - 40, psu[1], psu[2] - 40, psu[1] - 22, L["rect"][2] + 16, psu[1] - 22,
           L["rect"][2] + 16, (a[1] + a[3]) / 2, a[2] - 6, (a[1] + a[3]) / 2], "#e8c547")
    if build.has("cpu"):
        e = L["eps"]
        cable([psu[0] + 30, psu[1], psu[0] + 30, e[1] + 7, e[0] + 6, e[1] + 7], "#ff7b54")
    if build.has("gpu"):
        g = rects["gpu"]
        xr = psu[0] + 245
        cable([xr, psu[1], xr, g[3] + 22, g[2] - 30, g[3] + 22, g[2] - 30, g[3] + 6], "#52c7ea")
    for s in SATA_SLOTS:
        if build.has(s):
            r = rects[s]
            cable([psu[2] - 6, r[1] + 20, r[0] + 4, r[1] + 20], "#9be564")


# ====================================================================== scene
def slot_label(slot, G):
    if slot in RAM_SLOTS:
        return ("A1", "A2", "B1", "B2")[RAM_SLOTS.index(slot)]
    return SLOT_NAMES[slot]


def draw_slot_overlay(p, r, label, state, ctx, show_label):
    col = {"idle": "#3d4560", "valid": "#3ddc97", "invalid": "#ff5d73", "hint": "#ffd166",
           "hover": "#9a83ff", "selected": ACCENT_H}[state]
    wd = {"idle": 1.2, "valid": 2.4, "invalid": 2.2, "hint": 3.0, "hover": 2.0, "selected": 2.2}[state]
    if state == "hint":
        wd = 2.2 + 1.6 * (0.5 + 0.5 * math.sin(ctx.get("t", 0) * 6))
    p.rect(r[0] - 2, r[1] - 2, r[2] + 2, r[3] + 2, outline=col, w=wd, dash=None if state == "selected" else (6, 4), r=3)
    if show_label or state != "idle":
        p.text(r[0], r[1] - 8, label, fill=col, size=8, anchor="sw", bold=True)


def render_scene(p, build, G, ctx, armed=None, hints=(), flashes=None, hover=None, selected=None, overlays=True):
    """Draw the whole build. ctx: t, running, angle, labels, cables."""
    rects, L = G["rects"], G["L"]
    case, mobo = build.get("case"), build.get("mobo")
    if case:
        draw_case(p, case, G["case_rect"], ctx)
    else:
        draw_workbench(p, G["case_rect"])
    if mobo:
        draw_mobo(p, mobo, L, ctx, ctx.get("labels", True))
        draw_socket(p, mobo["socket"], L["cpu"], ctx)
        for i, r in enumerate(L["dimms"]):
            draw_ramslot(p, r, ("A1", "A2", "B1", "B2")[i], ctx, ctx.get("labels", True))
        cpu = build.get("cpu")
        if cpu:
            draw_cpu(p, cpu, L["cpu"], ctx)
        for s in RAM_SLOTS:
            if build.has(s) and s in rects:
                draw_ram(p, build.get(s), rects[s], ctx)
        for s in M2_SLOTS:
            if build.has(s) and s in rects:
                draw_storage(p, build.get(s), rects[s], ctx)
    if case:
        psu = build.get("psu")
        if psu:
            draw_psu(p, psu, rects["psu"], ctx)
        for s in SATA_SLOTS:
            if build.has(s):
                draw_storage(p, build.get(s), rects[s], ctx)
    gpu = build.get("gpu")
    if gpu:
        draw_gpu(p, gpu, rects["gpu"], ctx)
    if ctx.get("cables", True):
        draw_cables(p, G, build, ctx)
    cooler = build.get("cooler")
    if cooler:
        rad = None
        if cooler["kind"] == "aio":
            rx1 = L["rect"][0] + 24
            rad = (rx1, CY + 5, rx1 + cooler["rad"] * S * 0.95, CY + 37)
        draw_cooler(p, cooler, L["cooler"], ctx, rad)
    if not overlays:
        return
    vis = visible_slots(build)
    for s in vis:
        r = rects[s]
        if s == "case" and case:
            continue
        if s == "mobo" and mobo:
            continue
        filled = build.has(s)
        state = None
        if armed is not None and slot_accepts(s, armed) and not filled:
            ok, _ = can_install(build, s, armed)
            state = "valid" if ok else "invalid"
        elif s in hints and not filled:
            state = "hint"
        elif not filled and s not in ("case", "mobo") and s != "cooler":
            state = "idle"
        elif not filled:
            state = "idle"
        if state:
            draw_slot_overlay(p, r, slot_label(s, G), state, ctx,
                              ctx.get("labels", True) and state == "idle" and s != "case" and s not in RAM_SLOTS)
    if hover and hover in rects and hover in vis:
        draw_slot_overlay(p, rects[hover], slot_label(hover, G), "hover", ctx, True)
    if selected and selected in rects and build.has(selected):
        draw_slot_overlay(p, rects[selected], slot_label(selected, G), "selected", ctx, True)
    for s, age in (flashes or {}).items():
        r = rects.get(s)
        if r:
            g = int(255 * (1 - age))
            col = "#%02x%02x%02x" % (min(255, 60 + g), min(255, 60 + g), 255)
            grow = 14 * age
            p.rect(r[0] - grow, r[1] - grow, r[2] + grow, r[3] + grow, outline=col, w=3 * (1 - age) + 0.5, r=8)


def draw_part_preview(p, part, box, ctx):
    """Draw a single catalogue part centred and scaled inside box=(x1,y1,x2,y2) (used by the Learn tab)."""
    x1, y1, x2, y2 = box
    bw, bh = x2 - x1, y2 - y1
    c = part["cat"]
    if c == "mobo":
        form = part["form"]
        L = mobo_layout(0, 0, form, part["dimms"], part["m2"])
        sc = min(bw / (L["mw"] + 40), bh / (L["mh"] + 20))
        q = type(p)(p.img, p.s * sc, p.X(x1 + bw / 2 - L["mw"] * sc / 2), p.Y(y1 + bh / 2 - L["mh"] * sc / 2)) \
            if isinstance(p, PilPainter) else TkPainter(p.cv, p.s * sc, p.X(x1 + bw / 2 - L["mw"] * sc / 2),
                                                        p.Y(y1 + bh / 2 - L["mh"] * sc / 2))
        draw_mobo(q, part, L, ctx, True)
        draw_socket(q, part["socket"], L["cpu"], ctx)
        for i, r in enumerate(L["dimms"]):
            draw_ramslot(q, r, ("A1", "A2", "B1", "B2")[i], ctx, False)
        return
    if c == "case":
        w, h = part["px"]
        sc = min(bw / (w + 20), bh / (h + 20))
        ox, oy = p.X(x1 + bw / 2 - w * sc / 2), p.Y(y1 + bh / 2 - h * sc / 2)
        q = PilPainter(p.img, p.s * sc, ox, oy) if isinstance(p, PilPainter) else TkPainter(p.cv, p.s * sc, ox, oy)
        draw_case(q, part, (0, 0, w, h), ctx)
        return
    dims = {"cpu": (120, 120), "cooler": (104, 104), "ram": (36, 180), "gpu": (part.get("length", 280) * S, 20 * part.get("slots", 2) * S),
            "psu": (270, 80)}
    if c == "storage":
        dims["storage"] = (116, 24) if part["kind"] == "nvme" else (150, 40)
    aio = c == "cooler" and part["kind"] == "aio"
    if aio:
        dims["cooler"] = (230, 104)
    w, h = dims[c]
    sc = min(bw / (w + 30), bh / (h + (80 if aio else 30)))
    ox, oy = p.X(x1 + bw / 2 - w * sc / 2), p.Y(y1 + bh / 2 - h * sc / 2 + (28 * sc if aio else 0))
    q = PilPainter(p.img, p.s * sc, ox, oy) if isinstance(p, PilPainter) else TkPainter(p.cv, p.s * sc, ox, oy)
    r = (0, 0, w, h)
    if c == "cpu":
        draw_cpu(q, part, r, ctx)
    elif c == "cooler":
        draw_cooler(q, part, (63, 0, 167, 104), ctx, (0, -62, 230, -30)) if aio else draw_cooler(q, part, r, ctx)
    elif c == "ram":
        draw_ram(q, part, r, ctx)
    elif c == "gpu":
        draw_gpu(q, part, r, ctx)
    elif c == "storage":
        draw_storage(q, part, r, ctx)
    elif c == "psu":
        draw_psu(q, part, r, ctx)
