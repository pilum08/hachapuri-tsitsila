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
