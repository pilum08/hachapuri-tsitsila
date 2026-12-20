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
    var dense = (opts.smooth === false || ctrl.length < 3 || ctrl.length > 30) ? ctrl : PS.smooth(ctrl, closed, opts.steps || 10);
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

// Маска группы по выделению (Photoshop: Layer Mask → Reveal Selection)
PS.maskGroupBySelection = function (group, poly) {
    PS.doc.activeLayer = group;
    PS.doc.selection.select(PS.P(poly), SelectionType.REPLACE, 0.3, true);
    var d = new ActionDescriptor();
    d.putClass(charIDToTypeID('Nw  '), charIDToTypeID('Chnl'));
    var ref = new ActionReference();
    ref.putEnumerated(charIDToTypeID('Chnl'), charIDToTypeID('Chnl'), charIDToTypeID('Msk '));
    d.putReference(charIDToTypeID('At  '), ref);
    d.putEnumerated(charIDToTypeID('Usng'), charIDToTypeID('UsrM'), charIDToTypeID('RvlS'));
    executeAction(charIDToTypeID('Mk  '), d, DialogModes.NO);
    PS.doc.selection.deselect();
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
    board: 'C79D6F', boardShade: '99724E', boardLight: 'EACBA3',
    leaf: '6E9064', leafDark: '51734E', leafLight: 'A1BC93',
    steam: 'FFFFFF'
};

