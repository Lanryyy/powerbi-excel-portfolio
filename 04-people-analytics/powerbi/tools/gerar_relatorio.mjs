// Gera o relatório (PBIR) do Projeto 4 — People Analytics & DP (Horizonte Facilities, tema claro violeta).
// 3 páginas: Visão de pessoas (barra aberta/recolhida), Jornada e conformidade, Solicitações e SLA.
// Uso (com Power BI Desktop FECHADO): node tools/gerar_relatorio.mjs
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import * as dk from '../../../shared/componentes/deneb_kit.mjs';
import { cssHtml } from './estilos_html.mjs';
import * as g from './graficos_deneb.mjs';

const AQUI = path.dirname(fileURLToPath(import.meta.url));
const REPORT = path.join(AQUI, '..', 'PeopleAnalytics.Report');
const DEF = path.join(REPORT, 'definition');
const PAGE1 = 'visaopessoas0001';
const PAGE2 = 'jornadaconformidade0002';
const PAGE3 = 'solicitacoessla0003';

const SCHEMA_VISUAL = 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.11.0/schema.json';
const SCHEMA_BOOKMARK = 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/bookmark/2.1.0/schema.json';
const HTML_VISUAL = 'htmlContent443BE3AD55E043BF878BED274D3A6855';
const DENEB_VISUAL = dk.DENEB_VISUAL;

const C = {
  canvas: '#F6F5FA', panel: '#FFFFFF', border: '#E5E2EF', side: '#18213A', ink: '#111A2E', ink2: '#4B5A72', ink3: '#8A97AB',
  marca: '#6B4FC8', neg: '#C8455A', bom: '#1E9468', atencao: '#B87A14', zebra: '#F8F7FC', trilho: '#E5E2EF',
};
dk.configurar({ destaque: C.ink, suave: C.ink2, texto: C.ink, marca: C.marca, neg: C.neg, bom: C.bom, atencao: C.atencao });
const UI = 'Segoe UI';

const writeJson = (p, o) => { fs.mkdirSync(path.dirname(p), { recursive: true }); fs.writeFileSync(p, JSON.stringify(o, null, 2) + '\n'); };
const L = (v) => ({ expr: { Literal: { Value: v } } });
const S = (t) => L(`'${String(t).replace(/'/g, "''")}'`);
const D = (n) => L(`${n}D`);
const B = (b) => L(b ? 'true' : 'false');
const color = (hex) => ({ solid: { color: { expr: { Literal: { Value: `'${hex}'` } } } } });
const fixo = (prefixo, k) => prefixo + crypto.createHash('sha1').update('people-analytics/' + k).digest('hex').slice(0, 20);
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
const manterCamada = { general: [{ properties: { keepLayerOrder: B(true) } }] };
const semPadding = { padding: [{ properties: { top: D(0), bottom: D(0), left: D(0), right: D(0) } }] };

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
    const extra = o.hidden ? { isHidden: true } : {};
    const json = { $schema: SCHEMA_VISUAL, name, position: { x: box[0], y: box[1], z: (this.z += 100), height: box[3], width: box[2], tabOrder: this.z }, visualGroup: { displayName: nome, groupMode: 'ScaleMode' }, ...extra };
    this.visuals.push({ name, kind: 'group', estado: this.estado, desc: `group:${nome}`, pos: box, json });
    return name;
  }
}
const extraDe = (o = {}) => ({ ...(o.hidden ? { isHidden: true } : {}), ...(o.parentGroupName ? { parentGroupName: o.parentGroupName } : {}), ...(o.syncGroup ? { syncGroup: o.syncGroup } : {}) });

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
      items: [{ properties: { fontColor: color(C.ink), background: color(C.panel), textSize: D(10.5), fontFamily: S(UI) } }],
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

