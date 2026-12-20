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
    // переносим вставленный слой на верхний уровень документа (вне активных групп и обтравочных масок)
    lyr.move(target, ElementPlacement.PLACEATBEGINNING);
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
//  Согласовательный лист стиля «Тифлисские открытки».
//  Компоновка выполняется в Adobe Photoshop из ассетов, отрисованных
//  в Photoshop (PSD-исходники и прозрачные PNG лежат в out/).
// =====================================================================
function psRing(layer, pts, width, hex, opacity, seed) {
    PS.stroke(layer, pts, width, hex, { seed: seed || 1, opacity: opacity, closed: true, smooth: false, taper: false, variation: 0.12, feather: 0.18 });
}

function psSoftRect(x0, y0, x1, y1, bow) {
    var pts = [[x0 + 76, y0], [(x0 + x1) / 2, y0 - bow], [x1 - 76, y0], [x1, y0 + 70], [x1 + bow * 0.5, (y0 + y1) / 2],
               [x1, y1 - 70], [x1 - 76, y1], [(x0 + x1) / 2, y1 + bow], [x0 + 76, y1], [x0, y1 - 70], [x0 - bow * 0.5, (y0 + y1) / 2], [x0, y0 + 70]];
    return PS.smooth(pts, true, 10);
}

function drawCardDecor(st) {
    var deco = PS.group('Фон · рамка, овалы и ветвь');
    var f = PS.inkLayer(deco, 'Орнамент · мягкие цветовые акценты');
    var l = PS.inkLayer(deco, 'Орнамент · тонкие линии');
    // декоративные овалы-«медальоны» за персонажами и едой (едва заметные)
    psRing(l, PS.blob(300, 690, 252, 438, 1111, 12, 0.025), 1.05, st.inkSoft, 18, 1112);
    psRing(l, PS.blob(842, 700, 236, 420, 1121, 12, 0.025), 1.05, st.inkSoft, 17, 1122);
    psRing(l, PS.blob(1338, 860, 252, 240, 1131, 12, 0.03), 1.0, st.inkSoft, 14, 1132);
    psRing(l, PS.blob(1734, 980, 190, 170, 1141, 12, 0.04), 1.0, st.inkSoft, 11, 1142);
    // мягкая книжная рамка (волнистые линии без острых углов) + золотая нить
    psRing(l, psSoftRect(28, 28, 1952, 1172, 3), 1.25, st.inkSoft, 46, 1101);
    psRing(l, psSoftRect(40, 40, 1940, 1160, 2), 0.85, st.inkSoft, 28, 1102);
    psRing(l, psSoftRect(47, 47, 1933, 1153, 1.5), 1.1, st.trim, 48, 1103);
    // разделитель под заголовком
    PS.stroke(l, PS.smooth([[56, 158], [220, 155], [470, 160], [720, 155], [1010, 158]], false, 10), 1.05, st.inkSoft, { seed: 1143, opacity: 50, variation: 0.2 });
    PS.fill(l, PS.blob(1032, 158, 4.2, 4.0, 1144, 7, 0.08), st.roof, 82, 0.4);
    PS.fill(l, PS.blob(1044, 158, 2.4, 2.6, 1145, 7, 0.08), st.roof, 64, 0.4);
    // декоративная ветвь с гранатами в правой части шапки
    var stem = PS.smooth([[1306, 98], [1384, 72], [1472, 88], [1560, 66], [1650, 86], [1740, 64], [1830, 80], [1920, 58]], false, 10);
    PS.stroke(f, stem, 1.6, st.trim, { seed: 1151, opacity: 42, variation: 0.22 });
    var leaves = [[1350, 78, -0.8, 1.0], [1408, 78, 0.5, 0.95], [1476, 74, -0.6, 1.0], [1524, 80, 0.75, 0.85], [1588, 72, -0.6, 1.05], [1642, 78, 0.7, 0.95],
                  [1702, 72, -0.55, 1.0], [1764, 76, 0.6, 0.9], [1818, 72, -0.6, 0.95], [1872, 68, 0.5, 0.85], [1900, 62, -0.7, 0.8], [1556, 82, -0.15, 0.8]];
    var leafShapes = [];
    for (var i = 0; i < leaves.length; i++) {
        var lx = leaves[i][0], ly = leaves[i][1], la = leaves[i][2], ls = leaves[i][3];
        var tipx = lx + Math.cos(la) * 26 * ls, tipy = ly + Math.sin(la) * 26 * ls;
        var leafDense = PS.leaf(lx, ly, tipx, tipy, 0.36, 1160 + i);
        leafShapes.push(leafDense);
        // мягкая подложка-цвет листа (без видимых мазков)
        PS.fill(f, leafDense, i % 2 === 0 ? st.leaf : st.herb, 30, 0.8);
        PS.stroke(l, leafDense, 1.0, i % 2 === 0 ? st.inkSoft : st.ink, { seed: 1170 + i, opacity: 48, closed: true, smooth: false, taper: false, variation: 0.14 });
        PS.stroke(l, [[lx, ly], [(lx + tipx) / 2, (ly + tipy) / 2], [tipx, tipy]], 0.65, st.inkSoft, { seed: 1185 + i, opacity: 36, variation: 0.1 });
    }
    PS.stroke(l, stem, 1.35, st.inkSoft, { seed: 1152, opacity: 46, variation: 0.22 });
    // гранаты: полупрозрачная заливка + тонкий контур + коронка
    var fruits = [[1418, 108, 15.5, 1200], [1612, 98, 12.5, 1210], [1786, 100, 14.5, 1220]];
    for (i = 0; i < fruits.length; i++) {
        var fx = fruits[i][0], fy = fruits[i][1], fr = fruits[i][2], sd = fruits[i][3];
        var fruitDense = PS.blob(fx, fy, fr, fr * 1.02, sd, 11, 0.04);
        PS.fill(f, fruitDense, st.roof, 40, 0.8);
        PS.fill(f, PS.blob(fx - fr * 0.3, fy - fr * 0.3, fr * 0.45, fr * 0.5, sd + 7, 8, 0.1), '#E6A184', 34, 2.2);
        PS.stroke(l, fruitDense, 1.05, st.inkSoft, { seed: sd + 1, opacity: 54, closed: true, smooth: false, taper: false, variation: 0.14 });
        PS.stroke(l, PS.smooth([[fx - fr * 0.26, fy - fr * 0.9], [fx - fr * 0.36, fy - fr * 1.28], [fx - fr * 0.08, fy - fr * 1.1], [fx + fr * 0.06, fy - fr * 1.32], [fx + fr * 0.2, fy - fr * 1.08], [fx + fr * 0.38, fy - fr * 1.2], [fx + fr * 0.28, fy - fr * 0.88]], false, 8), 0.95, st.inkSoft, { seed: sd + 2, opacity: 50, variation: 0.15 });
        PS.stroke(l, PS.smooth([[fx - fr * 0.52, fy - fr * 0.3], [fx - fr * 0.38, fy - fr * 0.55], [fx - fr * 0.12, fy - fr * 0.62]], false, 8), 1.2, '#F8D6BC', { seed: sd + 3, opacity: 38, variation: 0.2 });
        PS.fill(l, PS.blob(fx + fr * 0.1, fy + fr * 0.02, fr * 0.3, fr * 0.34, sd + 5, 8, 0.08), st.roof, 24, 1.0);
    }
    // маленькая подпись-штемпель в левом нижнем углу рамки
    PS.stroke(l, PS.blob(74, 1130, 20, 20, 1230, 9, 0.04), 1.0, st.inkSoft, { seed: 1231, opacity: 34, closed: true, smooth: false, taper: false, variation: 0.12 });
    PS.stroke(l, PS.blob(74, 1130, 13, 13, 1232, 9, 0.04), 0.75, st.inkSoft, { seed: 1233, opacity: 27, closed: true, smooth: false, taper: false, variation: 0.12 });
    PS.fill(l, PS.blob(74, 1130, 4.4, 4.6, 1234, 7, 0.08), st.roof, 66, 0.5);
    PS.log('C: decor');
}

