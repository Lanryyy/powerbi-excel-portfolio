// Kit para gráficos Deneb (Vega) com o comportamento padrão dos dashboards deste portfólio:
//  - entrada: barras crescem em 600 ms (sinal `k`);
//  - hover: a categoria sob o cursor fica inteira e as demais esmaecem até 35% (sinais `foco` e `tw`), com tooltip explicativo;
//  - clique: contorno de 2 px no item e demais a 35%; Ctrl seleciona vários; clique no vazio ou duplo clique limpa;
//    a seleção FILTRA os outros visuais (pbiCrossFilterApply / pbiCrossFilterClear).
// Uso: import * as dk from '.../deneb_kit.mjs'; dk.configurar({...tema}); montarVisualDeneb(campos, spec).
// Os campos do dataset do Deneb chegam com o NOME DE EXIBIÇÃO da projeção (use alias curtos: 'Mes', 'Valor').

export const DENEB_VISUAL = 'deneb7E15AEF80B9E4D4F8E12924291ECE89A';
export const SCHEMA_VEGA = 'https://vega.github.io/schema/vega/v5.json';

// Fontes calibradas no Desktop: 13 px nos valores rende como os 12 pt nativos; eixos e legendas em 12 px.
export const TAM_VALOR = 13;
export const TAM_EIXO = 12;

// Tema padrão (sobrescreva com configurar): destaque = contorno do item selecionado.
export const COR = { destaque: '#111A2E', suave: '#6B7A93', texto: '#111A2E', marca: '#4453D3', neg: '#C8455A', bom: '#1E9468', atencao: '#B87A14' };
export function configurar(tema) {
  Object.assign(COR, tema);
}

// ---------- auxiliares de expressão Vega
export const lit = (s) => `'${String(s).replace(/\\/g, '\\\\').replace(/'/g, "\\'")}'`;
// inteiro com separador de milhar pt-BR (1.234) ou decimal com vírgula
export const num = (e, casas = 0) =>
  casas === 0
    ? `join(split(format(${e}, ',.0f'), ','), '.')`
    : `join(split(replace(join(split(format(${e}, ',.${casas}f'), ','), '#'), '.', ','), '#'), '.')`;
export const pct = (e, casas = 1) => `replace(format(${e}, '.${casas}%'), '.', ',')`;
export const sinal = (expr) => ({ signal: expr });
// R$ em milhões com 1 casa e vírgula: reais('datum.Valor') -> 'R$ 5,5 mi'
export const reaisMi = (e, casas = 1) => `'R$ ' + replace(format(${e} / 1000000, '.${casas}f'), '.', ',') + ' mi'`;

// ---------- movimento: entrada (k), hover (foco, tw)
export function movimento(grupo, campo) {
  return [
    {
      name: 'k',
      value: 1,
      on: [
        {
          // janela de 3 s: com o Desktop ocupado os quadros atrasam; qualquer quadro depois de 600 ms fecha k = 1
          events: { source: 'timer', type: 16, filter: 'event.elapsed < 3000' },
          update: 'min(1, event.elapsed / 600)',
        },
      ],
    },
    {
      name: 'tw',
      value: 1,
      on: [
        { events: `@${grupo}:mouseover`, update: '0' },
        { events: `@${grupo}:mouseout`, update: '1' },
        {
          events: {
            source: 'timer',
            type: 16,
            between: [
              { source: 'scope', type: 'mouseover', markname: grupo },
              { source: 'scope', type: 'mouseout', markname: grupo },
            ],
          },
          update: 'min(1, tw + 0.12)',
        },
      ],
    },
    {
      name: 'foco',
      value: null,
      on: [
        { events: `@${grupo}:mouseover`, update: `datum[${lit(campo)}]` },
        { events: `@${grupo}:mouseout`, update: 'null' },
      ],
    },
  ];
}

