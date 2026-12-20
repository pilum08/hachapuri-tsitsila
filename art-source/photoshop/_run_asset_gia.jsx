// =====================================================================
//  ps_lib.jsx — библиотека рисования ТОЛЬКО средствами Adobe Photoshop
//  (выделения, заливки, слои-обтравочные маски, фильтры Photoshop).
//  Никаких сторонних растровых генераторов: пиксели создаёт Photoshop.
// =====================================================================
var PS = (typeof PS !== 'undefined') ? PS : {};
PS.SCALE = 2;
PS.doc = null;
PS.logName = null;

PS.log = function (msg) {
    if (!PS.logName) return;
    var f = new File(PS.logName);
    f.encoding = 'UTF-8';
    f.open('a');
    f.writeln(msg);
    f.close();
};

PS.init = function () {
    app.displayDialogs = DialogModes.NO;
    app.preferences.rulerUnits = Units.PIXELS;
    app.preferences.typeUnits = TypeUnits.PIXELS;
    try { app.preferences.numberOfHistoryStates = 2; } catch (e) {}
    try { app.purge(PurgeTarget.HISTORYCACHES); } catch (e2) {}
    while (app.documents.length > 0) {
        app.activeDocument.close(SaveOptions.DONOTSAVECHANGES);
    }
};

PS.newPage = function (w, h, name) {
    PS.PAGE_W = w; PS.PAGE_H = h;
    PS.doc = app.documents.add(w * PS.SCALE, h * PS.SCALE, 72, name, NewDocumentMode.RGB, DocumentFill.TRANSPARENT, 1, BitsPerChannelType.EIGHT);
    return PS.doc;
};

PS.rgb = function (hex) {
    var c = new SolidColor();
    c.rgb.hexValue = hex.replace('#', '');
    return c;
};

// ---- детерминированный генератор (LCG): каждая форма уникальна ----
PS.rng = function (seed) {
    var st = (seed * 2654435761 + 1013904223) % 4294967296;
    if (st < 0) st += 4294967296;
    return function () {
        st = (st * 1664525 + 1013904223) % 4294967296;
        return st / 4294967296;
    };
};

// ---- геометрия: плавные кривые Кэтмалла-Рома ----
PS.cr = function (p0, p1, p2, p3, t) {
    var t2 = t * t, t3 = t2 * t;
    return [
        0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3),
        0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
    ];
};

PS.smooth = function (pts, closed, steps) {
    steps = steps || 12;
    var out = [], i, j, n = pts.length;
    if (n < 3) return pts.slice(0);
    if (closed) {
        for (i = 0; i < n; i++) {
            var a = pts[(i - 1 + n) % n], b = pts[i], c = pts[(i + 1) % n], d = pts[(i + 2) % n];
            for (j = 0; j < steps; j++) out.push(PS.cr(a, b, c, d, j / steps));
        }
    } else {
        var ext = [pts[0]];
        for (i = 0; i < n; i++) ext.push(pts[i]);
        ext.push(pts[n - 1]);
        for (i = 1; i < ext.length - 2; i++) {
            for (j = 0; j < steps; j++) out.push(PS.cr(ext[i - 1], ext[i], ext[i + 1], ext[i + 2], j / steps));
        }
        out.push(pts[n - 1]);
    }
    return out;
};

// живая замкнутая форма вместо правильного овала
PS.blob = function (cx, cy, rx, ry, seed, n, irr, rot) {
    n = n || 10; irr = irr || 0.04; rot = rot || 0;
    var rnd = PS.rng(seed), pts = [], off = rnd() * 6.283;
    for (var i = 0; i < n; i++) {
        var a = off + 6.283 * i / n + (rnd() - 0.5) * 0.3 * (6.283 / n);
        var k = 1 + (rnd() - 0.5) * 2 * irr;
        var x = Math.cos(a) * rx * k, y = Math.sin(a) * ry * k;
        if (rot) { var xx = x * Math.cos(rot) - y * Math.sin(rot); y = x * Math.sin(rot) + y * Math.cos(rot); x = xx; }
        pts.push([cx + x, cy + y]);
    }
    return PS.smooth(pts, true, 8);
};

PS.shift = function (pts, dx, dy) { var o = []; for (var i = 0; i < pts.length; i++) o.push([pts[i][0] + dx, pts[i][1] + dy]); return o; };
PS.scalePts = function (pts, k, cx, cy) { var o = []; for (var i = 0; i < pts.length; i++) o.push([cx + (pts[i][0] - cx) * k, cy + (pts[i][1] - cy) * k]); return o; };
PS.bounds = function (pts) {
    var x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (var i = 0; i < pts.length; i++) { if (pts[i][0] < x0) x0 = pts[i][0]; if (pts[i][0] > x1) x1 = pts[i][0]; if (pts[i][1] < y0) y0 = pts[i][1]; if (pts[i][1] > y1) y1 = pts[i][1]; }
    return [x0, y0, x1, y1];
};

// ---- работа с документом и слоями ----
PS.group = function (name) {
    var g = PS.doc.layerSets.add();
    g.name = name;
    return g;
};

PS.sub = function (parent, name) {
    var g = parent.layerSets.add();
    g.name = name;
    return g;
};

PS.P = function (pts) { // логические -> пиксельные координаты документа
    var o = [];
    for (var i = 0; i < pts.length; i++) o.push([pts[i][0] * PS.SCALE, pts[i][1] * PS.SCALE]);
    return o;
};

PS.layer = function (g, name) {
    var l = g.artLayers.add();
    l.name = name;
    PS.doc.activeLayer = l;
    return l;
};

// Заливка выделения (feather — в логических px; 0.25 — почти чёткий край)
PS.fill = function (layer, pts, hex, opacity, feather) {
    PS.doc.activeLayer = layer;
    if (opacity === undefined) opacity = 100;
    if (feather === undefined) feather = 0.25;
    PS.doc.selection.select(PS.P(pts), SelectionType.REPLACE, feather * PS.SCALE, true);
    PS.doc.selection.fill(PS.rgb(hex), ColorBlendMode.NORMAL, opacity, false);
    PS.doc.selection.deselect();
};

// Базовая фигура: слой с заливкой внутри группы; возвращает слой
PS.base = function (g, name, pts, hex, feather) {
    var l = PS.layer(g, name);
    PS.fill(l, pts, hex, 100, feather === undefined ? 0.25 : feather);
    return l;
};

// Мягкая тень/блик, обрезанный по базовой фигуре (clipping mask Photoshop)
PS.soft = function (g, name, pts, hex, opacity, feather, blend) {
    var l = PS.layer(g, name);
    l.grouped = true;
    if (blend) l.blendMode = blend;
    PS.fill(l, pts, hex, opacity, feather);
    return l;
};

PS.softCircle = function (g, name, cx, cy, rx, ry, hex, opacity, feather, blend) {
    return PS.soft(g, name, PS.blob(cx, cy, rx, ry, 7, 8, 0.02), hex, opacity, feather, blend);
};

PS.softBlob = function (g, name, cx, cy, rx, ry, hex, opacity, feather, seed, blend) {
    return PS.soft(g, name, PS.blob(cx, cy, rx, ry, seed || 7, 8, 0.03), hex, opacity, feather, blend);
};

PS.softCurve = function (g, name, ctrl, hex, opacity, feather, blend) {
    return PS.soft(g, name, PS.smooth(ctrl, true, 8), hex, opacity, feather, blend);
};

// Отдельный слой для тонких линий/деталей (не обрезается)
PS.inkLayer = function (g, name) {
    var l = PS.layer(g, name);
    return l;
};

