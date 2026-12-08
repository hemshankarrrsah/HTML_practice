"""A smooth, self-running Christmas tree animation using only Tkinter.

Run with: python3 christmas_tree_animation.py
Press Space to replay, and Escape to close.
"""

import math
import random
import time
import tkinter as tk


WIDTH, HEIGHT = 900, 720
FPS_MS = 16  # about 60 frames per second; animation timing uses real elapsed time
DURATION = 15.0
BG = "#071426"
GREEN_DARK = "#0c684d"
GREEN_LIGHT = "#1c9a68"
GOLD = "#ffd66b"


def clamp(value, low=0.0, high=1.0):
    return max(low, min(high, value))


def smooth(value):
    """Smoothstep easing: zero velocity at the beginning and end."""
    value = clamp(value)
    return value * value * (3.0 - 2.0 * value)


def mix_color(first, second, amount):
    amount = clamp(amount)
    a = tuple(int(first[i:i + 2], 16) for i in (1, 3, 5))
    b = tuple(int(second[i:i + 2], 16) for i in (1, 3, 5))
    c = tuple(round(x + (y - x) * amount) for x, y in zip(a, b))
    return "#%02x%02x%02x" % c


class ChristmasTree:
    def __init__(self, root):
        self.root = root
        self.root.title("A Little Christmas Magic")
        self.root.configure(bg=BG)
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg=BG,
                                highlightthickness=0)
        self.canvas.pack()
        self.started = time.perf_counter()
        self.paused_at = None
        self.paused_total = 0.0
        self.snow = self.make_snow()
        self.ornaments = self.make_ornaments()
        self.canvas.bind("<space>", self.replay)
        self.canvas.bind("<Escape>", lambda _event: self.root.destroy())
        self.canvas.focus_set()
        self.frame()

    def make_snow(self):
        rng = random.Random(12)
        return [
            (rng.uniform(0, WIDTH), rng.uniform(0, HEIGHT),
             rng.uniform(12, 34), rng.uniform(1.0, 3.4), rng.random() * math.tau)
            for _ in range(90)
        ]

    def make_ornaments(self):
        # Fixed positions keep the tree composition stable on every replay.
        rng = random.Random(7)
        colors = ["#ff5d6c", "#58d9ff", "#ffd166", "#d58aff", "#ff9f43"]
        points = []
        for tier, (top, bottom, half_width) in enumerate(
                [(260, 390, 150), (335, 485, 205), (425, 585, 265), (530, 650, 320)]):
            for _ in range(8 + tier * 2):
                y = rng.uniform(top + 20, bottom - 12)
                width = half_width * (y - top + 18) / (bottom - top + 18)
                x = WIDTH / 2 + rng.uniform(-width * .82, width * .82)
                points.append((x, y, rng.choice(colors), rng.uniform(5, 9), tier))
        return points

    def elapsed(self):
        now = self.paused_at if self.paused_at is not None else time.perf_counter()
        return now - self.started - self.paused_total

    def replay(self, _event=None):
        self.started = time.perf_counter()
        self.paused_total = 0.0
        self.paused_at = None

    def phase(self, t, start, duration):
        return smooth((t - start) / duration)

    def draw_background(self, t):
        # Gentle night-sky glow and tiny stars.
        self.canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill=BG, outline="")
        for i in range(9):
            y = 70 + i * 49
            color = mix_color(BG, "#102746", .17 + .08 * math.sin(t * .25 + i))
            self.canvas.create_line(0, y, WIDTH, y, fill=color, width=1)
        for i in range(42):
            x = (i * 197 + 29) % WIDTH
            y = (i * 83 + 24) % 300
            twinkle = .35 + .65 * (0.5 + 0.5 * math.sin(t * 1.8 + i * 2.3))
            color = mix_color(BG, "#d8efff", twinkle)
            self.canvas.create_oval(x, y, x + 2, y + 2, fill=color, outline="")

    def draw_tree(self, t):
        cx = WIDTH / 2
        ground = 654
        # Soft pool of light under the tree.
        glow = .35 + .10 * math.sin(t * 1.5)
        self.canvas.create_oval(cx - 245, ground - 12, cx + 245, ground + 28,
                                fill=mix_color(BG, "#22543f", glow), outline="")

        # Trunk grows up from the ground.
        trunk_progress = self.phase(t, 0.25, 1.05)
        trunk_top = ground - 108 * trunk_progress
        if trunk_progress > 0:
            self.canvas.create_rectangle(cx - 25, trunk_top, cx + 25, ground,
                                         fill="#9b5b35", outline="")
            self.canvas.create_rectangle(cx - 8, trunk_top + 5, cx - 3, ground - 4,
                                         fill="#bd7948", outline="")

        tiers = [
            (cx, 254, 390, 150, 1.15),
            (cx, 329, 485, 205, 2.05),
            (cx, 418, 585, 265, 2.95),
            (cx, 520, 654, 325, 3.85),
        ]
        for index, (x, top, bottom, width, start) in enumerate(tiers):
            progress = self.phase(t, start, 1.5)
            if progress <= 0:
                continue
            # Each tier unfurls from a narrow central point with eased scaling.
            scale = .035 + .965 * progress
            points = [x, top, x - width * scale, bottom,
                      x + width * scale, bottom]
            fill = mix_color(GREEN_DARK, GREEN_LIGHT, .18 + index * .11)
            self.canvas.create_polygon(points, fill=fill, outline="", smooth=True)
            # A subtle layered edge gives the branches a soft, dimensional look.
            self.canvas.create_line(x - width * scale * .82, bottom - 7,
                                    x, top + 28, x + width * scale * .82, bottom - 7,
                                    fill=mix_color(fill, "#8fe0a7", .30),
                                    width=2, smooth=True)

        # Warm, moving garland draws itself around the branches.
        garland = self.phase(t, 5.1, 2.6)
        if garland > 0:
            for strand in range(3):
                y0 = 345 + strand * 92
                x0 = 450 - strand * 17
                coords = []
                count = 80
                visible = max(2, int(count * garland))
                for n in range(visible + 1):
                    u = n / count
                    y = y0 + u * 105
                    x = x0 + math.sin(u * math.pi * 2.4 + strand * .75) * (90 + strand * 50)
                    coords.extend((x, y))
                if len(coords) >= 4:
                    self.canvas.create_line(*coords, fill="#f6cc62", width=3,
                                            smooth=True, capstyle=tk.ROUND)

        # Ornaments pop in softly after their branch has arrived.
        for index, (x, y, color, radius, tier) in enumerate(self.ornaments):
            appear = self.phase(t, 6.7 + tier * .27 + (index % 5) * .08, .55)
            if appear <= 0:
                continue
            r = radius * (.15 + .85 * appear)
            shine = .5 + .5 * math.sin(t * 3.5 + index)
            self.canvas.create_oval(x-r, y-r, x+r, y+r,
                                    fill=mix_color(BG, color, appear), outline="")
            self.canvas.create_oval(x-r*.48, y-r*.58, x-r*.12, y-r*.22,
                                    fill=mix_color(color, "#ffffff", .35 + .35*shine),
                                    outline="")

        # Tiny bulbs blink along the garland.
        if garland > 0:
            for i in range(27):
                u = i / 26
                y = 350 + u * 275
                x = 450 + math.sin(u * math.pi * 2.4) * (90 + (u * 3) * 50)
                pulse = .55 + .45 * math.sin(t * 5.3 + i * .9)
                color = mix_color("#7b5520", "#fff3a1", pulse * garland)
                r = 2 + pulse * 2.4
                self.canvas.create_oval(x-r, y-r, x+r, y+r, fill=color, outline="")

        # Star draws in with a soft scale-up and then twinkles.
        star_in = self.phase(t, 8.5, 1.0)
        if star_in > 0:
            scale = .08 + star_in * (.92 + .06 * math.sin(t * 4.0))
            self.draw_star(cx, 225, 40 * scale, 18 * scale,
                           mix_color("#684b29", GOLD, star_in))
            if star_in > .6:
                halo = .35 + .25 * (0.5 + 0.5 * math.sin(t * 2.8))
                self.canvas.create_oval(cx - 52, 173, cx + 52, 277,
                                        outline=mix_color(BG, GOLD, halo), width=2)

    def draw_star(self, cx, cy, outer, inner, color):
        points = []
        for i in range(10):
            angle = -math.pi / 2 + i * math.pi / 5
            radius = outer if i % 2 == 0 else inner
            points.extend((cx + math.cos(angle) * radius,
                           cy + math.sin(angle) * radius))
        self.canvas.create_polygon(points, fill=color, outline="#fff1b8", width=2)

    def draw_snow(self, t):
        amount = self.phase(t, 2.5, 1.8)
        if amount <= 0:
            return
        for x0, y0, speed, radius, offset in self.snow:
            y = (y0 + (t * speed * 20)) % (HEIGHT + 20) - 10
            x = (x0 + math.sin(t * .7 + offset) * 18) % WIDTH
            color = mix_color(BG, "#d8edff", amount * .78)
            r = radius * (.65 + .35 * math.sin(t * 2 + offset))
            self.canvas.create_oval(x-r, y-r, x+r, y+r, fill=color, outline="")

    def draw_title(self, t):
        reveal = self.phase(t, 9.25, 1.0)
        if reveal <= 0:
            return
        color = mix_color(BG, "#fff2cf", reveal)
        # Tkinter does not support a letterspacing option. Use spaces in the
        # text itself to get a similar look on macOS and other platforms.
        self.canvas.create_text(WIDTH / 2, 685, text="M E R R Y   C H R I S T M A S",
                                fill=color, font=("Avenir Next", 16, "bold"))

    def frame(self):
        t = self.elapsed()
        self.canvas.delete("all")
        self.draw_background(t)
        self.draw_tree(t)
        self.draw_snow(t)
        self.draw_title(t)
        if t >= DURATION:
            # Hold the finished scene, with the lights and snow still moving.
            self.started = time.perf_counter() - DURATION - self.paused_total
        self.root.after(FPS_MS, self.frame)


def main():
    root = tk.Tk()
    ChristmasTree(root)
    root.mainloop()


if __name__ == "__main__":
    main()
