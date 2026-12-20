# -*- coding: utf-8 -*-
"""Кистевой движок для новой растровой графики «Хачапури Цицила».
Главные принципы:
  * контуры — плавные кривые переменной толщины (никаких прямых линий);
  * заливка — растровые мазки кисти, акварельные потёки, зерно бумаги;
  * каждая форма (складка, листик, точка орнамента) уникальна — никаких клонов;
  * всё рисуется в увеличенном разрешении и уменьшается фильтром Ланцоша.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

INK = '#2b1a14'
INK_SOFT = '#4a3428'
PAPER = '#f3e6cf'
WHITE = '#fffaf0'


def col(c, a=255):
    if isinstance(c, str):
        c = c.lstrip('#')
        return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), int(a))
    if len(c) == 3:
        return (int(c[0]), int(c[1]), int(c[2]), int(a))
    if a != 255:
        return (int(c[0]), int(c[1]), int(c[2]), int(a))
    return (int(c[0]), int(c[1]), int(c[2]), int(c[3]))


def shade(c, factor, alpha=255, hue_shift=None):
    """Осветлить/затемнить цвет; при желании слегка сдвинуть оттенок."""
    r, g, b, _ = col(c)
    r, g, b = r * factor, g * factor, b * factor
    if hue_shift is not None:
        hr, hg, hb = hue_shift
        r += hr; g += hg; b += hb
    return (int(max(0, min(255, r))), int(max(0, min(255, g))), int(max(0, min(255, b))), int(alpha))


def mix(c1, c2, t, alpha=255):
    a, b = col(c1), col(c2)
    return (int(a[0] + (b[0] - a[0]) * t), int(a[1] + (b[1] - a[1]) * t), int(a[2] + (b[2] - a[2]) * t), int(alpha))


def _cr(p0, p1, p2, p3, t):
    t2, t3 = t * t, t * t * t
    x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
    y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
    return (x, y)


def catmull(points, steps=20, closed=False):
    """Плавная кривая Кэтмалла-Рома по опорным точкам (возвращает плотный список)."""
    pts = [(float(x), float(y)) for x, y in points]
    if len(pts) < 3:
        return pts
    out = []
    if closed:
        n = len(pts)
        for i in range(n):
            p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
            for s in range(steps):
                out.append(_cr(p0, p1, p2, p3, s / float(steps)))
        return out
    ext = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for s in range(steps):
            out.append(_cr(p0, p1, p2, p3, s / float(steps)))
    out.append(pts[-1])
    return out


def blob(cx, cy, rx, ry, seed=0, n=11, irregularity=0.055, rot=0.0, squash_bottom=1.0, pointy_top=0.0):
    """Живая органическая форма вместо правильного овала: все лепестки разные."""
    rng = np.random.default_rng(seed)
    pts = []
    off = rng.uniform(0, 2 * math.pi)
    for i in range(n):
        a = off + 2 * math.pi * i / n + rng.uniform(-0.22, 0.22) * (2 * math.pi / n)
        rad = 1.0 + rng.uniform(-irregularity, irregularity) + 0.03 * math.sin(3 * a + seed)
        x = math.cos(a) * rx * rad
        y = math.sin(a) * ry * rad
        if squash_bottom != 1.0 and y > 0:
            y *= squash_bottom
        if pointy_top > 0 and math.sin(a) < -0.55:
            x *= (1.0 - pointy_top * (-math.sin(a) - 0.55) / 0.45)
        if rot:
            x, y = x * math.cos(rot) - y * math.sin(rot), x * math.sin(rot) + y * math.cos(rot)
        pts.append((cx + x, cy + y))
    return catmull(pts, steps=14, closed=True)


def ribbon(pts, width, closed=False, taper=True, variation=0.2, seed=0, min_frac=0.22):
    """Полигон кисти переменной толщины вдоль плотной кривой (координаты в пикселях)."""
    n = len(pts)
    if n < 2:
        return [], []
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 2 * math.pi, 4)
    widths = []
    for i in range(n):
        t = (i / float(n)) if closed else (i / float(n - 1))
        if closed:
            base = 1.0
        elif taper:
            # мягкие округлые концы + лёгкая асимметрия нажима
            skew = 0.88 + 0.12 * math.sin(math.pi * t + 0.4)
            base = min_frac + (1.0 - min_frac) * (math.sin(math.pi * max(0.0, min(1.0, t))) ** 0.38) * skew
            base += 0.06 * math.sin(2 * math.pi * 2.2 * t + ph[3]) * math.sin(math.pi * t)
        else:
            base = 1.0
        v = 1.0 + variation * (0.48 * math.sin(2 * math.pi * 3 * t + ph[0]) + 0.30 * math.sin(2 * math.pi * 5 * t + ph[1]) + 0.18 * math.sin(2 * math.pi * 8 * t + ph[2]))
        if not closed:
            # на открытом мазке вариация проявляется сильнее в середине
            v = 1.0 + (v - 1.0) * (0.35 + 0.65 * math.sin(math.pi * t))
        widths.append(max(0.6, width * base * v))
    left, right = [], []
    for i in range(n):
        if closed:
            p_prev, p_next = pts[(i - 1) % n], pts[(i + 1) % n]
        else:
            p_prev, p_next = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        tx, ty = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
        ln = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / ln, tx / ln
        w = widths[i] * 0.5
        left.append((pts[i][0] + nx * w, pts[i][1] + ny * w))
        right.append((pts[i][0] - nx * w, pts[i][1] - ny * w))
    poly = left + right[::-1]
    return poly, widths


def soft_ellipse_mask(size, cx, cy, rx, ry, blur=0):
    w, h = size
    im = Image.new('L', (w, h), 0)
    ImageDraw.Draw(im).ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=255)
    if blur > 0:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    return im


class Style:
    def __init__(self, name, **kw):
        self.name = name
        self.swath_alpha = kw.get('swath_alpha', 70)
        self.swath_count = kw.get('swath_count', 1.0)       # множитель количества мазков
        self.swath_blur = kw.get('swath_blur', 1.2)         # размытие мазков (лог. px)
        self.swath_width = kw.get('swath_width', (14, 46))
        self.swath_len = kw.get('swath_len', (0.35, 0.85))
        self.edge_strength = kw.get('edge_strength', 0.45)  # акварельный «затёк» по краю
        self.edge_blur = kw.get('edge_blur', 6)
        self.edge_dark = kw.get('edge_dark', 0.62)
        self.vol_shade = kw.get('vol_shade', 0.10)          # объёмное светотеневое умножение
        self.highlight_alpha = kw.get('highlight_alpha', 110)
        self.ink = kw.get('ink', INK)
        self.ink_var = kw.get('ink_var', 0.2)
        self.ink_rough = kw.get('ink_rough', 0.0)           # «сухая кисть»/уголь
        self.ink_min = kw.get('ink_min', 0.22)
        self.grain = kw.get('grain', 1.0)
        self.tone = kw.get('tone', 1.0)                     # общий сдвиг насыщенности/тепла
        self.warm = kw.get('warm', 0.0)                     # тёплый/холодный сдвиг
        self.dry = kw.get('dry', 0.0)                       # сухие мазки с «пробелами»
        self.shade_bias = kw.get('shade_bias', (-0.55, -0.83))


STYLES = {
    'A': Style('Акварель и тушь', swath_alpha=98, swath_count=1.25, swath_blur=1.35, swath_width=(16, 52), edge_strength=0.72, edge_blur=8, edge_dark=0.55,
               vol_shade=0.13, highlight_alpha=150, ink='#2c1c17', ink_var=0.25, ink_rough=0.0, grain=1.05, tone=1.0, warm=0.02),
    'B': Style('Гуашь и уголь', swath_alpha=165, swath_count=1.45, swath_blur=0.35, swath_width=(22, 72), edge_strength=0.24, edge_blur=5, edge_dark=0.72,
               vol_shade=0.18, highlight_alpha=205, ink='#3a2f29', ink_var=0.32, ink_rough=0.3, ink_min=0.18, grain=0.9, tone=1.06, warm=0.04, dry=0.35),
    'C': Style('Комикс-гуашь', swath_alpha=140, swath_count=0.9, swath_blur=0.28, swath_width=(28, 86), edge_strength=0.14, edge_blur=4, edge_dark=0.8,
               vol_shade=0.12, highlight_alpha=185, ink='#241611', ink_var=0.19, ink_rough=0.08, ink_min=0.3, grain=0.72, tone=1.1, warm=0.03, dry=0.18),
}


class Painter:
    def __init__(self, w, h, s=2, bg=None, seed=1):
        self.w, self.h, self.s = w, h, s
        self.img = Image.new('RGBA', (int(w * s), int(h * s)), col(bg) if bg else (0, 0, 0, 0))
        self.rng = np.random.default_rng(seed)
        # многослойный «шум бумаги/краски» в пикселях холста
        W, H = self.img.size
        rng = np.random.default_rng(seed + 100)
        coarse = rng.normal(0, 1, (max(2, H // 48), max(2, W // 48))).astype(np.float32)
        coarse = np.array(Image.fromarray(coarse).resize((W, H), Image.BICUBIC))
        mid = rng.normal(0, 1, (max(2, H // 9), max(2, W // 9))).astype(np.float32)
        mid = np.array(Image.fromarray(mid).resize((W, H), Image.BICUBIC))
        fine = rng.normal(0, 1, (H, W)).astype(np.float32)
        self.grain_maps = (coarse * 0.55 + mid * 0.45, fine)

    def px(self, pts):
        s = self.s
        return [(x * s, y * s) for x, y in pts]

    def composite(self, img, x, y):
        self.img.alpha_composite(img, (int(x), int(y)))

    # ------------------------------------------------------------ штрихи и контуры
    def stroke(self, pts, width=6.0, color=INK, closed=False, smooth=True, steps=18, taper=True,
               variation=0.2, seed=0, alpha=255, min_frac=0.22, rough=None):
        """Кистевой штрих переменной толщины. Нет прямых линий: всё через сплайн."""
        dense = catmull(pts, steps, closed) if (smooth and len(pts) >= 3) else list(pts)
        if len(dense) < 2:
            return
        p = self.px(dense)
        # Замкнутый контур: кольцо переменной толщины + аккуратная «заплатка»-мазок в точке старта,
        # чтобы не было шва (и без самопересечения полигона).
        poly, widths = ribbon(p, width * self.s, closed=closed, taper=(taper and not closed), variation=variation, seed=seed, min_frac=min_frac)
        if not poly:
            return
        if rough is None:
            rough = 0.0
        if rough <= 0.001:
            d = ImageDraw.Draw(self.img)
            d.polygon(poly, fill=col(color, alpha))
            if closed:
                r = widths[0] * 0.56
                d.ellipse((p[0][0] - r, p[0][1] - r, p[0][0] + r, p[0][1] + r), fill=col(color, alpha))
            else:
                r = width * self.s * 0.24
                for pt in (p[0], p[-1]):
                    d.ellipse((pt[0] - r, pt[1] - r, pt[0] + r, pt[1] + r), fill=col(color, alpha))
            return
        # «сухая кисть» / уголь: штрих рисуем на слое и слегка «разъедаем» шумом
        xs = [q[0] for q in poly]; ys = [q[1] for q in poly]
        pad = int(width * self.s + 4)
        x0, y0 = max(0, int(min(xs)) - pad), max(0, int(min(ys)) - pad)
        x1, y1 = min(self.img.size[0], int(max(xs)) + pad), min(self.img.size[1], int(max(ys)) + pad)
        if x1 <= x0 or y1 <= y0:
            return
        bw, bh = x1 - x0, y1 - y0
        lay = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lay)
        lp = [(x - x0, y - y0) for x, y in poly]
        dl.polygon(lp, fill=col(color, 255))
        if closed:
            r = widths[0] * 0.56
            dl.ellipse((p[0][0] - x0 - r, p[0][1] - y0 - r, p[0][0] - x0 + r, p[0][1] - y0 + r), fill=col(color, 255))
        else:
            r = width * self.s * 0.24
            for pt in (p[0], p[-1]):
                dl.ellipse((pt[0] - x0 - r, pt[1] - y0 - r, pt[0] - x0 + r, pt[1] - y0 + r), fill=col(color, 255))
        arr = np.array(lay).astype(np.float32)
        rng = np.random.default_rng(seed + 77)
        # угольная зернистость: часть пикселей по краям становится прозрачной
        noise = rng.random((bh, bw)).astype(np.float32)
        soft = np.array(lay.getchannel('A').filter(ImageFilter.GaussianBlur(max(1.0, self.s * 0.6)))).astype(np.float32) / 255.0
        keep = np.clip((noise * 1.15 + (1.0 - soft) * 0.25), 0.0, 1.0)
        keep = 1.0 - rough * (1.0 - keep) * (1.0 - soft * 0.65)
        arr[:, :, 3] = np.clip(arr[:, :, 3] * keep * (alpha / 255.0), 0, 255)
        self.img.alpha_composite(Image.fromarray(arr.astype(np.uint8), 'RGBA'), (x0, y0))

    def outline(self, dense_pts, width, style: Style, seed=0, color=None):
        self.stroke(dense_pts, width=width, color=color or style.ink, closed=True, smooth=False, taper=False,
                    variation=style.ink_var, seed=seed, rough=style.ink_rough)

    # ------------------------------------------------------------ мазки
    def _swath_polygon(self, cx, cy, length, width, angle, curve_amt, rng):
        """Изогнутый мазок кисти: центральная кривая + переменная толщина + ворсинки."""
        n = 5
        dx, dy = math.cos(angle), math.sin(angle)
        nx, ny = -dy, dx
        pts = []
        for i in range(n):
            t = i / float(n - 1) - 0.5
            bend = curve_amt * math.sin(math.pi * (t + 0.5)) * length * 0.5
            pts.append((cx + dx * t * length + nx * bend, cy + dy * t * length + ny * bend))
        dense = catmull(pts, 6, closed=False)
        poly, widths = ribbon(dense, width, closed=False, taper=True, variation=0.28, seed=int(rng.integers(1, 1_000_000)), min_frac=0.12)
        # ворсинки: несколько тонких штрихов вдоль мазка
        bristles = []
        for k in range(int(rng.integers(2, 5))):
            off = rng.uniform(-0.32, 0.32) * width
            seg_t0, seg_t1 = sorted(rng.uniform(0.05, 0.95, 2))
            sub = []
            for j in range(9):
                tt = seg_t0 + (seg_t1 - seg_t0) * j / 8.0
                idx = int(tt * (len(dense) - 1))
                px_, py_ = dense[idx]
                tx, ty = dense[min(idx + 1, len(dense) - 1)][0] - dense[max(idx - 1, 0)][0], dense[min(idx + 1, len(dense) - 1)][1] - dense[max(idx - 1, 0)][1]
                ln = math.hypot(tx, ty) or 1.0
                sub.append((px_ - ty / ln * off, py_ + tx / ln * off))
            bristles.append(sub)
        return poly, bristles

    def _paint_swaths(self, crop_img, bbox, base_color, style: Style, rng, count_mult=1.0, region=None):
        """Рисует группы мазков поверх заливки (в координатах пикселей холста, обрезанных по bbox)."""
        x0, y0, x1, y1 = bbox
        bw, bh = x1 - x0, y1 - y0
        if bw < 4 or bh < 4:
            return crop_img
        s = self.s
        area_logical = (bw / s) * (bh / s)
        base_n = max(4, min(34, int(area_logical / 2600.0 * style.swath_count * count_mult)))
        if style.name.startswith('Гуашь'):
            groups = [
                ('dark', 0.95, 0.66, 0.9, 0.95, None, style.swath_blur),
                ('light', 0.95, 1.1, 1.36, 0.9, None, style.swath_blur),
                ('high', 0.38, 1.42, 1.72, 0.95, (-0.15, -0.95), style.swath_blur * 0.5),
            ]
        elif style.name.startswith('Комикс'):
            groups = [
                ('dark', 0.62, 0.68, 0.88, 0.95, (0.35, 0.9), style.swath_blur),
                ('light', 0.62, 1.1, 1.33, 0.9, (-0.15, -0.95), style.swath_blur),
                ('high', 0.3, 1.4, 1.68, 0.95, (-0.2, -0.9), style.swath_blur * 0.4),
            ]
        else:
            groups = [
                ('dark', 0.95, 0.70, 0.9, 0.92, None, style.swath_blur),
                ('light', 0.95, 1.08, 1.28, 0.88, None, style.swath_blur),
                ('high', 0.42, 1.32, 1.52, 0.9, (-0.2, -0.95), style.swath_blur * 0.45),
            ]
        for gname, mult, f0, f1, amul, dir_bias, blur in groups:
            n = max(2, int(base_n * mult))
            lay = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            for k in range(n):
                if region is not None:
                    rx0, ry0, rx1, ry1 = region
                    cx = rng.uniform(rx0, rx1) * s - x0
                    cy = rng.uniform(ry0, ry1) * s - y0
                else:
                    cx = rng.uniform(0.08, 0.92) * bw
                    cy = rng.uniform(0.08, 0.92) * bh
                if dir_bias is not None:
                    ang = math.atan2(dir_bias[1], dir_bias[0]) + rng.uniform(-0.55, 0.55)
                else:
                    ang = rng.uniform(-1.25, -0.45) if rng.random() < 0.7 else rng.uniform(0.35, 2.1)
                maxdim = max(bw, bh) / s
                length = rng.uniform(style.swath_len[0], style.swath_len[1]) * maxdim * s
                length = min(length, max(bw, bh) * 1.15)
                width = rng.uniform(style.swath_width[0], style.swath_width[1]) * s * rng.uniform(0.65, 1.15)
                width = min(width, max(bw, bh) * 0.55)
                poly, bristles = self._swath_polygon(cx, cy, length, width, ang, rng.uniform(-0.35, 0.35), rng)
                fac = rng.uniform(f0, f1)
                hue = (rng.uniform(-6, 6), rng.uniform(-3, 5), rng.uniform(-5, 7))
                c = shade(base_color, fac, 255, hue)
                a = int(min(238, max(12, style.swath_alpha * rng.uniform(0.6, 1.25) * amul)))
                # для «сухих» гуашевых мазков — рваный край: рисуем несколькими сегментами
                d.polygon(poly, fill=(c[0], c[1], c[2], a))
                for br in bristles:
                    bc = shade(base_color, fac * rng.uniform(0.9, 1.12), 255, hue)
                    ba = int(min(200, a * rng.uniform(0.7, 1.3)))
                    bp = self.px([(x + x0, y + y0) for x, y in br])
                    bp = [(x - x0, y - y0) for x, y in bp]
                    d.line(bp, fill=(bc[0], bc[1], bc[2], ba), width=max(1, int(rng.uniform(1.0, 2.6) * s * 0.6)), joint='curve')
            bl = style.swath_blur * s
            if bl > 0.5:
                lay = lay.filter(ImageFilter.GaussianBlur(bl))
            crop_img = Image.alpha_composite(crop_img, lay)
        return crop_img

    # ------------------------------------------------------------ основная функция заливки фигуры
    def paint(self, ctrl, base_color, style: Style, outline_w=7.0, seed=0, smooth=True, swath_mult=1.0,
              edge_mult=1.0, vol_mult=1.0, highlight=True, shade_bias=None, region=None, rough_seed=None):
        """Заливает замкнутую форму мазками кисти и обводит плавным контуром.
        ctrl — опорные точки (если smooth=True) или уже плотная кривая."""
        dense = catmull(ctrl, 18, closed=True) if smooth else list(ctrl)
        if len(dense) < 3:
            return
        s = self.s
        ppx = self.px(dense)
        xs = [q[0] for q in ppx]; ys = [q[1] for q in ppx]
        x0 = max(0, int(math.floor(min(xs))) - 2); y0 = max(0, int(math.floor(min(ys))) - 2)
        x1 = min(self.img.size[0], int(math.ceil(max(xs))) + 3); y1 = min(self.img.size[1], int(math.ceil(max(ys))) + 3)
        bw, bh = x1 - x0, y1 - y0
        if bw <= 0 or bh <= 0:
            return
        ctrl_shift = [(x - x0 / s, y - y0 / s) for x, y in dense]
        ctrl_px = [(x * s, y * s) for x, y in ctrl_shift]
        mask = Image.new('L', (bw, bh), 0)
        ImageDraw.Draw(mask).polygon(ctrl_px, fill=255)
        # базовая заливка с лёгким тональным градиентом
        base = col(base_color)
        fill = Image.new('RGBA', (bw, bh), base)
        # мазки
        rng = np.random.default_rng(seed * 7919 + 13)
        fill = self._paint_swaths(fill, (x0, y0, x1, y1), base_color, style, rng, count_mult=swath_mult, region=region)
        # объёмное светотеневое умножение
        sb = shade_bias or style.shade_bias
        arr = np.array(fill).astype(np.float32)
        yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32)
        nx_ = (xx / max(1, bw - 1)) * 2 - 1
        ny_ = (yy / max(1, bh - 1)) * 2 - 1
        light = -(nx_ * sb[0] + ny_ * sb[1])  # >0 в освещённой части
        k = style.vol_shade * vol_mult
        mult = 1.0 + k * light
        arr[:, :, 0] = np.clip(arr[:, :, 0] * (mult + style.warm * light * 0.5), 0, 255)
        arr[:, :, 1] = np.clip(arr[:, :, 1] * (mult + style.warm * light * 0.2), 0, 255)
        arr[:, :, 2] = np.clip(arr[:, :, 2] * mult, 0, 255)
        # зерно краски
        g1, gf = self.grain_maps
        g_crop = g1[y0:y1, x0:x1]
        gf_crop = gf[y0:y1, x0:x1]
        if g_crop.shape != (bh, bw):
            g_crop = np.zeros((bh, bw), np.float32); gf_crop = np.zeros((bh, bw), np.float32)
        gr = (g_crop * 5.5 + gf_crop * 2.4) * style.grain
        arr[:, :, :3] = np.clip(arr[:, :, :3] + gr[:, :, None], 0, 255)
        fill = Image.fromarray(arr.astype(np.uint8), 'RGBA')
        # акварельный затёк по краю
        if style.edge_strength > 0.01:
            bl = style.edge_blur * s
            blurred = mask.filter(ImageFilter.GaussianBlur(bl))
            edge = ImageChops.subtract(mask, blurred)
            edge = edge.point(lambda v: int(min(255, v * 2.2 * style.edge_strength * edge_mult)))
            dark_col = shade(base_color, style.edge_dark, 255)
            edge_layer = Image.new('RGBA', (bw, bh), dark_col)
            edge_layer.putalpha(edge)
            fill = Image.alpha_composite(fill, edge_layer)
        # клип по маске
        fill.putalpha(ImageChops.multiply(fill.getchannel('A'), mask))
        self.img.alpha_composite(fill, (x0, y0))
        # плавный контур
        if outline_w and outline_w > 0:
            self.outline(dense, outline_w, style, seed=(seed if rough_seed is None else rough_seed))

    def paint_soft(self, pts, color, blur=8.0, alpha=80, smooth=True, seed=0):
        """Мягкое полупрозрачное пятно (тень, румянец, акварельный подмалёвок)."""
        dense = catmull(pts, 16, closed=True) if smooth else list(pts)
        s = self.s
        ppx = self.px(dense)
        xs = [q[0] for q in ppx]; ys = [q[1] for q in ppx]
        pad = int(blur * s * 3) + 4
        x0 = max(0, int(min(xs)) - pad); y0 = max(0, int(min(ys)) - pad)
        x1 = min(self.img.size[0], int(max(xs)) + pad); y1 = min(self.img.size[1], int(max(ys)) + pad)
        bw, bh = x1 - x0, y1 - y0
        if bw <= 0 or bh <= 0:
            return
        lay = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
        ImageDraw.Draw(lay).polygon([(x - x0, y - y0) for x, y in ppx], fill=col(color, alpha))
        if blur > 0:
            lay = lay.filter(ImageFilter.GaussianBlur(blur * s))
        self.img.alpha_composite(lay, (x0, y0))

    def ellipse_fill(self, cx, cy, rx, ry, color, style: Style, outline_w=6.0, seed=0, irregularity=0.04, swath_mult=1.0, vol_mult=1.0, n=9):
        """Органическое пятно-«эллипс» с кистевой заливкой (не идеальный круг)."""
        pts = blob(cx, cy, rx, ry, seed=seed, n=n, irregularity=irregularity)
        self.paint(pts, color, style, outline_w=outline_w, seed=seed, smooth=False, swath_mult=swath_mult, vol_mult=vol_mult)

    def paint_canvas(self, base_color, style: Style, seed=0, swath_mult=2.2, vol=0.06):
        """Живописный фон на весь холст: базовый цвет + мазки кисти + мягкие акварельные разводы."""
        W, H = self.img.size
        base = col(base_color)
        fill = Image.new('RGBA', (W, H), base)
        rng = np.random.default_rng(seed * 3571 + 7)
        fill = self._paint_swaths(fill, (0, 0, W, H), base_color, style, rng, count_mult=swath_mult * 2.6)
        arr = np.array(fill).astype(np.float32)
        # лёгкая неоднородность тона
        g1, gf = self.grain_maps
        arr[:, :, :3] = np.clip(arr[:, :, :3] + (g1 * 7.0 + gf * 2.5)[:, :, None] * style.grain, 0, 255)
        fill = Image.fromarray(arr.astype(np.uint8), 'RGBA')
        self.img.alpha_composite(fill, (0, 0))

    def wash(self, cx, cy, rx, ry, color, alpha=55, blur=28.0, seed=0, irregularity=0.2):
        """Крупное акварельное пятно-подмалёвок (для фона)."""
        pts = blob(cx, cy, rx, ry, seed=seed, n=9, irregularity=irregularity)
        self.paint_soft(pts, color, blur=blur, alpha=alpha, smooth=False, seed=seed)

    def finish(self, paper=True, paper_strength=1.0, seed=5, texture=True):
        out = self.img.resize((self.w, self.h), Image.LANCZOS)
        if paper:
            arr = np.array(out).astype(np.float32)
            h, w = arr.shape[:2]
            rng = np.random.default_rng(seed)
            fine = rng.normal(0, 1, (h, w)).astype(np.float32)
            small = rng.normal(0, 1, (max(2, h // 24), max(2, w // 24))).astype(np.float32)
            blot = np.array(Image.fromarray(small).resize((w, h), Image.BICUBIC))
            fiber = rng.normal(0, 1, (max(2, h // 4), max(2, w // 4))).astype(np.float32)
            fiber = np.array(Image.fromarray(fiber).resize((w, h), Image.BICUBIC))
            s = paper_strength
            noise = fine * 3.0 * s + blot * 2.2 * s + fiber * 1.0 * s
            arr[:, :, 0] += noise + 0.8 * s
            arr[:, :, 1] += noise * 0.92
            arr[:, :, 2] += noise * 0.78 - 1.0 * s
            arr[:, :, :3] = np.clip(arr[:, :, :3], 0, 255)
            out = Image.fromarray(arr.astype(np.uint8), 'RGBA')
        return out

    # ------------------------------------------------------------ быстрые помощники
    def line(self, pts, style: Style, width=5.0, color=None, taper=True, variation=None, seed=0, closed=False, smooth=True, alpha=255):
        self.stroke(pts, width=width, color=color or style.ink, closed=closed, smooth=smooth, taper=taper,
                    variation=(style.ink_var if variation is None else variation), seed=seed, alpha=alpha, rough=style.ink_rough * 0.8)

    def highlight(self, pts, color='#fff8e8', alpha=110, width=10.0, blur=1.5, seed=0, taper=True):
        """Мягкий световой блик-мазок."""
        s = self.s
        dense = catmull(pts, 14, closed=False) if len(pts) >= 3 else list(pts)
        ppx = self.px(dense)
        poly, _ = ribbon(ppx, width * s, closed=False, taper=taper, variation=0.25, seed=seed, min_frac=0.1)
        if not poly:
            return
        xs = [q[0] for q in poly]; ys = [q[1] for q in poly]
        pad = int(blur * s * 3) + 4
        x0 = max(0, int(min(xs)) - pad); y0 = max(0, int(min(ys)) - pad)
        x1 = min(self.img.size[0], int(max(xs)) + pad); y1 = min(self.img.size[1], int(max(ys)) + pad)
        bw, bh = x1 - x0, y1 - y0
        if bw <= 0 or bh <= 0:
            return
        lay = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
        ImageDraw.Draw(lay).polygon([(x - x0, y - y0) for x, y in poly], fill=col(color, alpha))
        if blur > 0:
            lay = lay.filter(ImageFilter.GaussianBlur(blur * s))
        self.img.alpha_composite(lay, (x0, y0))

    def dot(self, cx, cy, r, color, seed=0, style: Style = None, outline=True, outline_w=3.5):
        """Уникальная клякса-точка (не идеальный круг)."""
        rng = np.random.default_rng(seed)
        pts = []
        n = 7
        off = rng.uniform(0, 6.28)
        for i in range(n):
            a = off + 2 * math.pi * i / n
            rr = r * (0.82 + rng.uniform(-0.18, 0.22))
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr * rng.uniform(0.82, 1.08)))
        dense = catmull(pts, 8, closed=True)
        ppx = self.px(dense)
        ImageDraw.Draw(self.img).polygon(ppx, fill=col(color))
        if outline and style is not None:
            self.outline(dense, outline_w, style, seed=seed + 3)