// ---- тонкие линии ----
// Полигон кисти переменной (очень небольшой) толщины вдоль плотной кривой
PS.ribbon = function (pts, width, closed, taper, variation, seed, minFrac) {
    var n = pts.length, i;
    if (n < 2) return [];
    var rnd = PS.rng(seed || 1), p1 = rnd() * 6.283, p2 = rnd() * 6.283, p3 = rnd() * 6.283;
    var L = [], R = [];
    for (i = 0; i < n; i++) {
        var t = closed ? i / n : i / (n - 1);
        var base = 1.0;
        if (!closed && taper) {
            base = (minFrac || 0.25) + (1 - (minFrac || 0.25)) * Math.pow(Math.sin(Math.PI * Math.max(0, Math.min(1, t))), 0.35);
        }
        var v = 1 + (variation || 0) * (0.5 * Math.sin(6.283 * 3 * t + p1) + 0.3 * Math.sin(6.283 * 5 * t + p2) + 0.2 * Math.sin(6.283 * 8 * t + p3));
        var w = width * base * v * 0.5;
        var prev = closed ? pts[(i - 1 + n) % n] : pts[Math.max(0, i - 1)];
        var next = closed ? pts[(i + 1) % n] : pts[Math.min(n - 1, i + 1)];
        var tx = next[0] - prev[0], ty = next[1] - prev[1];
        var ln = Math.sqrt(tx * tx + ty * ty) || 1;
        var nx = -ty / ln, ny = tx / ln;
        L.push([pts[i][0] + nx * w, pts[i][1] + ny * w]);
        R.push([pts[i][0] - nx * w, pts[i][1] - ny * w]);
    }
    if (closed) return L.concat(R.reverse());
    return L.concat(R.reverse());
};

// Штрих по опорным точкам (логические координаты)
PS.stroke = function (layer, ctrl, width, hex, opts) {
    opts = opts || {};
    var closed = !!opts.closed;
    var dense = (opts.smooth === false || ctrl.length < 3) ? ctrl : PS.smooth(ctrl, closed, opts.steps || 10);
    var rib = PS.ribbon(dense, width, closed, opts.taper !== false, opts.variation === undefined ? 0.12 : opts.variation, opts.seed || 1, opts.minFrac || 0.22);
    PS.fill(layer, rib, hex, opts.opacity === undefined ? 100 : opts.opacity, opts.feather === undefined ? 0.18 : opts.feather);
};

// Замкнутый контур тонкой линией переменной толщины
PS.outline = function (layer, dense, width, hex, opts) {
    opts = opts || {};
    var rib = PS.ribbon(dense, width, true, false, opts.variation === undefined ? 0.1 : opts.variation, opts.seed || 1);
    PS.fill(layer, rib, hex, opts.opacity === undefined ? 95 : opts.opacity, opts.feather === undefined ? 0.18 : opts.feather);
};

// Точка/пятнышко (не идеальный круг)
PS.dot = function (layer, cx, cy, r, hex, seed, opacity, feather) {
    var pts = PS.blob(cx, cy, r, r, (seed || 1) * 13 + 5, 7, 0.14);
    PS.fill(layer, pts, hex, opacity === undefined ? 100 : opacity, feather === undefined ? 0.25 : feather);
};

// Тонкая длинная деталь-«капля» (листик, блик, складка)
PS.leaf = function (bx, by, tx, ty, bulge, seed) {
    var rnd = PS.rng(seed || 3);
    var dx = tx - bx, dy = ty - by, mx = (bx + tx) / 2, my = (by + ty) / 2;
    var nx = -dy * bulge, ny = dx * bulge;
    var pts = [[bx, by], [mx + nx * 0.85, my + ny * 0.85], [tx, ty], [mx - nx * 0.7, my - ny * 0.7]];
    return PS.smooth(pts, true, 8);
};

// -*- текст -*-
PS.text = function (g, name, text, x, y, font, size, hex, opacity, justify, tracking) {
    var l = g.artLayers.add();
    l.kind = LayerKind.TEXT;
    l.name = name;
    var t = l.textItem;
    t.contents = text;
    t.font = font;
    t.size = UnitValue(size * PS.SCALE, 'pt');
    t.position = [UnitValue(x * PS.SCALE, 'px'), UnitValue(y * PS.SCALE, 'px')];
    t.color = PS.rgb(hex);
    if (justify) t.justification = justify;
    if (tracking !== undefined) t.tracking = tracking;
    if (opacity !== undefined) l.opacity = opacity;
    return l;
};

// -*- фон и текстура -*-
PS.gradientBackdrop = function (g, hex, washes) {
    // washes: [{cx,cy,rx,ry,hex,opacity,feather}]
    var w = PS.PAGE_W, h = PS.PAGE_H;
    var base = PS.base(g, 'Бумага / основа', [[0, 0], [w, 0], [w, h], [0, h]], hex, 0);
    for (var i = 0; i < washes.length; i++) {
        var q = washes[i];
        PS.soft(g, 'Тон ' + (i + 1), PS.blob(q.cx, q.cy, q.rx, q.ry, 31 + i * 7, 9, 0.05), q.hex, q.opacity, q.feather);
    }
    return base;
};

// Лёгкая бумажная текстура — только родные фильтры Photoshop
PS.paperTexture = function (grainOpacity, cloudsOpacity) {
    var g = PS.group('Бумага — текстура (Photoshop)');
    var l = PS.layer(g, 'Зерно бумаги');
    PS.doc.selection.selectAll();
    PS.doc.selection.fill(PS.rgb('808080'));
    PS.doc.selection.deselect();
    l.applyAddNoise(2.2, NoiseDistribution.GAUSSIAN, true);
    l.applyGaussianBlur(0.35 * PS.SCALE);
    l.blendMode = BlendMode.SOFTLIGHT;
    l.opacity = grainOpacity === undefined ? 32 : grainOpacity;
    var l2 = PS.layer(g, 'Неоднородность бумаги (Clouds)');
    PS.doc.selection.selectAll();
    PS.doc.selection.fill(PS.rgb('808080'));
    PS.doc.selection.deselect();
    l2.applyClouds();
    l2.applyGaussianBlur(1.2 * PS.SCALE);
    l2.blendMode = BlendMode.SOFTLIGHT;
    l2.opacity = cloudsOpacity === undefined ? 22 : cloudsOpacity;
};

// Лёгкая светотень по краям листа
PS.vignette = function (g, hex, opacity) {
    var l = PS.layer(g, 'Виньетка');
    var w = PS.PAGE_W, h = PS.PAGE_H;
    // рамка-выделение с большим растушёвкой
    PS.doc.activeLayer = l;
    PS.doc.selection.select(PS.P([[0, 0], [w, 0], [w, h], [0, h]]), SelectionType.REPLACE, 0, false);
    PS.doc.selection.select(PS.P([[90, 90], [w - 90, 90], [w - 90, h - 90], [90, h - 90]]), SelectionType.DIMINISH, 160 * PS.SCALE, true);
    PS.doc.selection.fill(PS.rgb(hex), ColorBlendMode.NORMAL, opacity, false);
    PS.doc.selection.deselect();
};

PS.saveOutputs = function (psdPath, pngPath, outW, outH) {
    var d = PS.doc;
    PS.doc.selection.deselect();
    var so = new PhotoshopSaveOptions();
    so.layers = true; so.embedColorProfile = true; so.maximizeCompatibility = true;
    d.saveAs(new File(psdPath), so, true, Extension.LOWERCASE);
    var flat = d.duplicate('_export', true);
    flat.flatten();
    if (outW && outH) flat.resizeImage(UnitValue(outW, 'px'), UnitValue(outH, 'px'), 72, ResampleMethod.BICUBICSHARPER);
    var po = new PNGSaveOptions();
    po.compression = 6; po.interlaced = false;
    flat.saveAs(new File(pngPath), po, true, Extension.LOWERCASE);
    flat.close(SaveOptions.DONOTSAVECHANGES);
    app.activeDocument = d;
};

// Универсальная форма: группа = заливка + мягкие тона (clipping) + тонкий контур.
// opt: {shades:[{cx,cy,rx,ry,hex,op,feather,seed,blend} | {pts,hex,op,feather,blend,noSmooth}], outlineW, outlineHex, outlineOp, seed, steps}
PS.form = function (parent, name, ctrl, fill, st, opt) {
    opt = opt || {};
    var g = PS.sub(parent, name);
    var dense = (opt.noSmooth ? ctrl : PS.smooth(ctrl, true, opt.steps || 8));
    var base = PS.base(g, 'Заливка', dense, fill);
    var ss = opt.shades || [];
    for (var i = 0; i < ss.length; i++) {
        var s = ss[i];
        if (s.cx !== undefined) PS.softBlob(g, s.name || 'Тон', s.cx, s.cy, s.rx, s.ry, s.hex, s.op, s.feather, s.seed || (i + 3), s.blend);
        else PS.soft(g, s.name || 'Тон', s.noSmooth ? s.pts : PS.smooth(s.pts, true, 8), s.hex, s.op, s.feather, s.blend);
    }
    var ink = null;
    if (opt.outlineW) {
        ink = PS.inkLayer(g, 'Линия');
        PS.outline(ink, dense, opt.outlineW, opt.outlineHex || st.ink, {opacity: opt.outlineOp === undefined ? st.inkOp : opt.outlineOp, seed: opt.seed || 1});
    }
    return { g: g, base: base, ink: ink, dense: dense };
};

