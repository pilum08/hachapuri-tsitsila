# -*- coding: utf-8 -*-
"""Мини-библиотека для рисования «карандашом и акварелью» в стиле Бургеров Боба.
Все координаты задаются в логических пикселях, внутри холст рисуется с увеличением
(суперсэмплинг), а на выходе уменьшается — края получаются гладкими и «рисованными».
"""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont
import numpy as np

INK = (45, 27, 20, 255)
INK_SOFT = (78, 50, 36, 255)
PAPER = (247, 232, 202, 255)
CREAM = (255, 243, 219, 255)
WHITE = (255, 252, 243, 255)


def rgba(color, alpha=None):
    """Принимает '#rrggbb', (r,g,b) или (r,g,b,a) и возвращает кортеж RGBA 0..255."""
    if isinstance(color, str):
        c = color.lstrip('#')
        r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
        a = 255 if alpha is None else alpha
        return (r, g, b, int(a))
    if len(color) == 3:
        return (int(color[0]), int(color[1]), int(color[2]), 255 if alpha is None else int(alpha))
    if alpha is not None:
        return (int(color[0]), int(color[1]), int(color[2]), int(alpha))
    return (int(color[0]), int(color[1]), int(color[2]), int(color[3]))


def darker(color, k=0.75):
    c = rgba(color)
    return (int(c[0] * k), int(c[1] * k), int(c[2] * k), c[3])


def lighter(color, k=1.2):
    c = rgba(color)
    return (min(255, int(c[0] * k)), min(255, int(c[1] * k)), min(255, int(c[2] * k)), c[3])


def mix(c1, c2, t):
    a, b = rgba(c1), rgba(c2)
    return (int(a[0] + (b[0] - a[0]) * t), int(a[1] + (b[1] - a[1]) * t), int(a[2] + (b[2] - a[2]) * t), 255)


def ellipse_points(cx, cy, rx, ry, n=48, rot=0.0, wobble=0.0, seed=0):
    rnd = random.Random(seed)
    ph1, ph2 = rnd.random() * 6.28, rnd.random() * 6.28
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        w = 1.0
        if wobble > 0:
            w += wobble * (0.6 * math.sin(3 * t + ph1) + 0.4 * math.sin(5 * t + ph2))
        x, y = rx * math.cos(t) * w, ry * math.sin(t) * w
        if rot:
            x, y = x * math.cos(rot) - y * math.sin(rot), x * math.sin(rot) + y * math.cos(rot)
        pts.append((cx + x, cy + y))
    return pts


def catmull_rom(points, samples=10, closed=False):
    pts = list(points)
    if len(pts) < 3:
        return pts
    out = []
    n = len(pts)
    if closed:
        seq = [pts[-1]] + pts + [pts[0], pts[1]]
    else:
        seq = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(seq) - 2):
        p0, p1, p2, p3 = seq[i - 1], seq[i], seq[i + 1], seq[i + 2]
        for s in range(samples):
            t = s / samples
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    if not closed:
        out.append(pts[-1])
    return out


