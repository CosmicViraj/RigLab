"""RigLab logo generator (Pillow only, no external image files needed)."""
from PIL import Image, ImageDraw

ACCENT = (124, 92, 255)
ACCENT_DARK = (62, 38, 190)
WHITE = (255, 255, 255)
SOFT = (210, 200, 255)


def make_logo(size=256):
    """Return an RGBA PIL image of the RigLab logo (a CPU chip on a purple tile)."""
    S = 1024
    k = S / 256.0
    grad = Image.new("RGBA", (S, S))
    gp = grad.load()
    for y in range(S):
        t = y / (S - 1)
        c = tuple(int(ACCENT[i] + (ACCENT_DARK[i] - ACCENT[i]) * t) for i in range(3)) + (255,)
        for x in range(S):
            gp[x, y] = c
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, S - 1, S - 1), radius=int(58 * k), fill=255)
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    img.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(img)

    def P(x, y):
        return (x * k, y * k)

    def line(a, b, w, col=WHITE):
        d.line([P(*a), P(*b)], fill=col, width=int(w * k))
        r = w * k / 2
        for (x, y) in (a, b):
            cx, cy = P(x, y)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)

    for gx in range(32, 256, 32):                      # faint blueprint dots
        for gy in range(32, 256, 32):
            cx, cy = P(gx, gy)
            d.ellipse((cx - 2 * k, cy - 2 * k, cx + 2 * k, cy + 2 * k), fill=(255, 255, 255, 45))

    # CPU pins on each side
    for i in range(5):
        t = 82 + i * 23
        line((t, 38), (t, 62), 9, SOFT)
        line((t, 194), (t, 218), 9, SOFT)
        line((38, t), (62, t), 9, SOFT)
        line((194, t), (218, t), 9, SOFT)
    # chip body
    d.rounded_rectangle((P(62, 62), P(194, 194)), radius=int(18 * k), fill=WHITE)
    d.rounded_rectangle((P(82, 82), P(174, 174)), radius=int(10 * k), fill=ACCENT_DARK)
    # "R" mark inside the chip
    line((104, 150), (104, 106), 11)
    line((104, 106), (136, 106), 11)
    line((136, 106), (146, 118), 11)
    line((146, 118), (136, 130), 11)
    line((136, 130), (104, 130), 11)
    line((124, 130), (148, 152), 11)
    # corner marker (like the gold triangle on a CPU)
    d.polygon([P(62, 194), P(80, 194), P(62, 176)], fill=(255, 209, 102))
    return img.resize((size, size), Image.LANCZOS)


def save_files(folder="."):
    import os
    make_logo(512).save(os.path.join(folder, "logo.png"))
    make_logo(256).save(os.path.join(folder, "logo.ico"),
                        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])


if __name__ == "__main__":
    import os
    save_files(os.path.dirname(os.path.abspath(__file__)))
    print("Created logo.png and logo.ico")