function painel(pg, pos, titulo, sub, o = {}) {
  const [x, y, w, h] = pos;
  const ids = [];
  ids.push(pg.add('shape', pos, {
    visualType: 'shape',
    objects: {
      shape: [{ properties: { tileShape: S('rectangleRoundedByPixel'), roundEdge: L('8L') }, selector: { id: 'default' } }],
      fill: [{ properties: { show: B(true) } }, { properties: { fillColor: color(C.panel), transparency: D(0) }, selector: { id: 'default' } }],
      outline: [{ properties: { show: B(true) } }, { properties: { lineColor: color(C.border), transparency: D(0), weight: D(1) }, selector: { id: 'default' } }],
      shadow: [{ properties: { show: B(true) } }, { properties: { color: color('#000000'), transparency: D(93), shadowBlur: D(8), shadowPositionPreset: S('bottom'), shadowDistance: D(2) }, selector: { id: 'default' } }],
    },
    visualContainerObjects: { ...noBox, ...manterCamada, ...semPadding },
    drillFilterOtherVisuals: true,
  }, extraDe(o), `painel:${titulo}`));
  ids.push(pg.add('shape', [x, y, w, 4], {
    visualType: 'shape',
    objects: { shape: [{ properties: { tileShape: S('rectangle') }, selector: { id: 'default' } }], fill: [{ properties: { show: B(true) } }, { properties: { fillColor: color(o.regua || C.marca), transparency: D(0) }, selector: { id: 'default' } }], outline: [{ properties: { show: B(false) } }] },
    visualContainerObjects: { ...noBox, ...manterCamada, ...semPadding },
    drillFilterOtherVisuals: true,
  }, extraDe(o), `regua:${titulo}`));
  ids.push(textbox(pg, [x + 20, y + 14, w - 40, 26], titulo, { size: 11, bold: true, ...o }));
  ids.push(textbox(pg, [x + 20, y + 38, w - 40, 20], sub, { size: 9, color: C.ink2, ...o }));
  return ids;
}

function deneb(pg, pos, grafico, o = {}) {
  return pg.add('deneb', pos, dk.montarVisualDeneb(grafico.campos, grafico.spec), extraDe(o), `deneb:${o.desc || ''}`);
}

function painelDeneb(pg, pos, titulo, sub, grafico, o = {}) {
  painel(pg, pos, titulo, sub, o);
  deneb(pg, [pos[0] + 12, pos[1] + 68, pos[2] - 24, pos[3] - 80], grafico, o);
}

function tabela(pg, pos, colunas, ordenar, o = {}) {
  const fonte = o.fonte || 11.5;
  return pg.add('tabela', pos, {
    visualType: 'tableEx',
    query: {
      queryState: { Values: { projections: colunas.map((c) => proj(c.campo, c.titulo)) } },
      sortDefinition: { sort: [{ field: ordenar, direction: o.descSort ? 'Descending' : 'Ascending' }], isDefaultSort: false },
    },
    objects: {
      columnHeaders: [{ properties: { fontSize: D(fonte), fontColor: color(C.ink2), bold: B(true), backColor: color(C.panel), fontFamily: S(UI), wordWrap: B(false) } }],
      values: [{ properties: { fontSize: D(fonte), fontColor: color(C.ink), fontFamily: S(UI), backColorPrimary: color(C.panel), backColorSecondary: color(C.zebra), wordWrap: B(false) } }],
      grid: [{ properties: { gridVertical: B(false), gridHorizontal: B(false), outlineColor: color(C.panel), rowPadding: D(o.padding ?? 5) } }],
      total: [{ properties: { totals: B(false) } }],
      columnWidth: colunas.filter((c) => c.largura).map((c) => ({ properties: { value: D(c.largura) }, selector: { metadata: `${Object.keys(c.campo)[0] === 'Measure' ? 'Medidas' : c.campo.Column.Expression.SourceRef.Entity}.${c.campo.Measure ? c.campo.Measure.Property : c.campo.Column.Property}` } })),
    },
    visualContainerObjects: { ...noBox },
    drillFilterOtherVisuals: true,
  }, extraDe(o), `tabela:${o.desc || ''}`);
}

const bm = {
  ABERTA: fixo('Bookmark', 'BM_P4_ABERTA'),
  RECOLHIDA: fixo('Bookmark', 'BM_P4_RECOLHIDA'),
  PAG1_RECOLHIDA: fixo('Bookmark', 'BM_P4_PAG1_RECOLHIDA'),
};
const FILTROS = [
  ['dCompetencia', 'Ano', 'Ano', 2025],
  ['dCompetencia', 'Ano-Mês', 'Competência', undefined],
  ['dEmpresa', 'Empresa', 'Empresa', undefined],
  ['dFilial', 'Filial', 'Filial', undefined],
  ['dCentroCusto', 'Centro de Custo', 'Centro de Custo', undefined],
];
const Y_LIMPAR = 656;