def rect_points(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rrect_points(x0, y0, x1, y1, r, n=6):
    r = max(0, min(r, (x1 - x0) / 2, (y1 - y0) / 2))
    pts = []
    for (cx, cy, a0) in [(x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90)]:
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


class Sketch:
    def __init__(self, w, h, scale=2, bg=None):
        self.w, self.h, self.s = w, h, scale
        mode = 'RGBA'
        self.img = Image.new(mode, (w * scale, h * scale), rgba(bg) if bg else (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    # ---------- координаты
    def p(self, x, y):
        return (x * self.s, y * self.s)

    def pp(self, pts):
        return [(x * self.s, y * self.s) for x, y in pts]

    def font(self, size, title=False):
        path = FONT_TITLE if title else FONT_BODY
        return ImageFont.truetype(path, int(size * self.s))

    # ---------- слои и маски
    def layer(self):
        img = Image.new('RGBA', self.img.size, (0, 0, 0, 0))
        return img, ImageDraw.Draw(img)

    def blend(self, layer, mask=None, blur=0):
        if blur:
            layer = layer.filter(ImageFilter.GaussianBlur(blur * self.s))
        if mask is not None:
            a = ImageChops.multiply(layer.getchannel('A'), mask)
            layer = layer.copy()
            layer.putalpha(a)
        self.img = Image.alpha_composite(self.img, layer)
        self.draw = ImageDraw.Draw(self.img)

    def mask_poly(self, pts):
        m = Image.new('L', self.img.size, 0)
        ImageDraw.Draw(m).polygon(self.pp(pts), fill=255)
        return m

    def mask_ellipse(self, cx, cy, rx, ry, wobble=0.0, seed=0, n=56):
        return self.mask_poly(ellipse_points(cx, cy, rx, ry, n=n, wobble=wobble, seed=seed))

    # ---------- заливка и контуры
    def fill_poly(self, pts, fill, outline=None, lw=5, wobble=0.0, seed=0, smooth=False, passes=1,
                  hatch=None, wash=None):
        """Рисует заполненный многоугольник с «дрожащим» контуром.
        hatch = (color, spacing, angle, alpha, width) — карандашная штриховка.
        wash = (color, alpha, blur) — мягкое акварельное пятно."""
        if smooth:
            pts = catmull_rom(pts, 8, closed=True)
        # Полностью прозрачная заливка означает «только контур».
        if fill is not None and rgba(fill)[3] == 0:
            fill = None
        if wobble > 0:
            rnd = random.Random(seed)
            ph = rnd.random() * 6.28
            npts = []
            for i, (x, y) in enumerate(pts):
                t = 2 * math.pi * i / max(1, len(pts))
                d = wobble * (math.sin(t * 3 + ph) * 0.7 + (rnd.random() - 0.5) * 0.6)
                npts.append((x + d, y + d * 0.6))
            pts = npts
        ppts = self.pp(pts)
        if fill:
            self.draw.polygon(ppts, fill=rgba(fill))
        if fill and (wash or hatch):
            mask = Image.new('L', self.img.size, 0)
            ImageDraw.Draw(mask).polygon(ppts, fill=255)
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            bbox = (min(xs), min(ys), max(xs), max(ys))
            if wash:
                self.add_wash(mask, bbox, *wash, seed=seed + 11)
            if hatch:
                self.add_hatch(mask, bbox, *hatch, seed=seed + 23)
            # после штриховки перерисуем заливку? нет — штриховка полупрозрачная поверх
            self.draw = ImageDraw.Draw(self.img)
        if outline:
            self.stroke(pts, outline, lw, closed=True, seed=seed + 7, passes=passes)
        return pts

    def add_wash(self, mask, bbox, color, alpha=55, blur=10, n=10, seed=0):
        rnd = random.Random(seed)
        lay, d = self.layer()
        x0, y0, x1, y1 = bbox
        w, h = max(1, x1 - x0), max(1, y1 - y0)
        for _ in range(n):
            cx = x0 + rnd.random() * w
            cy = y0 + rnd.random() * h
            rx = (0.15 + rnd.random() * 0.35) * w
            ry = (0.15 + rnd.random() * 0.35) * h
            a = int(alpha * (0.5 + rnd.random() * 0.7))
            d.ellipse([self.p(cx - rx, cy - ry), self.p(cx + rx, cy + ry)], fill=rgba(color, a))
        self.blend(lay, mask=mask, blur=blur)

    def add_hatch(self, mask, bbox, color, spacing=7, angle=-38, alpha=75, width=1.8, seed=0):
        rnd = random.Random(seed)
        lay, d = self.layer()
        x0, y0, x1, y1 = bbox
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        diag = math.hypot(x1 - x0, y1 - y0) * 0.6 + 4
        ang = math.radians(angle)
        dx, dy = math.cos(ang), math.sin(ang)
        nx, ny = -dy, dx
        k = -diag
        while k <= diag:
            jitter = (rnd.random() - 0.5) * spacing * 0.5
            ox, oy = cx + nx * (k + jitter), cy + ny * (k + jitter)
            # немного рваные штрихи «карандашом»
            segs = 3
            pts = []
            for s in range(segs + 1):
                t = -diag + 2 * diag * s / segs
                pts.append(self.p(ox + dx * t + (rnd.random() - 0.5) * 1.5, oy + dy * t + (rnd.random() - 0.5) * 1.5))
            d.line(pts, fill=rgba(color, alpha), width=max(1, int(width * self.s)), joint='curve')
            k += spacing
        self.blend(lay, mask=mask, blur=0.25)

    def stroke(self, pts, color=INK, lw=5, closed=False, seed=0, passes=2, wobble=0.9, smooth=False):
        if smooth:
            pts = catmull_rom(pts, 8, closed=closed)
        rnd = random.Random(seed)
        for p_i in range(max(1, passes)):
            jitter = 0.0 if p_i == 0 else wobble * 0.7
            offx = 0 if p_i == 0 else (rnd.random() - 0.5) * wobble * 1.4
            offy = 0 if p_i == 0 else (rnd.random() - 0.5) * wobble * 1.4
            pp = []
            for i, (x, y) in enumerate(pts):
                if jitter > 0 and i > 0:
                    jx = (rnd.random() - 0.5) * jitter
                    jy = (rnd.random() - 0.5) * jitter
                else:
                    jx = jy = 0
                pp.append(self.p(x + offx + jx, y + offy + jy))
            if closed:
                pp.append(pp[0])
            w = max(1, int(lw * self.s * (1.0 if p_i == 0 else 0.55)))
            self.draw.line(pp, fill=rgba(color), width=w, joint='curve')
            # круглые торцы
            r = w / 2.0
            for (x, y) in (pp[0], pp[-1]):
                self.draw.ellipse([x - r, y - r, x + r, y + r], fill=rgba(color))
            self.draw = ImageDraw.Draw(self.img)

    def line(self, pts, color=INK, lw=5, wobble=0.8, seed=0, smooth=False, passes=2, cap=True):
        if smooth:
            pts = catmull_rom(pts, 10, closed=False)
        self.stroke(pts, color, lw, closed=False, seed=seed, passes=passes, wobble=wobble)

    def poly(self, pts, fill, outline=INK, lw=5, wobble=1.2, seed=0, smooth=False, hatch=None, wash=None,
             passes=2, hatch_shadow=True):
        """Основной способ нарисовать предмет: заливка + акварельная тень + штриховка + контур."""
        if fill:
            self.fill_poly(pts, fill, outline=None, hatch=hatch, wash=wash, wobble=0, seed=seed)
        if outline:
            if smooth:
                sp = catmull_rom(pts, 10, closed=True)
            else:
                sp = list(pts)
            if wobble > 0:
                rnd = random.Random(seed + 101)
                nsp = []
                ph = rnd.random() * 6.28
                for i, (x, y) in enumerate(sp):
                    t = 2 * math.pi * i / max(1, len(sp))
                    d = wobble * (math.sin(t * 2.5 + ph) * 0.55 + (rnd.random() - 0.5) * 0.55)
                    nsp.append((x + d, y + d * 0.7))
                sp = nsp
            self.stroke(sp, outline, lw, closed=True, seed=seed, passes=passes, wobble=0.7)

    def ellipse(self, cx, cy, rx, ry, fill, outline=INK, lw=5, wobble=0.02, seed=0, hatch=None, wash=None,
                passes=2, n=64, rot=0.0, smooth=True):
        pts = ellipse_points(cx, cy, rx, ry, n=n, rot=rot, wobble=wobble, seed=seed)
        self.poly(pts, fill, outline=outline, lw=lw, wobble=0, seed=seed, hatch=hatch, wash=wash, passes=passes, smooth=False)
        return pts

    def rrect(self, x0, y0, x1, y1, r, fill, outline=INK, lw=5, wobble=1.0, seed=0, hatch=None, wash=None, passes=2):
        pts = rrect_points(x0, y0, x1, y1, r, n=5)
        self.poly(pts, fill, outline=outline, lw=lw, wobble=wobble, seed=seed, smooth=False, hatch=hatch, wash=wash, passes=passes)

    def text(self, x, y, text, size, color=INK, title=False, anchor='mm', stroke=0, stroke_fill=INK, spacing=4):
        f = self.font(size, title)
        if '\n' in text:
            lines = text.split('\n')
            total_h = len(lines) * (size + spacing) * 1.05
            cy = y - total_h / 2 + (size + spacing) * 0.55
            for line in lines:
                self.text(x, cy, line, size, color, title, anchor, stroke, stroke_fill, spacing)
                cy += (size + spacing) * 1.05
            return
        kw = dict(font=f, fill=rgba(color), anchor=anchor)
        if stroke > 0:
            kw['stroke_width'] = int(stroke * self.s)
            kw['stroke_fill'] = rgba(stroke_fill)
        self.draw.text(self.p(x, y), text, **kw)
        self.draw = ImageDraw.Draw(self.img)

    def paste(self, img, x, y, w=None, h=None):
        """Вставляет RGBA-картинку (в логических координатах)."""
        if w is not None and h is not None:
            img = img.resize((int(w * self.s), int(h * self.s)), Image.LANCZOS)
        self.img.alpha_composite(img, (int(x * self.s), int(y * self.s)))
        self.draw = ImageDraw.Draw(self.img)

    def finish(self, grain=1.0, texture=True):
        out = self.img.resize((self.w, self.h), Image.LANCZOS)
        if texture:
            out = paper_grain(out, grain)
        return out


def paper_grain(img, strength=1.0, seed=7):
    """Зернистость бумаги и лёгкая акварельная неоднородность (только RGB, альфа сохраняется)."""
    arr = np.array(img.convert('RGBA')).astype(np.float32)
    h, w = arr.shape[:2]
    rng = np.random.default_rng(seed)
    # мелкое зерно
    fine = rng.normal(0, 7.5 * strength, (h, w, 1))
    # крупные «пятна» бумаги
    small = rng.normal(0, 5.0 * strength, (max(1, h // 24), max(1, w // 24)))
    blot = np.array(Image.fromarray(((small - small.min()) / (small.max() - small.min() + 1e-6) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(np.float32)
    blot = (blot - 128) / 128.0 * 7.0 * strength
    # тёплый оттенок бумаги
    arr[:, :, 0] += fine[:, :, 0] * 1.0 + blot * 1.0 + 1.5 * strength
    arr[:, :, 1] += fine[:, :, 0] * 0.9 + blot * 0.8
    arr[:, :, 2] += fine[:, :, 0] * 0.7 + blot * 0.5 - 1.5 * strength
    arr[:, :, :3] = np.clip(arr[:, :, :3], 0, 255)
    return Image.fromarray(arr.astype(np.uint8), 'RGBA')


# Пути к шрифтам (заполняются из generate_all.py)
import os
FONT_BODY = os.path.join(os.path.dirname(__file__), '..', '..', 'fonts', 'Neucha-Regular.ttf')
FONT_TITLE = os.path.join(os.path.dirname(__file__), '..', '..', 'fonts', 'RussoOne-Regular.ttf')