// opacidade: a categoria sob o cursor fica inteira; as demais esmaecem até 35% durante a transição
export const esmaece = (campo) => `(foco == null || datum[${lit(campo)}] == foco ? 1 : 1 - 0.65 * tw)`;

// tooltip com explicação e valores: dica(['O que mostra', 'Como ler'], [['Mês', "datum['Mes']"], ['Valor', fmtExpr]])
const ROTULOS_AJUDA = ['Mostra', 'Como ler', 'Cálculo'];
export function dica(ajuda, pares) {
  const explicacao = (ajuda || []).map((t, i) => `${lit(ROTULOS_AJUDA[i] || 'Mostra')}: ${lit(t)}`);
  const valores = (pares || []).map(([nome, expr]) => `${lit(nome)}: ${expr}`);
  return `{${[...valores, ...explicacao].join(', ')}}`;
}

// ---------- seleção Power BI (filtro cruzado)
// campos: nomes dos campos que identificam o item (ex.: ['Mes']). Marcas elegíveis: rect/symbol/arc com tooltip.
export function aplicarSelecaoVega(spec, campos, aliases = {}) {
  if (!campos.length) return spec;
  const chave = (nomes) => `join([${nomes.map((n) => `datum[${lit(n)}]`).join(',')}], '\\u001f')`;
  const origem = '__selecao_original';
  const dados = spec.data;
  dados.push({
    name: origem,
    source: 'dataset',
    transform: [
      { type: 'formula', expr: chave(campos), as: '__chaveSelecao' },
      { type: 'formula', expr: "datum.__selected__ == 'on' ? 1 : 0", as: '__ligado' },
      { type: 'formula', expr: "datum.__selected__ == 'off' ? 1 : 0", as: '__desligado' },
      { type: 'aggregate', groupby: ['__chaveSelecao'], fields: ['__ligado', '__desligado'], ops: ['max', 'max'], as: ['__maxLigado', '__maxDesligado'] },
      { type: 'formula', expr: "datum.__maxLigado ? 'on' : datum.__maxDesligado ? 'off' : 'neutral'", as: '__estadoSelecao' },
    ],
  });
  const marcas = [];
  const expr = (enc, fallback) =>
    enc?.signal ?? (enc?.value !== undefined ? JSON.stringify(enc.value) : enc?.scale && enc?.field ? `scale(${lit(enc.scale)},datum[${lit(enc.field)}])` : fallback);
  const streams = new Map();
  function visitar(lista) {
    for (const m of lista ?? []) {
      if (m.marks) visitar(m.marks);
      if (m.interactive === false || !m.from?.data || !['rect', 'symbol', 'arc'].includes(m.type) || !m.encode?.update?.tooltip) continue;
      m.name ??= `selecionavel_${marcas.length}`;
      const origemMarca = m.from.data;
      const nomes = campos.map((n) => aliases[n] ?? n);
      const elegivel = nomes.map((n) => `isValid(datum[${lit(n)}]) && datum[${lit(n)}] != ''`).join(' && ');
      const elegivelEvento = `event.item && event.item.datum && (${elegivel.replaceAll('datum[', 'event.item.datum[')})`;
      if (!streams.has(origemMarca)) {
        const nome = `__selecao_marca_${streams.size}`;
        dados.push({
          name: nome,
          source: origemMarca,
          transform: [
            { type: 'formula', expr: chave(nomes), as: '__chaveSelecao' },
            { type: 'lookup', from: origem, key: '__chaveSelecao', fields: ['__chaveSelecao'], values: ['__estadoSelecao'], as: ['__marcaSelecionada'], default: 'neutral' },
          ],
        });
        streams.set(origemMarca, nome);
      }
      m.from.data = streams.get(origemMarca);
      const u = m.encode.update;
      u.opacity = sinal(`(datum.__marcaSelecionada == 'on' ? 1 : (${expr(u.opacity, '1')})) * (datum.__marcaSelecionada == 'off' ? .35 : 1)`);
      u.stroke = sinal(`datum.__marcaSelecionada == 'on' ? ${lit(COR.destaque)} : (${expr(u.stroke, lit('transparent'))})`);
      u.strokeWidth = sinal(`datum.__marcaSelecionada == 'on' ? 2 : (${expr(u.strokeWidth, '0')})`);
      u.cursor = sinal(`${elegivel} ? 'pointer' : 'default'`);
      const filtro = campos.map((n, i) => `datum[${lit(n)}] == _{${nomes[i]}}_`).join(' && ');
      marcas.push({ name: m.name, elegivelEvento, filtro });
    }
  }
  visitar(spec.marks);
  if (!marcas.length) return spec;
  const nomes = marcas.map((m) => lit(m.name)).join(',');
  spec.signals ??= [];
  spec.signals.push({
    name: 'selecaoPowerBI',
    value: [],
    on: [
      ...marcas.map((m) => ({ events: { source: 'scope', type: 'mouseup', markname: m.name, filter: [m.elegivelEvento] }, update: `pbiCrossFilterApply(event, ${lit(m.filtro)})` })),
      { events: { source: 'view', type: 'mouseup', filter: [`!event.item || indexof([${nomes}],event.item.mark.name) < 0`] }, update: 'pbiCrossFilterClear()' },
      { events: { source: 'view', type: 'dblclick' }, update: 'pbiCrossFilterClear()' },
    ],
  });
  return spec;
}

