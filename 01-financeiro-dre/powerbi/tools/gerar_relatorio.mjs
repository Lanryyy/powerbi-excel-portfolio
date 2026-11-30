// Gera o relatório (PBIR) do Projeto 1 — Financeiro e DRE: duas páginas, barra lateral retrátil, cards HTML, gráficos Deneb.
// Uso (com o Power BI Desktop FECHADO): node tools/gerar_relatorio.mjs
// Recria páginas, visuais, indicadores (bookmarks), interações e o registro dos visuais personalizados.
// Página 1 tem dois layouts alternados por indicadores ("aberto" e "recolhido"); a página 2 tem só o layout aberto.
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import * as dk from '../../../shared/componentes/deneb_kit.mjs';
import { cssHtml } from './estilos_html.mjs';
import * as g from './graficos_deneb.mjs';

const AQUI = path.dirname(fileURLToPath(import.meta.url));
const REPORT = path.join(AQUI, '..', 'FinanceiroDRE.Report');
const DEF = path.join(REPORT, 'definition');
const PAGE1 = 'visaoexecutiva0001';
const PAGE2 = 'dreorcadorealizado2';

const SCHEMA_VISUAL = 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.11.0/schema.json';
const SCHEMA_BOOKMARK = 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/bookmark/2.1.0/schema.json';
const HTML_VISUAL = 'htmlContent443BE3AD55E043BF878BED274D3A6855';
const DENEB_VISUAL = dk.DENEB_VISUAL;

// ---------- tema (escuro) — mesma paleta do protótipo aprovado
const C = {
  canvas: '#0D1524', panel: '#162236', border: '#26344D', side: '#0A111E', ink: '#E8EDF5', ink2: '#9BA9BF', ink3: '#66758E',
  marca: '#5B9BEA', neg: '#E5737A', bom: '#3DB48D', atencao: '#DDA94E', zebra: '#121C2E',
};
dk.configurar({ destaque: C.ink, suave: C.ink2, texto: C.ink, marca: C.marca, neg: C.neg, bom: C.bom, atencao: C.atencao });
const UI = 'Segoe UI';
const NUM = 'Bahnschrift';

// ---------- utilidades
const writeJson = (p, o) => { fs.mkdirSync(path.dirname(p), { recursive: true }); fs.writeFileSync(p, JSON.stringify(o, null, 2) + '\n'); };
const L = (v) => ({ expr: { Literal: { Value: v } } });
const S = (t) => L(`'${String(t).replace(/'/g, "''")}'`);
const D = (n) => L(`${n}D`);
const B = (b) => L(b ? 'true' : 'false');
const color = (hex) => ({ solid: { color: { expr: { Literal: { Value: `'${hex}'` } } } } });
const fixo = (prefixo, k) => prefixo + crypto.createHash('sha1').update('financeiro-dre/' + k).digest('hex').slice(0, 20);
const col = (entity, prop) => ({ Column: { Expression: { SourceRef: { Entity: entity } }, Property: prop } });
const mea = (prop) => ({ Measure: { Expression: { SourceRef: { Entity: 'Medidas' } }, Property: prop } });
const proj = (field, display) => {
  const k = Object.keys(field)[0];
  const p = { field, queryRef: `${field[k].Expression.SourceRef.Entity}.${field[k].Property}`, nativeQueryRef: field[k].Property };
  if (display) p.displayName = display;
  return p;
};

const noBox = {
  title: [{ properties: { show: B(false) } }],
  background: [{ properties: { show: B(false) } }],
  border: [{ properties: { show: B(false) } }],
  dropShadow: [{ properties: { show: B(false) } }],
};
// "Manter ordem das camadas": sem isso o Service traz o visual sob o mouse para a frente e cobre os vizinhos
const manterCamada = { general: [{ properties: { keepLayerOrder: B(true) } }] };
const semPadding = { padding: [{ properties: { top: D(0), bottom: D(0), left: D(0), right: D(0) } }] };

