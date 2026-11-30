// Gera o projeto EffectCraft promo_portfolio_reel.ecproj com as composições Reel_PT e Reel_EN
// (1920x1080, 30 fps, 20.0 s) seguindo _brief/video-roteiro.md + quadro do Projeto 4.

function repoDir() {
    var f = new File($.fileName);
    return f.parent.parent.parent.fsName;
}

function importar(caminho) {
    var io = new ImportOptions(new File(caminho));
    return app.project.importFile(io);
}

function animarProp(prop, pts) {
    for (var i = 0; i < pts.length; i++) {
        prop.setValueAtTime(pts[i][0], pts[i][1]);
    }
}

function criarReel(nomeComp, lang, assetsDir) {
    var comp = app.project.items.addComp(nomeComp, 1920, 1080, 1.0, 20.0, 30.0);

    // Fundo azul noturno #0D1524
    var bg = comp.layers.addSolid([13 / 255, 21 / 255, 36 / 255], 'Fundo_0D1524', 1920, 1080, 1.0, 20.0);
    bg.inPoint = 0.0;
    bg.outPoint = 20.0;

    function addImg(arq, nome, tIn, tOut, dur) {
        var it = importar(assetsDir + '/' + arq);
        var l = comp.layers.add(it);
        l.name = nome;
        l.startTime = 0.0;
        l.inPoint = tIn;
        l.outPoint = tOut;
        return l;
    }

    // --- Cena 1 (0 - 5 s): O problema ---
    var c1Caos = addImg('cena1_caos_' + lang + '.png', 'Cena1_Planilha_Caos', 0.0, 5.15);
    var tCaos = c1Caos.property('ADBE Transform Group');
    animarProp(tCaos.property('ADBE Position'), [
        [0.0, [940, 550]], [0.15, [974, 540]], [0.30, [948, 544]], [0.45, [968, 538]],
        [0.65, [960, 540]], [4.6, [960, 540]], [5.1, [740, 540]]
    ]);
    animarProp(tCaos.property('ADBE Scale'), [[0.0, [95, 95]], [0.55, [100, 100]], [4.6, [102, 102]]]);
    animarProp(tCaos.property('ADBE Opacity'), [[0.0, 0], [0.35, 100], [4.6, 100], [5.05, 0]]);

    var c1Al = addImg('cena1_alerta_' + lang + '.png', 'Cena1_Alerta', 0.35, 5.05);
    var tAl = c1Al.property('ADBE Transform Group');
    animarProp(tAl.property('ADBE Scale'), [
        [0.35, [92, 92]], [0.7, [103, 103]], [1.3, [98, 98]], [1.9, [103, 103]],
        [2.5, [98, 98]], [3.1, [103, 103]], [3.7, [98, 98]], [4.3, [102, 102]]
    ]);
    animarProp(tAl.property('ADBE Opacity'), [[0.35, 0], [0.65, 100], [4.55, 100], [5.0, 0]]);

    var c1Txt = addImg('cena1_texto_' + lang + '.png', 'Cena1_Texto', 0.15, 5.05);
    var tTxt = c1Txt.property('ADBE Transform Group');
    animarProp(tTxt.property('ADBE Position'), [[0.15, [960, 552]], [0.70, [960, 540]]]);
    animarProp(tTxt.property('ADBE Opacity'), [[0.15, 0], [0.70, 100], [4.55, 100], [5.0, 0]]);

    // --- Cena 2 (5 - 13 s): A transformação ---
    var c2Topo = addImg('cena2_topo_' + lang + '.png', 'Cena2_Topo', 4.95, 13.1);
    var tTopo = c2Topo.property('ADBE Transform Group');
    animarProp(tTopo.property('ADBE Position'), [[4.95, [960, 556]], [5.45, [960, 540]]]);
    animarProp(tTopo.property('ADBE Opacity'), [[4.95, 0], [5.35, 100], [12.6, 100], [13.05, 0]]);

    var slides = [
        ['cena2_p1_' + lang + '.png', 'Cena2_P1_Financeiro', 5.00, 7.15],
        ['cena2_p2_' + lang + '.png', 'Cena2_P2_Comercial', 6.85, 9.15],
        ['cena2_p4_' + lang + '.png', 'Cena2_P4_People', 8.85, 11.15],
        ['cena2_pdf_' + lang + '.png', 'Cena2_PDF_Relatorio', 10.85, 13.10]
    ];
    for (var i = 0; i < slides.length; i++) {
        var s = slides[i];
        var sl = addImg(s[0], s[1], s[2], s[3]);
        var ts = sl.property('ADBE Transform Group');
        var tIn = s[2], tOut = s[3];
        animarProp(ts.property('ADBE Position'), [
            [tIn, [1040, 540]], [tIn + 0.45, [960, 540]], [tOut - 0.35, [960, 540]], [tOut, [880, 540]]
        ]);
        animarProp(ts.property('ADBE Scale'), [
            [tIn, [96, 96]], [tIn + 0.45, [100, 100]], [tOut - 0.35, [102, 102]]
        ]);
        animarProp(ts.property('ADBE Opacity'), [
            [tIn, 0], [tIn + 0.38, 100], [tOut - 0.35, 100], [tOut, 0]
        ]);
    }

    // --- Cena 3 (13 - 20 s): Chamada / CTA (últimos 2 s parados para leitura) ---
    var c3Hs = addImg('cena3_hs.png', 'Cena3_Monograma_HS', 13.0, 20.0);
    var tHs = c3Hs.property('ADBE Transform Group');
    animarProp(tHs.property('ADBE Scale'), [[13.0, [86, 86]], [13.55, [100, 100]]]);
    animarProp(tHs.property('ADBE Opacity'), [[13.0, 0], [13.45, 100]]);

    var c3L1 = addImg('cena3_cta1_' + lang + '.png', 'Cena3_CTA_Linha1', 13.25, 20.0);
    var tL1 = c3L1.property('ADBE Transform Group');
    animarProp(tL1.property('ADBE Position'), [[13.25, [960, 558]], [13.80, [960, 540]]]);
    animarProp(tL1.property('ADBE Opacity'), [[13.25, 0], [13.75, 100]]);

    var c3L2 = addImg('cena3_cta2_' + lang + '.png', 'Cena3_CTA_Linha2', 13.40, 20.0);
    var tL2 = c3L2.property('ADBE Transform Group');
    animarProp(tL2.property('ADBE Position'), [[13.40, [960, 558]], [13.95, [960, 540]]]);
    animarProp(tL2.property('ADBE Opacity'), [[13.40, 0], [13.90, 100]]);

    var c3Sig = addImg('cena3_sig.png', 'Cena3_Assinatura', 13.85, 20.0);
    var tSig = c3Sig.property('ADBE Transform Group');
    animarProp(tSig.property('ADBE Position'), [[13.85, [960, 552]], [14.45, [960, 540]]]);
    animarProp(tSig.property('ADBE Opacity'), [[13.85, 0], [14.40, 100]]);

    return comp;
}

var raiz = repoDir().replace(/\\/g, '/');
var assetsDir = raiz + '/03-vitrine/video/assets';
criarReel('Reel_PT', 'pt', assetsDir);
criarReel('Reel_EN', 'en', assetsDir);
writeLn('Projeto montado com 2 composicoes: Reel_PT e Reel_EN');