// =====================================================================
//  Уголок зала для стиля «Тифлисские открытки».
//  Арочное окно, шторы, кошечка на подоконнике, столик с кувшином,
//  лоза с гранатами, лампа. Тонкая линия, гладкие переходы, Photoshop.
// =====================================================================
function drawInterior(parent, ox, oy, st) {
    var root = PS.sub(parent, 'Уголок зала');
    var LW = st.lw;
    function cp(pts) { return PS.shift(pts, ox, oy); }
    function bl(cx, cy, rx, ry, seed, irr) { return PS.blob(ox + cx, oy + cy, rx, ry, seed, 9, irr === undefined ? 0.035 : irr); }
    function SB(hex, op, feather, cx, cy, rx, ry, seed) {
        return { name: 'Тон', pts: bl(cx, cy, rx, ry, seed), noSmooth: true, hex: hex, op: op, feather: feather };
    }
    function ln(layer, pts, width, hex, opacity, seed, closed, feather) {
        PS.stroke(layer, cp(pts), width, hex, { seed: seed || 1, opacity: opacity === undefined ? st.inkOp : opacity, feather: feather === undefined ? 0.18 : feather, closed: !!closed, taper: !closed, variation: 0.14 });
    }
    var gs, g, l, i, k;
    PS.log('I: start');

    // ---- стена
    var wall = PS.form(root, 'Стена', cp([[-20, -10], [740, -10], [740, 410], [-20, 410]]), st.wall, st, {
        shades: [SB(st.wallLight, 42, 44, 220, 150, 230, 190, 2), SB(st.wallShade, 30, 42, 630, 210, 150, 180, 3),
                 SB(st.wallShade, 26, 30, 360, -10, 400, 70, 4), SB('#F2C98D', 30, 26, 548, 96, 100, 80, 5),
                 SB(st.wallLight, 30, 30, 70, 330, 130, 80, 6), SB(st.wallShade, 18, 24, 10, 200, 90, 160, 7)],
        outlineW: 0, seed: 1
    });
    // тонкий орнаментальный поясок на стене (ручная линия)
    gs = PS.sub(root, 'Роспись стены');
    l = PS.inkLayer(gs, 'Тонкий орнамент');
    var belt = [];
    for (i = 0; i <= 14; i++) { var tt = i / 14; belt.push([388 + tt * 330, 64 + 4.5 * Math.sin(tt * 18) + 2 * Math.sin(tt * 31 + 1)]); }
    PS.stroke(l, cp(belt), 0.75, st.inkSoft, { seed: 10, opacity: 34, variation: 0.25 });
    PS.log('I: wall');

    // ---- панель-вайнскот внизу
    var wains = PS.form(root, 'Панель-вайнскот', cp([[-20, 366], [70, 356], [170, 362], [280, 352], [390, 360], [500, 350], [610, 358], [740, 350], [740, 412], [-20, 412]]), st.wainscot, st, {
        shades: [SB(st.wainscotShade, 38, 20, 360, 388, 380, 22, 11), SB(st.wainscotShade, 30, 18, 690, 380, 70, 30, 12), SB(st.wallLight, 22, 18, 90, 372, 90, 16, 13)],
        outlineW: 0, seed: 12
    });
    gs = PS.sub(root, 'Молдинг и роспись панели');
    l = PS.inkLayer(gs, 'Линии');
    ln(l, [[-10, 358], [80, 348], [176, 353], [286, 344], [396, 352], [506, 342], [616, 350], [730, 341]], 5.2, st.molding, 92, 14, false);
    ln(l, [[-10, 355], [80, 345], [176, 350], [286, 341], [396, 349], [506, 339], [616, 347], [730, 338]], 1.25, st.moldingLight, 68, 15, false);
    // вьющаяся ветвь по панели (все завитки и листочки разные)
    var vine2 = [];
    for (i = 0; i <= 22; i++) { var tw = i / 22; vine2.push([-10 + tw * 740, 382 + 5.5 * Math.sin(tw * 27) + 2.5 * Math.sin(tw * 11 + 1)]); }
    PS.stroke(l, cp(vine2), 0.95, st.trim, { seed: 16, opacity: 66, variation: 0.26 });
    var motifs = [[48, 378, 5.2, 0], [108, 386, 4.2, 1], [166, 376, 5.6, 2], [228, 388, 4.0, 0], [288, 376, 5.4, 1], [350, 386, 4.4, 2], [414, 376, 5.2, 0], [476, 386, 4.2, 1], [540, 376, 5.0, 2], [604, 386, 4.2, 0], [666, 376, 5.4, 1], [710, 384, 4.4, 2]];
    for (i = 0; i < motifs.length; i++) {
        var mx = motifs[i][0], my = motifs[i][1], mr = motifs[i][2], kind = motifs[i][3];
        if (kind === 0) {
            var sp = [];
            for (k = 0; k < 9; k++) { var an = k * 0.62 + i; sp.push([mx + Math.cos(an) * (mr + 2 - k * 0.55), my + Math.sin(an) * (mr + 2 - k * 0.55) * 0.8]); }
            PS.stroke(l, cp(sp), 0.8, st.trim, { seed: 20 + i, opacity: 72, variation: 0.2 });
        } else if (kind === 1) {
            PS.fill(l, cp(PS.leaf(mx - mr, my + 1, mx + mr, my - 2, 0.3, 30 + i)), st.trim, 64, 0.25);
            PS.stroke(l, cp([[mx - mr * 0.7, my + 1], [mx + mr * 0.7, my - 1]]), 0.55, st.molding, { seed: 40 + i, opacity: 55, variation: 0.1 });
        } else {
            PS.dot(l, ox + mx, oy + my, mr * 0.5, st.trim, 50 + i, 78);
            PS.stroke(l, cp([[mx + mr * 0.6, my], [mx + mr * 1.25, my - mr * 0.5]]), 0.7, st.trim, { seed: 60 + i, opacity: 62, variation: 0.15 });
        }
    }
    PS.log('I: wainscot');

    // ---- геометрия арок
    function archPts(cx, bottom, top, halfW) {
        var ctrl = [[cx - halfW, bottom], [cx - halfW - 2, bottom - (bottom - top) * 0.32], [cx - halfW * 0.9, top + (bottom - top) * 0.32],
                    [cx - halfW * 0.62, top + (bottom - top) * 0.12], [cx - halfW * 0.2, top], [cx + halfW * 0.22, top + (bottom - top) * 0.03],
                    [cx + halfW * 0.68, top + (bottom - top) * 0.2], [cx + halfW * 0.95, top + (bottom - top) * 0.42], [cx + halfW + 1, bottom - (bottom - top) * 0.3], [cx + halfW - 1, bottom]];
        var open = PS.smooth(ctrl, false, 7), extra = [];
        for (var q = 1; q <= 5; q++) { var t = q / 6; extra.push([cx + halfW - 1 - 2 * halfW * t, bottom + 3.2 * Math.sin(Math.PI * t) - 0.6 * Math.sin(3 * Math.PI * t)]); }
        return open.concat(extra);
    }
    var outerArch = archPts(214, 300, 38, 156);
    var innerArch = archPts(214, 282, 62, 128);

    // ---- окно: рама-арка
    var frameBase = PS.form(root, 'Окно · рама', outerArch, st.frame, st, {
        noSmooth: true,
        shades: [SB(st.frameLight, 38, 12, 120, 160, 70, 130, 71), SB(st.frameShade, 36, 12, 330, 230, 60, 100, 72),
                 SB(st.frameShade, 24, 8, 214, 312, 150, 14, 73), SB(st.frameLight, 28, 8, 190, 42, 80, 12, 74)],
        outlineW: 1.45, seed: 71
    });
    PS.log('I: window frame');

    // ---- вид из окна (рисуется поверх рамы, затем перекрывается ободом рамы)
    var glass = PS.form(root, 'Окно · небо', innerArch, st.glassSky, st, {
        noSmooth: true,
        shades: [SB(st.glassSkyShade, 34, 24, 214, 96, 150, 60, 81), SB(st.glassHorizon, 58, 22, 214, 252, 150, 46, 82),
                 SB('#FFF1CF', 46, 20, 272, 108, 56, 56, 83), SB(st.glassSkyShade, 22, 18, 98, 220, 36, 60, 84)],
        outlineW: 0, seed: 81
    });
    // солнце и облака
    gs = PS.sub(root, 'Окно · солнце и облака');
    var sun = PS.form(gs, 'Солнце', bl(284, 118, 25, 24, 85, 0.05), '#F5DDA6', st, {
        noSmooth: true, shades: [SB('#FFF1C9', 50, 8, 278, 111, 16, 14, 86), SB('#D9B776', 25, 8, 294, 134, 18, 12, 87)], outlineW: 0, seed: 85
    });
    l = PS.inkLayer(gs, 'Облака');
    PS.fill(l, cp(PS.blob(156, 128, 38, 15, 88, 9, 0.08)), st.cloud, 78, 3.2);
    PS.fill(l, cp(PS.blob(184, 118, 23, 13, 89, 9, 0.08)), st.cloud, 76, 3.0);
    PS.fill(l, cp(PS.blob(132, 122, 18, 9, 90, 8, 0.08)), st.cloud, 70, 2.6);
    PS.fill(l, cp(PS.blob(252, 160, 26, 10, 91, 9, 0.08)), st.cloud, 72, 2.6);
    PS.fill(l, cp(PS.blob(270, 152, 17, 9, 92, 8, 0.08)), st.cloud, 68, 2.4);
    PS.fill(l, cp(PS.blob(328, 140, 22, 9, 93, 9, 0.08)), st.cloud, 62, 2.6);
    // дальние горы
    var farRidge = PS.form(gs, 'Дальние горы', cp([[64, 246], [92, 204], [118, 220], [148, 174], [176, 198], [206, 162], [238, 192], [270, 210], [302, 176], [336, 198], [372, 184], [376, 312], [60, 312]]), st.mountainFar, st, {
        shades: [SB(st.mountainNear, 32, 16, 280, 240, 80, 50, 94), SB('#C9D7E4', 34, 12, 150, 200, 60, 40, 95), SB(st.glassHorizon, 26, 18, 200, 300, 150, 40, 96)], outlineW: 1.05, outlineOp: 55, seed: 94
    });
    // снежные шапки
    var snow = [[146, 174, 30, 30, 0], [206, 162, 30, 26, 1], [302, 176, 26, 25, 2], [92, 204, 16, 15, 3]];
    for (i = 0; i < snow.length; i++) {
        var px = snow[i][0], py = snow[i][1], ww = snow[i][2], hh = snow[i][3];
        var cap = PS.form(gs, 'Снег ' + (i + 1), cp([[px, py], [px + ww * 0.42, py + hh * 0.72], [px + ww * 0.14, py + hh * 0.58], [px - ww * 0.05, py + hh * 0.82], [px - ww * 0.24, py + hh * 0.6], [px - ww * 0.48, py + hh * 0.78]]), st.snow, st, {
            shades: [SB(st.mountainFar, 28, 5, px + ww * 0.1, py + hh * 0.58, ww * 0.3, hh * 0.22, 100 + i), SB('#FFFFFF', 36, 4, px - ww * 0.12, py + hh * 0.24, ww * 0.2, hh * 0.18, 105 + i)],
            outlineW: 0.9, outlineOp: 45, seed: 100 + i
        });
    }
    // ближние холмы и деревня
    var hills1 = PS.form(gs, 'Холмы дальние', cp([[60, 248], [112, 228], [172, 242], [236, 222], [300, 242], [356, 224], [378, 242], [378, 322], [58, 322]]), st.hillFar, st, {
        shades: [SB(st.hillNear, 32, 14, 300, 280, 80, 30, 111), SB('#B9CFAB', 34, 10, 160, 246, 70, 14, 112)], outlineW: 1.05, outlineOp: 55, seed: 111
    });
    var hills2 = PS.form(gs, 'Холмы ближние', cp([[58, 268], [128, 252], [210, 268], [290, 252], [378, 266], [378, 326], [58, 326]]), st.hillNear, st, {
        shades: [SB(st.tree, 32, 16, 290, 300, 90, 22, 113), SB('#9DB895', 30, 12, 140, 282, 70, 16, 114)], outlineW: 1.05, outlineOp: 52, seed: 113
    });
    // домики
    var houses = [[150, 254, 28, 22], [188, 248, 22, 20], [262, 250, 26, 20]];
    for (i = 0; i < houses.length; i++) {
        var hx = houses[i][0], hy = houses[i][1], hw = houses[i][2], hh = houses[i][3];
        PS.form(gs, 'Домик ' + (i + 1), cp([[hx, hy + hh], [hx - 1, hy + 2], [hx + hw * 0.5, hy - 4], [hx + hw + 1, hy + 2], [hx + hw, hy + hh]]), st.house, st, {
            shades: [SB('#C9B08F', 34, 5, hx + hw * 0.82, hy + hh * 0.7, hw * 0.24, hh * 0.34, 120 + i), SB('#FBF2E0', 32, 4, hx + hw * 0.25, hy + hh * 0.36, hw * 0.22, hh * 0.28, 125 + i)], outlineW: 0.9, outlineOp: 58, seed: 120 + i
        });
        PS.form(gs, 'Крыша ' + (i + 1), cp([[hx - 7, hy + 5], [hx + hw * 0.48, hy - 16], [hx + hw + 7, hy + 4], [hx + hw * 0.5, hy + 10]]), st.roof, st, {
            shades: [SB('#D27B64', 38, 4, hx + hw * 0.3, hy - 2, hw * 0.22, hh * 0.28, 130 + i), SB('#7A3A31', 34, 4, hx + hw * 0.78, hy + 6, hw * 0.18, hh * 0.24, 135 + i)], outlineW: 0.9, outlineOp: 58, seed: 130 + i
        });
        // оконце-точка
        PS.fill(gs.artLayers.add ? PS.inkLayer(gs, 'Окно домика ' + (i + 1)) : gs, cp(PS.blob(hx + hw * 0.45, hy + hh * 0.5, 2.4, 2.9, 140 + i, 7, 0.1)), '#6B5345', 62, 0.25);
    }
    // кипарисы
    var trees = [[226, 278, 34, 0.9], [122, 272, 27, 1.0], [314, 272, 30, 0.95], [176, 274, 22, 0.85]];
    for (i = 0; i < trees.length; i++) {
        var tx = trees[i][0], ty = trees[i][1], th = trees[i][2], ts = trees[i][3];
        PS.form(gs, 'Кипарис ' + (i + 1), cp([[tx, ty], [tx - 8 * ts, ty - th * 0.42], [tx - 2.4 * ts, ty - th * 0.85], [tx + 4 * ts, ty - th], [tx + 9 * ts, ty - th * 0.56], [tx + 10 * ts, ty - th * 0.18]]), st.tree, st, {
            shades: [SB('#7FA072', 36, 5, tx - 3 * ts, ty - th * 0.55, 4 * ts, th * 0.3, 150 + i), SB('#2E4B3E', 38, 5, tx + 6 * ts, ty - th * 0.28, 4 * ts, th * 0.3, 155 + i)], outlineW: 0.95, outlineOp: 58, seed: 150 + i
        });
    }
    // птицы
    l = PS.inkLayer(gs, 'Птицы');
    ln(l, [[164, 108], [172, 101], [176, 107], [183, 100], [190, 103]], 0.95, '#4B3940', 62, 160);
    ln(l, [[194, 96], [199, 91], [202, 95], [207, 90], [212, 92]], 0.85, '#4B3940', 56, 161);
    ln(l, [[228, 104], [234, 99], [238, 103], [244, 97], [250, 100]], 0.85, '#4B3940', 52, 162);
    // маска группы «вид из окна» строго по арочному стеклу (Photoshop Layer Mask)
    PS.maskGroupBySelection(gs, innerArch);
    PS.log('I: window view');

    // ---- тонкие линии поверх стекла: обводка, переплёт, резьба
    gs = PS.sub(root, 'Окно · тонкие линии рамы');
    l = PS.inkLayer(gs, 'Линии рамы');
    PS.stroke(l, innerArch, 1.3, st.ink, { seed: 175, opacity: 48, variation: 0.12, smooth: false, closed: true, taper: false });
    PS.stroke(l, PS.shift(innerArch, 0, -2.2), 1.05, st.frameLight, { seed: 184, opacity: 40, variation: 0.12, smooth: false, closed: true, taper: false });
    var mull = PS.smooth([[214, 64], [222, 110], [212, 158], [224, 204], [216, 246], [222, 282]], false, 10);
    PS.stroke(l, cp(mull), 8.5, st.frame, { seed: 176, opacity: 97, taper: false, variation: 0.15, feather: 0.18 });
    PS.stroke(l, cp(mull), 1.25, st.ink, { seed: 177, opacity: 55, taper: false, variation: 0.15, feather: 0.18 });
    PS.stroke(l, PS.shift(mull, -2.2, 0), 1.25, st.frameLight, { seed: 178, opacity: 62, taper: false, variation: 0.15, feather: 0.18 });
    PS.stroke(l, PS.shift(mull, 2.2, 0), 0.9, st.frameShade, { seed: 179, opacity: 45, taper: false, variation: 0.15, feather: 0.18 });
    // резной орнамент на раме: три разных завитка
    ln(l, [[160, 74], [176, 62], [196, 66], [206, 78]], 1.15, st.frameLight, 68, 180);
    ln(l, [[232, 66], [252, 62], [270, 72], [276, 88]], 1.1, st.frameLight, 64, 181);
    ln(l, [[84, 206], [90, 188], [102, 178], [114, 184]], 1.0, st.frameLight, 56, 182);
    ln(l, [[316, 178], [330, 190], [336, 208], [330, 220]], 1.0, st.frameShade, 54, 183);
    ln(l, [[120, 52], [150, 42], [184, 38]], 1.4, st.frameLight, 52, 184, false, 1.4);
    // лёгкие тени и блики на самой раме
    ln(l, [[66, 210], [72, 160], [90, 116]], 2.2, st.frameLight, 36, 185, false, 2.0);
    ln(l, [[322, 268], [340, 244], [352, 214]], 1.8, st.frameShade, 34, 186, false, 1.8);
    PS.log('I: window frame done');

    // ---- подоконник
    gs = PS.sub(root, 'Подоконник · тень');
    l = PS.inkLayer(gs, 'Тень на стене');
    PS.fill(l, cp(PS.blob(220, 332, 176, 14, 191, 9, 0.04)), st.wallShade, 32, 8);
    var sill = PS.form(root, 'Подоконник', cp([[40, 296], [112, 290], [206, 294], [292, 288], [358, 294], [358, 310], [284, 322], [206, 326], [112, 322], [38, 314]]), st.sill, st, {
        shades: [SB(st.sillLight, 44, 8, 142, 304, 80, 7, 192), SB(st.sillShade, 36, 9, 318, 312, 40, 12, 193), SB(st.sillShade, 26, 6, 204, 326, 120, 6, 194)],
        outlineW: 1.45, seed: 192
    });
    ln(sill.ink, [[70, 306], [140, 302], [220, 306], [292, 300], [334, 302]], 0.95, st.sillLight, 60, 195);
    ln(sill.ink, [[92, 316], [170, 314], [246, 318], [312, 312]], 0.85, st.sillShade, 48, 196);
    PS.log('I: sill');

    // ---- шторы
    gs = PS.sub(root, 'Шторы');
    // левая штора
    var curL = PS.form(gs, 'Левая штора', cp([[24, 34], [70, 34], [94, 58], [92, 122], [82, 184], [90, 236], [72, 278], [28, 302], [4, 280], [26, 232], [22, 172], [10, 104], [6, 56]]), st.curtain, st, {
        shades: [SB(st.curtainShade, 40, 10, 28, 176, 16, 110, 201), SB(st.curtainLight, 36, 10, 56, 74, 22, 40, 202),
                 SB(st.curtainShade, 38, 8, 58, 258, 22, 34, 203), SB(st.curtainLight, 28, 8, 76, 122, 12, 46, 204)],
        outlineW: 1.45, seed: 201
    });
    ln(curL.ink, [[34, 58], [26, 122], [36, 188], [46, 238]], 1.05, st.curtainShade, 52, 205);
    ln(curL.ink, [[58, 54], [52, 124], [62, 188], [58, 228]], 1.0, st.curtainShade, 48, 206);
    ln(curL.ink, [[78, 72], [74, 132], [76, 194], [68, 238]], 0.95, st.curtainShade, 44, 207);
    ln(curL.ink, [[42, 66], [34, 130], [44, 192]], 1.5, st.curtainLight, 45, 208, false, 1.6);
    ln(curL.ink, [[66, 60], [60, 128], [68, 186]], 1.3, st.curtainLight, 40, 209, false, 1.4);
    // золотая кайма по внутреннему краю
    ln(curL.ink, [[70, 38], [93, 62], [91, 124], [81, 184], [89, 236], [73, 274]], 1.35, st.trim, 86, 210);
    // подхват и кисть
    var tieL = PS.form(gs, 'Подхват левый', cp([[20, 224], [50, 238], [88, 222], [92, 232], [52, 248], [18, 234]]), st.trim, st, {
        shades: [SB(st.trimLight, 48, 3.5, 40, 232, 20, 3.5, 211), SB('#8E6E3E', 34, 3.5, 68, 234, 18, 4, 212)], outlineW: 1.05, seed: 211
    });
    var tass1 = PS.form(gs, 'Кисть левая', cp([[48, 244], [62, 244], [70, 268], [64, 286], [52, 290], [42, 276], [42, 258]]), st.trim, st, {
        shades: [SB(st.trimLight, 44, 4, 56, 254, 6, 8, 213), SB('#8E6E3E', 34, 4, 60, 278, 6, 8, 214)], outlineW: 1.15, seed: 213
    });
    ln(tass1.ink, [[52, 258], [50, 282]], 0.8, '#8E6E3E', 62, 215);
    ln(tass1.ink, [[58, 256], [59, 284]], 0.8, '#8E6E3E', 62, 216);
    // правая штора
    var curR = PS.form(gs, 'Правая штора', cp([[390, 34], [350, 36], [326, 62], [328, 122], [336, 182], [326, 230], [342, 266], [382, 284], [408, 264], [384, 228], [390, 170], [402, 102], [406, 54]]), st.curtain, st, {
        shades: [SB(st.curtainShade, 40, 10, 392, 172, 16, 108, 221), SB(st.curtainLight, 34, 10, 362, 72, 20, 38, 222),
                 SB(st.curtainShade, 38, 8, 364, 244, 22, 30, 223), SB(st.curtainLight, 26, 8, 346, 120, 11, 44, 224)],
        outlineW: 1.45, seed: 221
    });
    ln(curR.ink, [[380, 58], [388, 120], [378, 184], [368, 226]], 1.05, st.curtainShade, 52, 225);
    ln(curR.ink, [[358, 56], [364, 122], [354, 184], [358, 222]], 1.0, st.curtainShade, 48, 226);
    ln(curR.ink, [[340, 74], [344, 132], [342, 190], [350, 232]], 0.95, st.curtainShade, 44, 227);
    ln(curR.ink, [[372, 64], [380, 128], [370, 186]], 1.4, st.curtainLight, 42, 228, false, 1.5);
    ln(curR.ink, [[350, 62], [356, 128], [348, 184]], 1.3, st.curtainLight, 38, 229, false, 1.3);
    ln(curR.ink, [[350, 40], [326, 64], [328, 124], [336, 182], [326, 230], [342, 264]], 1.35, st.trim, 86, 230);
    var tieR = PS.form(gs, 'Подхват правый', cp([[324, 224], [354, 236], [386, 220], [382, 232], [352, 246], [322, 234]]), st.trim, st, {
        shades: [SB(st.trimLight, 46, 3.5, 346, 230, 18, 3.5, 231), SB('#8E6E3E', 34, 3.5, 368, 232, 16, 4, 232)], outlineW: 1.05, seed: 231
    });
    var tass2 = PS.form(gs, 'Кисть правая', cp([[366, 242], [380, 242], [390, 266], [384, 282], [372, 286], [360, 272], [360, 254]]), st.trim, st, {
        shades: [SB(st.trimLight, 42, 4, 372, 252, 6, 8, 233), SB('#8E6E3E', 34, 4, 380, 274, 6, 8, 234)], outlineW: 1.15, seed: 233
    });
    ln(tass2.ink, [[372, 254], [372, 280]], 0.8, '#8E6E3E', 62, 235);
    ln(tass2.ink, [[378, 254], [381, 280]], 0.8, '#8E6E3E', 62, 236);
    // верхний сваг (ламбрекен)
    var swag = PS.form(gs, 'Ламбрекен', cp([[24, 30], [112, 20], [214, 28], [318, 18], [408, 30], [396, 66], [346, 82], [282, 70], [214, 90], [146, 72], [78, 84], [38, 62]]), st.curtain, st, {
        shades: [SB(st.curtainShade, 40, 10, 62, 54, 42, 26, 241), SB(st.curtainLight, 36, 9, 170, 34, 70, 20, 242),
                 SB(st.curtainShade, 38, 9, 268, 74, 52, 18, 243), SB(st.curtainLight, 32, 8, 326, 40, 40, 18, 244),
                 SB(st.curtainShade, 34, 8, 382, 56, 24, 22, 245), SB(st.curtainLight, 26, 7, 100, 46, 38, 14, 246)],
        outlineW: 1.45, seed: 241
    });
    ln(swag.ink, [[58, 38], [102, 48], [148, 42]], 1.1, st.curtainShade, 50, 247);
    ln(swag.ink, [[160, 56], [210, 68], [266, 58]], 1.1, st.curtainShade, 48, 248);
    ln(swag.ink, [[278, 56], [330, 62], [374, 48]], 1.05, st.curtainShade, 46, 249);
    ln(swag.ink, [[54, 44], [100, 54], [148, 48]], 1.3, st.curtainLight, 40, 250, false, 1.4);
    ln(swag.ink, [[164, 62], [214, 74], [268, 64]], 1.3, st.curtainLight, 38, 251, false, 1.4);
    ln(swag.ink, [[40, 62], [78, 82], [146, 70], [214, 88], [282, 68], [346, 80], [394, 64]], 1.35, st.trim, 86, 252);
    // золотая бахрома (каждая нить чуть отличается)
    for (i = 0; i < 13; i++) {
        var bxp = 46 + i * 28.2, byp = 68 + 12 * Math.sin(Math.PI * i / 12) + 2.5 * Math.sin(i * 1.7);
        ln(swag.ink, [[bxp, byp], [bxp + 2 * Math.sin(i * 1.3), byp + 10 + 2.5 * Math.sin(i * 2.1)]], 0.85, st.trim, 82, 260 + i);
        PS.dot(swag.ink, ox + bxp, oy + byp + 12 + 2 * Math.sin(i * 1.8), 1.7, st.trimLight, 280 + i, 86);
    }
    PS.log('I: curtains');

    // ---- кошечка на подоконнике
    drawCat(root, ox, oy, 292, 288, 0.96, st);
    PS.log('I: cat');

    // ---- лоза с гранатами на правой стене
    gs = PS.sub(root, 'Лоза с гранатами');
    l = PS.inkLayer(gs, 'Ветвь и листья');
    var vine = [[430, 84], [466, 68], [506, 84], [544, 64], [586, 84], [628, 66], [674, 86], [706, 74]];
    PS.stroke(l, cp(vine), 3.2, '#576A44', { seed: 301, opacity: 90, taper: false, variation: 0.24 });
    PS.stroke(l, cp(vine), 0.9, '#97A77A', { seed: 302, opacity: 58, taper: false, variation: 0.24 });
    var leafPos = [[452, 62, -0.8, 1.0], [492, 76, 0.65, 0.9], [528, 60, -0.55, 1.05], [566, 74, 0.7, 0.9], [604, 62, -0.6, 1.0], [644, 74, 0.6, 0.9], [684, 78, 0.4, 0.85], [696, 64, -0.5, 0.75]];
    for (i = 0; i < leafPos.length; i++) {
        var lx = leafPos[i][0], ly = leafPos[i][1], la = leafPos[i][2], ls = leafPos[i][3];
        var tipx = lx + Math.cos(la) * 23 * ls, tipy = ly + Math.sin(la) * 23 * ls;
        var leafPts = PS.leaf(lx, ly, tipx, tipy, 0.34, 310 + i);
        PS.fill(l, cp(leafPts), i % 3 === 0 ? st.leaf : (i % 3 === 1 ? st.leafDark : '#7C9A6E'), 88, 0.3);
        PS.stroke(l, cp([[lx, ly], [(lx + tipx) / 2 + 1, (ly + tipy) / 2 - 1], [tipx, tipy]]), 0.7, '#C2D4B2', { seed: 320 + i, opacity: 55, variation: 0.15 });
    }
    // два граната на ветви
    function pomegranate(name, cx, cy, r, seed, open) {
        var grp = PS.sub(gs, name);
        var crown = PS.form(grp, 'Коронка', cp([[cx - r * 0.22, cy - r * 0.86], [cx - r * 0.34, cy - r * 1.2], [cx - r * 0.1, cy - r * 1.07], [cx + r * 0.04, cy - r * 1.3],
                                                [cx + r * 0.16, cy - r * 1.05], [cx + r * 0.38, cy - r * 1.16], [cx + r * 0.26, cy - r * 0.84]]), st.roof, st, {
            shades: [SB('#D27B64', 38, 2.5, cx - r * 0.1, cy - r * 1.06, r * 0.2, r * 0.16, seed), SB('#6E352D', 34, 2.5, cx + r * 0.2, cy - r * 0.98, r * 0.2, r * 0.16, seed + 1)], outlineW: 1.1, seed: seed
        });
        var fruit = PS.form(grp, 'Плод', cp([[cx - r, cy - r * 0.12], [cx - r * 0.86, cy - r * 0.62], [cx - r * 0.36, cy - r * 0.92], [cx + r * 0.12, cy - r * 0.94],
                                              [cx + r * 0.72, cy - r * 0.74], [cx + r * 1.0, cy - r * 0.24], [cx + r * 0.92, cy + r * 0.36], [cx + r * 0.5, cy + r * 0.84],
                                              [cx - r * 0.06, cy + r * 0.98], [cx - r * 0.6, cy + r * 0.72], [cx - r * 0.92, cy + r * 0.28]]), st.roof, st, {
            shades: [SB('#D97F68', 44, r * 0.28, cx - r * 0.34, cy - r * 0.3, r * 0.54, r * 0.52, seed + 2), SB('#6F2D2B', 44, r * 0.3, cx + r * 0.48, cy + r * 0.34, r * 0.5, r * 0.52, seed + 3),
                     SB('#F2B39D', 36, r * 0.14, cx - r * 0.4, cy - r * 0.36, r * 0.18, r * 0.24, seed + 4), SB('#8B3B35', 26, r * 0.2, cx + r * 0.1, cy + r * 0.6, r * 0.56, r * 0.24, seed + 5)],
            outlineW: 1.35, seed: seed + 2
        });
        if (open) {
            // разлом с зёрнами
            PS.fill(fruit.ink, cp(PS.blob(cx + r * 0.12, cy + r * 0.04, r * 0.5, r * 0.56, seed + 6, 8, 0.1)), '#6E2A2C', 80, 1.0);
            var rnd = PS.rng(seed + 7);
            for (var s = 0; s < 14; s++) {
                var sa = rnd() * 6.283, sr = rnd() * 0.42;
                PS.dot(fruit.ink, ox + cx + r * 0.12 + Math.cos(sa) * r * sr, oy + cy + r * 0.04 + Math.sin(sa) * r * sr * 1.1, r * (0.07 + rnd() * 0.035), s % 3 === 0 ? '#D55B5F' : '#A63842', seed + 10 + s, 92);
            }
        }
    }
    pomegranate('Гранат 1', 544, 108, 19, 331, false);
    pomegranate('Гранат 2', 648, 106, 15, 341, true);
    PS.log('I: vine');

    // ---- настенная лампа
    gs = PS.sub(root, 'Лампа');
    l = PS.inkLayer(gs, 'Шнур');
    PS.stroke(l, cp([[556, -6], [552, 18], [558, 42], [555, 62]]), 1.45, st.ink, { seed: 351, opacity: 74, variation: 0.12 });
    var lampShade = PS.form(gs, 'Плафон', cp([[524, 78], [534, 62], [552, 55], [570, 62], [580, 78], [566, 88], [554, 86], [540, 88]]), '#6B4B3A', st, {
        shades: [SB('#94705A', 42, 5, 540, 66, 12, 8, 352), SB('#3D2A24', 40, 5, 568, 78, 10, 8, 353)], outlineW: 1.35, seed: 352
    });
    var lampGlow = PS.form(gs, 'Лампочка', cp(PS.blob(552, 88, 9, 7, 354, 8, 0.05)), '#F2C777', st, {
        noSmooth: true, shades: [SB('#FFF0C2', 55, 4, 549, 85, 5, 4, 355), SB('#C98F40', 32, 4, 557, 92, 5, 4, 356)], outlineW: 0.95, outlineOp: 55, seed: 354
    });
    ln(gs.artLayers.add ? PS.inkLayer(gs, 'Свет') : gs, [[534, 102], [548, 116], [554, 136]], 4.2, '#F8DC9B', 26, 357, false, 4.0);
    PS.log('I: lamp');

    // ---- столик, кувшин, бокал, половинка граната
    gs = PS.sub(root, 'Столик · тень');
    l = PS.inkLayer(gs, 'Тень под столиком');
    PS.fill(l, cp(PS.blob(574, 342, 136, 20, 361, 9, 0.04)), '#2F2027', 24, 9);
    // ножки-изгибы
    var legL = PS.form(root, 'Столик · левая ножка', cp([[470, 308], [452, 328], [448, 350], [462, 370], [476, 374], [480, 366], [464, 352], [464, 330], [478, 312]]), st.table, st, {
        shades: [SB(st.tableLight, 34, 4, 460, 334, 6, 20, 362), SB(st.tableShade, 36, 4, 470, 360, 8, 12, 363)], outlineW: 1.3, seed: 362
    });
    var legR = PS.form(root, 'Столик · правая ножка', cp([[660, 306], [676, 326], [682, 350], [670, 370], [654, 374], [650, 366], [666, 350], [664, 330], [650, 310]]), st.table, st, {
        shades: [SB(st.tableLight, 32, 4, 660, 332, 6, 20, 364), SB(st.tableShade, 38, 4, 670, 358, 8, 12, 365)], outlineW: 1.3, seed: 364
    });
    var tableTop = PS.form(root, 'Столик · столешница', cp([[446, 296], [512, 286], [602, 290], [694, 282], [708, 296], [686, 314], [598, 320], [506, 318], [440, 312]]), st.table, st, {
        shades: [SB(st.tableLight, 42, 9, 540, 294, 70, 5, 371), SB(st.tableShade, 38, 9, 660, 308, 44, 10, 372), SB(st.tableShade, 26, 6, 572, 320, 100, 5, 373)],
        outlineW: 1.45, seed: 371
    });
    ln(tableTop.ink, [[472, 300], [530, 296], [594, 300], [658, 292]], 0.9, st.tableLight, 55, 374);
    // кувшин
    gs = PS.sub(root, 'Кувшин');
    var handlePts = [[548, 208], [580, 196], [598, 218], [590, 252], [568, 268]];
    var hL = PS.inkLayer(gs, 'Ручка');
    PS.stroke(hL, cp(handlePts), 11.5, st.jug, { seed: 381, opacity: 96, variation: 0.18, taper: false });
    PS.stroke(hL, cp([[548, 208], [580, 196], [598, 218], [590, 252], [568, 268]]), 1.25, st.ink, { seed: 382, opacity: 62, variation: 0.14, taper: false });
    PS.stroke(hL, cp([[549, 205], [580, 193], [601, 216], [593, 252], [570, 271]]), 1.25, st.ink, { seed: 383, opacity: 56, variation: 0.14, taper: false });
    PS.stroke(hL, cp([[553, 208], [579, 199], [594, 219], [586, 250], [567, 263]]), 1.4, st.jugLight, { seed: 384, opacity: 44, variation: 0.15, taper: false });
    var jug = PS.form(gs, 'Кувшин', cp([[500, 168], [508, 184], [490, 202], [470, 232], [468, 264], [482, 292], [520, 304], [554, 296], [568, 268], [564, 234], [544, 204], [524, 186], [526, 166]]), st.jug, st, {
        shades: [SB(st.jugLight, 46, 10, 492, 232, 14, 40, 385), SB(st.jugShade, 44, 12, 548, 268, 24, 32, 386),
                 SB(st.jugShade, 30, 8, 512, 294, 40, 14, 387), SB('#F0B78C', 34, 8, 486, 272, 10, 24, 388)],
        outlineW: 1.45, seed: 385
    });
    var neck = PS.form(gs, 'Горлышко', cp([[494, 156], [510, 148], [524, 152], [532, 162], [524, 178], [502, 178]]), st.jug, st, {
        shades: [SB(st.jugLight, 42, 5, 504, 158, 8, 6, 389), SB(st.jugShade, 36, 5, 523, 172, 7, 6, 390)], outlineW: 1.35, seed: 389
    });
    // орнамент на кувшине: тонкие полосы и уникальные мотивы
    ln(jug.ink, [[476, 236], [500, 244], [532, 242], [558, 234]], 1.05, st.jugTrim, 82, 391);
    ln(jug.ink, [[474, 250], [504, 258], [538, 254], [562, 244]], 1.0, st.jugTrim, 80, 392);
    for (i = 0; i < 3; i++) {
        var dxp = [496, 516, 538][i], dyp = [268, 274, 266][i], drp = [5.2, 4.0, 4.6][i];
        PS.dot(jug.ink, ox + dxp, oy + dyp, drp, st.jugTrim, 393 + i, 82);
        ln(jug.ink, [[dxp - 8, dyp + 4], [dxp, dyp - 5], [dxp + 8, dyp + 3]], 0.85, st.jugTrim, 64, 397 + i);
    }
    ln(jug.ink, [[480, 282], [508, 290], [542, 286], [558, 274]], 0.9, st.jugShade, 52, 401);
    // бокал вина
    gs = PS.sub(root, 'Бокал вина');
    l = PS.inkLayer(gs, 'Ножка и основание');
    PS.stroke(l, cp([[628, 268], [627, 286], [629, 298]]), 2.7, st.glass, { seed: 411, opacity: 92, variation: 0.1, taper: false });
    PS.stroke(l, cp([[628, 268], [627, 286], [629, 298]]), 0.95, st.ink, { seed: 412, opacity: 62, variation: 0.1, taper: false });
    PS.fill(l, cp(PS.blob(629, 300, 17, 4.8, 413, 8, 0.05)), st.glass, 88, 0.3);
    PS.stroke(l, cp([[613, 302], [628, 305], [645, 300]]), 0.95, st.ink, { seed: 414, opacity: 58, variation: 0.1 });
    var bowl = PS.form(gs, 'Чаша', cp([[606, 208], [608, 234], [618, 258], [630, 268], [642, 260], [652, 238], [656, 208], [646, 202], [616, 202]]), st.glass, st, {
        shades: [SB('#FFFFFF', 42, 5, 616, 222, 6, 14, 415), SB(st.glassShade, 34, 5, 648, 244, 7, 14, 416), SB(st.glassShade, 26, 4, 630, 264, 14, 4, 417)],
        outlineW: 1.2, outlineOp: 72, seed: 415
    });
    var wine = PS.form(gs, 'Вино', cp([[607, 236], [612, 250], [622, 262], [631, 267], [642, 260], [650, 244], [653, 234], [638, 227], [620, 228]]), st.wine, st, {
        shades: [SB('#B24D63', 32, 5, 620, 242, 8, 10, 421), SB('#4A1728', 38, 5, 648, 252, 8, 10, 422), SB('#C88090', 28, 3, 628, 250, 5, 8, 423)],
        outlineW: 1.05, outlineOp: 65, seed: 421
    });
    PS.fill(wine.ink, cp(PS.blob(620, 242, 2.4, 7.5, 424, 7, 0.08, 0.2)), '#F2C3CE', 48, 0.9);
    PS.dot(wine.ink, ox + 633, oy + 258, 1.9, '#F5D5DC', 425, 62);
    ln(bowl.ink, [[613, 206], [616, 228], [624, 250]], 1.3, '#FFFFFF', 48, 426, false, 1.2);
    PS.dot(bowl.ink, ox + 610, oy + 206, 2.7, '#FBF8F1', 427, 58);
    // половинка граната на столике
    gs = PS.sub(root, 'Половинка граната');
    l = PS.inkLayer(gs, 'Тень');
    PS.fill(l, cp(PS.blob(676, 300, 20, 5, 431, 8, 0.06)), '#2F2027', 26, 3.5);
    var rind = PS.form(gs, 'Кожура', cp([[655, 286], [664, 274], [682, 272], [695, 282], [697, 294], [686, 302], [668, 302], [657, 296]]), '#B75A4C', st, {
        shades: [SB('#DD8B74', 40, 5, 665, 280, 9, 5, 432), SB('#7B3836', 36, 5, 690, 296, 8, 5, 433)], outlineW: 1.25, seed: 432
    });
    PS.fill(rind.ink, cp(PS.blob(676, 286, 14.5, 10, 434, 9, 0.06)), '#6C2A2C', 88, 0.5);
    var rndp = PS.rng(435);
    for (i = 0; i < 13; i++) {
        var pa = rndp() * 6.283, pr = rndp() * 0.72;
        PS.dot(rind.ink, ox + 676 + Math.cos(pa) * 11 * pr, oy + 286 + Math.sin(pa) * 7 * pr, 1.6 + rndp() * 0.9, i % 3 === 0 ? '#E07176' : (i % 3 === 1 ? '#B5404B' : '#982F3D'), 436 + i, 92);
    }
    PS.dot(rind.ink, ox + 670, oy + 283, 1.5, '#FFD8D8', 450, 70);
    PS.log('I: done');
    return root;
}

