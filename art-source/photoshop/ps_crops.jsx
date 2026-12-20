// =====================================================================
//  Крупные фрагменты готового листа (Photoshop: duplicate → crop → PNG).
// =====================================================================
function exportCardCrops(cardPng, outDir) {
    var lf = new File("C:/Games/hachapuri/art-source/photoshop/crops_log.txt");
    lf.encoding = 'UTF-8'; lf.open('w'); lf.writeln('start'); lf.close();
    try {
        PS.init();
        var base = app.open(new File(cardPng));
        var crops = [
            { name: 'example_day_characters.png', x0: 0, y0: 120, x1: 1110, y1: 1200 },
            { name: 'example_day_hall_food.png', x0: 1030, y0: 120, x1: 1980, y1: 1200 },
            { name: 'example_day_faces.png', x0: 40, y0: 170, x1: 1090, y1: 760 }
        ];
        for (var i = 0; i < crops.length; i++) {
            var c = crops[i];
            var d = base.duplicate('_crop_' + i, true);
            d.crop([UnitValue(c.x0, 'px'), UnitValue(c.y0, 'px'), UnitValue(c.x1, 'px'), UnitValue(c.y1, 'px')]);
            var po = new PNGSaveOptions(); po.compression = 6; po.interlaced = false;
            d.saveAs(new File(outDir + '/' + c.name), po, true, Extension.LOWERCASE);
            d.close(SaveOptions.DONOTSAVECHANGES);
            PS.log('crop ' + c.name);
        }
        base.close(SaveOptions.DONOTSAVECHANGES);
        PS.log('OK');
    } catch (e) { 
        var f = new File("C:/Games/hachapuri/art-source/photoshop/crops_log.txt"); f.encoding = 'UTF-8'; f.open('a'); f.writeln('ERROR: ' + e.message + ' line ' + e.line); f.close();
    }
}