function adicionarSlicersBarra(pg, o = {}) {
  return FILTROS.map(([ent, prop, disp, sel], k) =>
    slicer(pg, [24, 314 + k * 70, 224, 38], ent, prop, disp, sel, o)
  );
}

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
    filhos.push(htmlVisual(pg, [0, 0, 272, 1080], 'Barra Lateral HTML Pág1', { parentGroupName: grupoBarra }));
    filhos.push(...adicionarSlicersBarra(pg, { parentGroupName: grupoBarra }));
    filhos.push(botaoIndicador(pg, [224, 18, 32, 32], bm.RECOLHIDA, 'Recolher barra lateral', { parentGroupName: grupoBarra }));
    filhos.push(botaoPagina(pg, [16, 160, 240, 40], PAGE2, 'Ir para Jornada e conformidade', { parentGroupName: grupoBarra }));
    filhos.push(botaoPagina(pg, [16, 206, 240, 40], PAGE3, 'Ir para Solicitações e SLA', { parentGroupName: grupoBarra }));
    filhos.push(botaoLimpar(pg, [24, Y_LIMPAR, 224, 40], 'Limpar todos os filtros', { parentGroupName: grupoBarra }));
    cardNativo(pg, [X0, 12, 1250, 40], 'Título Pessoas', { size: 18 });
    cardNativo(pg, [X0, 56, 1250, 24], 'Data Atualização', { size: 9, bold: false, color: C.ink2 });
  } else {
    grupoBarra = pg.grupo([0, 0, 1920, 1080], 'Trilho e cabeçalho (recolhido)', { hidden: true });
    filhos.push(htmlVisual(pg, [0, 0, 64, 1080], 'Trilho HTML', { parentGroupName: grupoBarra }));
    filhos.push(htmlVisual(pg, [64, 0, 1856, 60], 'Cabeçalho HTML', { parentGroupName: grupoBarra }));
    filhos.push(botaoIndicador(pg, [16, 18, 32, 32], bm.ABERTA, 'Abrir barra lateral', { parentGroupName: grupoBarra }));
    filhos.push(botaoIndicador(pg, [8, 266, 48, 40], bm.ABERTA, 'Abrir filtros na barra lateral', { parentGroupName: grupoBarra }));
    filhos.push(botaoPagina(pg, [8, 160, 48, 40], PAGE2, 'Ir para Jornada e conformidade', { parentGroupName: grupoBarra }));
    filhos.push(botaoPagina(pg, [8, 206, 48, 40], PAGE3, 'Ir para Solicitações e SLA', { parentGroupName: grupoBarra }));
    filhos.push(botaoLimpar(pg, [8, 318, 48, 40], 'Limpar todos os filtros', { parentGroupName: grupoBarra }));
    cardNativo(pg, [296, 14, 900, 34], 'Título Pessoas', { size: 14, hidden });
  }

  const cw = (W - 4 * gap) / 5;
  ['Card Quadro', 'Card Turnover', 'Card Absenteísmo', 'Card Custo HE', 'Card Folha'].forEach((m, i) => {
    const cx = Math.round(X0 + i * (cw + gap));
    htmlVisual(pg, [cx, top, i === 4 ? X0 + W - cx : Math.round(cw), cardH], m, { indice: i, hidden });
  });

  const y1 = top + cardH + gap, h1 = 370, wl = Math.round((W - gap) * 0.54);
  painelDeneb(pg, [X0, y1, wl, h1], 'Quadro ativo e turnover mensal', 'colaboradores no fim do mês · linha = turnover mensal %', g.graficoQuadroTurnover(), { hidden, desc: 'quadro turnover' });
  painelDeneb(pg, [X0 + wl + gap, y1, W - wl - gap, h1], 'Admissões × desligamentos por mês', 'roxo = admissões · coral = desligamentos', g.graficoAdmDesl(), { hidden, desc: 'adm desl' });

  const y2 = y1 + h1 + gap, h2 = base - y2;
  const w1 = Math.round((W - 2 * gap) * 0.34), w2 = Math.round((W - 2 * gap) * 0.34), w3 = W - w1 - w2 - 2 * gap;
  painelDeneb(pg, [X0, y2, w1, h2], 'Desligamentos por motivo', 'acumulado no filtro atual', g.graficoMotivos(), { hidden, desc: 'motivos' });
  painelDeneb(pg, [X0 + w1 + gap, y2, w2, h2], 'Quadro ativo por filial', 'colaboradores na última competência do filtro', g.graficoFiliais(), { hidden, desc: 'filiais' });
  painelDeneb(pg, [X0 + w1 + w2 + 2 * gap, y2, w3, h2], 'Pirâmide de perfil (faixa etária × sexo)', 'esquerda = Feminino · direita = Masculino', g.graficoPiramide(), { hidden, desc: 'piramide' });

  const todos = pg.visuals.filter((v) => v.estado === estado && v.kind !== 'group').map((v) => v.name);
  const filhosSet = new Set(filhos);
  return { grupoBarra, filhos, todos, conteudo: todos.filter((n) => !filhosSet.has(n)) };
}