// ---- кошечка (естественные пропорции, тонкая линия)
function drawCat(parent, ox, oy, cx, baseY, sc, st) {
    var root = PS.sub(parent, 'Кошечка Цицила');
    var s = sc;
    function cp(pts) { return PS.shift(pts, ox, oy); }
    function bl(cx2, cy2, rx, ry, seed, irr) { return PS.blob(ox + cx2, oy + cy2, rx, ry, seed, 9, irr === undefined ? 0.04 : irr); }
    function SB(hex, op, feather, x, y, rx, ry, seed) {
        return { name: 'Тон', pts: bl(x, y, rx, ry, seed), noSmooth: true, hex: hex, op: op, feather: feather };
    }
    function ln(layer, pts, width, hex, opacity, seed, feather) {
        PS.stroke(layer, cp(pts), width, hex, { seed: seed || 1, opacity: opacity === undefined ? st.inkOp : opacity, feather: feather === undefined ? 0.18 : feather, taper: true, variation: 0.14 });
    }
    var gs, l, i;
    // тень
    gs = PS.sub(root, 'Тень на подоконнике');
    l = PS.inkLayer(gs, 'Мягкая тень');
    PS.fill(l, PS.shift(PS.blob(cx + 2 * s, baseY + 2 * s, 54 * s, 8 * s, 511, 9, 0.04), ox, oy), '2E2020', 30, 4);

    // хвост, обвивающий лапы
    gs = PS.sub(root, 'Хвост');
    l = PS.inkLayer(gs, 'Хвост');
    var tail = [[cx + 16 * s, baseY - 16 * s], [cx + 46 * s, baseY - 8 * s], [cx + 64 * s, baseY - 26 * s], [cx + 56 * s, baseY - 46 * s], [cx + 42 * s, baseY - 42 * s], [cx + 48 * s, baseY - 28 * s]];
    PS.stroke(l, cp(tail), 15.5 * s, st.catFur, { seed: 512, opacity: 96, variation: 0.18, taper: false });
    PS.stroke(l, cp(tail), 1.25, st.ink, { seed: 513, opacity: 76, variation: 0.12, taper: false });
    // контур хвоста сверху и снизу (две тонкие линии по краям вместо плотного)
    PS.stroke(l, cp(PS.shift(tail, 0, -7.8 * s)), 1.15, st.ink, { seed: 514, opacity: 70, variation: 0.12, taper: false });
    PS.stroke(l, cp(PS.shift(tail, 0, 7.8 * s)), 1.15, st.ink, { seed: 515, opacity: 70, variation: 0.12, taper: false });
    PS.stroke(l, cp(tail), 4.2 * s, st.catFurLight, { seed: 516, opacity: 55, variation: 0.2, taper: false, feather: 1.2 });
    ln(l, [[cx + 34 * s, baseY - 12 * s], [cx + 38 * s, baseY - 8 * s]], 2.6 * s, st.catStripe, 70, 517);
    ln(l, [[cx + 54 * s, baseY - 16 * s], [cx + 57 * s, baseY - 22 * s]], 2.6 * s, st.catStripe, 70, 518);
    ln(l, [[cx + 63 * s, baseY - 34 * s], [cx + 58 * s, baseY - 36 * s]], 2.4 * s, st.catStripe, 68, 519);
    ln(l, [[cx + 47 * s, baseY - 45 * s], [cx + 46 * s, baseY - 39 * s]], 2.2 * s, st.catStripe, 64, 520);

    // тело
    var body = PS.form(root, 'Туловище', cp([[cx - 32 * s, baseY - 4 * s], [cx - 28 * s, baseY - 38 * s], [cx - 14 * s, baseY - 56 * s], [cx + 12 * s, baseY - 56 * s],
                                               [cx + 30 * s, baseY - 36 * s], [cx + 34 * s, baseY - 5 * s], [cx + 4 * s, baseY + 1 * s]]), st.catFur, st, {
        shades: [SB(st.catFurShade, 38, 8, cx + 20 * s, baseY - 20 * s, 16 * s, 26 * s, 521), SB(st.catFurLight, 42, 7, cx - 18 * s, baseY - 34 * s, 12 * s, 20 * s, 522),
                 SB(st.catFurShade, 28, 6, cx + 4 * s, baseY - 2 * s, 24 * s, 7 * s, 523)],
        outlineW: 1.45, seed: 521
    });
    var chest = PS.form(root, 'Грудка', cp([[cx - 13 * s, baseY - 5 * s], [cx - 12 * s, baseY - 30 * s], [cx - 1 * s, baseY - 39 * s], [cx + 11 * s, baseY - 30 * s], [cx + 12 * s, baseY - 5 * s], [cx, baseY - 1 * s]]), st.catCream, st, {
        shades: [SB(st.catCreamShade, 34, 6, cx + 7 * s, baseY - 10 * s, 10 * s, 16 * s, 524), SB('#FFFFFF', 38, 5, cx - 6 * s, baseY - 22 * s, 6 * s, 12 * s, 525)],
        outlineW: 0, seed: 524
    });
    // полоски на боках
    var stripes = [[[cx - 28 * s, baseY - 34 * s], [cx - 20 * s, baseY - 28 * s], [cx - 22 * s, baseY - 22 * s]], [[cx + 24 * s, baseY - 32 * s], [cx + 18 * s, baseY - 27 * s], [cx + 20 * s, baseY - 21 * s]], [[cx - 26 * s, baseY - 18 * s], [cx - 19 * s, baseY - 15 * s]]];
    for (i = 0; i < stripes.length; i++) ln(body.ink, stripes[i], 2.8 * s, st.catStripe, 66, 526 + i, 0.8);
    // лапки
    for (i = 0; i < 2; i++) {
        var fx = cx + (i === 0 ? -17 : 6) * s, fy = baseY - 3 * s, fw = (i === 0 ? 10 : 11) * s;
        var paw = PS.form(root, 'Лапка ' + (i + 1), cp(PS.blob(fx, fy, fw, 5.6 * s, 530 + i, 8, 0.06)), st.catCream, st, {
            noSmooth: true, shades: [SB(st.catCreamShade, 32, 3, fx + 4 * s, fy + 2 * s, 8 * s, 3 * s, 532 + i), SB('#FFFFFF', 34, 2.5, fx - 3 * s, fy - 2 * s, 6 * s, 2.4 * s, 534 + i)],
            outlineW: 1.25, seed: 530 + i
        });
        ln(paw.ink, [[fx - 3 * s, fy - 1 * s], [fx - 3 * s, fy + 4 * s]], 0.9, '#B08D6D', 62, 536 + i * 2);
        ln(paw.ink, [[fx + 2.4 * s, fy - 1 * s], [fx + 2.4 * s, fy + 4 * s]], 0.9, '#B08D6D', 62, 537 + i * 2);
    }

    // уши
    for (i = 0; i < 2; i++) {
        var hx = cx + 2 * s, hy = baseY - 74 * s;
        var ear = i === 0 ? [[hx - 32 * s, hy - 14 * s], [hx - 38 * s, hy - 44 * s], [hx - 11 * s, hy - 30 * s]] : [[hx + 14 * s, hy - 30 * s], [hx + 38 * s, hy - 42 * s], [hx + 33 * s, hy - 12 * s]];
        var ef = PS.form(root, 'Ухо ' + (i + 1), cp(ear), st.catFur, st, {
            shades: [SB(st.catFurLight, 42, 3, ear[1][0] - 2 * s, ear[1][1] + 9 * s, 6 * s, 10 * s, 541 + i), SB(st.catFurShade, 34, 3, ear[0][0], ear[0][1] - 4 * s, 7 * s, 6 * s, 543 + i)],
            outlineW: 1.4, seed: 541 + i
        });
        var inner = i === 0 ? [[hx - 28 * s, hy - 18 * s], [hx - 33 * s, hy - 36 * s], [hx - 18 * s, hy - 27 * s]] : [[hx + 20 * s, hy - 27 * s], [hx + 33 * s, hy - 35 * s], [hx + 30 * s, hy - 17 * s]];
        PS.form(root, 'Ухо ' + (i + 1) + ' · внутри', cp(inner), st.catEar, st, {
            shades: [SB('#F2BFB0', 42, 2, inner[1][0], inner[1][1] + 8 * s, 4 * s, 7 * s, 545 + i)], outlineW: 0, seed: 545 + i
        });
    }
    // голова
    var hx = cx + 2 * s, hy = baseY - 74 * s;
    var head = PS.form(root, 'Голова', cp([[hx - 39 * s, hy - 16 * s], [hx - 28 * s, hy - 38 * s], [hx + 1 * s, hy - 43 * s], [hx + 29 * s, hy - 36 * s], [hx + 42 * s, hy - 14 * s],
                                            [hx + 39 * s, hy + 12 * s], [hx + 18 * s, hy + 30 * s], [hx - 7 * s, hy + 32 * s], [hx - 31 * s, hy + 21 * s], [hx - 41 * s, hy + 2 * s]]), st.catFur, st, {
        shades: [SB(st.catFurLight, 42, 8, hx - 15 * s, hy - 18 * s, 18 * s, 16 * s, 551), SB(st.catFurShade, 36, 8, hx + 24 * s, hy + 12 * s, 16 * s, 18 * s, 552),
                 SB(st.catFurShade, 24, 5, hx + 1 * s, hy + 32 * s, 22 * s, 6 * s, 553)],
        outlineW: 1.5, seed: 551
    });
    // полоски на лбу (тонкие, разные)
    var hstripes = [[[hx - 7 * s, hy - 39 * s], [hx - 4 * s, hy - 27 * s], [hx - 9 * s, hy - 21 * s]], [[hx + 4 * s, hy - 41 * s], [hx + 6 * s, hy - 28 * s], [hx + 2 * s, hy - 22 * s]],
                    [[hx + 16 * s, hy - 36 * s], [hx + 14 * s, hy - 25 * s], [hx + 20 * s, hy - 19 * s]], [[hx - 20 * s, hy - 30 * s], [hx - 17 * s, hy - 23 * s], [hx - 22 * s, hy - 18 * s]]];
    for (i = 0; i < hstripes.length; i++) ln(head.ink, hstripes[i], 2.7 * s, st.catStripe, 62, 554 + i, 0.8);
    // щёчки и подбородок (светлые)
    var cheekL = PS.form(root, 'Щёчка левая', cp(PS.blob(hx - 15 * s, hy + 16 * s, 18 * s, 12 * s, 561, 8, 0.06)), st.catCream, st, {
        noSmooth: true, shades: [SB(st.catCreamShade, 28, 4, hx - 8 * s, hy + 22 * s, 12 * s, 5 * s, 562)], outlineW: 0, seed: 561
    });
    var cheekR = PS.form(root, 'Щёчка правая', cp(PS.blob(hx + 15 * s, hy + 16 * s, 17 * s, 12 * s, 563, 8, 0.06)), st.catCream, st, {
        noSmooth: true, shades: [SB(st.catCreamShade, 28, 4, hx + 21 * s, hy + 22 * s, 11 * s, 5 * s, 564)], outlineW: 0, seed: 563
    });
    // глаза (естественные, не огромные)
    function catEye(name, ex, ey, rx, ry, seed) {
        var grp = PS.sub(root, name);
        var white = PS.form(grp, 'Глаз', cp(PS.blob(ex, ey, rx, ry, seed, 9, 0.035)), '#F5F0DC', st, {
            noSmooth: true, shades: [SB('#B9AE96', 28, 3, ex, ey - ry * 0.6, rx, ry * 0.35, seed + 1), SB('#FFFFFF', 32, 2, ex - rx * 0.2, ey + ry * 0.4, rx * 0.5, ry * 0.25, seed + 2)], outlineW: 1.15, outlineOp: 65, seed: seed
        });
        var iris = PS.form(grp, 'Радужка', cp(PS.blob(ex + 1.2 * s, ey + 1 * s, rx * 0.68, ry * 0.86, seed + 3, 8, 0.04)), st.catEyeIris, st, {
            noSmooth: true, shades: [SB('#6F7F35', 40, 2, ex + 1.2 * s, ey - ry * 0.45, rx * 0.5, ry * 0.3, seed + 4), SB('#D6DA82', 36, 2, ex, ey + ry * 0.45, rx * 0.42, ry * 0.26, seed + 5)], outlineW: 0.85, outlineHex: '#39412B', outlineOp: 65, seed: seed + 3
        });
        PS.fill(iris.ink, cp(PS.blob(ex + 1.3 * s, ey + 1 * s, rx * 0.22, ry * 0.62, seed + 6, 8, 0.05)), '#22201C', 94, 0.3);
        PS.fill(iris.ink, cp(PS.blob(ex - 1.4 * s, ey - 2.8 * s, rx * 0.14, ry * 0.15, seed + 7, 7, 0.08)), '#FFF9E8', 88, 0.3);
        PS.fill(iris.ink, cp(PS.blob(ex + 3.3 * s, ey + 4.2 * s, rx * 0.08, ry * 0.09, seed + 8, 7, 0.08)), '#FFF6DE', 58, 0.3);
        // веки
        PS.stroke(white.ink, cp([[ex - rx * 0.92, ey - ry * 0.34], [ex - rx * 0.4, ey - ry * 1.0], [ex + rx * 0.36, ey - ry * 1.02], [ex + rx * 0.94, ey - ry * 0.32]]), 1.35 * s, st.ink, { seed: seed + 9, opacity: 88, variation: 0.18 });
        PS.stroke(white.ink, cp([[ex - rx * 0.75, ey + ry * 0.56], [ex, ey + ry * 0.96], [ex + rx * 0.8, ey + ry * 0.5]]), 0.85 * s, st.ink, { seed: seed + 10, opacity: 58, variation: 0.16 });
    }
    catEye('Левый глаз', hx - 14.5 * s, hy - 4 * s, 9.2 * s, 9.8 * s, 571);
    catEye('Правый глаз', hx + 15.5 * s, hy - 4 * s, 9.0 * s, 9.8 * s, 581);
    // носик и улыбка
    gs = PS.sub(root, 'Носик и ротик');
    var nose = PS.form(gs, 'Носик', cp([[hx - 4.6 * s, hy + 11 * s], [hx + 1.4 * s, hy + 8.6 * s], [hx + 6.4 * s, hy + 11.6 * s], [hx + 1.4 * s, hy + 15.6 * s]]), st.catNose, st, {
        shades: [SB('#F0B6B0', 40, 2, hx, hy + 10.4 * s, 3 * s, 2 * s, 591), SB('#9A5A5A', 30, 2, hx + 2.4 * s, hy + 14 * s, 3 * s, 2 * s, 592)], outlineW: 1.05, outlineOp: 72, seed: 591
    });
    l = PS.inkLayer(gs, 'Ротик и усы');
    ln(l, [[hx + 1.2 * s, hy + 15.6 * s], [hx, hy + 20.4 * s], [hx - 7.4 * s, hy + 21.6 * s], [hx - 12 * s, hy + 18 * s]], 1.15 * s, st.ink, 78, 593);
    ln(l, [[hx + 1.2 * s, hy + 20.4 * s], [hx + 8.4 * s, hy + 21.4 * s], [hx + 13 * s, hy + 17.6 * s]], 1.15 * s, st.ink, 78, 594);
    // усы — каждый своей длины
    var whisk = [[hx - 22 * s, hy + 14 * s, hx - 48 * s, hy + 8 * s], [hx - 22 * s, hy + 18 * s, hx - 49 * s, hy + 20 * s], [hx - 20 * s, hy + 22 * s, hx - 42 * s, hy + 29 * s],
                 [hx + 24 * s, hy + 13 * s, hx + 50 * s, hy + 6 * s], [hx + 24 * s, hy + 17 * s, hx + 51 * s, hy + 19 * s], [hx + 22 * s, hy + 21 * s, hx + 43 * s, hy + 28 * s]];
    for (i = 0; i < whisk.length; i++) ln(l, [[whisk[i][0], whisk[i][1]], [(whisk[i][0] + whisk[i][2]) / 2, (whisk[i][1] + whisk[i][3]) / 2 - 2 * s], [whisk[i][2], whisk[i][3]]], 0.75 * s, '#5D4A3D', 58, 600 + i);
    // лёгкий румянец-подпалины
    var soft = PS.inkLayer(gs, 'Тёплые тени');
    PS.fill(soft, cp(PS.blob(hx - 31 * s, hy + 11 * s, 8 * s, 5 * s, 611, 7, 0.08)), '#C9866A', 24, 2.4);
    PS.fill(soft, cp(PS.blob(hx + 31 * s, hy + 11 * s, 8 * s, 5 * s, 612, 7, 0.08)), '#C9866A', 24, 2.4);
    PS.log('I: cat done');
    return root;
}

PS.logName = "C:/Games/hachapuri/art-source/photoshop/asset_interior_log.txt";
var lf = new File(PS.logName); lf.encoding='UTF-8'; lf.open('w'); lf.writeln('start'); lf.close();
try {
  PS.init(); PS.SCALE = 2;
  PS.newPage(720, 400, 'Уголок зала');
  var root = PS.group('Уголок зала');
  var t0 = new Date().getTime();
  drawInterior(root, 0, 0, STYLE_DAY);
  PS.log('drawn ' + ((new Date().getTime() - t0) / 1000) + 's');
  PS.saveAsset('C:/Games/hachapuri/art-source/photoshop/out/interior.psd', 'C:/Games/hachapuri/art-source/photoshop/out/interior.png');
  PS.log('OK ' + ((new Date().getTime() - t0) / 1000) + 's');
} catch(e) { PS.log('ERROR: ' + e.message + ' line ' + e.line); }