function renderDayCard(outDir) {
    PS.logName = "C:/Games/hachapuri/art-source/photoshop/card_day_log.txt";
    var lf = new File(PS.logName); lf.encoding = 'UTF-8'; lf.open('w'); lf.writeln('start'); lf.close();
    try {
        PS.init();
        PS.SCALE = 2;
        PS.newPage(1980, 1200, 'Тифлисская открытка — дневная');
        var st = STYLE_DAY;
        var bg = PS.group('Фон · тёплые тона');
        PS.gradientBackdrop(bg, 'D2A672', [
            { cx: 300, cy: 300, rx: 560, ry: 440, hex: 'F0D3A6', opacity: 50, feather: 130 },
            { cx: 1050, cy: 640, rx: 440, ry: 520, hex: 'B9784A', opacity: 30, feather: 130 },
            { cx: 1680, cy: 280, rx: 360, ry: 280, hex: '67897F', opacity: 26, feather: 120 },
            { cx: 1640, cy: 980, rx: 420, ry: 280, hex: '9F4638', opacity: 28, feather: 120 },
            { cx: 860, cy: 1140, rx: 420, ry: 200, hex: '7F5237', opacity: 24, feather: 110 },
            { cx: 260, cy: 980, rx: 380, ry: 280, hex: 'EBCB9A', opacity: 32, feather: 120 },
            { cx: 1400, cy: 760, rx: 300, ry: 240, hex: 'F0C987', opacity: 26, feather: 110 },
            { cx: 610, cy: 190, rx: 340, ry: 130, hex: 'E5B375', opacity: 28, feather: 100 },
            { cx: 120, cy: 120, rx: 180, ry: 140, hex: '825A3C', opacity: 20, feather: 90 }
        ]);
        PS.log('C: background');
        drawCardDecor(st);

        // ---- паспарту для интерьерной вставки (тень, подложка)
        var matG = PS.group('Паспарту интерьера · подложка');
        var sh = PS.inkLayer(matG, 'Мягкая тень');
        PS.fill(sh, PS.blob(1516, 372, 386, 218, 1301, 9, 0.04), '#39232A', 22, 14);
        var mat = PS.form(matG, 'Подложка', psSoftRect(1136, 148, 1884, 576, 1.5), st.surface, st, {
            noSmooth: true,
            shades: [{ name: 'Тон', pts: PS.blob(1180, 220, 150, 120, 1302, 9, 0.04), noSmooth: true, hex: '#FFF8EC', op: 48, feather: 34 },
                     { name: 'Тон', pts: PS.blob(1800, 520, 130, 110, 1303, 9, 0.04), noSmooth: true, hex: st.tamApronShade, op: 26, feather: 30 }],
            outlineW: 1.25, outlineOp: 68, seed: 1302
        });
        // ---- прозрачные ассеты, отрисованные в Photoshop (2x)
        PS.placePNG(outDir + '/gia.png', 24, 178, 'Гия');
        PS.log('C: Gia placed');
        PS.placePNG(outDir + '/tamara.png', 576, 224, 'Тамара');
        PS.log('C: Tamara placed');
        PS.placePNG(outDir + '/interior.png', 1152, 164, 'Уголок зала');
        PS.log('C: interior placed');

        // ---- тонкая рамка паспарту поверх интерьерной вставки
        var frG = PS.group('Паспарту интерьера · тонкая рамка');
        var fr = PS.inkLayer(frG, 'Линии');
        psRing(fr, psSoftRect(1142, 154, 1878, 570, 1.2), 1.25, st.ink, 80, 1305);
        psRing(fr, psSoftRect(1147, 159, 1873, 565, 1.0), 0.8, st.inkSoft, 60, 1306);
        // тонкие золотые точки-«гвоздики» по углам паспарту
        PS.fill(fr, PS.blob(1157, 169, 2.4, 2.4, 1310, 7, 0.08), st.trim, 84, 0.4);
        PS.fill(fr, PS.blob(1863, 169, 2.4, 2.4, 1311, 7, 0.08), st.trim, 84, 0.4);
        PS.fill(fr, PS.blob(1157, 555, 2.4, 2.4, 1312, 7, 0.08), st.trim, 84, 0.4);
        PS.fill(fr, PS.blob(1863, 555, 2.4, 2.4, 1313, 7, 0.08), st.trim, 84, 0.4);
        PS.log('C: mat frame');

        PS.placePNG(outDir + '/khinkali.png', 1064, 602, 'Хинкали');
        PS.log('C: khinkali placed');
        PS.placePNG(outDir + '/hachapuri.png', 1500, 800, 'Хачапури');
        PS.log('C: hachapuri placed');

        // ---- типографика
        var tg = PS.group('Типографика');
        PS.text(tg, 'Надзаголовок', 'СТИЛЕВОЙ ЭСКИЗ  ·  ГРАФИКА СОЗДАНА В ADOBE PHOTOSHOP', 58, 50, 'PalatinoLinotype-Roman', 12.5, st.inkSoft, 88, Justification.LEFT, 160);
        PS.text(tg, 'Заголовок', 'ТИФЛИССКАЯ ОТКРЫТКА', 54, 102, 'PalatinoLinotype-Bold', 45, st.ink, 97, Justification.LEFT, 20);
        PS.text(tg, 'Подзаголовок', 'дневной свет  ·  тонкая линия  ·  гладкие переходы цвета  ·  тёплая книжная палитра', 59, 137, 'Georgia-Italic', 18.5, st.ink, 84, Justification.LEFT, 10);
        PS.text(tg, 'Подпись Гия', 'Гия — гурман и радушный хозяин', 28, 1160, 'Georgia-Italic', 15.5, st.ink, 80, Justification.LEFT, 0);
        PS.text(tg, 'Подпись Тамара', 'Тамара — хранительница рецептов', 580, 1160, 'Georgia-Italic', 15.5, st.ink, 80, Justification.LEFT, 0);
        PS.text(tg, 'Подпись зала', 'Уголок зала: арка, шторы, лампа, лоза с гранатами и кошечка Цицила', 1152, 592, 'Georgia-Italic', 15.5, st.ink, 82, Justification.LEFT, 0);
        PS.text(tg, 'Подпись еды', 'Хинкали с бульоном и хачапури по-аджарски', 1066, 1160, 'Georgia-Italic', 15.5, st.ink, 80, Justification.LEFT, 0);
        PS.log('C: typography');
        PS.paperTexture(15, 5);
        PS.vignette(PS.group('Виньетка'), '4C2D22', 15);
        PS.saveOutputs(outDir + '/example_day.psd', outDir + '/example_day.png', 1980, 1200);
        PS.log('C: saved OK');
    } catch (e) { PS.log('ERROR: ' + e.message + ' line ' + e.line); }
}

renderDayCard('C:/Games/hachapuri/art-source/photoshop/out');