// ---------- construtor de página
class Pagina {
  constructor(id, nome) {
    this.id = id; this.nome = nome; this.visuals = []; this.slicers = {}; this.z = 1000; this.estado = 'unico'; this.seq = 0;
  }
  add(kind, pos, visual, extra = {}, desc = '') {
    const name = fixo('', `${this.id}/${this.estado}/${desc || kind}/${++this.seq}`);
    const box = pos.map(Math.round);
    const json = { $schema: SCHEMA_VISUAL, name, position: { x: box[0], y: box[1], z: (this.z += 100), height: box[3], width: box[2], tabOrder: this.z }, visual, ...extra };
    this.visuals.push({ name, kind, estado: this.estado, desc: desc || kind, pos: box, json });
    return name;
  }
  grupo(pos, nome, o = {}) {
    const name = fixo('', `${this.id}/${this.estado}/grupo/${nome}`);
    const box = pos.map(Math.round);
    const extra = {};
    if (o.hidden) extra.isHidden = true;
    const json = { $schema: SCHEMA_VISUAL, name, position: { x: box[0], y: box[1], z: (this.z += 100), height: box[3], width: box[2], tabOrder: this.z }, visualGroup: { displayName: nome, groupMode: 'ScaleMode' }, ...extra };
    this.visuals.push({ name, kind: 'group', estado: this.estado, desc: `group:${nome}`, pos: box, json });
    return name;
  }
}
const extraDe = (o = {}) => ({ ...(o.hidden ? { isHidden: true } : {}), ...(o.parentGroupName ? { parentGroupName: o.parentGroupName } : {}), ...(o.syncGroup ? { syncGroup: o.syncGroup } : {}) });

// ---------- componentes
function textbox(pg, pos, text, o = {}) {
  const need = Math.ceil((o.size || 11) * 1.34) + 22;
  const runs = [{ value: text, textStyle: { fontSize: `${o.size || 11}pt`, fontWeight: o.bold ? 'bold' : 'normal', color: o.color || C.ink, fontFamily: o.family || UI } }];
  return pg.add('textbox', [pos[0], pos[1] - 8, pos[2], Math.max(pos[3], need)], {
    visualType: 'textbox',
    objects: { general: [{ properties: { paragraphs: [{ textRuns: runs, horizontalTextAlignment: o.align || 'left' }] } }] },
    visualContainerObjects: { ...noBox },
    drillFilterOtherVisuals: true,
  }, extraDe(o), `textbox:${text.slice(0, 24)}`);
}

function cardNativo(pg, pos, medida, o = {}) {
  return pg.add('card', pos, {
    visualType: 'cardVisual',
    query: { queryState: { Data: { projections: [proj(mea(medida))] } } },
    objects: {
      value: [{ properties: { show: B(true) } }, { properties: { fontSize: D(o.size || 18), fontFamily: S(o.family || UI), bold: B(o.bold !== false), fontColor: color(o.color || C.ink), horizontalAlignment: S('left'), labelDisplayUnits: D(1) }, selector: { id: 'default' } }],
      label: [{ properties: { show: B(false) }, selector: { id: 'default' } }],
      fillCustom: [{ properties: { show: B(false) } }],
      outline: [{ properties: { show: B(false) }, selector: { id: 'default' } }],
      padding: [{ properties: { paddingSelection: S('Custom'), topMargin: D(0), leftMargin: D(0), rightMargin: D(0), bottomMargin: D(0) }, selector: { id: 'default' } }],
    },
    visualContainerObjects: { ...noBox },
    drillFilterOtherVisuals: true,
  }, extraDe(o), `card:${medida}`);
}

function htmlVisual(pg, pos, medida, o = {}) {
  const css = cssHtml(medida, { estado: pg.estado, indice: o.indice ?? 0 });
  return pg.add('html', pos, {
    visualType: HTML_VISUAL,
    query: { queryState: { content: { projections: [proj(mea(medida))] } } },
    objects: css ? { stylesheet: [{ properties: { stylesheet: S(css) } }] } : {},
    visualContainerObjects: { ...noBox, ...manterCamada, ...semPadding, visualHeader: [{ properties: { show: B(false) } }] },
    drillFilterOtherVisuals: true,
  }, extraDe(o), `html:${medida}`);
}

