// =====================================================================
//  Еда для стиля «Тифлисские открытки»: хинкали и хачапури по-аджарски.
//  Тонкая линия, гладкие светотеневые переходы, только Adobe Photoshop.
// =====================================================================
function drawKhinkaliPlate(parent, ox, oy, st) {
    var root = PS.sub(parent, 'Хинкали на тарелке');
    var LW = st.lw;
    function cp(pts) { return PS.shift(pts, ox, oy); }
    function bl(cx, cy, rx, ry, seed, irr) { return PS.blob(ox + cx, oy + cy, rx, ry, seed, 9, irr === undefined ? 0.035 : irr); }
    function SB(hex, op, feather, cx, cy, rx, ry, seed) {
        return { name: 'Тон', pts: bl(cx, cy, rx, ry, seed), noSmooth: true, hex: hex, op: op, feather: feather };
    }
    function ln(layer, pts, width, hex, opacity, seed, feather) {
        PS.stroke(layer, cp(pts), width, hex, { seed: seed || 1, opacity: opacity === undefined ? st.inkOp : opacity, feather: feather === undefined ? 0.18 : feather, taper: true, variation: 0.14 });
    }
    function lnd(layer, dense, width, hex, opacity, seed, feather) {
        PS.stroke(layer, dense, width, hex, { seed: seed || 1, opacity: opacity === undefined ? st.inkOp : opacity, feather: feather === undefined ? 0.18 : feather, taper: true, variation: 0.14, smooth: false });
    }
    var gs, l, i, k;
    PS.log('K: start');

    // мягкая тень под тарелкой
    gs = PS.sub(root, 'Тень под тарелкой');
    l = PS.inkLayer(gs, 'Мягкая тень');
    PS.fill(l, PS.shift(PS.blob(263, 388, 236, 42, 3, 10, 0.04), ox, oy), '33232A', 25, 12);
    PS.fill(l, PS.shift(PS.blob(254, 380, 196, 28, 4, 9, 0.04), ox, oy), '33232A', 21, 5);

    // тарелка
    var plate = PS.form(root, 'Тарелка', bl(260, 246, 226, 160, 5, 0.03), st.plate, st, {
        noSmooth: true,
        shades: [SB(st.plateShade, 30, 24, 394, 300, 86, 82, 6), SB(st.plateLight, 52, 18, 140, 196, 96, 68, 7),
                 SB(st.plateShade, 20, 10, 260, 392, 180, 18, 8), SB(st.plateLight, 30, 12, 236, 136, 120, 28, 9)],
        outlineW: LW, seed: 5
    });
    PS.log('K: plate');
    var well = PS.form(root, 'Углубление тарелки', bl(260, 254, 176, 118, 10, 0.03), st.plateWell, st, {
        noSmooth: true,
        shades: [SB(st.plateWellShade, 38, 14, 262, 158, 120, 22, 11), SB(st.plateLight, 38, 12, 260, 322, 130, 22, 12),
                 SB(st.plateWellShade, 22, 16, 392, 270, 44, 70, 13), SB(st.plateLight, 26, 12, 132, 228, 40, 56, 14)],
        outlineW: 1.15, outlineOp: 55, seed: 10
    });
    // тонкая ручная роспись по борту тарелки
    var rimLine = [], rimLine2 = [];
    for (i = 0; i <= 16; i++) {
        var t = i / 16, a = 0.18 + t * 2.78;
        rimLine.push([260 + Math.cos(a) * (205 + 3.2 * Math.sin(t * 22)), 246 + Math.sin(a) * (143 + 2.6 * Math.sin(t * 19 + 1))]);
        rimLine2.push([260 + Math.cos(a) * (211 + 2.5 * Math.sin(t * 15 + 2)), 246 + Math.sin(a) * (148 + 2 * Math.sin(t * 17))]);
    }
    PS.stroke(plate.ink, cp(rimLine), 0.85, st.ceramicLine, { seed: 15, opacity: 72, variation: 0.2 });
    PS.stroke(plate.ink, cp(rimLine2), 0.65, st.ceramicBlue, { seed: 16, opacity: 52, variation: 0.2 });
    // маленькие уникальные мотивы на борту
    var motifs = [[112, 320, 0.12, 1], [170, 350, 0.4, 2], [250, 366, -0.2, 3], [332, 346, 0.25, 4], [396, 306, -0.1, 5]];
    for (i = 0; i < motifs.length; i++) {
        var mx = motifs[i][0], my = motifs[i][1], ang = motifs[i][2];
        if (i % 2 === 0) {
            // цветочек-гранат: 4 лепестка
            for (k = 0; k < 4; k++) {
                var fa = k * 1.57 + ang + i;
                PS.fill(plate.ink, cp(PS.blob(mx + Math.cos(fa) * 4.6, my + Math.sin(fa) * 4.2, 2.6, 2.1, 20 + i * 5 + k, 7, 0.12)), st.ceramicLine, 70, 0.25);
            }
            PS.dot(plate.ink, ox + mx, oy + my, 1.9, st.ceramicBlue, 30 + i, 80);
        } else {
            // листик-пёрышко
            PS.fill(plate.ink, cp(PS.leaf(mx - 7, my + 1, mx + 7, my - 3, 0.28, 40 + i)), st.ceramicBlue, 58, 0.25);
            PS.stroke(plate.ink, cp([[mx - 5, my + 1], [mx + 5, my - 2]]), 0.55, st.ceramicLine, { seed: 45 + i, opacity: 62, variation: 0.1 });
        }
    }
    ln(plate.ink, [[98, 250], [118, 202], [158, 164]], 2.2, st.plateLight, 55, 48, 2.2);
    PS.log('K: plate done');

    // ---- целая хинкали
    function wholeK(cx, cy, r, seed, lean, dough, parentGroup) {
        var rnd = PS.rng(seed);
        var grp = PS.sub(parentGroup, 'Хинкали');
        // тень
        var sg = PS.sub(grp, 'Тень');
        var sl = PS.inkLayer(sg, 'Мягкая тень');
        PS.fill(sl, PS.shift(PS.blob(cx + r * 0.1, cy + r * 0.78, r * 0.92, r * 0.26, seed + 1, 9, 0.05), ox, oy), '2E2020', 32, 5);
        // тело
        var basePts = [[0, -0.72], [0.3, -0.62], [0.62, -0.4], [0.9, -0.06], [1.0, 0.28], [0.84, 0.6], [0.46, 0.82], [0.0, 0.88],
                       [-0.46, 0.82], [-0.84, 0.6], [-1.0, 0.28], [-0.9, -0.08], [-0.62, -0.4], [-0.3, -0.62]];
        var ctrl = [];
        for (var b = 0; b < basePts.length; b++) {
            var kk = 1 + (rnd() - 0.5) * 0.085;
            ctrl.push([cx + basePts[b][0] * r * kk + lean * (-basePts[b][1] + 0.2) * r, cy + basePts[b][1] * r * kk * (1 + (rnd() - 0.5) * 0.05)]);
        }
        var body = PS.form(grp, 'Тело', cp(ctrl), dough, st, {
            shades: [SB(st.doughShade, 36, 9, cx + 0.44 * r, cy + 0.28 * r, 0.36 * r, 0.36 * r, seed + 5),
                     SB(st.doughLight, 48, 8, cx - 0.34 * r, cy - 0.06 * r, 0.3 * r, 0.4 * r, seed + 6),
                     SB(st.doughDeep, 22, 9, cx + 0.05 * r, cy + 0.38 * r, 0.46 * r, 0.3 * r, seed + 7),
                     SB(st.doughLight, 38, 6, cx - 0.08 * r, cy - 0.48 * r, 0.32 * r, 0.16 * r, seed + 8),
                     SB(st.doughShade, 24, 6, cx + 0.62 * r, cy + 0.42 * r, 0.22 * r, 0.2 * r, seed + 9)],
            outlineW: LW, seed: seed + 3
        });
        // мягкие блики на тесте
        ln(body.ink, [[cx - 0.54 * r, cy + 0.04 * r], [cx - 0.44 * r, cy - 0.26 * r], [cx - 0.18 * r, cy - 0.48 * r]], 0.16 * r, st.doughLight, 50, seed + 10, 2.6);
        ln(body.ink, [[cx + 0.46 * r, cy + 0.02 * r], [cx + 0.58 * r, cy + 0.24 * r], [cx + 0.48 * r, cy + 0.46 * r]], 0.11 * r, st.doughLight, 39, seed + 11, 2.4);
        // складки — каждая уникальна
        var knotX = cx + lean * r * 0.74 + (rnd() - 0.5) * 0.1 * r, knotY = cy - r * 0.72;
        var nPleats = 11;
        for (var p = 0; p < nPleats; p++) {
            var u = (p / (nPleats - 1)) * 2 - 1;
            var a = u * 1.9 + (rnd() - 0.5) * 0.18;
            var len = r * (0.78 + 0.2 * (1 - Math.abs(u)) + (rnd() - 0.5) * 0.22);
            var sx = knotX + Math.cos(a) * r * 0.1 + (rnd() - 0.5) * 0.05 * r;
            var sy = knotY + r * 0.1 + Math.sin(a) * r * 0.04;
            var m1x = sx + Math.cos(a) * len * 0.42 - Math.sin(a) * (rnd() - 0.5) * 0.14 * r;
            var m1y = sy + Math.sin(a) * len * 0.3 + r * 0.13;
            var ex = sx + Math.cos(a + (rnd() - 0.5) * 0.42) * len * 0.74;
            var ey = sy + Math.sin(a) * len * 0.5 + r * (0.14 + rnd() * 0.09) + Math.abs(Math.sin(a)) * r * 0.08;
            var dx = (ex - cx) / (0.8 * r), dy = (ey - cy - 0.05 * r) / (0.72 * r);
            var ell = dx * dx + dy * dy;
            if (ell > 0.84) { var sc = Math.sqrt(0.84 / ell); ex = cx + (ex - cx) * sc; ey = cy + 0.05 * r + (ey - cy - 0.05 * r) * sc; }
            m1x = cx + (m1x - cx) * 0.7; m1y = cy + (m1y - cy) * 0.78 + r * 0.14;
            var pts = [[sx, sy], [m1x, m1y], [ex, ey]];
            ln(body.ink, pts, (0.75 + rnd() * 0.4) * (r / 62), st.doughLine, 66, seed + 20 + p);
            var nx = -(ey - sy), ny = ex - sx, nl = Math.sqrt(nx * nx + ny * ny) || 1;
            var off = (0.04 + rnd() * 0.025) * r;
            var ridge = [[sx + nx / nl * off, sy + ny / nl * off], [m1x + nx / nl * off, m1y + ny / nl * off], [ex + nx / nl * off, ey + ny / nl * off]];
            ln(body.ink, ridge, (0.6 + rnd() * 0.3) * (r / 62), st.doughLight, 58, seed + 40 + p);
        }
        // короткие складочки у донышка
        for (var q = 0; q < 4; q++) {
            var aa = (0.3 + rnd() * 1.9) * (q % 2 === 0 ? 1 : -1);
            var qx = cx + Math.cos(aa) * r * (0.62 + rnd() * 0.16), qy = cy + Math.abs(Math.sin(aa)) * r * (0.3 + rnd() * 0.18) + r * 0.08;
            ln(body.ink, [[qx, qy], [qx + Math.cos(aa + 0.4) * r * 0.14, qy + (0.06 + rnd() * 0.07) * r], [qx + Math.cos(aa + 0.2) * r * 0.19, qy + (0.14 + rnd() * 0.07) * r]], 0.85, st.doughLine, 46, seed + 60 + q);
        }
        // мука и подпечённые точки
        for (var d = 0; d < 4; d++) PS.dot(body.ink, ox + cx + (rnd() - 0.5) * 1.2 * r, oy + cy + (rnd() - 0.3) * 0.6 * r, 1.2 + rnd() * 1.2, st.doughLight, seed + 80 + d, 72);
        // хвостик
        var kx = knotX + lean * r * 0.08, ky = knotY - r * 0.06;
        var knot = PS.form(grp, 'Хвостик', cp([[kx - r * 0.13, ky + r * 0.16], [kx - r * 0.17, ky - r * 0.02], [kx - r * 0.05, ky - r * 0.22], [kx + r * 0.1, ky - r * 0.17], [kx + r * 0.16, ky], [kx + r * 0.1, ky + r * 0.16], [kx - r * 0.02, ky + r * 0.22]]), st.dough, st, {
            shades: [SB(st.doughLight, 46, 4, kx - 0.05 * r, ky - 0.06 * r, 0.12 * r, 0.12 * r, seed + 90), SB(st.doughShade, 36, 4, kx + 0.08 * r, ky + 0.08 * r, 0.12 * r, 0.12 * r, seed + 91)],
            outlineW: 1.25, seed: seed + 90
        });
        ln(knot.ink, [[kx - 0.07 * r, ky + 0.08 * r], [kx - 0.04 * r, ky - 0.06 * r], [kx + 0.06 * r, ky - 0.03 * r], [kx + 0.02 * r, ky + 0.09 * r], [kx - 0.03 * r, ky + 0.03 * r]], 0.95, st.doughLine, 62, seed + 92);
        ln(knot.ink, [[kx - 0.1 * r, ky - 0.03 * r], [kx - 0.04 * r, ky - 0.16 * r], [kx + 0.05 * r, ky - 0.12 * r]], 0.8, st.doughLight, 58, seed + 93);
    }

    // ---- разрезанная хинкали с начинкой
    function cutK(cx, cy, r, seed, dough, parentGroup) {
        var rnd = PS.rng(seed + 5);
        var grp = PS.sub(parentGroup, 'Хинкали · разрез');
        var sg = PS.sub(grp, 'Тень');
        var sl = PS.inkLayer(sg, 'Мягкая тень');
        PS.fill(sl, PS.shift(PS.blob(cx + 0.08 * r, cy + 0.64 * r, 1.04 * r, 0.34 * r, seed + 1, 9, 0.05), ox, oy), '2E2020', 34, 6);
        // оболочка-лодочка
        var shellCtrl = [[cx - 1.06 * r, cy + 0.18 * r], [cx - 0.92 * r, cy - 0.24 * r], [cx - 0.52 * r, cy - 0.58 * r], [cx + 0.06 * r, cy - 0.72 * r], [cx + 0.64 * r, cy - 0.56 * r], [cx + 1.04 * r, cy - 0.22 * r], [cx + 1.1 * r, cy + 0.16 * r], [cx + 0.74 * r, cy + 0.48 * r], [cx + 0.12 * r, cy + 0.62 * r], [cx - 0.52 * r, cy + 0.54 * r], [cx - 0.9 * r, cy + 0.38 * r]];
        var shell = PS.form(grp, 'Тестяная оболочка', cp(shellCtrl), dough, st, {
            shades: [SB(st.doughShade, 38, 9, cx + 0.56 * r, cy - 0.02 * r, 0.42 * r, 0.38 * r, seed + 5),
                     SB(st.doughLight, 46, 8, cx - 0.56 * r, cy - 0.16 * r, 0.34 * r, 0.32 * r, seed + 6),
                     SB(st.doughShade, 30, 7, cx + 0.04 * r, cy + 0.56 * r, 0.82 * r, 0.14 * r, seed + 7),
                     SB(st.doughLight, 34, 5, cx - 0.08 * r, cy - 0.62 * r, 0.42 * r, 0.12 * r, seed + 8)],
            outlineW: LW, seed: seed + 3
        });
        // складочки по верхнему краю оболочки
        for (var p = 0; p < 8; p++) {
            var a = -2.55 + p * 0.52;
            var sx = cx + Math.cos(a) * r * 0.86, sy = cy + Math.sin(a) * r * 0.46 - r * 0.1;
            if (sy > cy + 0.02 * r) continue;
            ln(shell.ink, [[sx, sy], [sx + Math.cos(a + 0.7) * r * 0.18, sy + r * 0.11], [sx + Math.cos(a + 0.35) * r * 0.3, sy + r * 0.22]], 1.0, st.doughLine, 60, seed + 10 + p);
            ln(shell.ink, [[sx - r * 0.04, sy - r * 0.02], [sx - r * 0.04 + Math.cos(a + 0.65) * r * 0.16, sy + r * 0.1], [sx - r * 0.03 + Math.cos(a + 0.3) * r * 0.26, sy + r * 0.2]], 0.8, st.doughLight, 55, seed + 20 + p);
        }
        // начинка (срез)
        var fx = cx + 0.03 * r, fy = cy + 0.07 * r;
        var fillShape = bl(fx, fy, 0.76 * r, 0.44 * r, seed + 30, 0.06);
        var fill = PS.form(grp, 'Начинка', fillShape, st.meat, st, {
            noSmooth: true,
            shades: [SB(st.meatDark, 42, 8, fx + 0.3 * r, fy + 0.16 * r, 0.46 * r, 0.28 * r, seed + 31),
                     SB(st.meatLight, 36, 7, fx - 0.26 * r, fy - 0.1 * r, 0.38 * r, 0.22 * r, seed + 32),
                     SB(st.broth, 34, 8, fx - 0.05 * r, fy + 0.14 * r, 0.55 * r, 0.17 * r, seed + 33)],
            outlineW: 1.25, outlineHex: st.ink, outlineOp: 78, seed: seed + 30
        });
        // кусочки мяса, лук, зелень, бульонные блики
        var cols = [st.meatLight, st.meatDark, st.meat, '#9B5C40', '#7C4630', '#B27252'];
        for (var m = 0; m < 9; m++) {
            var ma = rnd() * 6.283, mr = rnd() * 0.64;
            var mx = fx + Math.cos(ma) * 0.6 * r * mr, my = fy + Math.sin(ma) * 0.33 * r * mr;
            PS.fill(fill.ink, PS.shift(PS.blob(mx, my, (0.08 + rnd() * 0.08) * r, (0.05 + rnd() * 0.05) * r, seed + 40 + m, 7, 0.15, rnd() * 3), ox, oy), cols[m % cols.length], 86, 0.9);
        }
        for (var g = 0; g < 5; g++) {
            var ga = rnd() * 6.283, gr = rnd() * 0.65;
            var gx = fx + Math.cos(ga) * 0.6 * r * gr, gy = fy + Math.sin(ga) * 0.32 * r * gr;
            if (g % 2 === 0) PS.dot(fill.ink, ox + gx, oy + gy, 2.2 + rnd() * 1.4, st.herb, seed + 60 + g, 90);
            else PS.fill(fill.ink, PS.shift(PS.blob(gx, gy, 3.4, 2.0, seed + 70 + g, 7, 0.18, rnd() * 3), ox, oy), '#F1E0C1', 82, 0.5);
        }
        // сочные блики
        PS.fill(fill.ink, PS.shift(PS.blob(fx - 0.34 * r, fy - 0.12 * r, 0.22 * r, 0.07 * r, seed + 80, 8, 0.1, -0.2), ox, oy), '#FFE5C4', 38, 1.8);
        PS.fill(fill.ink, PS.shift(PS.blob(fx + 0.1 * r, fy + 0.08 * r, 0.26 * r, 0.06 * r, seed + 81, 8, 0.1, -0.1), ox, oy), st.brothLight, 34, 1.6);
        PS.dot(fill.ink, ox + fx + 0.05 * r, oy + fy - 0.14 * r, 2.0, '#FFF4DF', seed + 82, 72);
        PS.dot(fill.ink, ox + fx + 0.22 * r, oy + fy + 0.03 * r, 1.6, '#FFF4DF', seed + 83, 60);
        // капля бульона на оболочке
        var drop = PS.form(grp, 'Капля бульона', cp(PS.blob(cx + 0.46 * r, cy + 0.44 * r, 0.085 * r, 0.13 * r, seed + 90, 8, 0.08)), st.broth, st, {
            noSmooth: true, shades: [SB(st.brothLight, 45, 2, cx + 0.43 * r, cy + 0.4 * r, 0.05 * r, 0.06 * r, seed + 91)], outlineW: 0.95, outlineOp: 68, seed: seed + 90
        });
        ln(fill.ink, [[cx - 0.18 * r, cy + 0.17 * r], [cx + 0.02 * r, cy + 0.22 * r], [cx + 0.22 * r, cy + 0.16 * r]], 0.85, st.doughDeep, 42, seed + 92, 1.4);
    }

    PS.log('K: dumplings');
    // задние хинкали
    wholeK(160, 184, 58, 11, -0.04, st.dough, root); PS.log('K: k1');
    wholeK(318, 172, 62, 23, 0.05, st.dough, root); PS.log('K: k2');
    wholeK(198, 252, 66, 37, -0.03, st.dough, root); PS.log('K: k3');
    wholeK(358, 240, 68, 49, 0.06, st.dough, root); PS.log('K: k4');
    cutK(268, 306, 62, 61, st.dough, root); PS.log('K: cut');
    PS.log('K: dumplings done');

    // зелень
    function sprig(name, x, y, sc, angle, seed) {
        var grp = PS.sub(root, name);
        var lay = PS.inkLayer(grp, 'Веточка');
        var rnd = PS.rng(seed);
        PS.stroke(lay, cp([[x, y], [x + Math.cos(angle) * 22 * sc, y + Math.sin(angle) * 22 * sc - 8 * sc], [x + Math.cos(angle) * 46 * sc, y + Math.sin(angle) * 46 * sc - 10 * sc]]), 1.15 * sc, st.herbShade, { seed: seed, opacity: 88, variation: 0.2 });
        for (var q = 0; q < 5; q++) {
            var tt = 0.24 + q * 0.17;
            var bx = x + Math.cos(angle) * 46 * sc * tt, by = y + Math.sin(angle) * 46 * sc * tt - 9 * sc * tt;
            var side = q % 2 === 0 ? 1 : -1;
            var la = angle + side * (0.95 + (rnd() - 0.5) * 0.3) + (side > 0 ? 0.25 : -0.25);
            var ll = (15 + (rnd() - 0.5) * 7) * sc * (1 - 0.1 * q);
            var tipx = bx + Math.cos(la) * ll, tipy = by + Math.sin(la) * ll;
            var leafPts = PS.leaf(bx, by, tipx, tipy, 0.3, seed + 5 + q);
            PS.fill(lay, cp(leafPts), q % 2 === 0 ? st.leaf : st.leafDark, 88, 0.3);
            // светлая половинка листа
            var midx = (bx + tipx) / 2, midy = (by + tipy) / 2;
            PS.fill(lay, cp(PS.leaf(bx + 1, by - 1, midx, midy, 0.22, seed + 20 + q)), st.leafLight, 45, 0.8);
            PS.stroke(lay, cp([[bx, by], [midx, midy], [tipx, tipy]]), 0.8 * sc, st.leafShade, { seed: seed + 30 + q, opacity: 62, variation: 0.15 });
        }
    }
    sprig('Зелень 1', 104, 350, 1.25, -0.35, 201);
    sprig('Зелень 2', 412, 330, 1.05, 0.55, 221);
    sprig('Зелень 3', 328, 370, 0.72, 0.2, 241);
    // перец горошком
    var rndp = PS.rng(303);
    var pg = PS.sub(root, 'Перец');
    var pl = PS.inkLayer(pg, 'Горошины перца');
    for (i = 0; i < 22; i++) {
        var pa = rndp() * 6.283, pr = 0.2 + rndp() * 0.75;
        var px = 260 + Math.cos(pa) * 178 * pr, py = 250 + Math.sin(pa) * 116 * pr;
        PS.dot(pl, ox + px, oy + py, 1.4 + rndp() * 1.5, i % 4 === 0 ? '#5A3C2D' : st.pepper, 310 + i, 85);
    }
    // пар: тонкие полупрозрачные струйки
    var steam = PS.sub(root, 'Пар');
    var stl = PS.inkLayer(steam, 'Струйки пара');
    function steamWisp(pts, width, opacity, seed) {
        PS.stroke(stl, cp(pts), width, st.steam, { seed: seed, opacity: opacity, feather: 3.2, taper: true, variation: 0.22, minFrac: 0.12 });
    }
    steamWisp([[154, 194], [136, 162], [160, 130], [140, 96]], 10, 26, 401);
    steamWisp([[286, 160], [268, 124], [294, 92], [276, 58]], 11, 25, 402);
    steamWisp([[378, 184], [400, 152], [378, 118], [394, 86]], 10, 24, 403);
    steamWisp([[224, 310], [208, 280], [228, 248], [216, 218]], 8, 18, 404);
    steamWisp([[342, 306], [356, 276], [338, 246], [348, 216]], 8, 17, 405);
    PS.log('K: done');
    return root;
}

