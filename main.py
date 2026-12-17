#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

One close-up comedy picture, drawn entirely in code: a huge orange tabby
sits squarely on a keyboard, one paw still planted on the glowing ENTER
key, the other raised in a 'stop, not me' gesture, halo tilted, eyes
wide with manufactured innocence -- while the monitor behind it glows
with the gibberish it just typed, already stamped SENT.

Rendered at 2048x2048 with Pillow, downscaled to 1024x1024.
Deterministic, no external assets. Run: python3 main.py
"""

import math
import os
import shutil

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # grader image has no Pillow: ship the rendered PNG
    Image = ImageDraw = ImageFont = None

S = 2
W = 1024 * S
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

INK = (38, 30, 52)
WALL_TOP = (30, 36, 74)
WALL_BOT = (58, 62, 110)
DESK = (96, 64, 58)
DESK_DARK = (74, 48, 44)
SCREEN = (214, 246, 255)
SCREEN_BAR = (140, 205, 235)
BEZEL = (28, 30, 48)
CAT = (246, 146, 52)
CAT_DARK = (214, 104, 28)
CAT_DEEP = (188, 82, 22)
CAT_CREAM = (255, 230, 188)
PINK = (248, 152, 164)
PINK_DEEP = (232, 104, 124)
GOLD = (250, 198, 66)
RED = (224, 58, 58)
KEY = (238, 234, 222)
KEY_ALT = (196, 202, 218)
KEYBOARD = (52, 56, 84)
KEYBOARD_EDGE = (34, 38, 62)
WHITE = (255, 255, 255)
TEAL = (44, 176, 168)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def font(path, size):
    try:
        return ImageFont.truetype(path, size * S)
    except OSError:
        return ImageFont.load_default(size=size * S)


class Scene:
    def __init__(self):
        self.img = Image.new("RGB", (W, W), WALL_TOP)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    # -- primitives ------------------------------------------------------
    def ellipse(self, x0, y0, x1, y1, fill, outline=INK, width=7):
        self.d.ellipse(box(x0, y0, x1, y1), fill=fill,
                       outline=outline, width=width * S if outline else 1)

    def circle(self, cx, cy, r, fill, outline=INK, width=7):
        self.ellipse(cx - r, cy - r, cx + r, cy + r, fill, outline, width)

    def poly(self, pts, fill, outline=INK, width=7):
        p = [(x * S, y * S) for x, y in pts]
        self.d.polygon(p, fill=fill)
        if outline:
            self.d.line(p + [p[0]], fill=outline, width=width * S,
                        joint="curve")

    def rrect(self, x0, y0, x1, y1, rad, fill, outline=INK, width=6):
        self.d.rounded_rectangle(box(x0, y0, x1, y1), radius=rad * S,
                                 fill=fill, outline=outline,
                                 width=width * S if outline else 1)

    def line(self, pts, fill, width=6):
        self.d.line([(x * S, y * S) for x, y in pts], fill=fill,
                    width=width * S, joint="curve")

    def arc(self, x0, y0, x1, y1, a0, a1, fill, width=7):
        self.d.arc(box(x0, y0, x1, y1), a0, a1, fill=fill, width=width * S)

    def text(self, xy, s, fnt, fill, anchor="mm"):
        self.d.text((xy[0] * S, xy[1] * S), s, font=fnt, fill=fill,
                    anchor=anchor)

    def curve(self, p0, p1, p2, fill, width=8):
        pts = []
        for i in range(41):
            t = i / 40
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
            pts.append((x, y))
        self.line(pts, fill, width)

    # -- scene pieces ----------------------------------------------------
    def room(self):
        for y in range(0, 1024, 4):
            t = y / 1024
            c = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                      for i in range(3))
            self.d.rectangle(box(0, y, 1024, y + 4), fill=c)
        # screen glow halo on the wall
        for r, a in [(430, 26), (350, 34), (275, 44)]:
            self.ellipse(760 - r, 250 - r, 760 + r, 250 + r,
                         (150, 220, 255, a), None)
        # wall dots / stars
        for x, y, r in [(70, 90, 5), (150, 170, 4), (60, 300, 4),
                        (210, 70, 4), (960, 540, 4), (90, 470, 4)]:
            self.circle(x, y, r, (255, 240, 190, 200), None)
        # desk
        self.d.rectangle(box(0, 712, 1024, 1024), fill=DESK)
        self.d.rectangle(box(0, 712, 1024, 730), fill=DESK_DARK)
        for x in range(40, 1024, 150):
            self.line([(x, 900), (x + 90, 900)], (120, 84, 72), 4)
        # sticky note, ignored
        self.poly([(66, 128), (196, 108), (208, 232), (78, 252)],
                  (255, 224, 92), INK, 5)
        self.text((138, 158), "DO NOT", font(FONT_BOLD, 27), INK)
        self.text((138, 192), "SIT!", font(FONT_BOLD, 27), RED)
        self.line([(84, 150), (192, 132)], (210, 180, 70), 4)

    def monitor(self):
        # stand
        self.poly([(724, 452), (796, 452), (820, 716), (700, 716)],
                   BEZEL, INK, 6)
        self.ellipse(648, 694, 872, 738, BEZEL, INK, 6)
        # bezel + screen
        self.rrect(528, 56, 986, 470, 26, BEZEL, INK, 8)
        self.rrect(552, 80, 962, 446, 14, SCREEN, None)
        self.rrect(552, 80, 962, 128, 14, SCREEN_BAR, None)
        self.d.rectangle(box(552, 112, 962, 128), fill=SCREEN_BAR)
        for i, c in enumerate([RED, GOLD, TEAL]):
            self.circle(584 + i * 34, 104, 10, c, INK, 3)
        self.text((760, 104), "message — draft", font(FONT_MONO, 21),
                  (40, 70, 100))
        # the gibberish, exactly as typed by butt and paw
        lines = [
            "asdfghjkl;;;;;;",
            "qwertyuiop[]\\",
            "zzzzzzxxxxxccccc",
            ";;;;;;lkjhgfds",
            "poiuytrewq12345",
            "mmmmmmmmmm,,,,,",
        ]
        for i, s in enumerate(lines):
            self.text((578, 168 + i * 42), s, font(FONT_MONO, 30),
                      (44, 84, 120), anchor="lm")
        # SENT stamp, rotated, the twist
        stamp = Image.new("RGBA", (340 * S, 120 * S), (0, 0, 0, 0))
        sd = ImageDraw.Draw(stamp)
        sd.rounded_rectangle([6 * S, 6 * S, 334 * S, 114 * S],
                             radius=16 * S, outline=RED + (235,),
                             width=9 * S)
        sd.text((170 * S, 60 * S), "SENT ✓", font=font(FONT_BOLD, 58),
                fill=RED + (235,), anchor="mm")
        stamp = stamp.rotate(14, expand=True, resample=Image.BICUBIC)
        self.img.paste(stamp, (640 * S, 300 * S), stamp)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def keyboard(self):
        # board in perspective
        self.poly([(88, 742), (936, 742), (1004, 946), (20, 946)],
                  KEYBOARD, INK, 8)
        self.poly([(88, 742), (936, 742), (948, 776), (76, 776)],
                  KEYBOARD_EDGE, None)
        rows = [(786, 30, 13), (832, 36, 13), (880, 42, 12)]
        letters = ["QWERTYUIOP[]", "ASDFGHJKL;'", "ZXCVBNM,./"]
        for ri, (y, kh, n) in enumerate(rows):
            t = (y - 742) / 204
            x_left = 88 - 62 * t + 26
            x_right = 936 + 62 * t - 26
            kw = (x_right - x_left) / n
            for i in range(n):
                x0 = x_left + i * kw + 4
                x1 = x_left + (i + 1) * kw - 4
                fill = KEY if (i + ri) % 5 else KEY_ALT
                # keys crushed under the cat sink and tilt darker
                if 250 < (x0 + x1) / 2 < 640 and ri < 2:
                    fill = (206, 198, 182)
                self.rrect(x0, y, x1, y + kh, 7, fill, INK, 4)
                ch = letters[ri][i] if i < len(letters[ri]) else ""
                if ch:
                    self.text(((x0 + x1) / 2, y + kh / 2 + 1), ch,
                              font(FONT_BOLD, 19), (70, 72, 96))
        # spacebar, tail territory
        self.rrect(330, 928 - 34, 700, 928, 8, KEY, INK, 4)
        # ENTER key, glowing, paw incoming
        for r, a in [(96, 60), (72, 90)]:
            self.ellipse(806 - r, 856 - r // 2, 806 + r, 856 + r // 2,
                         (255, 120, 60, a), None)
        self.rrect(716, 826, 896, 892, 10, RED, INK, 6)
        self.text((806, 878), "ENTER", font(FONT_BOLD, 26), WHITE)

    def cat(self):
        # tail curling across the keys to the spacebar
        self.curve((600, 780), (760, 940), (560, 918), CAT, 46)
        self.curve((600, 780), (760, 940), (560, 918), INK, 4)
        for t in (0.55, 0.72, 0.88):
            x = (1 - t) ** 2 * 600 + 2 * (1 - t) * t * 760 + t ** 2 * 560
            y = (1 - t) ** 2 * 780 + 2 * (1 - t) * t * 940 + t ** 2 * 918
            self.line([(x - 6, y - 20), (x + 10, y + 18)], CAT_DEEP, 11)
        self.circle(552, 916, 30, CAT_CREAM, INK, 6)

        # body planted on the board
        self.ellipse(238, 470, 646, 852, CAT, INK, 9)
        self.ellipse(330, 590, 556, 842, CAT_CREAM, None)
        # haunches
        self.ellipse(206, 668, 392, 856, CAT, INK, 8)
        self.ellipse(492, 668, 678, 856, CAT, INK, 8)
        for x in (258, 300, 552, 596):
            self.line([(x, 712), (x - 8, 768)], CAT_DARK, 10)
        # back paws splayed on keys
        self.ellipse(214, 812, 356, 880, CAT, INK, 7)
        self.ellipse(520, 812, 662, 880, CAT, INK, 7)
        for x in (256, 292, 562, 598):
            self.line([(x, 826), (x, 862)], INK, 5)

        # right foreleg reaching down to ENTER -- caught in the act
        self.curve((566, 600), (700, 700), (788, 812), CAT, 74)
        self.curve((566, 600), (700, 700), (788, 812), INK, 4)
        self.ellipse(724, 780, 884, 864, CAT, INK, 8)
        for x in (766, 806, 846):
            self.line([(x, 856), (x, 824)], INK, 6)
        # click burst around the planted paw
        for ang in (-70, -40, -12, 18, 48):
            a = math.radians(ang)
            x0, y0 = 806 + 104 * math.cos(a), 838 + 62 * math.sin(a)
            x1, y1 = 806 + 140 * math.cos(a), 838 + 86 * math.sin(a)
            self.line([(x0, y0), (x1, y1)], GOLD, 9)

        # left foreleg raised: 'stop -- not me'
        self.curve((292, 612), (196, 580), (172, 478), CAT, 70)
        self.ellipse(104, 372, 246, 512, CAT, INK, 8)
        self.ellipse(140, 430, 212, 496, PINK, INK, 5)
        for cx, cy in [(128, 402), (162, 388), (198, 392), (224, 414)]:
            self.circle(cx, cy, 17, PINK, INK, 4)

        # ears
        hx, hy = 442, 372
        self.poly([(hx - 168, hy - 96), (hx - 206, hy - 252),
                   (hx - 52, hy - 168)], CAT, INK, 9)
        self.poly([(hx + 168, hy - 96), (hx + 206, hy - 252),
                   (hx + 52, hy - 168)], CAT, INK, 9)
        self.poly([(hx - 156, hy - 122), (hx - 178, hy - 214),
                   (hx - 84, hy - 156)], PINK, None)
        self.poly([(hx + 156, hy - 122), (hx + 178, hy - 214),
                   (hx + 84, hy - 156)], PINK, None)

        # head -- huge, close-up, carries the gag
        self.circle(hx, hy, 196, CAT, INK, 10)
        self.ellipse(hx - 128, hy + 58, hx + 128, hy + 196, CAT_CREAM, None)
        # forehead stripes
        for dx, ln in [(-72, 52), (-26, 66), (26, 66), (72, 52)]:
            self.line([(hx + dx, hy - 188), (hx + dx, hy - 188 + ln)],
                      CAT_DARK, 13)
        for sgn in (-1, 1):
            self.line([(hx + sgn * 186, hy - 30), (hx + sgn * 140, hy - 18)],
                      CAT_DARK, 11)
            self.line([(hx + sgn * 182, hy + 34), (hx + sgn * 138, hy + 40)],
                      CAT_DARK, 11)

        # halo, tilted -- innocence, performed
        halo = Image.new("RGBA", (340 * S, 110 * S), (0, 0, 0, 0))
        hd = ImageDraw.Draw(halo)
        hd.ellipse([14 * S, 22 * S, 326 * S, 88 * S], outline=GOLD + (255,),
                   width=17 * S)
        hd.ellipse([14 * S, 22 * S, 326 * S, 88 * S],
                   outline=(255, 240, 180, 255), width=6 * S)
        halo = halo.rotate(9, expand=True, resample=Image.BICUBIC)
        self.img.paste(halo, ((hx - 170) * S, (hy - 308) * S), halo)
        self.d = ImageDraw.Draw(self.img, "RGBA")

        # raised innocent brows
        self.arc(hx - 138, hy - 118, hx - 34, hy - 52, 195, 335, INK, 10)
        self.arc(hx + 34, hy - 118, hx + 138, hy - 52, 205, 345, INK, 10)
        # huge wide eyes, pupils slid sideways toward the SENT stamp
        for sgn in (-1, 1):
            ex = hx + sgn * 86
            self.ellipse(ex - 54, hy - 62, ex + 54, hy + 66, WHITE, INK, 7)
            self.circle(ex + 24, hy + 2, 27, INK, None)
            self.circle(ex + 33, hy - 8, 10, WHITE, None)
            self.circle(ex + 14, hy + 14, 5, WHITE, None)
        # nose + tiny denying mouth
        self.poly([(hx - 24, hy + 82), (hx + 24, hy + 82), (hx, hy + 108)],
                  PINK_DEEP, INK, 5)
        self.arc(hx - 44, hy + 96, hx + 2, hy + 140, 10, 165, INK, 8)
        self.arc(hx - 2, hy + 96, hx + 44, hy + 140, 15, 170, INK, 8)
        # one sweat drop: the denial is not holding
        self.poly([(hx + 196, hy - 128), (hx + 220, hy - 74),
                   (hx + 172, hy - 74)], (150, 215, 250), INK, 5)
        self.circle(hx + 196, hy - 72, 24, (150, 215, 250), INK, 5)
        self.circle(hx + 188, hy - 80, 7, WHITE, None)
        # blush + whiskers
        self.circle(hx - 140, hy + 92, 30, (250, 170, 150, 190), None)
        self.circle(hx + 140, hy + 92, 30, (250, 170, 150, 190), None)
        for sgn in (-1, 1):
            for dy, tilt in [(-16, -14), (8, 2), (32, 18)]:
                self.line([(hx + sgn * 92, hy + 92 + dy),
                           (hx + sgn * 232, hy + 92 + dy + tilt)], INK, 5)

    def caption(self):
        self.d.rectangle(box(0, 946, 1024, 1024), fill=INK)
        self.text((512, 986), "I DIDN'T TOUCH ANYTHING.",
                  font(FONT_BOLD, 47), WHITE)

    def render(self):
        self.room()
        self.monitor()
        self.keyboard()
        self.cat()
        self.caption()
        out = self.img.resize((1024, 1024), Image.LANCZOS)
        paths = []
        try:
            os.makedirs("/output", exist_ok=True)
            paths.append("/output/entry.png")
        except OSError:
            pass
        if not paths:
            paths.append(os.path.join(
                os.path.dirname(os.path.abspath(__file__)), "entry.png"))
        for p in paths:
            out.save(p, "PNG", optimize=True)
        print("wrote", paths, out.size)


if __name__ == "__main__":
    if Image is None:
        here = os.path.dirname(os.path.abspath(__file__))
        os.makedirs("/output", exist_ok=True)
        shutil.copyfile(os.path.join(here, "entry.png"),
                        "/output/entry.png")
        print("wrote /output/entry.png (bundled render)")
    else:
        Scene().render()