// Сохранить многослойный PSD-исходник и прозрачный PNG в натуральном размере (для ассетов)
PS.saveAsset = function (psdPath, pngPath) {
    var d = PS.doc;
    d.selection.deselect();
    var so = new PhotoshopSaveOptions();
    so.layers = true; so.embedColorProfile = true; so.maximizeCompatibility = true;
    d.saveAs(new File(psdPath), so, true, Extension.LOWERCASE);
    if (pngPath) {
        var po = new PNGSaveOptions();
        po.compression = 6; po.interlaced = false;
        d.saveAs(new File(pngPath), po, true, Extension.LOWERCASE);
    }
};

// Вставить прозрачный PNG в текущий документ и точно поставить по левому верхнему углу (лог. координаты)
PS.placePNG = function (path, left, top, name) {
    var target = PS.doc;
    var src = app.open(new File(path));
    src.selection.selectAll();
    src.selection.copy();
    src.close(SaveOptions.DONOTSAVECHANGES);
    app.activeDocument = target;
    target.paste();
    var lyr = target.activeLayer;
    if (name) lyr.name = name;
    var b = lyr.bounds;
    var curLeft = b[0].value, curTop = b[1].value;
    lyr.translate(left * PS.SCALE - curLeft, top * PS.SCALE - curTop);
    return lyr;
};

// =====================================================================
//  Палитра стиля «Тифлисские открытки» — тёплая, книжная, ремесленная.
//  Одна уникальная стилистика: тонкий сепийный контур, гладкие переходы
//  цвета, приглушённое золото и гранат. Без мазков и без карикатурности.
// =====================================================================
var STYLE_DAY = {
    key: 'day',
    bg: 'D8B17F',
    surface: 'F0E0C6',
    ink: '3C2B2D', inkSoft: '6A5150', inkOp: 95,
    outer: '3C2B2D', outerOp: 92,
    lw: 1.6, dw: 1.0, hair: 0.75,
    // Гия
    giaSkin: 'D7A07C', giaSkinShade: 'A96F59', giaSkinLight: 'F0C4A0', giaCheek: 'C37662',
    giaLip: 'AD6258', giaLipLight: 'D59684',
    giaHat: '655752', giaHatShade: '413632', giaHatLight: '917F76',
    giaHair: '40302A', giaHairLight: '70574C',
    giaCoat: '7A3246', giaCoatShade: '511F31', giaCoatLight: '9F5266',
    giaCollar: '552333', giaTrim: 'C49B58', giaTrimLight: 'E6C589',
    giaTrouser: '383948', giaTrouserShade: '242531',
    giaShoe: '54392E', giaShoeLight: '7F5C4A', giaSole: '2D1E1A',
    giaBelt: '332429', giaBeltLight: '5B464B',
    giaPouch: ['D6BE98', 'C8AE88', 'DEC8A4', 'CFB791', 'D8C29D', 'C4A980', 'D9C3A0', 'C7AC84'],
    // Тамара
    tamSkin: 'DFAD8C', tamSkinShade: 'B57F65', tamSkinLight: 'F2D0B2', tamCheek: 'C87768',
    tamLip: 'B0605F', tamHair: 'ADA59D', tamHairShade: '7C746D', tamHairLight: 'D5CEC6',
    tamScarf: 'AE4A40', tamScarfShade: '82312F', tamScarfLight: 'CD7264', tamScarfDot: 'EDD7B1', tamTrim: 'CFA65F',
    tamDress: '5F8167', tamDressShade: '41604F', tamDressLight: '8AA791',
    tamApron: 'E6D5B8', tamApronShade: 'BFA989', tamApronLight: 'F4E8D3',
    tamShoe: '563C30', tamShoeLight: '82614F', tamStock: '3A3543', tamEye: '4A3A31', tamEyeIris: '69523E',
    // Зал / окно
    wall: 'D3A874', wallShade: 'B28457', wallLight: 'EFD0A0', wainscot: '55746F', wainscotShade: '3B5854', molding: '76492F', moldingLight: 'C0905D',
    frame: '7F5038', frameShade: '563526', frameLight: 'BC8A5A',
    glassSky: 'A9CEDF', glassSkyShade: '7FA5BD', glassHorizon: 'F0DDBE', sun: 'F1C97A', cloud: 'F7EFE1',
    mountainFar: '98ABC4', mountainNear: '7689A5', snow: 'F2EDE5', hillFar: '8DA782', hillNear: '66876A', tree: '41614B', house: 'E4D2B5', roof: '9F4F40',
    curtain: '752F42', curtainShade: '531F2E', curtainLight: '9D5264', trim: 'C59D5B', trimLight: 'E5CA92',
    sill: 'A0704B', sillShade: '744E34', sillLight: 'CEA072',
    catFur: 'D08D57', catFurShade: 'A4633B', catFurLight: 'EBB283', catCream: 'F1E0C8', catCreamShade: 'D2B998', catStripe: '854C30', catEar: 'D48D87', catNose: 'C37474', catEyeIris: 'A5B65B',
    jug: 'B05F43', jugShade: '7F4230', jugLight: 'DB956C', jugTrim: 'E2BD73',
    table: '754A31', tableShade: '4F3022', tableLight: 'B37F58',
    wine: '6F2239', glass: 'E5D9C8', glassShade: 'B5AA9A',
    // Еда
    plate: 'EFE4D3', plateShade: 'C0B7AE', plateLight: 'FAF4E9', plateWell: 'E3D6C4', plateWellShade: 'C7B8A6', ceramicLine: '9A5A4B', ceramicBlue: '637F8B',
    dough: 'E4BF8B', doughShade: 'BF9463', doughDeep: 'A27349', doughLight: 'F4DFB9', doughLine: '8F6B45',
    meat: '864730', meatDark: '653120', meatLight: 'A96647', broth: 'C17B3C', brothLight: 'E2AC70',
    herb: '6F8F64', herbShade: '4C6B4A', herbLight: '9CB78C', leafShade: '3F5C3F', pepper: '3B2922',
    crust: 'D8A25C', crustShade: 'AD7038', crustDark: '8A5428', crustLight: 'EAC086',
    cheese: 'F0CC7B', cheeseShade: 'D3A552', cheeseLight: 'F9E4AD', cheeseDeep: 'B98A3E',
    eggWhite: 'F8F2E7', eggWhiteShade: 'D9CDB9', yolk: 'EEA93C', yolkShade: 'CC7F24', yolkLight: 'F9D583',
    butter: 'F5D675', butterShade: 'D2AD4D', butterLight: 'FBEBB4',
    board: 'B58252', boardShade: '875B37', boardLight: 'D9AF84',
    leaf: '6E9064', leafDark: '51734E', leafLight: 'A1BC93',
    steam: 'FFFFFF'
};