// =====================================================================
//  Хачапури по-аджарски
// =====================================================================
function drawHachapuri(parent, ox, oy, st) {
    var root = PS.sub(parent, 'Хачапури по-аджарски');
    var LW = st.lw;
    function cp(pts) { return PS.shift(pts, ox, oy); }
    function bl(cx, cy, rx, ry, seed, irr) { return PS.blob(ox + cx, oy + cy, rx, ry, seed, 9, irr === undefined ? 0.035 : irr); }
    function SB(hex, op, feather, cx, cy, rx, ry, seed) {
        return { name: 'Тон', pts: bl(cx, cy, rx, ry, seed), noSmooth: true, hex: hex, op: op, feather: feather };
    }
    function ln(layer, pts, width, hex, opacity, seed, feather) {
        PS.stroke(layer, cp(pts), width, hex, { seed: seed || 1, opacity: opacity === undefined ? st.inkOp : opacity, feather: feather === undefined ? 0.18 : feather, taper: true, variation: 0.14 });
    }
    var gs, l, i;
    PS.log('H: start');

    // тень
    gs = PS.sub(root, 'Тень');
    l = PS.inkLayer(gs, 'Мягкая тень');
    PS.fill(l, PS.shift(PS.blob(240, 304, 200, 34, 2, 10, 0.04), ox, oy), '2E2020', 26, 10);
    PS.fill(l, PS.shift(PS.blob(236, 298, 160, 22, 3, 9, 0.04), ox, oy), '2E2020', 22, 5);

    // деревянная доска
    var board = PS.form(root, 'Доска', cp([[28, 250], [60, 300], [148, 334], [246, 344], [344, 330], [414, 290], [436, 240], [420, 206], [336, 222], [240, 230], [142, 224], [62, 208], [34, 220]]), st.board, st, {
        shades: [SB(st.boardShade, 38, 14, 380, 280, 70, 50, 4), SB(st.boardLight, 42, 12, 130, 252, 70, 34, 5), SB(st.boardShade, 26, 8, 238, 330, 140, 14, 6)],
        outlineW: 1.5, seed: 4
    });
    ln(board.ink, [[50, 254], [132, 270], [240, 278], [356, 262]], 0.95, st.boardShade, 48, 7);
    ln(board.ink, [[64, 278], [152, 298], [254, 304], [372, 286]], 0.9, st.boardShade, 44, 8);
    ln(board.ink, [[74, 320], [164, 335], [258, 337], [350, 326], [412, 296]], 0.95, st.boardShade, 50, 9);
    ln(board.ink, [[96, 330], [190, 343], [288, 338], [378, 318]], 0.8, st.boardLight, 46, 10);
    ln(board.ink, [[66, 296], [120, 314], [190, 322]], 0.8, st.boardLight, 40, 11);
    ln(board.ink, [[310, 314], [364, 300], [408, 274]], 0.8, st.boardShade, 38, 12);
    PS.log('H: board');

    // лодочка из теста
    var boat = PS.form(root, 'Лодочка', cp([[42, 186], [36, 210], [62, 248], [108, 280], [164, 300], [226, 308], [290, 300], [342, 278], [392, 244], [418, 206], [410, 178], [374, 170], [338, 190], [292, 206], [226, 212], [152, 206], [98, 194], [66, 176]]), st.crust, st, {
        shades: [SB(st.crustShade, 40, 13, 352, 258, 62, 42, 21), SB(st.crustShade, 34, 12, 246, 292, 104, 20, 22),
                 SB(st.crustLight, 46, 12, 100, 212, 54, 30, 23), SB(st.crustLight, 34, 8, 344, 192, 36, 16, 24),
                 SB(st.crustDark, 28, 6, 78, 216, 22, 12, 25), SB(st.crustDark, 30, 6, 176, 288, 26, 11, 26),
                 SB(st.crustDark, 28, 6, 294, 290, 24, 11, 27), SB(st.crustDark, 26, 6, 392, 222, 17, 12, 28),
                 SB(st.crustLight, 32, 7, 284, 298, 48, 8, 29)],
        outlineW: 1.55, seed: 21
    });
    // румяные пузыри и маслянистый блеск на тесте
    var blisters = [[80, 208, 10, 6], [124, 264, 15, 8], [192, 290, 16, 7], [300, 290, 14, 7], [366, 254, 13, 8], [400, 200, 10, 8], [68, 188, 8, 5], [332, 196, 10, 6]];
    for (i = 0; i < blisters.length; i++) {
        ln(board.ink, [[blisters[i][0] - blisters[i][2], blisters[i][1] + 1], [blisters[i][0], blisters[i][1] - 3], [blisters[i][0] + blisters[i][2] * 0.8, blisters[i][1]]], 1.0, st.crustLight, 40, 30 + i, 1.4);
    }
    ln(board.ink, [[82, 190], [128, 208], [182, 214]], 2.4, st.crustLight, 50, 40, 2.2);
    ln(board.ink, [[302, 214], [352, 196], [392, 186]], 2.2, st.crustLight, 44, 41, 2.2);
    PS.log('H: boat');

    // сырная начинка
    var cavity = PS.form(root, 'Сыр', cp([[94, 188], [126, 204], [178, 214], [238, 218], [296, 212], [344, 198], [374, 186], [392, 202], [366, 232], [320, 258], [262, 276], [206, 278], [152, 266], [108, 242], [82, 208]]), st.cheese, st, {
        shades: [SB(st.cheeseShade, 42, 12, 292, 256, 76, 28, 51), SB(st.cheeseLight, 46, 12, 204, 232, 70, 22, 52),
                 SB(st.cheeseShade, 30, 10, 126, 226, 30, 20, 53), SB(st.cheeseLight, 34, 8, 252, 202, 70, 12, 54),
                 SB(st.cheeseDeep, 26, 7, 340, 214, 28, 16, 55), SB(st.cheeseDeep, 22, 7, 112, 204, 22, 14, 56)],
        outlineW: 1.35, seed: 51
    });
    // пузырьки сыра
    var bub = [[122, 214, 12], [154, 232, 8], [196, 224, 11], [300, 238, 11], [334, 218, 8], [262, 262, 9], [182, 258, 7], [350, 204, 6]];
    for (i = 0; i < bub.length; i++) {
        var bx = bub[i][0], by = bub[i][1], br = bub[i][2];
        PS.fill(cavity.ink, cp(PS.blob(bx + 1.5, by + br * 0.3, br, br * 0.66, 60 + i, 8, 0.1)), st.cheeseDeep, 32, 2.6);
        PS.fill(cavity.ink, cp(PS.blob(bx, by, br, br * 0.72, 70 + i, 8, 0.12)), st.cheeseLight, 80, 0.6);
        ln(cavity.ink, [[bx - br * 0.82, by + br * 0.14], [bx - br * 0.2, by + br * 0.62], [bx + br * 0.45, by + br * 0.52], [bx + br * 0.86, by + br * 0.02]], 0.85, st.cheeseDeep, 60, 80 + i);
        PS.fill(cavity.ink, cp(PS.blob(bx - br * 0.3, by - br * 0.28, br * 0.34, br * 0.16, 90 + i, 7, 0.12)), '#FFF8E0', 72, 0.6);
    }
    // сырный потёк через бортик
    var drip = PS.form(root, 'Сырный потёк', cp([[366, 194], [388, 202], [394, 224], [384, 250], [396, 266], [388, 280], [372, 268], [370, 240], [360, 212]]), st.cheese, st, {
        shades: [SB(st.cheeseLight, 48, 5, 382, 224, 9, 24, 101), SB(st.cheeseShade, 38, 5, 380, 268, 9, 10, 102)], outlineW: 1.3, seed: 101
    });
    ln(drip.ink, [[384, 210], [386, 230], [378, 246]], 1.2, st.cheeseLight, 58, 103);
    PS.log('H: cheese');

    // яичный белок
    var white = PS.form(root, 'Яичный белок', cp([[196, 216], [222, 202], [258, 208], [284, 200], [306, 216], [310, 242], [288, 262], [250, 268], [214, 258], [194, 238]]), st.eggWhite, st, {
        shades: [SB(st.eggWhiteShade, 38, 8, 256, 258, 46, 14, 111), SB('#FFFDF7', 46, 7, 232, 220, 26, 12, 112), SB(st.eggWhiteShade, 28, 6, 300, 244, 14, 14, 113)],
        outlineW: 1.3, seed: 111
    });
    // желток
    var yolk = PS.form(root, 'Желток', bl(256, 234, 29, 23, 121, 0.045), st.yolk, st, {
        noSmooth: true,
        shades: [SB(st.yolkShade, 44, 7, 270, 244, 18, 12, 122), SB(st.yolkLight, 48, 6, 244, 224, 15, 10, 123), SB(st.yolkLight, 40, 3, 248, 222, 7, 4, 124)],
        outlineW: 1.25, seed: 121
    });
    PS.fill(yolk.ink, cp(PS.blob(242, 226, 4.2, 2.6, 125, 7, 0.1, -0.4)), '#FFF8DC', 82, 0.6);
    PS.dot(yolk.ink, ox + 272, oy + 224, 2.4, '#FFF0B8', 126, 68);
    PS.log('H: egg');

    // тающий кусочек масла
    var melt = PS.sub(root, 'Масло');
    l = PS.inkLayer(melt, 'Масляная лужица');
    PS.fill(l, cp(PS.blob(322, 240, 28, 10, 131, 9, 0.08)), st.butter, 42, 6);
    var butter = PS.form(melt, 'Кусочек масла', cp([[304, 214], [324, 205], [346, 212], [346, 230], [326, 240], [304, 232]]), st.butter, st, {
        shades: [SB(st.butterLight, 55, 5, 320, 214, 14, 6, 132), SB(st.butterShade, 40, 5, 332, 234, 12, 5, 133)], outlineW: 1.2, seed: 131
    });
    ln(butter.ink, [[310, 216], [326, 210], [340, 214]], 1.3, st.butterLight, 62, 134);

    // зелень на хачапури
    function leafOnTop(x, y, ang, sc, seed) {
        var tipx = x + Math.cos(ang) * 20 * sc, tipy = y + Math.sin(ang) * 20 * sc;
        PS.fill(l, cp(PS.leaf(x, y, tipx, tipy, 0.3, seed)), st.leaf, 90, 0.25);
        PS.stroke(l, cp([[x, y], [(x + tipx) / 2, (y + tipy) / 2], [tipx, tipy]]), 0.8 * sc, st.leafDark, { seed: seed + 1, opacity: 65, variation: 0.15 });
    }
    leafOnTop(140, 196, -0.5, 1.1, 141);
    leafOnTop(158, 194, 0.35, 0.95, 151);
    leafOnTop(358, 184, 0.5, 1.05, 161);
    leafOnTop(372, 180, -0.2, 0.85, 171);
    leafOnTop(214, 244, 0.4, 0.8, 181);
    leafOnTop(286, 264, -0.35, 0.85, 191);
    // перец на сыре
    var rnd = PS.rng(555);
    for (i = 0; i < 14; i++) {
        var cxp = 116 + rnd() * 256, cyp = 206 + rnd() * 76;
        PS.dot(cavity.ink, ox + cxp, oy + cyp, 1.2 + rnd() * 1.2, st.pepper, 200 + i, 78);
    }
    // пар
    var steam = PS.sub(root, 'Пар');
    var stl = PS.inkLayer(steam, 'Струйки пара');
    function wisp(pts, width, opacity, seed) {
        PS.stroke(stl, cp(pts), width, st.steam, { seed: seed, opacity: opacity, feather: 3.0, taper: true, variation: 0.22, minFrac: 0.12 });
    }
    wisp([[148, 178], [130, 146], [152, 114], [134, 80]], 10, 26, 211);
    wisp([[268, 176], [252, 140], [276, 106], [258, 72]], 11, 25, 212);
    wisp([[358, 168], [378, 138], [358, 104], [372, 72]], 10, 24, 213);
    PS.log('H: done');
    return root;
}