function slicer(pg, pos, entity, prop, display, selecionado, o = {}) {
  const sel = selecionado === undefined ? {} : { filter: { filter: { Version: 2, From: [{ Name: 'c', Entity: entity, Type: 0 }], Where: [{ Condition: { In: { Expressions: [{ Column: { Expression: { SourceRef: { Source: 'c' } }, Property: prop } }], Values: [[{ Literal: { Value: `${selecionado}L` } }]] } } }] } } };
  const name = pg.add('slicer', pos, {
    visualType: 'slicer',
    query: { queryState: { Values: { projections: [{ ...proj(col(entity, prop), display), active: true }] } } },
    objects: {
      data: [{ properties: { mode: S('Dropdown') } }],
      header: [{ properties: { show: B(false) } }],
      items: [{ properties: { fontColor: color(C.ink), background: color(C.panel), textSize: D(11), fontFamily: S(UI) } }],
      general: [{ properties: { ...sel, selfFilterEnabled: B(true) } }],
      selection: [{ properties: { selectAllCheckboxEnabled: B(true), singleSelect: B(false) } }],
    },
    visualContainerObjects: {
      title: [{ properties: { show: B(false) } }],
      background: [{ properties: { show: B(true), color: color(C.panel), transparency: D(0) } }],
      border: [{ properties: { show: B(true), color: color(C.border), radius: D(6) } }],
      padding: [{ properties: { top: D(0), bottom: D(0), left: D(0), right: D(0) } }],
    },
    syncGroup: { groupName: `sync-${prop}`, fieldChanges: true, filterChanges: true },
    drillFilterOtherVisuals: true,
  }, extraDe(o), `slicer:${display}`);
  pg.slicers[name] = { entity, prop };
  return name;
}

function botao(pg, pos, linkProps, o = {}) {
  return pg.add('button', pos, {
    visualType: 'actionButton',
    objects: { icon: [{ properties: { show: B(false) } }, { properties: { shapeType: S('blank') }, selector: { id: 'default' } }], fill: [{ properties: { show: B(false) } }], outline: [{ properties: { show: B(false) } }], text: [{ properties: { show: B(false) } }] },
    visualContainerObjects: { visualLink: [{ properties: { show: B(true), ...linkProps } }] },
    drillFilterOtherVisuals: true,
  }, extraDe(o), o.desc || 'button');
}
const botaoIndicador = (pg, pos, bookmark, tip, o) => botao(pg, pos, { type: S('Bookmark'), bookmark: S(bookmark), tooltip: S(tip) }, { desc: `button:${tip}`, ...o });
const botaoLimpar = (pg, pos, tip, o) => botao(pg, pos, { type: S('ClearAllSlicers'), tooltip: S(tip) }, { desc: `button:${tip}`, ...o });
const botaoPagina = (pg, pos, pagina, tip, o) => botao(pg, pos, { type: S('PageNavigation'), navigationSection: S(pagina), tooltip: S(tip) }, { desc: `button:${tip}`, ...o });

// painel: forma arredondada + régua de 4 px (marca) + título + subtítulo
function painel(pg, pos, titulo, sub, o = {}) {
  const [x, y, w, h] = pos;
  const ids = [];
  ids.push(pg.add('shape', pos, {
    visualType: 'shape',
    objects: {
      shape: [{ properties: { tileShape: S('rectangleRoundedByPixel'), roundEdge: L('8L') }, selector: { id: 'default' } }],
      fill: [{ properties: { show: B(true) } }, { properties: { fillColor: color(C.panel), transparency: D(0) }, selector: { id: 'default' } }],
      outline: [{ properties: { show: B(true) } }, { properties: { lineColor: color(C.border), transparency: D(0), weight: D(1) }, selector: { id: 'default' } }],
    },
    visualContainerObjects: { ...noBox, ...manterCamada, ...semPadding },
    drillFilterOtherVisuals: true,
  }, extraDe(o), `painel:${titulo}`));
  ids.push(pg.add('shape', [x, y, w, 4], {
    visualType: 'shape',
    objects: { shape: [{ properties: { tileShape: S('rectangle') }, selector: { id: 'default' } }], fill: [{ properties: { show: B(true) } }, { properties: { fillColor: color(C.marca), transparency: D(0) }, selector: { id: 'default' } }], outline: [{ properties: { show: B(false) } }] },
    visualContainerObjects: { ...noBox, ...manterCamada, ...semPadding },
    drillFilterOtherVisuals: true,
  }, extraDe(o), `regua:${titulo}`));
  ids.push(textbox(pg, [x + 20, y + 14, w - 40, 26], titulo, { size: 11, bold: true, ...o }));
  ids.push(textbox(pg, [x + 20, y + 38, w - 40, 20], sub, { size: 9, color: C.ink2, ...o }));
  return ids;
}