// =====================================================================
//  Гия — новый образ для стиля «Тифлисские открытки».
//  Естественные пропорции, тонкая линия, гладкие светотеневые переходы.
//  Рисуется только в Adobe Photoshop (выделения, заливки, clipping-слои).
// =====================================================================
function drawGia(parent, ox, oy, st) {
    var LW = st.lw, DW = st.dw, HW = st.hair;
    var root = PS.sub(parent, 'Гия');
    function cp(pts) { return PS.shift(pts, ox, oy); }
    function bl(cx, cy, rx, ry, seed, irr) { return PS.blob(ox + cx, oy + cy, rx, ry, seed, 8, irr === undefined ? 0.035 : irr); }
    function SB(hex, op, feather, cx, cy, rx, ry, seed) {
        return { name: 'Тон', pts: bl(cx, cy, rx, ry, seed), noSmooth: true, hex: hex, op: op, feather: feather };
    }
    function ln(layer, pts, width, hex, opacity, seed, closed) {
        PS.stroke(layer, cp(pts), width, hex || st.ink, { seed: seed || 1, opacity: opacity === undefined ? st.inkOp : opacity, closed: !!closed, taper: !closed, variation: 0.14 });
    }
    function lnd(layer, dense, width, hex, opacity, seed, closed) {
        PS.stroke(layer, dense, width, hex || st.ink, { seed: seed || 1, opacity: opacity === undefined ? st.inkOp : opacity, closed: !!closed, taper: !closed, variation: 0.12, smooth: false });
    }
    var gs;

    // ---------- тень на полу
    gs = PS.sub(root, 'Тень на полу');
    var sh = PS.inkLayer(gs, 'Мягкая тень');
    PS.fill(sh, PS.shift(PS.blob(262, 932, 158, 15, 3, 9, 0.04), ox, oy), '39252E', 22, 9);
    PS.fill(sh, PS.shift(PS.blob(258, 927, 112, 7, 4, 8, 0.04), ox, oy), '39252E', 20, 3.5);

    // ---------- брюки
    var legL = PS.form(root, 'Брюки · левая', cp([[214, 768], [199, 806], [203, 848], [205, 888], [242, 893], [251, 852], [251, 810], [247, 770]]), st.giaTrouser, st, {
        shades: [SB(st.giaTrouserShade, 44, 11, 229, 832, 22, 58, 11), SB('7F8196', 26, 9, 211, 820, 10, 44, 12), SB(st.giaTrouserShade, 24, 4, 222, 850, 22, 6, 13)],
        outlineW: LW, seed: 11
    });
    ln(legL.ink, [[207, 804], [213, 836], [211, 866]], 0.9, st.giaTrouserShade, 48, 14);
    ln(legL.ink, [[238, 814], [236, 850], [239, 880]], 0.85, st.giaTrouserShade, 42, 15);
    var legR = PS.form(root, 'Брюки · правая', cp([[294, 770], [298, 812], [300, 852], [304, 890], [340, 892], [342, 850], [340, 800], [326, 768]]), st.giaTrouser, st, {
        shades: [SB(st.giaTrouserShade, 46, 11, 330, 836, 16, 56, 16), SB('7F8196', 22, 9, 310, 814, 9, 42, 17), SB(st.giaTrouserShade, 22, 4, 320, 858, 18, 6, 18)],
        outlineW: LW, seed: 16
    });
    ln(legR.ink, [[309, 802], [313, 834], [313, 864]], 0.9, st.giaTrouserShade, 46, 19);
    ln(legR.ink, [[332, 822], [335, 850], [333, 878]], 0.85, st.giaTrouserShade, 40, 20);

    // ---------- туфли
    var shoeL = PS.form(root, 'Туфля · левая', cp([[174, 884], [164, 902], [178, 918], [222, 923], [252, 915], [249, 900], [234, 886], [208, 878]]), st.giaShoe, st, {
        shades: [SB(st.giaShoeLight, 42, 6, 199, 892, 17, 7, 21), SB(st.giaSole, 45, 4, 211, 916, 36, 5, 22), SB(st.giaShoeLight, 26, 8, 238, 898, 9, 11, 23)],
        outlineW: LW, seed: 21
    });
    ln(shoeL.ink, [[173, 909], [198, 919], [230, 919], [249, 911]], 1.2, st.ink, 75, 24);
    ln(shoeL.ink, [[190, 888], [203, 900], [226, 905]], 0.8, st.giaShoeLight, 55, 25);
    for (var i = 0; i < 3; i++) {
        ln(shoeL.ink, [[210 + i * 7, 890 + i * 2], [216 + i * 7, 898 + i * 2]], 0.8, st.giaShoeLight, 55, 26 + i);
        ln(shoeL.ink, [[216 + i * 7, 888 + i * 2], [210 + i * 7, 898 + i * 2]], 0.7, st.ink, 55, 29 + i);
    }
    var shoeR = PS.form(root, 'Туфля · правая', cp([[300, 884], [295, 900], [304, 915], [340, 921], [382, 912], [385, 894], [367, 880], [334, 876]]), st.giaShoe, st, {
        shades: [SB(st.giaShoeLight, 38, 6, 337, 886, 20, 6, 32), SB(st.giaSole, 45, 4, 340, 914, 34, 5, 33), SB(st.giaShoeLight, 22, 8, 364, 896, 9, 10, 34)],
        outlineW: LW, seed: 31
    });
    ln(shoeR.ink, [[302, 906], [338, 917], [364, 915], [383, 904]], 1.2, st.ink, 75, 35);
    ln(shoeR.ink, [[318, 884], [334, 898], [356, 902]], 0.8, st.giaShoeLight, 55, 36);
    for (var i = 0; i < 3; i++) {
        ln(shoeR.ink, [[340 + i * 7, 886 + i * 2], [346 + i * 7, 894 + i * 2]], 0.8, st.giaShoeLight, 52, 37 + i);
        ln(shoeR.ink, [[346 + i * 7, 884 + i * 2], [340 + i * 7, 894 + i * 2]], 0.7, st.ink, 52, 40 + i);
    }

    // ---------- чоха: стан
    var coat = PS.form(root, 'Чоха · стан', cp([[222, 328], [184, 336], [154, 372], [148, 430], [156, 496], [164, 552], [152, 620], [132, 732], [116, 812], [170, 820], [226, 828], [262, 834], [304, 828], [360, 818], [418, 808], [400, 738], [378, 636], [360, 556], [368, 494], [368, 428], [358, 372], [336, 334], [290, 350], [260, 360]]), st.giaCoat, st, {
        shades: [
            SB(st.giaCoatShade, 44, 23, 380, 648, 76, 210, 41), SB(st.giaCoatLight, 38, 20, 178, 472, 44, 130, 42),
            SB(st.giaCoatShade, 42, 8, 262, 814, 148, 16, 43), SB(st.giaCoatShade, 18, 12, 260, 560, 108, 24, 44),
            SB(st.giaCoatLight, 22, 17, 238, 416, 54, 62, 45), SB(st.giaCoatShade, 26, 13, 344, 390, 34, 46, 46),
            SB(st.giaCoatShade, 18, 14, 320, 704, 52, 100, 47)
        ],
        outlineW: LW, seed: 41
    });
    ln(coat.ink, [[177, 430], [170, 498], [162, 554]], 0.95, st.giaCoatShade, 52, 48);
    ln(coat.ink, [[348, 430], [358, 498], [350, 552]], 0.95, st.giaCoatShade, 52, 49);
    ln(coat.ink, [[190, 590], [180, 662], [156, 746]], 1.0, st.giaCoatShade, 43, 50);
    ln(coat.ink, [[330, 590], [334, 664], [354, 748]], 1.0, st.giaCoatShade, 43, 51);
    ln(coat.ink, [[224, 610], [218, 690], [204, 772]], 0.8, st.giaCoatShade, 34, 52);
    ln(coat.ink, [[302, 612], [308, 692], [322, 770]], 0.8, st.giaCoatShade, 34, 53);
    ln(coat.ink, [[206, 378], [192, 420], [176, 470]], 0.8, st.giaCoatLight, 32, 54);
    ln(coat.ink, [[258, 390], [252, 452], [256, 512]], 0.8, st.giaCoatShade, 40, 55);
    ln(coat.ink, [[262, 600], [256, 692], [258, 800]], 1.0, st.ink, 58, 56);

    // ---------- тесьма по борту
    gs = PS.sub(root, 'Застёжка чохи');
    var placketCtrl = [[258, 366], [266, 420], [260, 500], [266, 604], [262, 700], [265, 804], [252, 806], [250, 700], [254, 604], [250, 500], [256, 420], [250, 368]];
    var placket = PS.form(gs, 'Тесьма', cp(placketCtrl), st.giaCollar, st, { shades: [SB(st.giaCoatLight, 26, 4, 256, 600, 5, 150, 57)], outlineW: 0, seed: 57 });
    var l = placket.ink = PS.inkLayer(placket.g, 'Линия');
    PS.outline(l, placket.dense, 1.0, st.ink, { seed: 58, opacity: 62 });
    ln(l, [[258, 378], [260, 440], [257, 500], [260, 548]], 0.75, st.giaTrim, 80, 59);
    ln(l, [[260, 602], [258, 660], [261, 720], [259, 800]], 0.75, st.giaTrim, 80, 60);
    var btns = [394, 438, 482, 626, 676, 726, 774];
    for (var i = 0; i < btns.length; i++) {
        var by = btns[i], bx = 258 + 1.4 * Math.sin(i * 1.7);
        PS.dot(l, ox + bx, oy + by, 2.8, st.giaTrim, 61 + i, 96);
        PS.dot(l, ox + bx - 0.7, oy + by - 0.8, 1.0, st.giaTrimLight, 70 + i, 90);
    }

    // ---------- кушак
    var belt = PS.form(root, 'Кушак', cp([[160, 550], [208, 562], [260, 568], [312, 562], [356, 550], [360, 573], [312, 588], [260, 594], [207, 589], [156, 574]]), st.giaBelt, st, {
        shades: [SB(st.giaBeltLight, 34, 5, 202, 561, 40, 6, 71), SB('21171B', 36, 6, 310, 583, 46, 7, 72), SB(st.giaBeltLight, 20, 4, 260, 580, 36, 4, 73)],
        outlineW: 1.15, outlineOp: 82, seed: 71
    });
    ln(belt.ink, [[170, 568], [214, 578], [260, 582], [312, 576], [348, 566]], 0.75, st.giaBeltLight, 35, 74);
    var buckle = PS.form(root, 'Пряжка', cp([[250, 567], [262, 563], [274, 568], [278, 580], [272, 592], [260, 595], [249, 590], [245, 578]]), st.giaTrim, st, {
        shades: [SB(st.giaTrimLight, 55, 3, 255, 573, 7, 4, 75), SB('8A6A38', 38, 4, 270, 590, 7, 5, 76)], outlineW: 1.0, seed: 75
    });
    PS.dot(buckle.ink, ox + 261.5, oy + 579, 3.4, st.giaCoat, 77, 88);
    PS.dot(buckle.ink, ox + 260.6, oy + 578, 1.3, st.giaTrimLight, 78, 88);

    // ---------- газыри (каждый уникален)
    var gz = [
        [192, 426, 48, -0.018, 0], [208, 431, 54, 0.012, 1], [225, 428, 50, -0.014, 2], [242, 436, 56, 0.016, 3],
        [281, 436, 54, -0.015, 4], [298, 428, 49, 0.012, 5], [315, 431, 55, 0.02, 6], [331, 424, 47, -0.012, 7]
    ];
    for (var i = 0; i < gz.length; i++) {
        var x = gz[i][0], y = gz[i][1], len = gz[i][2], tilt = gz[i][3], ci = gz[i][4];
        var tx = tilt * len;
        var tubeCtrl = [[x - 4.8, y + 2], [x - 6.0, y + len * 0.42], [x - 4.2 + tx * 0.6, y + len], [x + 2.6 + tx, y + len + 1.4],
                        [x + 5.8 + tx * 0.7, y + len * 0.52], [x + 4.8, y + 2.5], [x + 2.0, y - 0.6]];
        var tube = PS.form(root, 'Газырь ' + (i + 1), cp(tubeCtrl), st.giaPouch[ci], st, {
            shades: [SB(st.giaTrimLight, 42, 2.5, x - 2.2 + tx * 0.25, y + len * 0.38, 2.1, len * 0.3, 80 + i),
                     SB(st.giaCoatShade, 32, 3, x + 4.6 + tx * 0.5, y + len * 0.58, 3.0, len * 0.34, 90 + i)],
            outlineW: 1.0, outlineOp: 78, seed: 80 + i
        });
        ln(tube.ink, [[x - 4.5 + tx * 0.25, y + len * 0.32], [x + 0.2 + tx * 0.28, y + len * 0.35], [x + 4.3 + tx * 0.3, y + len * 0.31]], 0.7, st.giaCoatShade, 55, 100 + i);
        ln(tube.ink, [[x - 3.8 + tx * 0.62, y + len * 0.72], [x + 0.8 + tx * 0.65, y + len * 0.75], [x + 4.8 + tx * 0.68, y + len * 0.7]], 0.7, st.giaCoatShade, 48, 110 + i);
        // золотая головка
        var cap = PS.form(root, 'Газырь ' + (i + 1) + ' · головка', cp([[x - 4.2, y + 1], [x - 4.4, y - 2.4], [x - 1.3, y - 4.2], [x + 3.0, y - 3.4], [x + 4.5, y - 0.6], [x + 2.4, y + 2.0]]), st.giaTrim, st, {
            shades: [SB(st.giaTrimLight, 55, 2, x - 1.5, y - 1.6, 2.6, 1.7, 120 + i), SB('886534', 35, 2, x + 2.6, y + 0.4, 2.4, 2.4, 130 + i)],
            outlineW: 0.9, outlineOp: 75, seed: 120 + i
        });
    }

    // ---------- шея
    var neck = PS.form(root, 'Шея', cp([[236, 278], [228, 314], [242, 344], [266, 354], [292, 344], [304, 312], [298, 278], [284, 300], [258, 302]]), st.giaSkin, st, {
        shades: [SB(st.giaSkinShade, 42, 8, 284, 328, 16, 23, 141), SB(st.giaSkinLight, 26, 6, 247, 316, 11, 22, 142), SB(st.giaSkinShade, 30, 4, 266, 310, 28, 6, 143)],
        outlineW: 1.1, outlineOp: 68, seed: 141
    });
    ln(neck.ink, [[243, 333], [259, 341], [281, 336]], 0.9, st.giaSkinShade, 42, 144);
    ln(neck.ink, [[252, 316], [266, 322], [284, 318]], 0.8, st.giaSkinShade, 32, 145);

    // ---------- воротник
    var collar = PS.form(root, 'Воротник', cp([[224, 296], [216, 322], [232, 344], [258, 354], [288, 352], [312, 334], [320, 300], [310, 286], [296, 310], [266, 324], [238, 314], [230, 292]]), st.giaCollar, st, {
        shades: [SB(st.giaCoatLight, 28, 5, 238, 304, 18, 6, 151), SB(st.giaCoatShade, 32, 7, 300, 342, 20, 9, 152), SB(st.giaCoatShade, 24, 6, 264, 342, 26, 5, 153)],
        outlineW: 1.3, seed: 151
    });
    ln(collar.ink, [[221, 312], [234, 336], [258, 346], [286, 344], [308, 326]], 0.8, st.giaTrim, 82, 154);
    ln(collar.ink, [[230, 298], [238, 316], [264, 326], [294, 314], [307, 290]], 0.7, st.giaTrim, 55, 155);

    // ---------- левый рукав, кисть, обшлаг
    var slL = PS.form(root, 'Левый рукав', cp([[214, 330], [176, 336], [148, 372], [134, 428], [136, 494], [146, 556], [158, 620], [170, 676], [160, 692], [188, 700], [204, 682], [190, 620], [180, 556], [176, 494], [182, 438], [192, 392], [216, 356]]), st.giaCoat, st, {
        shades: [SB(st.giaCoatShade, 36, 14, 152, 540, 22, 118, 161), SB(st.giaCoatLight, 36, 12, 186, 430, 20, 80, 162), SB(st.giaCoatShade, 26, 8, 178, 650, 26, 30, 163)],
        outlineW: 1.4, seed: 161
    });
    ln(slL.ink, [[182, 470], [178, 526], [182, 580]], 0.9, st.giaCoatShade, 50, 164);
    ln(slL.ink, [[160, 512], [160, 556], [170, 598]], 0.85, st.giaCoatShade, 42, 165);
    ln(slL.ink, [[148, 398], [142, 438], [144, 482]], 0.85, st.giaCoatLight, 32, 166);
    var handL = PS.form(root, 'Левая кисть', cp([[172, 690], [166, 710], [174, 734], [191, 748], [205, 740], [211, 716], [204, 694]]), st.giaSkin, st, {
        shades: [SB(st.giaSkinLight, 36, 5, 184, 706, 9, 12, 171), SB(st.giaSkinShade, 40, 6, 202, 732, 10, 12, 172), SB(st.giaSkinShade, 24, 4, 194, 690, 14, 5, 173)],
        outlineW: 1.2, seed: 171
    });
    ln(handL.ink, [[179, 707], [180, 720], [183, 735]], 0.85, st.giaSkinShade, 62, 174);
    ln(handL.ink, [[190, 704], [192, 721], [193, 741]], 0.85, st.giaSkinShade, 62, 175);
    ln(handL.ink, [[201, 701], [204, 716], [202, 733]], 0.8, st.giaSkinShade, 56, 176);
    ln(handL.ink, [[172, 698], [176, 711], [186, 716]], 0.8, st.giaSkinShade, 52, 177);
    var cuffL = PS.form(root, 'Обшлаг левый', cp([[158, 668], [170, 674], [187, 679], [204, 670], [205, 687], [189, 696], [170, 691], [157, 682]]), st.giaCollar, st, {
        shades: [SB(st.giaCoatLight, 28, 3, 172, 677, 14, 4, 181), SB(st.giaCoatShade, 26, 3, 189, 690, 12, 4, 182)], outlineW: 1.0, outlineOp: 80, seed: 181
    });
    ln(cuffL.ink, [[163, 676], [175, 683], [192, 686], [202, 678]], 0.7, st.giaTrim, 78, 183);

    // ---------- правый рукав, кисть, обшлаг
    var slR = PS.form(root, 'Правый рукав', cp([[326, 330], [364, 338], [392, 372], [406, 428], [404, 494], [394, 556], [382, 620], [370, 676], [378, 694], [350, 700], [336, 682], [348, 620], [358, 556], [362, 494], [356, 438], [346, 392], [324, 356]]), st.giaCoat, st, {
        shades: [SB(st.giaCoatShade, 42, 14, 390, 544, 20, 116, 191), SB(st.giaCoatLight, 28, 10, 346, 406, 18, 60, 192), SB(st.giaCoatShade, 26, 8, 356, 656, 22, 28, 193)],
        outlineW: 1.4, seed: 191
    });
    ln(slR.ink, [[364, 452], [372, 512], [368, 570]], 0.9, st.giaCoatShade, 50, 194);
    ln(slR.ink, [[386, 498], [388, 548], [378, 598]], 0.85, st.giaCoatShade, 42, 195);
    ln(slR.ink, [[346, 392], [358, 426], [362, 470]], 0.85, st.giaCoatLight, 28, 196);
    var handR = PS.form(root, 'Правая кисть', cp([[338, 694], [334, 714], [344, 736], [362, 746], [376, 734], [382, 710], [372, 692]]), st.giaSkin, st, {
        shades: [SB(st.giaSkinLight, 34, 5, 350, 708, 9, 11, 201), SB(st.giaSkinShade, 42, 6, 372, 726, 10, 12, 202), SB(st.giaSkinShade, 24, 4, 362, 692, 14, 5, 203)],
        outlineW: 1.2, seed: 201
    });
    ln(handR.ink, [[348, 706], [350, 720], [354, 734]], 0.85, st.giaSkinShade, 62, 204);
    ln(handR.ink, [[360, 702], [363, 720], [365, 738]], 0.85, st.giaSkinShade, 62, 205);
    ln(handR.ink, [[371, 700], [373, 716], [370, 730]], 0.8, st.giaSkinShade, 56, 206);
    ln(handR.ink, [[371, 696], [366, 710], [358, 715]], 0.8, st.giaSkinShade, 52, 207);
    var cuffR = PS.form(root, 'Обшлаг правый', cp([[378, 670], [366, 676], [350, 680], [336, 674], [337, 688], [350, 696], [370, 692], [381, 684]]), st.giaCollar, st, {
        shades: [SB(st.giaCoatLight, 26, 3, 362, 680, 13, 4, 211), SB(st.giaCoatShade, 28, 3, 352, 690, 12, 4, 212)], outlineW: 1.0, outlineOp: 80, seed: 211
    });
    ln(cuffR.ink, [[378, 677], [366, 684], [350, 686], [340, 680]], 0.7, st.giaTrim, 78, 213);

    // ---------- уши и волосы у висков
    var earL = PS.form(root, 'Левое ухо', cp([[188, 196], [174, 186], [164, 201], [168, 228], [181, 245], [194, 238], [196, 214]]), st.giaSkin, st, {
        shades: [SB(st.giaSkinShade, 34, 5, 177, 220, 7, 15, 221), SB(st.giaSkinLight, 26, 4, 185, 202, 5, 8, 222)], outlineW: 1.25, seed: 221
    });
    ln(earL.ink, [[180, 202], [175, 214], [178, 228], [186, 235]], 1.0, st.giaSkinShade, 65, 223);
    ln(earL.ink, [[171, 208], [174, 215]], 0.8, st.giaSkinShade, 50, 224);
    var earR = PS.form(root, 'Правое ухо', cp([[332, 194], [346, 184], [356, 199], [353, 227], [340, 244], [328, 237], [326, 213]]), st.giaSkin, st, {
        shades: [SB(st.giaSkinShade, 38, 5, 343, 220, 7, 15, 225), SB(st.giaSkinLight, 22, 4, 334, 200, 5, 8, 226)], outlineW: 1.25, seed: 225
    });
    ln(earR.ink, [[341, 200], [346, 214], [343, 228], [335, 234]], 1.0, st.giaSkinShade, 65, 227);
    ln(earR.ink, [[349, 206], [346, 214]], 0.8, st.giaSkinShade, 50, 228);
    var sbL = PS.form(root, 'Висок левый', cp([[197, 148], [185, 170], [180, 200], [185, 230], [197, 243], [204, 219], [204, 182], [206, 154]]), st.giaHair, st, {
        shades: [SB(st.giaHairLight, 34, 4, 193, 190, 5, 24, 231)], outlineW: 1.1, outlineOp: 70, seed: 231
    });
    ln(sbL.ink, [[195, 174], [190, 198], [192, 224]], 0.75, st.giaHairLight, 48, 232);
    var sbR = PS.form(root, 'Висок правый', cp([[325, 148], [337, 170], [342, 200], [337, 228], [327, 241], [320, 217], [320, 180], [318, 154]]), st.giaHair, st, {
        shades: [SB(st.giaHairLight, 30, 4, 330, 190, 5, 24, 233)], outlineW: 1.1, outlineOp: 70, seed: 233
    });
    ln(sbR.ink, [[328, 172], [333, 196], [331, 220]], 0.75, st.giaHairLight, 46, 234);

    // ---------- лицо
    var face = PS.form(root, 'Лицо', cp([[222, 126], [252, 118], [288, 118], [316, 130], [332, 154], [338, 190], [336, 224], [326, 254], [308, 278], [284, 296], [260, 302], [236, 296], [214, 280], [196, 256], [184, 226], [180, 190], [186, 154], [202, 134]]), st.giaSkin, st, {
        shades: [
            SB(st.giaSkinShade, 36, 13, 318, 246, 28, 52, 241), SB(st.giaSkinShade, 24, 10, 324, 196, 16, 34, 242),
            SB(st.giaSkinLight, 42, 12, 248, 146, 42, 22, 243), SB(st.giaSkinLight, 34, 9, 208, 206, 20, 22, 244),
            SB(st.giaCheek, 20, 9, 204, 230, 22, 14, 245), SB(st.giaCheek, 16, 8, 314, 226, 18, 12, 246),
            SB(st.giaSkinShade, 22, 7, 225, 191, 24, 11, 247), SB(st.giaSkinShade, 22, 7, 296, 190, 23, 11, 248),
            SB(st.giaSkinShade, 28, 8, 262, 149, 54, 9, 249), SB(st.giaSkinShade, 20, 7, 270, 292, 24, 8, 250),
            SB(st.giaSkinLight, 28, 6, 260, 280, 14, 8, 251)
        ],
        outlineW: LW, seed: 241
    });
    ln(face.ink, [[207, 171], [222, 163], [242, 162]], 0.85, st.giaSkinShade, 52, 252);
    ln(face.ink, [[274, 161], [296, 159], [317, 168]], 0.85, st.giaSkinShade, 52, 253);
    ln(face.ink, [[218, 148], [244, 142], [266, 143]], 0.8, st.giaSkinShade, 36, 254);
    ln(face.ink, [[272, 142], [292, 140], [311, 146]], 0.8, st.giaSkinShade, 34, 255);
    ln(face.ink, [[230, 155], [254, 151], [280, 152]], 0.7, st.giaSkinShade, 26, 256);
    ln(face.ink, [[199, 240], [194, 254], [201, 268]], 0.85, st.giaSkinShade, 48, 257);
    ln(face.ink, [[319, 238], [325, 251], [318, 266]], 0.85, st.giaSkinShade, 48, 258);
    ln(face.ink, [[246, 290], [264, 296], [286, 289]], 0.85, st.giaSkinShade, 38, 259);
    // «гусиные лапки»
    ln(face.ink, [[200, 190], [191, 186]], 0.75, st.giaSkinShade, 50, 260);
    ln(face.ink, [[199, 196], [189, 196]], 0.75, st.giaSkinShade, 48, 261);
    ln(face.ink, [[200, 201], [191, 206]], 0.75, st.giaSkinShade, 44, 262);
    ln(face.ink, [[321, 189], [330, 184]], 0.75, st.giaSkinShade, 50, 263);
    ln(face.ink, [[322, 194], [332, 194]], 0.75, st.giaSkinShade, 46, 264);
    ln(face.ink, [[321, 199], [330, 204]], 0.75, st.giaSkinShade, 42, 265);

    // ---------- глаза
    // белки
    var sclL = PS.form(root, 'Левый глаз · белок', cp([[210, 193], [219, 188], [232, 187], [243, 194], [235, 202], [220, 202]]), '#F4EDE3', st, {
        shades: [SB('#B9AEA2', 26, 3, 227, 189, 14, 4, 271), SB('#FFFFFF', 36, 2, 227, 199, 10, 3, 272)], outlineW: 0, seed: 271
    });
    var sclR = PS.form(root, 'Правый глаз · белок', cp([[278, 191], [288, 186], [302, 185], [313, 192], [305, 199], [289, 199]]), '#F4EDE3', st, {
        shades: [SB('#B9AEA2', 26, 3, 296, 187, 13, 4, 273), SB('#FFFFFF', 34, 2, 296, 197, 10, 3, 274)], outlineW: 0, seed: 273
    });
    // радужки и зрачки
    function drawEyeIris(name, cx, cy, r, seed) {
        var grp = PS.sub(root, name);
        var ir = PS.form(grp, 'Радужка', cp([[cx - r, cy], [cx - r * 0.7, cy - r * 0.8], [cx, cy - r * 1.02], [cx + r * 0.7, cy - r * 0.8], [cx + r, cy], [cx + r * 0.72, cy + r * 0.8], [cx, cy + r], [cx - r * 0.72, cy + r * 0.8]]), st.giaEyeIris, st, {
            shades: [SB('#2D1F1B', 55, 2.5, cx + r * 0.15, cy - r * 0.55, r * 0.95, r * 0.35, seed), SB(st.giaEyeIrisLight, 45, 2, cx - r * 0.2, cy + r * 0.5, r * 0.6, r * 0.36, seed + 1)], outlineW: 0.8, outlineHex: st.ink, outlineOp: 70, seed: seed
        });
        var pu = PS.inkLayer(grp, 'Зрачок');
        PS.fill(pu, cp(PS.blob(cx + 0.2, cy - 0.2, r * 0.45, r * 0.5, seed + 2, 8, 0.05)), '#241917', 96, 0.25);
        var hl = PS.inkLayer(grp, 'Блик');
        PS.fill(hl, cp(PS.blob(cx - r * 0.32, cy - r * 0.38, r * 0.2, r * 0.22, seed + 3, 7, 0.08)), '#FFF9EF', 90, 0.4);
        PS.fill(hl, cp(PS.blob(cx + r * 0.28, cy + r * 0.32, r * 0.1, r * 0.1, seed + 4, 7, 0.08)), '#FFF2DC', 55, 0.4);
    }
    // (палитра глаз)
    st.giaEyeIris = '5C4637'; st.giaEyeIrisLight = '8B6B51';
    drawEyeIris('Левый глаз · радужка', 229.5, 194.6, 6.6, 281);
    drawEyeIris('Правый глаз · радужка', 297.5, 192.4, 6.5, 291);
    // веки и ресницы
    gs = PS.sub(root, 'Веки');
    l = PS.inkLayer(gs, 'Верхние веки');
    ln(l, [[207, 194], [216, 186], [232, 185], [245, 194]], 1.75, st.ink, 95, 301);
    ln(l, [[277, 192], [288, 183], [303, 183], [315, 192]], 1.75, st.ink, 95, 302);
    ln(l, [[205, 192], [211, 186], [217, 184]], 1.1, st.ink, 85, 303);
    ln(l, [[315, 190], [311, 183], [305, 181]], 1.1, st.ink, 85, 304);
    ln(l, [[212, 201], [227, 204], [242, 199]], 0.8, st.ink, 55, 305);
    ln(l, [[281, 199], [296, 201], [311, 197]], 0.8, st.ink, 55, 306);
    ln(l, [[209, 181], [224, 176], [241, 180]], 0.8, st.giaSkinShade, 52, 307);
    ln(l, [[279, 179], [295, 175], [311, 180]], 0.8, st.giaSkinShade, 52, 308);
    // лёгкие тени ресниц
    ln(l, [[214, 200], [222, 203]], 0.7, st.giaHair, 42, 309);
    ln(l, [[233, 198], [240, 194]], 0.7, st.giaHair, 38, 310);

    // ---------- брови
    function drawBrow(name, ctrl, seed, hiPts, hairPts) {
        var grp = PS.sub(root, name);
        var br = PS.form(grp, 'Бровь', cp(ctrl), st.giaHair, st, {
            shades: [SB(st.giaHairLight, 30, 2.5, ctrl[2][0] + 2, ctrl[2][1] - 2, 14, 3, seed), SB('#2C1F1B', 30, 2.5, ctrl[3][0], ctrl[3][1] + 3, 12, 3, seed + 1)],
            outlineW: 0.8, outlineOp: 50, seed: seed
        });
        ln(br.ink, hiPts, 0.7, st.giaHairLight, 52, seed + 2);
        for (var k = 0; k < hairPts.length; k++) ln(br.ink, hairPts[k], 0.65, st.giaHairLight, 46, seed + 3 + k);
        return br;
    }
    drawBrow('Левая бровь', [[200, 173], [210, 164], [226, 160], [242, 162], [250, 168], [239, 170], [223, 168], [208, 176]], 321, [[211, 166], [224, 162], [238, 164]],
        [[[206, 172], [212, 166]], [[216, 167], [220, 161]], [[227, 165], [229, 159]], [[235, 165], [238, 161]], [[242, 167], [246, 164]]]);
    drawBrow('Правая бровь', [[268, 168], [277, 162], [293, 159], [309, 159], [318, 168], [312, 174], [298, 170], [281, 165], [270, 165]], 331, [[281, 162], [294, 161], [309, 166]],
        [[[313, 171], [307, 164]], [[302, 165], [298, 159]], [[291, 164], [288, 158]], [[281, 164], [277, 160]], [[273, 167], [268, 164]]]);

    // ---------- нос
    gs = PS.sub(root, 'Нос');
    var noseBase = PS.base(gs, 'Форма', PS.smooth(cp([[256, 176], [262, 190], [270, 206], [280, 220], [290, 232], [294, 242], [286, 250], [272, 253], [256, 250], [248, 242], [250, 228], [254, 212], [252, 194]]), true, 8), st.giaSkin);
    PS.softBlob(gs, 'Свет на переносице', ox + 265, oy + 198, 7, 28, st.giaSkinLight, 42, 5, 341);
    PS.softBlob(gs, 'Тень справа', ox + 287, oy + 222, 7, 22, st.giaSkinShade, 22, 5, 342);
    PS.softBlob(gs, 'Тень под кончиком', ox + 277, oy + 247, 16, 7, st.giaSkinShade, 28, 4, 343);
    PS.softBlob(gs, 'Блик на кончике', ox + 282, oy + 231, 5, 3.4, '#FFF0DC', 46, 2, 344);
    var nl = PS.inkLayer(gs, 'Линии носа');
    ln(nl, [[252, 179], [250, 198], [253, 216], [258, 233]], 1.0, st.ink, 52, 345);
    ln(nl, [[260, 240], [267, 247], [280, 252], [292, 246], [295, 238]], 1.45, st.ink, 88, 346);
    ln(nl, [[260, 246], [265, 243], [271, 244]], 1.2, st.ink, 80, 347);
    ln(nl, [[280, 246], [286, 242], [291, 241]], 1.15, st.ink, 78, 348);
    ln(nl, [[291, 235], [296, 239], [296, 245]], 0.9, st.ink, 58, 349);
    ln(nl, [[280, 228], [285, 230], [288, 235]], 1.0, '#FFF1DF', 52, 350);

    // ---------- усы
    gs = PS.sub(root, 'Усы');
    var mustL = PS.form(gs, 'Левая половина', cp([[258, 252], [247, 246], [233, 245], [219, 247], [207, 244], [197, 236], [199, 249], [209, 260], [224, 266], [241, 263], [255, 260]]), st.giaHair, st, {
        shades: [SB(st.giaHairLight, 40, 3, 224, 252, 24, 4, 361), SB('#2B1E1B', 32, 3, 236, 262, 20, 4, 362)], outlineW: 1.15, outlineOp: 62, seed: 361
    });
    ln(mustL.ink, [[252, 254], [236, 251], [220, 253], [203, 248]], 0.7, st.giaHairLight, 52, 363);
    ln(mustL.ink, [[249, 259], [232, 258], [215, 261], [201, 254]], 0.7, st.giaHairLight, 46, 364);
    ln(mustL.ink, [[240, 249], [226, 248], [213, 247]], 0.65, st.giaHairLight, 42, 365);
    ln(mustL.ink, [[231, 255], [218, 255]], 0.65, st.giaHairLight, 38, 366);
    var mustR = PS.form(gs, 'Правая половина', cp([[263, 252], [274, 246], [289, 245], [303, 247], [315, 244], [325, 236], [323, 249], [312, 260], [297, 266], [280, 263], [266, 260]]), st.giaHair, st, {
        shades: [SB(st.giaHairLight, 38, 3, 288, 252, 24, 4, 371), SB('#2B1E1B', 34, 3, 299, 262, 18, 4, 372)], outlineW: 1.15, outlineOp: 62, seed: 371
    });
    ln(mustR.ink, [[269, 254], [285, 251], [300, 253], [318, 248]], 0.7, st.giaHairLight, 52, 373);
    ln(mustR.ink, [[271, 259], [288, 258], [305, 261], [320, 254]], 0.7, st.giaHairLight, 46, 374);
    ln(mustR.ink, [[282, 249], [296, 248], [309, 247]], 0.65, st.giaHairLight, 42, 375);
    ln(mustR.ink, [[290, 255], [303, 255]], 0.65, st.giaHairLight, 38, 376);

    // ---------- рот
    gs = PS.sub(root, 'Рот');
    var lip = PS.form(gs, 'Нижняя губа', cp([[236, 263], [248, 270], [262, 275], [278, 273], [296, 263], [288, 276], [268, 283], [250, 279]]), st.giaLip, st, {
        shades: [SB(st.giaLipLight, 46, 2.5, 266, 278, 14, 3.2, 381), SB('#7C4744', 30, 3, 290, 273, 9, 5, 382)], outlineW: 0, seed: 381
    });
    l = PS.inkLayer(gs, 'Линия губ');
    ln(l, [[233, 261], [246, 266], [262, 270], [282, 267], [301, 259]], 1.35, st.ink, 85, 383);
    ln(l, [[246, 274], [262, 281], [283, 278], [296, 270]], 0.8, st.ink, 55, 384);
    ln(l, [[230, 258], [226, 264], [230, 269]], 0.8, st.giaSkinShade, 60, 385);
    ln(l, [[304, 256], [308, 262], [304, 267]], 0.8, st.giaSkinShade, 60, 386);

    // ---------- папаха
    gs = PS.sub(root, 'Папаха');
    var hatCtrl = [[184, 140], [168, 132], [156, 112], [160, 92], [178, 74], [204, 64], [236, 58], [270, 60], [302, 64], [332, 78], [350, 98], [356, 116], [350, 136], [336, 144], [322, 138], [310, 152], [294, 140], [278, 152], [262, 142], [246, 152], [230, 140], [214, 150], [200, 138]];
    var hat = PS.form(gs, 'Мех', cp(hatCtrl), st.giaHat, st, {
        shades: [SB(st.giaHatLight, 42, 15, 234, 94, 64, 32, 391), SB(st.giaHatShade, 44, 12, 320, 128, 38, 22, 392), SB(st.giaHatShade, 30, 7, 262, 143, 78, 9, 393), SB(st.giaHatLight, 30, 7, 220, 78, 28, 10, 394), SB(st.giaHatShade, 26, 8, 178, 132, 22, 14, 395)],
        outlineW: 1.55, seed: 391
    });
    var furHi = [
        [[[190, 112], [198, 100], [212, 94]], [[207, 88], [221, 80], [237, 78]], [[245, 82], [259, 76], [275, 76]],
         [[287, 80], [303, 86], [315, 96]], [[327, 104], [339, 116], [343, 128]], [[185, 126], [194, 118], [206, 114]],
         [[222, 128], [233, 118], [247, 114]], [[262, 118], [273, 110], [287, 112]], [[300, 116], [314, 116], [327, 126]],
         [[338, 118], [347, 124], [349, 134]], [[203, 132], [213, 124], [226, 124]], [[284, 128], [296, 122], [308, 126]],
         [[237, 98], [251, 90], [266, 90]], [[274, 96], [288, 90], [302, 94]], [[170, 108], [176, 96], [188, 88]],
         [[330, 86], [342, 94], [349, 106]], [[212, 74], [227, 68], [242, 68]], [[258, 68], [273, 68], [288, 72]]],
        [[[196, 120], [204, 108], [219, 102]], [[228, 92], [243, 86], [259, 86]], [[268, 86], [283, 86], [297, 92]],
         [[309, 102], [323, 108], [333, 119]], [[180, 136], [188, 128], [198, 124]], [[248, 126], [259, 118], [273, 118]],
         [[316, 134], [326, 130], [338, 136]]]
    ];
    for (var h = 0; h < furHi[0].length; h++) ln(hat.ink, furHi[0][h], 0.85, st.giaHatLight, 52, 400 + h);
    for (var h2 = 0; h2 < furHi[1].length; h2++) ln(hat.ink, furHi[1][h2], 0.8, st.giaHatShade, 55, 430 + h2);
    ln(hat.ink, [[166, 118], [170, 102], [182, 88]], 0.85, st.giaHatLight, 44, 440);

    // передние пряди меха на лоб (очень аккуратные, тонкие)
    var tufts = [
        [[[212, 140], [214, 132], [223, 133], [228, 141], [226, 151], [218, 155], [212, 149]]],
        [[[283, 140], [288, 132], [297, 134], [300, 143], [295, 153], [287, 151]]],
        [[[330, 134], [335, 126], [343, 131], [344, 140], [337, 147]]]
    ];
    for (var t = 0; t < tufts.length; t++) {
        var tf = PS.form(root, 'Прядь меха ' + (t + 1), cp(tufts[t][0]), st.giaHat, st, {
            shades: [SB(st.giaHatLight, 36, 3, tufts[t][0][0][0] + 4, tufts[t][0][0][1] + 2, 6, 6, 450 + t), SB(st.giaHatShade, 30, 3, tufts[t][0][4][0], tufts[t][0][4][1], 5, 4, 460 + t)],
            outlineW: 1.1, seed: 450 + t
        });
        ln(tf.ink, [tufts[t][0][2], [tufts[t][0][2][0] + 1, tufts[t][0][2][1] + 6]], 0.7, st.giaHatShade, 50, 470 + t);
    }
    return root;
}


PS.logName = "C:/Games/hachapuri/art-source/photoshop/asset_gia_log.txt";
var lf = new File(PS.logName); lf.encoding='UTF-8'; lf.open('w'); lf.writeln('start'); lf.close();
try {
  PS.init(); PS.SCALE = 2; app.preferences.numberOfHistoryStates = 2;
  PS.newPage(560, 980, 'Гия');
  var root = PS.group('Гия');
  var t0 = new Date().getTime();
  drawGia(root, 0, 0, STYLE_DAY);
  PS.log('drawn ' + ((new Date().getTime() - t0) / 1000) + 's');
  PS.saveAsset('C:/Games/hachapuri/art-source/photoshop/out/gia.psd', 'C:/Games/hachapuri/art-source/photoshop/out/gia.png');
  PS.log('OK ' + ((new Date().getTime() - t0) / 1000) + 's');
} catch(e) { PS.log('ERROR: ' + e.message + ' line ' + e.line); }