// fonte das marcas: só linhas com categoria preenchida (sem null/vazio, logo sem "(Em branco)") e algum valor
export function dadosValidos(campoCategoria, camposValor) {
  const cat = `datum[${lit(campoCategoria)}]`;
  const algumValor = camposValor.map((c) => `isValid(datum[${lit(c)}])`).join(' || ');
  return { name: 'dados', source: 'dataset', transform: [{ type: 'filter', expr: `isValid(${cat}) && ${cat} != '' && (${algumValor})` }] };
}

// ---------- projeções PBIR (campos do modelo). `alias` = nome de exibição = nome do campo no dataset do Deneb
export const projCol = (entity, prop, alias) => ({
  field: { Column: { Expression: { SourceRef: { Entity: entity } }, Property: prop } },
  queryRef: `${entity}.${prop}`,
  nativeQueryRef: alias,
  displayName: alias,
});
export const projMea = (prop, alias) => ({
  field: { Measure: { Expression: { SourceRef: { Entity: 'Medidas' } }, Property: prop } },
  queryRef: `Medidas.${prop}`,
  nativeQueryRef: alias,
  displayName: alias,
});

const L = (v) => ({ expr: { Literal: { Value: v } } });
const semCaixa = { show: L('false') };

// ---------- visual Deneb (conteúdo de visual.json). campos = lista de projCol/projMea; spec = especificação Vega
export function montarVisualDeneb(campos, spec) {
  return {
    visualType: DENEB_VISUAL,
    query: { queryState: { dataset: { projections: campos } } },
    objects: {
      vega: [
        {
          properties: {
            provider: L("'vega'"),
            renderMode: L("'svg'"),
            enableSelection: L('true'),
            selectionMode: L("'advanced'"),
            enableTooltips: L('true'),
            enableContextMenu: L('true'),
            enableHighlight: L('false'),
            selectionMaxDataPoints: L('100D'),
            jsonSpec: L(`'${JSON.stringify(spec).replace(/'/g, "''")}'`),
          },
        },
      ],
      developer: [{ properties: { version: L("'2.0.0.0'") } }],
    },
    visualContainerObjects: {
      title: [{ properties: semCaixa }],
      background: [{ properties: semCaixa }],
      border: [{ properties: semCaixa }],
      dropShadow: [{ properties: semCaixa }],
      visualHeader: [{ properties: semCaixa }],
    },
    drillFilterOtherVisuals: true,
  };
}
