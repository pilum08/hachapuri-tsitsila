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
//  Тамара — новый образ для стиля «Тифлисские открытки».
//  Тонкая линия, гладкие светотеневые переходы, сдержанные пропорции.
// =====================================================================
function drawTamara(parent, ox, oy, st) {
    var LW = st.lw, DW = st.dw, HW = st.hair;
    var root = PS.sub(parent, 'Тамара');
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
    var gs, l, i, k;

    // тень на полу
    PS.log('T: shadow');
    // тень на полу
    gs = PS.sub(root, 'Тень на полу');
    l = PS.inkLayer(gs, 'Мягкая тень');
    PS.fill(l, PS.shift(PS.blob(262, 902, 152, 14, 3, 9, 0.04), ox, oy), '39252E', 22, 9);
    PS.fill(l, PS.shift(PS.blob(258, 897, 108, 6.5, 4, 8, 0.04), ox, oy), '39252E', 20, 3.5);

    PS.log('T: legs');
    // чулки / ноги
    var legL = PS.form(root, 'Нога левая', cp([[218, 748], [206, 790], [210, 836], [212, 862], [242, 866], [246, 824], [246, 784], [244, 750]]), st.tamStock, st, {
        shades: [SB('#5E586D', 26, 7, 236, 806, 7, 36, 11), SB('#221E2B', 32, 8, 214, 826, 8, 28, 12)], outlineW: 1.35, seed: 11
    });
    ln(legL.ink, [[226, 786], [230, 818], [231, 848]], 0.8, '#221E2B', 42, 13);
    var legR = PS.form(root, 'Нога правая', cp([[300, 750], [300, 792], [300, 838], [304, 862], [334, 864], [336, 822], [334, 782], [326, 748]]), st.tamStock, st, {
        shades: [SB('#5E586D', 24, 7, 318, 802, 7, 36, 14), SB('#221E2B', 34, 8, 332, 830, 8, 26, 15)], outlineW: 1.35, seed: 14
    });
    ln(legR.ink, [[312, 786], [314, 818], [313, 846]], 0.8, '#221E2B', 42, 16);

    PS.log('T: shoes');
    // туфли
    var shoeL = PS.form(root, 'Туфля левая', cp([[192, 860], [180, 878], [188, 896], [222, 902], [250, 894], [246, 878], [234, 862]]), st.tamShoe, st, {
        shades: [SB(st.tamShoeLight || '#8B6854', 40, 5, 208, 869, 13, 5, 21), SB('#33221C', 40, 4, 218, 894, 30, 4, 22)], outlineW: 1.3, seed: 21
    });
    ln(shoeL.ink, [[188, 890], [212, 897], [240, 892]], 1.0, st.ink, 65, 23);
    ln(shoeL.ink, [[203, 866], [216, 878], [234, 880]], 0.8, '#B08A72', 48, 24);
    var shoeR = PS.form(root, 'Туфля правая', cp([[302, 860], [296, 878], [304, 896], [338, 900], [368, 892], [370, 876], [354, 862]]), st.tamShoe, st, {
        shades: [SB('#8B6854', 36, 5, 334, 868, 15, 5, 25), SB('#33221C', 40, 4, 342, 892, 28, 4, 26)], outlineW: 1.3, seed: 25
    });
    ln(shoeR.ink, [[300, 888], [330, 896], [360, 888]], 1.0, st.ink, 65, 27);
    ln(shoeR.ink, [[322, 864], [334, 876], [350, 878]], 0.8, '#B08A72', 46, 28);

    PS.log('T: dress');
    // платье
    var dressCtrl = [[214, 306], [180, 318], [162, 356], [156, 420], [152, 500], [140, 580], [120, 666], [104, 750], [118, 786], [176, 796], [258, 804], [338, 798], [404, 786], [422, 750], [410, 670], [394, 590], [378, 510], [370, 424], [356, 352], [332, 312], [286, 326], [250, 332]];
    var dress = PS.form(root, 'Платье', cp(dressCtrl), st.tamDress, st, {
        shades: [SB(st.tamDressShade, 40, 18, 388, 560, 36, 150, 31), SB(st.tamDressLight, 38, 14, 176, 468, 26, 110, 32),
                 SB(st.tamDressShade, 38, 8, 262, 786, 142, 14, 33), SB(st.tamDressShade, 20, 10, 258, 506, 92, 22, 34),
                 SB(st.tamDressLight, 20, 12, 232, 368, 38, 42, 35), SB(st.tamDressShade, 26, 12, 354, 690, 34, 70, 36)],
        outlineW: LW, seed: 31
    });
    ln(dress.ink, [[182, 402], [174, 470], [164, 540]], 0.95, st.tamDressShade, 46, 37);
    ln(dress.ink, [[346, 402], [356, 470], [368, 542]], 0.95, st.tamDressShade, 46, 38);
    ln(dress.ink, [[166, 600], [150, 670], [126, 748]], 1.0, st.tamDressShade, 40, 39);
    ln(dress.ink, [[376, 602], [392, 678], [406, 752]], 1.0, st.tamDressShade, 40, 40);
    ln(dress.ink, [[196, 690], [184, 732], [162, 768]], 0.85, st.tamDressShade, 32, 41);
    ln(dress.ink, [[332, 692], [348, 736], [372, 768]], 0.85, st.tamDressShade, 32, 42);
    ln(dress.ink, [[240, 640], [228, 710], [216, 776]], 0.8, st.tamDressShade, 26, 43);
    ln(dress.ink, [[300, 644], [314, 714], [328, 778]], 0.8, st.tamDressShade, 26, 44);

    PS.log('T: dress flowers');
    // цветочная вышивка на подоле платья (все цветки разные)
    function flower(fx, fy, r, petals, col, seed, layer) {
        for (var p = 0; p < petals; p++) {
            var a = p * 6.283 / petals + seed * 0.37;
            var px = fx + Math.cos(a) * r, py = fy + Math.sin(a) * r * 0.82;
            PS.fill(layer, cp(PS.blob(px, py, r * 0.62, r * 0.5, seed + p * 3, 7, 0.12)), col, 92, 0.25);
        }
        PS.fill(layer, cp(PS.blob(fx, fy, r * 0.4, r * 0.36, seed + 20, 7, 0.1)), st.tamTrim, 95, 0.25);
    }
    gs = PS.sub(root, 'Вышивка на платье');
    l = PS.inkLayer(gs, 'Цветы и стебли');
    var fls = [[132, 704, 6.4, 5, st.tamScarfLight], [156, 750, 5.2, 6, st.tamTrim], [402, 712, 5.8, 5, st.tamScarfLight], [384, 754, 4.8, 6, st.tamTrim]];
    for (i = 0; i < fls.length; i++) {
        flower(fls[i][0], fls[i][1], fls[i][2], fls[i][3], fls[i][4], 50 + i * 7, l);
        ln(l, [[fls[i][0] - 8, fls[i][1] + 14], [fls[i][0] + 1, fls[i][1] + 4], [fls[i][0] + 11, fls[i][1] + 11]], 0.8, st.tamDressShade, 70, 60 + i);
        PS.fill(l, cp(PS.leaf(fls[i][0] - 4, fls[i][1] + 10, fls[i][0] - 16, fls[i][1] + 3, 0.28, 70 + i)), st.tamDressShade, 75, 0.25);
        PS.fill(l, cp(PS.leaf(fls[i][0] + 5, fls[i][1] + 10, fls[i][0] + 16, fls[i][1] + 4, 0.28, 75 + i)), st.tamDressShade, 65, 0.25);
    }

    PS.log('T: apron');
    // фартук
    var apronCtrl = [[212, 344], [198, 404], [182, 490], [166, 590], [152, 690], [166, 770], [248, 782], [326, 778], [392, 766], [398, 688], [382, 590], [362, 486], [342, 400], [324, 346], [278, 362], [244, 350]];
    var apron = PS.form(root, 'Фартук', cp(apronCtrl), st.tamApron, st, {
        shades: [SB(st.tamApronShade, 38, 16, 360, 620, 28, 130, 81), SB(st.tamApronLight, 45, 14, 218, 470, 30, 100, 82),
                 SB(st.tamApronShade, 30, 10, 238, 728, 46, 32, 83), SB(st.tamApronShade, 26, 8, 292, 764, 72, 10, 84),
                 SB(st.tamApronLight, 30, 9, 276, 450, 36, 40, 85)],
        outlineW: LW, seed: 81
    });
    // мережка по краю (тонкая линия + фестоны)
    ln(apron.ink, [[168, 756], [248, 769], [326, 765], [388, 752]], 0.85, st.tamApronShade, 70, 86);
    var fest = [[166, 766], [198, 777], [232, 782], [268, 784], [304, 782], [340, 777], [372, 770], [396, 762]];
    for (i = 0; i < fest.length - 1; i++) {
        ln(apron.ink, [[fest[i][0], fest[i][1]], [(fest[i][0] + fest[i + 1][0]) / 2, fest[i][1] + 4 + (i % 2)], [fest[i + 1][0], fest[i + 1][1]]], 0.75, st.tamApronShade, 65, 87 + i);
    }
    PS.log('T: pocket');
    // карман
    var pocket = PS.form(root, 'Карман фартука', cp([[202, 590], [194, 646], [206, 690], [272, 700], [340, 692], [358, 648], [348, 592], [286, 602]]), '#EEDFC6', st, {
        shades: [SB(st.tamApronShade, 34, 12, 330, 660, 24, 36, 101), SB(st.tamApronLight, 36, 10, 224, 614, 24, 28, 102), SB(st.tamApronShade, 24, 6, 276, 694, 62, 8, 103)],
        outlineW: 1.25, seed: 101
    });
    ln(pocket.ink, [[206, 606], [244, 614], [292, 612], [344, 602]], 0.8, st.tamApronShade, 65, 104);
    PS.log('T: pocket embroidery');
    // вышивка на кармане: веточка с плодами и листьями
    gs = PS.sub(root, 'Вышивка на кармане');
    l = PS.inkLayer(gs, 'Веточка');
    ln(l, [[238, 668], [256, 644], [282, 630], [308, 634], [326, 650]], 1.0, '#8E5B42', 88, 111);
    ln(l, [[256, 650], [250, 666], [262, 674]], 0.8, '#8E5B42', 80, 112);
    ln(l, [[280, 632], [284, 648], [298, 656]], 0.8, '#8E5B42', 80, 113);
    var leaves = [[252, 652, 238, 638, 0.3], [272, 634, 264, 620, 0.28], [300, 630, 304, 614, 0.26], [314, 642, 332, 636, 0.26], [294, 646, 302, 662, 0.28], [270, 655, 258, 662, 0.25]];
    for (i = 0; i < leaves.length; i++) {
        PS.fill(l, cp(PS.leaf(leaves[i][0], leaves[i][1], leaves[i][2], leaves[i][3], leaves[i][4], 120 + i)), i % 2 ? st.tamDress : st.tamDressShade, 88, 0.25);
        ln(l, [[leaves[i][0], leaves[i][1]], [leaves[i][2], leaves[i][3]]], 0.65, st.tamApron, 60, 130 + i);
    }
    for (i = 0; i < 3; i++) {
        var px = [258, 282, 306][i], py = [670, 660, 668][i], pr = [4.6, 5.4, 4.2][i];
        var pg = PS.form(gs, 'Ягодка ' + (i + 1), cp([[px - pr, py], [px - pr * 0.7, py - pr * 0.9], [px, py - pr * 1.1], [px + pr * 0.8, py - pr * 0.8], [px + pr, py], [px + pr * 0.7, py + pr * 0.9], [px, py + pr * 1.05], [px - pr * 0.75, py + pr * 0.8]]), st.tamScarf, st, {
            shades: [SB(st.tamScarfLight, 48, 2.2, px - pr * 0.3, py - pr * 0.4, pr * 0.45, pr * 0.4, 140 + i), SB(st.tamScarfShade, 34, 2.4, px + pr * 0.4, py + pr * 0.45, pr * 0.5, pr * 0.45, 145 + i)],
            outlineW: 0.8, outlineOp: 65, seed: 140 + i
        });
    }
    PS.log('T: apron ties');
    // завязки фартука
    gs = PS.sub(root, 'Завязки фартука');
    var tieL = PS.form(gs, 'Левая завязка', cp([[160, 494], [186, 486], [212, 480], [222, 490], [204, 500], [176, 506], [158, 506]]), '#F0E2C9', st, {
        shades: [SB(st.tamApronShade, 32, 3, 188, 498, 18, 5, 151)], outlineW: 1.05, outlineOp: 75, seed: 151
    });
    var tieR = PS.form(gs, 'Правая завязка', cp([[370, 492], [344, 482], [318, 476], [308, 486], [326, 496], [352, 500], [372, 502]]), '#F0E2C9', st, {
        shades: [SB(st.tamApronShade, 30, 3, 342, 494, 18, 5, 152)], outlineW: 1.05, outlineOp: 75, seed: 152
    });

    PS.log('T: sleeves');
    // рукава
    var slL = PS.form(root, 'Левый рукав', cp([[206, 316], [176, 326], [156, 360], [146, 412], [150, 466], [164, 520], [180, 568], [190, 590], [216, 578], [210, 544], [194, 492], [186, 438], [186, 388], [196, 348]]), st.tamDress, st, {
        shades: [SB(st.tamDressShade, 34, 12, 160, 470, 18, 90, 161), SB(st.tamDressLight, 34, 10, 186, 386, 18, 56, 162), SB(st.tamDressShade, 24, 7, 200, 552, 20, 26, 163)], outlineW: 1.4, seed: 161
    });
    ln(slL.ink, [[172, 410], [166, 456], [172, 500]], 0.9, st.tamDressShade, 46, 164);
    ln(slL.ink, [[156, 386], [152, 422], [156, 458]], 0.8, st.tamDressLight, 34, 165);
    var slR = PS.form(root, 'Правый рукав', cp([[328, 312], [358, 322], [380, 356], [392, 410], [390, 464], [376, 520], [358, 568], [346, 590], [322, 578], [328, 544], [342, 492], [350, 438], [350, 388], [338, 344]]), st.tamDress, st, {
        shades: [SB(st.tamDressShade, 36, 12, 380, 466, 16, 90, 171), SB(st.tamDressLight, 30, 10, 350, 380, 18, 54, 172), SB(st.tamDressShade, 24, 7, 338, 552, 20, 26, 173)], outlineW: 1.4, seed: 171
    });
    ln(slR.ink, [[368, 406], [374, 454], [366, 498]], 0.9, st.tamDressShade, 46, 174);
    ln(slR.ink, [[354, 386], [360, 420], [358, 456]], 0.8, st.tamDressShade, 30, 175);

    PS.log('T: hands');
    // ---- кисти рук (изящные, с пальцами)
    var handGrp = PS.sub(root, 'Руки');
    // ладони
    var palmL = PS.form(handGrp, 'Левая ладонь', cp([[168, 582], [156, 602], [162, 624], [184, 636], [210, 630], [224, 614], [216, 594], [194, 582]]), st.tamSkin, st, {
        shades: [SB(st.tamSkinLight, 36, 4, 178, 594, 10, 12, 181), SB(st.tamSkinShade, 38, 5, 202, 626, 12, 10, 182)], outlineW: 1.15, seed: 181
    });
    var palmR = PS.form(handGrp, 'Правая ладонь', cp([[392, 582], [402, 602], [396, 622], [376, 634], [350, 630], [336, 614], [346, 594], [368, 580]]), st.tamSkin, st, {
        shades: [SB(st.tamSkinLight, 34, 4, 380, 594, 10, 12, 183), SB(st.tamSkinShade, 40, 5, 356, 624, 12, 10, 184)], outlineW: 1.15, seed: 183
    });
    // пальцы левой руки, тянущиеся к центру (каждый со своим изгибом)
    var fingersL = [
        [[204, 594], [224, 592], [244, 598], [250, 604], [242, 608], [222, 604], [204, 603]],
        [[206, 604], [228, 605], [250, 612], [254, 618], [245, 622], [226, 617], [206, 613]],
        [[204, 614], [224, 617], [243, 624], [246, 630], [236, 633], [219, 627], [202, 622]],
        [[198, 622], [212, 628], [226, 636], [224, 642], [213, 640], [198, 634], [190, 628]]
    ];
    for (i = 0; i < fingersL.length; i++) {
        var fg = PS.form(handGrp, 'Палец левой ' + (i + 1), cp(fingersL[i]), st.tamSkin, st, {
            shades: [SB(st.tamSkinLight, 34, 2.4, fingersL[i][1][0], fingersL[i][1][1] - 1.5, 9, 3, 190 + i), SB(st.tamSkinShade, 30, 2.4, fingersL[i][2][0], fingersL[i][2][1] + 2.2, 9, 2.6, 196 + i)],
            outlineW: 1.0, seed: 190 + i
        });
    }
    var fingersR = [
        [[354, 592], [334, 592], [314, 598], [308, 604], [317, 608], [336, 604], [354, 602]],
        [[352, 603], [332, 605], [311, 612], [306, 618], [315, 622], [334, 617], [353, 613]],
        [[352, 614], [333, 617], [316, 624], [312, 630], [322, 633], [338, 627], [354, 622]],
        [[360, 622], [346, 628], [333, 636], [336, 642], [347, 640], [360, 634], [368, 628]]
    ];
    for (i = 0; i < fingersR.length; i++) {
        var fgr = PS.form(handGrp, 'Палец правой ' + (i + 1), cp(fingersR[i]), st.tamSkin, st, {
            shades: [SB(st.tamSkinLight, 32, 2.4, fingersR[i][1][0], fingersR[i][1][1] - 1.5, 9, 3, 200 + i), SB(st.tamSkinShade, 32, 2.4, fingersR[i][2][0], fingersR[i][2][1] + 2.2, 9, 2.6, 206 + i)],
            outlineW: 1.0, seed: 200 + i
        });
    }
    // складки кожи и ногти (тонкие линии)
    var nails = PS.inkLayer(handGrp, 'Детали кистей');
    ln(nails, [[240, 599], [245, 601], [244, 606]], 0.65, st.tamSkinShade, 50, 211);
    ln(nails, [[242, 614], [247, 617], [243, 621]], 0.65, st.tamSkinShade, 50, 212);
    ln(nails, [[234, 626], [238, 629], [232, 631]], 0.65, st.tamSkinShade, 48, 213);
    ln(nails, [[318, 599], [313, 601], [314, 606]], 0.65, st.tamSkinShade, 50, 214);
    ln(nails, [[316, 614], [311, 617], [315, 621]], 0.65, st.tamSkinShade, 50, 215);
    ln(nails, [[324, 626], [320, 629], [326, 631]], 0.65, st.tamSkinShade, 48, 216);
    ln(nails, [[172, 600], [166, 612], [170, 624]], 0.75, st.tamSkinShade, 48, 217);
    ln(nails, [[388, 600], [394, 612], [390, 624]], 0.75, st.tamSkinShade, 48, 218);

    PS.log('T: neck');
    // шея
    var neck = PS.form(root, 'Шея', cp([[244, 242], [236, 282], [250, 312], [272, 322], [296, 312], [306, 282], [300, 242], [282, 264], [258, 264]]), st.tamSkin, st, {
        shades: [SB(st.tamSkinShade, 38, 7, 288, 294, 14, 22, 221), SB(st.tamSkinLight, 26, 5, 254, 286, 10, 18, 222), SB(st.tamSkinShade, 28, 4, 266, 278, 26, 6, 223)],
        outlineW: 1.05, outlineOp: 66, seed: 221
    });
    ln(neck.ink, [[248, 300], [262, 308], [282, 303]], 0.8, st.tamSkinShade, 38, 224);

    PS.log('T: scarf tails');
    // концы платка на груди
    var tailL = PS.form(root, 'Платок · левый конец', cp([[248, 276], [220, 304], [200, 352], [212, 394], [236, 368], [252, 322], [254, 284]]), st.tamScarf, st, {
        shades: [SB(st.tamScarfLight, 38, 7, 222, 324, 14, 34, 231), SB(st.tamScarfShade, 38, 7, 228, 376, 16, 20, 232)], outlineW: 1.35, seed: 231
    });
    ln(tailL.ink, [[210, 366], [224, 378], [236, 358], [246, 344]], 0.75, st.tamTrim, 85, 233);
    ln(tailL.ink, [[230, 300], [220, 330], [210, 352]], 0.75, st.tamScarfShade, 42, 234);
    var tailR = PS.form(root, 'Платок · правый конец', cp([[280, 278], [306, 302], [332, 346], [326, 390], [300, 370], [282, 326], [274, 286]]), st.tamScarf, st, {
        shades: [SB(st.tamScarfLight, 34, 6, 296, 320, 12, 32, 235), SB(st.tamScarfShade, 40, 7, 314, 368, 14, 22, 236)], outlineW: 1.35, seed: 235
    });
    ln(tailR.ink, [[332, 350], [318, 370], [300, 362], [286, 338]], 0.75, st.tamTrim, 85, 237);
    ln(tailR.ink, [[298, 298], [310, 326], [322, 352]], 0.75, st.tamScarfShade, 42, 238);

    PS.log('T: head');
    // ---- голова
    PS.log('T: ears');
    // уши и серьги
    var earL = PS.form(root, 'Левое ухо', cp([[198, 162], [186, 154], [178, 166], [180, 188], [190, 202], [200, 196], [202, 178]]), st.tamSkin, st, {
        shades: [SB(st.tamSkinShade, 34, 4, 188, 180, 6, 12, 241), SB(st.tamSkinLight, 26, 3, 194, 166, 4, 7, 242)], outlineW: 1.2, seed: 241
    });
    ln(earL.ink, [[190, 166], [186, 176], [188, 188], [194, 194]], 0.9, st.tamSkinShade, 62, 243);
    var earR = PS.form(root, 'Правое ухо', cp([[324, 160], [336, 152], [344, 164], [342, 186], [332, 200], [322, 194], [320, 176]]), st.tamSkin, st, {
        shades: [SB(st.tamSkinShade, 38, 4, 334, 178, 6, 12, 244), SB(st.tamSkinLight, 22, 3, 328, 164, 4, 7, 245)], outlineW: 1.2, seed: 244
    });
    ln(earR.ink, [[332, 164], [336, 174], [334, 186], [328, 192]], 0.9, st.tamSkinShade, 62, 246);
    // серьги-капли
    gs = PS.sub(root, 'Серьги');
    l = PS.inkLayer(gs, 'Золотые серьги');
    for (i = 0; i < 2; i++) {
        var ex = i === 0 ? 188 : 332, ey = i === 0 ? 200 : 198;
        ln(l, [[ex, ey], [ex + (i === 0 ? -2 : 2), ey + 9], [ex + (i === 0 ? -4 : 4), ey + 16]], 1.0, st.giaTrim, 88, 250 + i);
        var drop = PS.form(gs, 'Подвеска ' + (i + 1), cp([[ex - 4 + (i === 0 ? -2 : 2), ey + 18], [ex + (i === 0 ? -2 : 2), ey + 14], [ex + 4 + (i === 0 ? -2 : 2), ey + 18], [ex + 2 + (i === 0 ? -2 : 2), ey + 26], [ex + (i === 0 ? -2 : 2), ey + 30], [ex - 3 + (i === 0 ? -2 : 2), ey + 25]]), st.tamTrim, st, {
            shades: [SB(st.giaTrimLight, 55, 2, ex + 1 + (i === 0 ? -2 : 2), ey + 19, 2.4, 3, 252 + i), SB('#8A6A38', 32, 2, ex + 2 + (i === 0 ? -2 : 2), ey + 26, 2.4, 3, 254 + i)],
            outlineW: 0.8, outlineOp: 70, seed: 252 + i
        });
    }

    PS.log('T: face');
    // лицо
    var face = PS.form(root, 'Лицо', cp([[206, 112], [234, 100], [264, 96], [292, 102], [316, 120], [326, 150], [326, 184], [316, 214], [298, 238], [274, 250], [250, 248], [226, 238], [208, 218], [196, 192], [194, 160], [196, 132]]), st.tamSkin, st, {
        shades: [
            SB(st.tamSkinShade, 34, 11, 306, 208, 20, 38, 261), SB(st.tamSkinLight, 42, 11, 244, 122, 34, 18, 262),
            SB(st.tamSkinLight, 34, 8, 214, 174, 17, 19, 263), SB(st.tamCheek, 24, 8, 210, 196, 20, 13, 264),
            SB(st.tamCheek, 18, 8, 304, 192, 17, 12, 265), SB(st.tamSkinShade, 20, 6, 232, 160, 21, 9, 266),
            SB(st.tamSkinShade, 20, 6, 292, 158, 20, 9, 267), SB(st.tamSkinShade, 22, 7, 262, 130, 48, 8, 268),
            SB(st.tamSkinShade, 18, 6, 264, 238, 20, 8, 269), SB(st.tamSkinLight, 26, 6, 263, 226, 12, 8, 270)
        ],
        outlineW: LW, seed: 261
    });
    ln(face.ink, [[220, 134], [242, 128], [264, 128]], 0.8, st.tamSkinShade, 38, 271);
    ln(face.ink, [[268, 127], [290, 126], [308, 132]], 0.8, st.tamSkinShade, 36, 272);
    ln(face.ink, [[228, 141], [250, 137], [278, 138]], 0.7, st.tamSkinShade, 28, 273);
    ln(face.ink, [[212, 184], [204, 196], [206, 210]], 0.85, st.tamSkinShade, 44, 274);
    ln(face.ink, [[314, 182], [322, 194], [320, 208]], 0.85, st.tamSkinShade, 44, 275);
    ln(face.ink, [[248, 242], [264, 247], [282, 241]], 0.8, st.tamSkinShade, 36, 276);
    // морщинки у глаз
    ln(face.ink, [[206, 168], [197, 164]], 0.75, st.tamSkinShade, 48, 277);
    ln(face.ink, [[205, 173], [196, 175]], 0.75, st.tamSkinShade, 46, 278);
    ln(face.ink, [[206, 178], [198, 184]], 0.75, st.tamSkinShade, 42, 279);
    ln(face.ink, [[316, 164], [325, 160]], 0.75, st.tamSkinShade, 48, 280);
    ln(face.ink, [[317, 170], [327, 171]], 0.75, st.tamSkinShade, 46, 281);
    ln(face.ink, [[316, 176], [324, 181]], 0.75, st.tamSkinShade, 42, 282);

    PS.log('T: eyes');
    // глаза
    st.tamEyeIris = '6A523E'; st.tamEyeIrisLight = '9A7A5C';
    var sclL = PS.form(root, 'Левый глаз · белок', cp([[214, 164], [222, 159], [234, 158], [243, 164], [236, 170], [223, 171]]), '#F4EDE3', st, {
        shades: [SB('#B9AEA2', 22, 2.5, 229, 160, 13, 3.5, 291), SB('#FFFFFF', 30, 2, 228, 168, 9, 2.5, 292)], outlineW: 0, seed: 291
    });
    var sclR = PS.form(root, 'Правый глаз · белок', cp([[274, 162], [283, 157], [296, 157], [305, 163], [299, 169], [285, 170]]), '#F4EDE3', st, {
        shades: [SB('#B9AEA2', 22, 2.5, 289, 159, 12, 3.5, 293), SB('#FFFFFF', 28, 2, 289, 167, 9, 2.5, 294)], outlineW: 0, seed: 293
    });
    function eyeIris(name, cx, cy, r, seed) {
        var grp = PS.sub(root, name);
        var ir = PS.form(grp, 'Радужка', cp([[cx - r, cy], [cx - r * 0.7, cy - r * 0.8], [cx, cy - r * 1.02], [cx + r * 0.7, cy - r * 0.8], [cx + r, cy], [cx + r * 0.72, cy + r * 0.8], [cx, cy + r], [cx - r * 0.72, cy + r * 0.8]]), st.tamEyeIris, st, {
            shades: [SB('#2E211C', 50, 2.2, cx + 0.1, cy - r * 0.5, r * 0.9, r * 0.34, seed), SB(st.tamEyeIrisLight, 45, 2, cx - r * 0.2, cy + r * 0.48, r * 0.55, r * 0.32, seed + 1)], outlineW: 0.75, outlineOp: 68, seed: seed
        });
        var pu = PS.inkLayer(grp, 'Зрачок');
        PS.fill(pu, cp(PS.blob(cx + 0.15, cy - 0.15, r * 0.44, r * 0.48, seed + 2, 8, 0.05)), '#241917', 96, 0.25);
        var hl = PS.inkLayer(grp, 'Блик');
        PS.fill(hl, cp(PS.blob(cx - r * 0.3, cy - r * 0.36, r * 0.2, r * 0.22, seed + 3, 7, 0.08)), '#FFF9EF', 88, 0.4);
    }
    eyeIris('Левый глаз · радужка', 230, 164.2, 5.8, 301);
    eyeIris('Правый глаз · радужка', 292, 162.6, 5.8, 311);
    PS.log('T: eyelids');
    // веки
    gs = PS.sub(root, 'Веки');
    l = PS.inkLayer(gs, 'Линии век');
    ln(l, [[211, 164], [220, 158], [234, 157], [245, 164]], 1.6, st.ink, 92, 321);
    ln(l, [[272, 162], [282, 156], [296, 156], [307, 163]], 1.6, st.ink, 92, 322);
    ln(l, [[208, 162], [213, 157], [219, 155]], 1.0, st.ink, 82, 323);
    ln(l, [[307, 161], [302, 155], [297, 153]], 1.0, st.ink, 82, 324);
    ln(l, [[216, 170], [228, 173], [240, 169]], 0.8, st.ink, 50, 325);
    ln(l, [[277, 169], [290, 172], [302, 168]], 0.8, st.ink, 50, 326);
    ln(l, [[212, 152], [226, 147], [243, 152]], 0.8, st.tamSkinShade, 50, 327);
    ln(l, [[274, 150], [289, 146], [304, 151]], 0.8, st.tamSkinShade, 50, 328);
    PS.log('T: brows');
    // брови (седые, мягкие)
    gs = PS.sub(root, 'Брови');
    var browL = PS.form(gs, 'Левая бровь', cp([[204, 144], [214, 135], [230, 131], [246, 136], [250, 142], [238, 140], [224, 138], [210, 147]]), st.tamHair, st, {
        shades: [SB(st.tamHairLight, 40, 2.5, 224, 136, 13, 3, 331), SB(st.tamHairShade, 34, 2.5, 236, 142, 10, 3, 332)], outlineW: 0.8, outlineOp: 45, seed: 331
    });
    ln(browL.ink, [[212, 140], [224, 133], [238, 136]], 0.65, st.tamHairLight, 55, 333);
    ln(browL.ink, [[218, 142], [230, 138]], 0.6, st.tamHairLight, 45, 334);
    var browR = PS.form(gs, 'Правая бровь', cp([[270, 142], [274, 136], [288, 130], [304, 132], [316, 141], [310, 145], [296, 138], [282, 138], [272, 144]]), st.tamHair, st, {
        shades: [SB(st.tamHairLight, 38, 2.5, 288, 133, 12, 3, 335), SB(st.tamHairShade, 34, 2.5, 302, 139, 10, 3, 336)], outlineW: 0.8, outlineOp: 45, seed: 335
    });
    ln(browR.ink, [[282, 134], [296, 132], [308, 138]], 0.65, st.tamHairLight, 55, 337);
    ln(browR.ink, [[290, 137], [302, 137]], 0.6, st.tamHairLight, 45, 338);

    PS.log('T: nose');
    // нос
    gs = PS.sub(root, 'Нос');
    var noseBase = PS.base(gs, 'Форма', PS.smooth(cp([[256, 160], [260, 172], [266, 186], [276, 198], [278, 208], [270, 214], [258, 216], [248, 210], [246, 200], [252, 188], [254, 174]]), true, 8), st.tamSkin);
    PS.softBlob(gs, 'Свет на переносице', ox + 260, oy + 178, 5.5, 20, st.tamSkinLight, 42, 4, 341);
    PS.softBlob(gs, 'Тень под кончиком', ox + 266, oy + 210, 14, 6, st.tamSkinShade, 28, 3.5, 342);
    PS.softBlob(gs, 'Тень справа', ox + 275, oy + 194, 5, 14, st.tamSkinShade, 22, 4, 343);
    PS.softBlob(gs, 'Блик', ox + 266, oy + 198, 4.2, 3.2, '#FFF0DC', 46, 2, 344);
    var nl = PS.inkLayer(gs, 'Линии носа');
    ln(nl, [[254, 164], [255, 178], [258, 188]], 0.9, st.ink, 45, 345);
    ln(nl, [[252, 206], [258, 213], [268, 215], [277, 208], [278, 198]], 1.35, st.ink, 84, 346);
    ln(nl, [[253, 209], [259, 205], [264, 206]], 1.1, st.ink, 76, 347);
    ln(nl, [[269, 208], [274, 204], [277, 203]], 1.05, st.ink, 72, 348);
    // носогубные складки
    ln(nl, [[240, 198], [234, 210], [238, 222]], 0.85, st.tamSkinShade, 48, 349);
    ln(nl, [[286, 194], [293, 206], [290, 218]], 0.85, st.tamSkinShade, 48, 350);

    PS.log('T: mouth');
    // рот — мягкая улыбка
    gs = PS.sub(root, 'Рот');
    var lip = PS.form(gs, 'Губы', cp([[238, 224], [248, 228], [260, 231], [274, 227], [288, 220], [280, 232], [266, 238], [250, 236]]), st.tamLip, st, {
        shades: [SB(st.tamSkinLight, 36, 2.2, 258, 234, 12, 2.6, 361), SB('#7A4444', 28, 2.4, 280, 228, 8, 4, 362)], outlineW: 0, seed: 361
    });
    l = PS.inkLayer(gs, 'Линия губ');
    ln(l, [[235, 223], [246, 226], [260, 228], [276, 224], [292, 219]], 1.3, st.ink, 80, 363);
    ln(l, [[245, 232], [258, 237], [274, 234], [283, 228]], 0.75, st.ink, 48, 364);
    ln(l, [[231, 219], [226, 223], [228, 229]], 0.8, st.tamSkinShade, 58, 365);
    ln(l, [[295, 215], [299, 219], [296, 225]], 0.8, st.tamSkinShade, 58, 366);

    PS.log('T: curls');
    // седые кудряшки у висков
    var curlCols = [st.tamHair, st.tamHairShade, st.tamHairLight];
    var curls = [[[197, 174, 10, 8]], [[194, 190, 8, 7]], [[200, 202, 7, 6]], [[326, 172, 9, 8]], [[330, 188, 8, 7]], [[324, 200, 7, 6]]];
    for (i = 0; i < curls.length; i++) {
        var cxx = curls[i][0][0], cyy = curls[i][0][1], crx = curls[i][0][2], cry = curls[i][0][3];
        var cg = PS.form(root, 'Кудряшка ' + (i + 1), cp([[cxx - crx, cyy], [cxx - crx * 0.6, cyy - cry], [cxx + crx * 0.3, cyy - cry * 1.1], [cxx + crx, cyy - cry * 0.2], [cxx + crx * 0.7, cyy + cry], [cxx - crx * 0.2, cyy + cry * 0.9]]), curlCols[i % 3], st, {
            shades: [SB(st.tamHairLight, 42, 2.5, cxx - crx * 0.2, cyy - cry * 0.4, crx * 0.6, cry * 0.5, 370 + i), SB(st.tamHairShade, 34, 2.5, cxx + crx * 0.4, cyy + cry * 0.4, crx * 0.6, cry * 0.5, 376 + i)],
            outlineW: 1.05, outlineOp: 72, seed: 370 + i
        });
        ln(cg.ink, [[cxx - crx * 0.5, cyy + 1], [cxx - crx * 0.1, cyy - cry * 0.4], [cxx + crx * 0.4, cyy]], 0.75, st.tamHairShade, 62, 382 + i);
    }

    PS.log('T: scarf');
    // ---- платок на голове
    var scarfCtrl = [[196, 164], [190, 140], [198, 112], [216, 88], [244, 72], [274, 64], [304, 68], [330, 82], [350, 104], [358, 132], [354, 160], [340, 168], [328, 146], [310, 130], [286, 126], [260, 132], [234, 130], [212, 146], [204, 168]];
    var scarf = PS.form(root, 'Платок на голове', cp(scarfCtrl), st.tamScarf, st, {
        shades: [SB(st.tamScarfLight, 42, 13, 248, 94, 48, 26, 391), SB(st.tamScarfShade, 42, 11, 326, 142, 28, 26, 392),
                 SB(st.tamScarfShade, 28, 8, 264, 126, 58, 9, 393), SB(st.tamScarfLight, 26, 7, 212, 114, 20, 20, 394)],
        outlineW: LW, seed: 391
    });
    // складки платка
    ln(scarf.ink, [[210, 138], [222, 112], [248, 92], [280, 82]], 1.0, st.tamScarfShade, 46, 395);
    ln(scarf.ink, [[286, 82], [314, 92], [336, 114], [348, 140]], 1.0, st.tamScarfShade, 44, 396);
    ln(scarf.ink, [[226, 118], [252, 100], [286, 92], [316, 102]], 0.9, st.tamScarfLight, 44, 397);
    ln(scarf.ink, [[202, 152], [222, 128], [250, 112], [286, 108], [320, 118], [346, 150]], 0.85, st.tamScarfShade, 42, 398);
    PS.log('T: scarf pattern');
    // узор платка: мелкие цветочки и точки (все уникальны)
    gs = PS.sub(root, 'Узор платка');
    l = PS.inkLayer(gs, 'Цветочки');
    var sp = [[224, 104, 4.6, 5], [268, 88, 4.2, 5], [312, 100, 4.8, 5], [342, 126, 4.0, 5], [244, 124, 3.4, 5], [292, 120, 3.6, 5], [210, 138, 3.4, 5]];
    for (i = 0; i < sp.length; i++) {
        // пятилепестковый цветочек
        for (k = 0; k < sp[i][3]; k++) {
            var a = k * 6.283 / sp[i][3] + i * 0.4;
            PS.fill(l, cp(PS.blob(sp[i][0] + Math.cos(a) * sp[i][2], sp[i][1] + Math.sin(a) * sp[i][2] * 0.82, sp[i][2] * 0.52, sp[i][2] * 0.44, 400 + i * 7 + k, 7, 0.12)), st.tamScarfDot, 88, 0.25);
        }
        PS.dot(l, ox + sp[i][0], oy + sp[i][1], sp[i][2] * 0.36, st.tamTrim, 420 + i, 95);
    }
    for (i = 0; i < 10; i++) {
        var dxp = [216, 236, 258, 278, 300, 322, 340, 252, 286, 316][i], dyp = [132, 96, 112, 98, 108, 122, 144, 142, 134, 138][i];
        PS.dot(l, ox + dxp, oy + dyp, 1.6 + (i % 3) * 0.3, st.tamScarfDot, 430 + i, 78);
    }
    // золотая кайма по краю
    ln(scarf.ink, [[196, 158], [205, 141], [226, 127], [252, 124], [286, 121], [316, 127], [340, 144], [351, 160]], 0.9, st.tamTrim, 86, 441);
    ln(scarf.ink, [[201, 164], [211, 147], [230, 134], [254, 131], [286, 128], [314, 133], [336, 149], [346, 164]], 0.8, st.tamTrim, 70, 442);

    PS.log('T: knot');
    // узел платка под подбородком
    gs = PS.sub(root, 'Узел платка');
    var loopL = PS.form(gs, 'Левый бант', cp([[250, 258], [238, 252], [232, 264], [238, 278], [250, 280], [258, 270]]), st.tamScarf, st, {
        shades: [SB(st.tamScarfLight, 42, 3.5, 242, 260, 6, 6, 451), SB(st.tamScarfShade, 34, 3.5, 243, 274, 6, 5, 452)], outlineW: 1.25, seed: 451
    });
    var loopR = PS.form(gs, 'Правый бант', cp([[272, 256], [284, 248], [294, 256], [294, 272], [282, 280], [270, 272]]), st.tamScarf, st, {
        shades: [SB(st.tamScarfLight, 40, 3.5, 282, 256, 6, 6, 453), SB(st.tamScarfShade, 36, 3.5, 286, 270, 6, 5, 454)], outlineW: 1.25, seed: 453
    });
    var knot = PS.form(gs, 'Узелок', cp([[258, 258], [266, 252], [276, 258], [278, 270], [270, 279], [258, 276], [252, 266]]), st.tamScarfLight, st, {
        shades: [SB(st.tamScarfLight, 45, 2.5, 261, 259, 5, 4, 455), SB(st.tamScarfShade, 42, 3, 273, 272, 5, 5, 456)], outlineW: 1.25, seed: 455
    });

    return root;
}


PS.logName = "C:/Games/hachapuri/art-source/photoshop/asset_tamara_log.txt";
var lf = new File(PS.logName); lf.encoding='UTF-8'; lf.open('w'); lf.writeln('start'); lf.close();
try {
  PS.init(); PS.SCALE = 2; app.preferences.numberOfHistoryStates = 2;
  PS.newPage(520, 920, 'Тамара');
  var root = PS.group('Тамара');
  var t0 = new Date().getTime();
  drawTamara(root, 0, 0, STYLE_DAY);
  PS.log('drawn ' + ((new Date().getTime() - t0) / 1000) + 's');
  PS.saveAsset('C:/Games/hachapuri/art-source/photoshop/out/tamara.psd', 'C:/Games/hachapuri/art-source/photoshop/out/tamara.png');
  PS.log('OK ' + ((new Date().getTime() - t0) / 1000) + 's');
} catch(e) { PS.log('ERROR: ' + e.message + ' line ' + e.line); }