function deneb(pg, pos, grafico, o = {}) {
  const { campos, spec } = grafico;
  return pg.add('deneb', pos, dk.montarVisualDeneb(campos, spec), extraDe(o), `deneb:${o.desc || ''}`);
}

// matriz nativa da DRE (linhas = dDRE[Linha DRE]); colunas = [medida, título, formato]
function matriz(pg, pos, colunas, o = {}) {
  const fonte = o.fonte || 12;
  return pg.add('matriz', pos, {
    visualType: 'pivotTable',
    query: {
      queryState: {
        Rows: { projections: [{ ...proj(col('dDRE', 'Linha DRE'), 'Conta'), active: true }] },
        Values: { projections: colunas.map(([m, t]) => proj(mea(m), t)) },
      },
      sortDefinition: { sort: [{ field: col('dDRE', 'Ordem'), direction: 'Ascending' }], isDefaultSort: false },
    },
    objects: {
      columnHeaders: [{ properties: { fontSize: D(fonte), fontFamily: S('Segoe UI Semibold'), fontColor: color(C.ink2), backColor: color(C.panel), alignment: S('Right'), wordWrap: B(false) } }],
      rowHeaders: [{ properties: { fontSize: D(fonte), fontFamily: S(UI), fontColor: color(C.ink), backColor: color(C.panel), wordWrap: B(false) } }],
      values: [{ properties: { fontSize: D(fonte), fontFamily: S(UI), fontColorPrimary: color(C.ink), backColorPrimary: color(C.panel), fontColorSecondary: color(C.ink), backColorSecondary: color(C.zebra), wordWrap: B(false) } }],
      subTotals: [{ properties: { rowSubtotals: B(false), columnSubtotals: B(false) } }],
      total: [{ properties: { totals: B(false) } }],
      grid: [{ properties: { gridVertical: B(false), gridHorizontal: B(false), outlineColor: color(C.panel), rowPadding: D(o.padding ?? 4) } }],
      columnFormatting: colunas.filter((c) => c[2]).map(([m, , f]) => ({ properties: f, selector: { metadata: `Medidas.${m}` } })),
    },
    visualContainerObjects: { ...noBox },
    drillFilterOtherVisuals: true,
  }, extraDe(o), `matriz:${o.desc || ''}`);
}
const FMT_MI = { labelDisplayUnits: D(1000000), labelPrecision: D(1) };
const FMT_PCT = { labelPrecision: D(1) };

// ---------- páginas
const bm = {
  ABERTA: fixo('Bookmark', 'BM_BARRA_ABERTA'),
  RECOLHIDA: fixo('Bookmark', 'BM_BARRA_RECOLHIDA'),
  PAG1_RECOLHIDA: fixo('Bookmark', 'BM_PAG1_RECOLHIDA'),
};
const FILTROS = [['dCalendario', 'Ano', 'Ano', 2025], ['dCalendario', 'Mês', 'Mês', undefined], ['dCentroCusto', 'Centro de Custo', 'Centro de custo', undefined]];
const KPIS = ['Card Receita Líquida', 'Card Margem Bruta', 'Card EBITDA', 'Card Lucro Líquido', 'Card Inadimplência'];