function paginaJornada(pg) {
  pg.estado = 'unico'; pg.seq = 0;
  const X0 = 296, W = 1600, top = 96, gap = 16, base = 1056, cardH = 164;
  htmlVisual(pg, [0, 0, 272, 1080], 'Barra Lateral HTML Pág2');
  adicionarSlicersBarra(pg);
  botaoPagina(pg, [16, 114, 240, 40], PAGE1, 'Ir para Visão de pessoas');
  botaoPagina(pg, [16, 206, 240, 40], PAGE3, 'Ir para Solicitações e SLA');
  botaoIndicador(pg, [224, 18, 32, 32], bm.PAG1_RECOLHIDA, 'Recolher barra lateral (Visão de pessoas)');
  botaoLimpar(pg, [24, Y_LIMPAR, 224, 40], 'Limpar todos os filtros');
  cardNativo(pg, [X0, 12, 1250, 40], 'Título Jornada', { size: 18 });
  cardNativo(pg, [X0, 56, 1250, 24], 'Data Atualização', { size: 9, bold: false, color: C.ink2 });

  const cw = (W - 3 * gap) / 4;
  ['Card HE Pct', 'Card Absenteísmo P2', 'Card Férias Vencidas', 'Card Exames'].forEach((m, i) => {
    const cx = Math.round(X0 + i * (cw + gap));
    htmlVisual(pg, [cx, top, i === 3 ? X0 + W - cx : Math.round(cw), cardH], m, { indice: i });
  });

  const y1 = top + cardH + gap, h1 = 370, wl = Math.round((W - gap) / 2);
  painelDeneb(pg, [X0, y1, wl, h1], 'Custo de horas extras por mês', 'coral = dezembro (pico em Recife ~2× a média)', g.graficoCustoHE(), { desc: 'custo he' });
  painelDeneb(pg, [X0 + wl + gap, y1, W - wl - gap, h1], 'Absenteísmo % por mês', 'âmbar = jun–ago (atestados de inverno no Sul)', g.graficoAbsenteismo(), { desc: 'absenteismo' });

  const y2 = y1 + h1 + gap, h2 = base - y2, w1 = Math.round((W - gap) * 0.40);
  painelDeneb(pg, [X0, y2, w1, h2], 'Férias e exames por situação', 'posição em 31/12/2025 · colaboradores ativos', g.graficoConformidade(), { desc: 'conformidade' });
  const pTab = [X0 + w1 + gap, y2, W - w1 - gap, h2];
  painel(pg, pTab, 'Pendências críticas por colaborador', 'matrículas e nomes sintéticos · férias e exames vencidos ou a vencer', { regua: C.neg });
  tabela(pg, [pTab[0] + 16, pTab[1] + 62, pTab[2] - 32, pTab[3] - 74], [
    { campo: col('dColaboradores', 'Matrícula'), titulo: 'Matrícula', largura: 110 },
    { campo: col('dColaboradores', 'Colaborador'), titulo: 'Colaborador', largura: 240 },
    { campo: col('dCentroCusto', 'Centro de Custo'), titulo: 'Centro de Custo', largura: 240 },
    { campo: mea('Tipo Pendência'), titulo: 'Pendência', largura: 150 },
    { campo: mea('Prazo Limite Pendência'), titulo: 'Prazo / Limite', largura: 130 },
  ], mea('Prazo Limite Pendência'), { desc: 'pendencias' });
}

