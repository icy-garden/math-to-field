"""Scene commands in a 1200 × 420 viewport. Delays are fractions of a spoken line."""
INK, TEAL, RED, GOLD = "#112E41", "#00796B", "#BC442D", "#FFBC51"
MINT, PALE, WHITE, LINE, SOFT, BG = "#D7EFE6", "#FBE2D8", "#FFFFFF", "#BED0D0", "#426372", "#FBF9F1"


class Stage:
    def __init__(self):
        self.items = []

    def text(self, x, y, s, size=36, color=INK, bold=True, anchor="mm", delay=0):
        self.items.append((delay, "text", x, y, str(s), size, color, bold, anchor))

    def box(self, x, y, w, h, fill, r=16, outline=None, width=2, delay=0):
        self.items.append((delay, "box", x, y, w, h, fill, r, outline, width))

    def dot(self, x, y, r, fill, outline=None, width=2, delay=0):
        self.items.append((delay, "dot", x, y, r, fill, outline, width))

    def line(self, x1, y1, x2, y2, color=LINE, width=5, delay=0):
        self.items.append((delay, "line", x1, y1, x2, y2, color, width))

    def arrow(self, x1, y1, x2, y2, color=TEAL, width=6, delay=0):
        self.items.append((delay, "arrow", x1, y1, x2, y2, color, width))

    def poly(self, points, fill, delay=0):
        self.items.append((delay, "poly", tuple(points), fill))