// layout da página 1 por estado
function layoutPagina1(pg, estado) {
  const aberto = estado === 'aberto';
  const hidden = !aberto;
  pg.estado = estado; pg.seq = 0;
  const X0 = aberto ? 296 : 88, W = aberto ? 1600 : 1808, top = aberto ? 96 : 76;
  const gap = 16, cardH = 164, base = 1056;

  let grupoBarra;
  const filhos = [];
  if (aberto) {
    grupoBarra = pg.grupo([0, 0, 272, 1080], 'Barra lateral (aberto)');
    filhos.push(htmlVisual(pg, [0, 0, 272, 1080], 'Barra Lateral HTML', { parentGroupName: grupoBarra }));
    FILTROS.forEach(([ent, prop, disp, sel], k) => filhos.push(slicer(pg, [24, 278 + k * 74, 224, 40], ent, prop, disp, sel, { parentGroupName: grupoBarra })));
    filhos.push(botaoIndicador(pg, [224, 18, 32, 32], bm.RECOLHIDA, 'Recolher barra lateral', { parentGroupName: grupoBarra }));
    filhos.push(botaoPagina(pg, [16, 164, 240, 40], PAGE2, 'Ir para DRE e Orçado × Realizado', { parentGroupName: grupoBarra }));
    filhos.push(botaoLimpar(pg, [24, 488, 224, 40], 'Limpar todos os filtros', { parentGroupName: grupoBarra }));
    cardNativo(pg, [X0, 12, 1250, 40], 'Título Dashboard', { size: 18 });
    cardNativo(pg, [X0, 56, 1250, 24], 'Data Atualização', { size: 9, bold: false, color: C.ink2 });
  } else {
    grupoBarra = pg.grupo([0, 0, 1920, 1080], 'Trilho e cabeçalho (recolhido)', { hidden: true });
    filhos.push(htmlVisual(pg, [0, 0, 64, 1080], 'Trilho HTML', { parentGroupName: grupoBarra }));
    filhos.push(htmlVisual(pg, [64, 0, 1856, 60], 'Cabeçalho HTML', { parentGroupName: grupoBarra }));
    filhos.push(botaoIndicador(pg, [16, 18, 32, 32], bm.ABERTA, 'Abrir barra lateral', { parentGroupName: grupoBarra }));
    filhos.push(botaoIndicador(pg, [8, 228, 48, 40], bm.ABERTA, 'Abrir filtros na barra lateral', { parentGroupName: grupoBarra }));
    filhos.push(botaoPagina(pg, [8, 164, 48, 40], PAGE2, 'Ir para DRE e Orçado × Realizado', { parentGroupName: grupoBarra }));
    filhos.push(botaoLimpar(pg, [8, 280, 48, 40], 'Limpar todos os filtros', { parentGroupName: grupoBarra }));
    cardNativo(pg, [296, 14, 900, 34], 'Título Dashboard', { size: 14, hidden });
  }

  // KPIs
  const cw = (W - 4 * gap) / 5;
  KPIS.forEach((m, i) => {
    const cx = Math.round(X0 + i * (cw + gap));
    htmlVisual(pg, [cx, top, i === 4 ? X0 + W - cx : Math.round(cw), cardH], m, { indice: i, hidden });
  });

  // linha 1: cascata e receita × despesa
  const y1 = top + cardH + gap, h1 = 370, wl = Math.round((W - gap) / 2);
  const pCasc = [X0, y1, wl, h1];
  const pRD = [X0 + wl + gap, y1, W - wl - gap, h1];
  painel(pg, pCasc, 'Da receita ao lucro líquido — DRE em cascata', 'R$ mi · barras azuis = totais · vermelho = deduções e custos', { hidden });
  deneb(pg, [pCasc[0] + 12, pCasc[1] + 68, pCasc[2] - 24, pCasc[3] - 80], g.graficoCascataDRE(), { hidden, desc: 'cascata' });
  painel(pg, pRD, 'Receita líquida × despesa total por mês', 'R$ mi · azul = receita · cinza-azulado = despesa', { hidden });
  deneb(pg, [pRD[0] + 12, pRD[1] + 68, pRD[2] - 24, pRD[3] - 80], g.graficoReceitaDespesa(), { hidden, desc: 'receita x despesa' });

  // linha 2: centro de custo e DRE resumida
  const y2 = y1 + h1 + gap, h2 = base - y2, w1 = Math.round((W - gap) * 0.38);
  const pCC = [X0, y2, w1, h2];
  const pDRE = [X0 + w1 + gap, y2, W - w1 - gap, h2];
  painel(pg, pCC, 'Despesas por centro de custo', 'R$ mi · despesas de venda e fixas', { hidden });
  deneb(pg, [pCC[0] + 12, pCC[1] + 68, pCC[2] - 24, pCC[3] - 80], g.graficoCentroCusto(), { hidden, desc: 'centro de custo' });
  painel(pg, pDRE, 'DRE gerencial resumida', 'R$ mi · % AV sobre a receita líquida · desvio contra o orçado', { hidden });
  matriz(pg, [pDRE[0] + 16, pDRE[1] + 54, pDRE[2] - 32, pDRE[3] - 60], [['Valor DRE', 'Realizado', FMT_MI], ['% AV', '% AV', FMT_PCT], ['Valor DRE Orçado', 'Orçado', FMT_MI], ['Desvio %', 'Desvio', FMT_PCT]], { hidden, padding: 0, desc: 'dre resumida' });

  const todos = pg.visuals.filter((v) => v.estado === estado && v.kind !== 'group').map((v) => v.name);
  const filhosSet = new Set(filhos);
  return { grupoBarra, filhos, todos, conteudo: todos.filter((n) => !filhosSet.has(n)) };
}