function paginaSolicitacoes(pg) {
  pg.estado = 'unico'; pg.seq = 0;
  const X0 = 296, W = 1600, top = 96, gap = 16, base = 1056, cardH = 164;
  htmlVisual(pg, [0, 0, 272, 1080], 'Barra Lateral HTML Pág3');
  adicionarSlicersBarra(pg);
  botaoPagina(pg, [16, 114, 240, 40], PAGE1, 'Ir para Visão de pessoas');
  botaoPagina(pg, [16, 160, 240, 40], PAGE2, 'Ir para Jornada e conformidade');
  botaoIndicador(pg, [224, 18, 32, 32], bm.PAG1_RECOLHIDA, 'Recolher barra lateral (Visão de pessoas)');
  botaoLimpar(pg, [24, Y_LIMPAR, 224, 40], 'Limpar todos os filtros');
  cardNativo(pg, [X0, 12, 1250, 40], 'Título Solicitações', { size: 18 });
  cardNativo(pg, [X0, 56, 1250, 24], 'Data Atualização', { size: 9, bold: false, color: C.ink2 });

  const cw = (W - 4 * gap) / 5;
  ['Card Solicitações', 'Card Pendente Gestor', 'Card Pendente RH', 'Card SLA', 'Card Aprovadas'].forEach((m, i) => {
    const cx = Math.round(X0 + i * (cw + gap));
    htmlVisual(pg, [cx, top, i === 4 ? X0 + W - cx : Math.round(cw), cardH], m, { indice: i });
  });

  const y1 = top + cardH + gap, h1 = 350, wl = Math.round((W - gap) * 0.46);
  painelDeneb(pg, [X0, y1, wl, h1], 'Tempo médio por etapa e tipo (dias úteis)', 'linha tracejada = SLA de 2,0 dias úteis por etapa', g.graficoTempoEtapa(), { desc: 'tempo etapa' });
  painelDeneb(pg, [X0 + wl + gap, y1, W - wl - gap, h1], 'Atrasos por centro de custo', 'solicitações fora do SLA · ~71% concentradas no gestor', g.graficoAtrasosCC(), { desc: 'atrasos cc', regua: C.neg });

  const y2 = y1 + h1 + gap, h2 = base - y2, w1 = Math.round((W - gap) * 0.36);
  painelDeneb(pg, [X0, y2, w1, h2], 'Abonos × inclusões de marcação', '% de solicitações atendidas no prazo (SLA)', g.graficoTipoSLA(), { desc: 'tipo sla' });
  const pFila = [X0 + w1 + gap, y2, W - w1 - gap, h2];
  painel(pg, pFila, 'Fila atual em aberto', 'solicitações aguardando aprovação do gestor ou do RH');
  tabela(pg, [pFila[0] + 16, pFila[1] + 62, pFila[2] - 32, pFila[3] - 74], [
    { campo: col('fSolicitacoes', 'ID Solicitação'), titulo: 'ID', largura: 110 },
    { campo: col('dColaboradores', 'Colaborador'), titulo: 'Colaborador', largura: 230 },
    { campo: col('fSolicitacoes', 'Tipo'), titulo: 'Tipo', largura: 170 },
    { campo: col('fSolicitacoes', 'Situação'), titulo: 'Etapa atual', largura: 170 },
    { campo: col('fSolicitacoes', 'Dias Úteis Gestor'), titulo: 'Dias Gestor', largura: 115 },
    { campo: mea('Fila Aberta Flag'), titulo: 'Em aberto', largura: 95 },
  ], col('fSolicitacoes', 'Dias Úteis Gestor'), { desc: 'fila aberta', descSort: true });
}

const pg1 = new Pagina(PAGE1, 'Visão de pessoas');
const est1 = { aberto: layoutPagina1(pg1, 'aberto'), recolhido: layoutPagina1(pg1, 'recolhido') };
const pg2 = new Pagina(PAGE2, 'Jornada e conformidade');
paginaJornada(pg2);
const pg3 = new Pagina(PAGE3, 'Solicitações e SLA');
paginaSolicitacoes(pg3);

function escreverPagina(pg, nomeExibicao) {
  const dir = path.join(DEF, 'pages', pg.id);
  fs.rmSync(path.join(dir, 'visuals'), { recursive: true, force: true });
  for (const v of pg.visuals) writeJson(path.join(dir, 'visuals', v.name, 'visual.json'), v.json);

  const ORIGEM = new Set(['pivotTable', DENEB_VISUAL]);
  const DESTINO = new Set([...ORIGEM, HTML_VISUAL, 'cardVisual', 'tableEx']);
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

const nInter = escreverPagina(pg1, 'Visão de pessoas') + escreverPagina(pg2, 'Jornada e conformidade') + escreverPagina(pg3, 'Solicitações e SLA');
writeJson(path.join(DEF, 'pages', 'pages.json'), {
  $schema: 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json',
  pageOrder: [PAGE1, PAGE2, PAGE3], activePageName: PAGE1,
});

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
gravarBookmark(bm.PAG1_RECOLHIDA, 'Visão de pessoas · barra recolhida', A.conteudo, todosAlvos, gruposRecolhida, { mudarPagina: true });
writeJson(path.join(bmDir, 'bookmarks.json'), {
  $schema: 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/bookmarksMetadata/1.0.0/schema.json',
  items: [{ name: bm.ABERTA }, { name: bm.RECOLHIDA }, { name: bm.PAG1_RECOLHIDA }],
});

console.log(`${pg1.visuals.length} visuais pág1, ${pg2.visuals.length} pág2, ${pg3.visuals.length} pág3, 3 indicadores, ${nInter} interações`);