function paginaDRE(pg) {
  pg.estado = 'unico'; pg.seq = 0;
  const X0 = 296, W = 1600, top = 96, gap = 16, base = 1056;
  htmlVisual(pg, [0, 0, 272, 1080], 'Barra Lateral HTML Pág2');
  FILTROS.forEach(([ent, prop, disp, sel], k) => slicer(pg, [24, 278 + k * 74, 224, 40], ent, prop, disp, sel));
  botaoPagina(pg, [16, 116, 240, 40], PAGE1, 'Ir para Visão executiva');
  botaoIndicador(pg, [224, 18, 32, 32], bm.PAG1_RECOLHIDA, 'Recolher barra lateral (Visão executiva)');
  botaoLimpar(pg, [24, 488, 224, 40], 'Limpar todos os filtros');
  cardNativo(pg, [X0, 12, 1250, 40], 'Título DRE', { size: 18 });
  cardNativo(pg, [X0, 56, 1250, 24], 'Data Atualização', { size: 9, bold: false, color: C.ink2 });

  const hMat = 470;
  const pMat = [X0, top, W, hMat];
  painel(pg, pMat, 'DRE gerencial — realizado × orçado × ano anterior', 'R$ mi · % AV sobre a receita líquida · % AH contra o ano anterior');
  matriz(pg, [pMat[0] + 16, pMat[1] + 64, pMat[2] - 32, pMat[3] - 76],
    [['Valor DRE', 'Realizado', FMT_MI], ['% AV', '% AV', FMT_PCT], ['Valor DRE Orçado', 'Orçado', FMT_MI], ['Desvio R$', 'Desvio R$', FMT_MI], ['Desvio %', 'Desvio %', FMT_PCT], ['Valor DRE Ano Anterior', 'Ano anterior', FMT_MI], ['% AH', '% AH', FMT_PCT]],
    { fonte: 13, padding: 3, desc: 'dre completa' });

  const y2 = top + hMat + gap, h2 = base - y2, wl = Math.round((W - gap) / 2);
  const pDev = [X0, y2, wl, h2], pAg = [X0 + wl + gap, y2, W - wl - gap, h2];
  painel(pg, pDev, 'Maiores desvios contra o orçado', 'R$ mil · vermelho = pior que o orçado · verde = melhor');
  deneb(pg, [pDev[0] + 12, pDev[1] + 68, pDev[2] - 24, pDev[3] - 80], g.graficoDesvios(), { desc: 'desvios' });
  painel(pg, pAg, 'Aging dos recebíveis', 'R$ mi · posição na data de referência do filtro');
  deneb(pg, [pAg[0] + 12, pAg[1] + 68, pAg[2] - 24, pAg[3] - 80], g.graficoAging(), { desc: 'aging' });
  return { todos: pg.visuals.filter((v) => v.kind !== 'group').map((v) => v.name) };
}

const pg1 = new Pagina(PAGE1, 'Visão executiva');
const est1 = { aberto: layoutPagina1(pg1, 'aberto'), recolhido: layoutPagina1(pg1, 'recolhido') };
const pg2 = new Pagina(PAGE2, 'DRE e Orçado × Realizado');
const est2 = paginaDRE(pg2);

// ---------- escrita das páginas
function escreverPagina(pg, nomeExibicao) {
  const dir = path.join(DEF, 'pages', pg.id);
  fs.rmSync(path.join(dir, 'visuals'), { recursive: true, force: true });
  for (const v of pg.visuals) writeJson(path.join(dir, 'visuals', v.name, 'visual.json'), v.json);

  const ORIGEM = new Set(['pivotTable', DENEB_VISUAL]);
  const DESTINO = new Set([...ORIGEM, HTML_VISUAL, 'cardVisual']);
  const inter = [];
  for (const estado of new Set(pg.visuals.map((v) => v.estado))) {
    const doEstado = pg.visuals.filter((v) => v.estado === estado && v.json.visual);
    for (const o of doEstado.filter((v) => ORIGEM.has(v.json.visual.visualType)))
      for (const d of doEstado.filter((v) => DESTINO.has(v.json.visual.visualType)))
        if (o.name !== d.name) inter.push({ source: o.name, target: d.name, type: 'DataFilter' });
  }
  writeJson(path.join(dir, 'page.json'), {
    $schema: 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json',
    name: pg.id, displayName: nomeExibicao, displayOption: 'FitToPage', height: 1080, width: 1920,
    objects: { background: [{ properties: { color: color(C.canvas), transparency: D(0) } }] },
    visualInteractions: inter,
  });
  return inter.length;
}
const nInter = escreverPagina(pg1, 'Visão executiva') + escreverPagina(pg2, 'DRE e Orçado × Realizado');
writeJson(path.join(DEF, 'pages', 'pages.json'), {
  $schema: 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json',
  pageOrder: [PAGE1, PAGE2], activePageName: PAGE1,
});

// ---------- visuais personalizados
const repPath = path.join(DEF, 'report.json');
const rep = JSON.parse(fs.readFileSync(repPath, 'utf8'));
rep.publicCustomVisuals = [...new Set([...(rep.publicCustomVisuals || []), HTML_VISUAL, DENEB_VISUAL])];
writeJson(repPath, rep);

// ---------- indicadores (bookmarks)
const bmDir = path.join(DEF, 'bookmarks');
fs.rmSync(bmDir, { recursive: true, force: true });
const visualTypes = Object.fromEntries(pg1.visuals.filter((v) => v.json.visual).map((v) => [v.name, v.json.visual.visualType]));

function containerBookmark(bookmarkId, t, esconder, pg) {
  if (pg.slicers[t]) {
    const { entity, prop } = pg.slicers[t];
    const colExpr = col(entity, prop);
    return {
      filters: { byExpr: [{ name: fixo('', `bm-filter/${bookmarkId}/${t}`), type: 'Categorical', expression: colExpr, howCreated: 0 }] },
      singleVisual: { visualType: 'slicer', objects: { merge: { data: [{ properties: { mode: S('Dropdown') } }] } }, activeProjections: { Values: [colExpr] } },
    };
  }
  return { singleVisual: { visualType: visualTypes[t], objects: {}, ...(esconder ? { display: { mode: 'hidden' } } : {}) } };
}

function gravarBookmark(id, rotulo, esconder, alvos, grupos, opcoes = {}) {
  const hide = new Set(esconder);
  const containers = {};
  for (const t of alvos) containers[t] = containerBookmark(id, t, hide.has(t), pg1);
  writeJson(path.join(bmDir, `${id}.bookmark.json`), {
    $schema: SCHEMA_BOOKMARK, displayName: rotulo, name: id,
    options: { targetVisualNames: alvos, ...(grupos ? {} : { applyOnlyToTargetVisuals: true }), suppressData: true, suppressActiveSection: opcoes.mudarPagina ? false : true },
    explorationState: { version: '1.3', activeSection: PAGE1, sections: { [PAGE1]: { visualContainers: containers, ...(grupos ? { visualContainerGroups: grupos } : {}) } } },
  });
}
const A = est1.aberto, R = est1.recolhido;
const todosAlvos = [...A.todos, ...R.todos];
const gruposAberta = { [A.grupoBarra]: { isHidden: false }, [R.grupoBarra]: { isHidden: true } };
const gruposRecolhida = { [A.grupoBarra]: { isHidden: true }, [R.grupoBarra]: { isHidden: false } };
gravarBookmark(bm.ABERTA, 'Barra aberta', R.conteudo, todosAlvos, gruposAberta);
gravarBookmark(bm.RECOLHIDA, 'Barra recolhida', A.conteudo, todosAlvos, gruposRecolhida);
gravarBookmark(bm.PAG1_RECOLHIDA, 'Visão executiva · barra recolhida', A.conteudo, todosAlvos, gruposRecolhida, { mudarPagina: true });
writeJson(path.join(bmDir, 'bookmarks.json'), {
  $schema: 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/bookmarksMetadata/1.0.0/schema.json',
  items: [{ name: bm.ABERTA }, { name: bm.RECOLHIDA }, { name: bm.PAG1_RECOLHIDA }],
});

console.log(`${pg1.visuals.length} visuais na página 1 (${A.todos.length} aberto + ${R.todos.length} recolhido), ${pg2.visuals.length} na página 2, 3 indicadores, ${nInter} interações`);
