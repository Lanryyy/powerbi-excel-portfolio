import {
  COR,
  SCHEMA_VEGA,
  TAM_EIXO,
  TAM_VALOR,
  aplicarSelecaoVega,
  dadosValidos,
  dica,
  esmaece,
  lit,
  movimento,
  projCol,
  projMea,
  sinal,
} from '../../../shared/componentes/deneb_kit.mjs';

const CONFIG_BASE = {
  font: 'Segoe UI',
  view: { stroke: null },
};

const COR_SUAVE = '#4B5A72';
const COR_SEC = '#A8B1F0';
const COR_TRILHO = '#E2E7EF';
const COR_CLASSE_C = '#C9D0DC';

const fmtReaisMi = (e, casas = 1) =>
  `(${e} < 0 ? '−R$ ' : 'R$ ') + replace(format(abs(${e}) / 1000000, '.${casas}f'), '.', ',') + ' mi'`;

const fmtMilhar = (e) =>
  `join(split(format(${e}, ',.0f'), ','), '.')`;

const fmtPct = (e, casas = 1) =>
  `replace(format(${e} > 1 ? ${e} / 100 : ${e}, '.${casas}%'), '.', ',')`;

export function graficoFatMeta() {
  const campos = [
    projCol('dCalendario', 'Mês Número', 'Ordem'),
    projCol('dCalendario', 'Mês', 'Mes'),
    projMea('Faturamento', 'Valor'),
    projMea('Meta', 'Meta'),
  ];

  const spec = {
    $schema: SCHEMA_VEGA,
    autosize: { type: 'fit', contains: 'padding' },
    padding: { top: 28, left: 16, right: 16, bottom: 28 },
    signals: movimento('barras_fat', 'Mes'),
    data: [{ name: 'dataset' }, dadosValidos('Mes', ['Valor', 'Meta'])],
    scales: [
      {
        name: 'x',
        type: 'band',
        domain: { data: 'dados', field: 'Mes', sort: { field: 'Ordem', op: 'min' } },
        range: 'width',
        padding: 0.28,
        paddingOuter: 0.06,
      },
      {
        name: 'y',
        type: 'linear',
        domain: { data: 'dados', fields: ['Valor', 'Meta'] },
        range: [{ signal: 'height' }, 28],
        zero: true,
        nice: true,
      },
    ],
    axes: [
      {
        orient: 'bottom',
        scale: 'x',
        domain: false,
        ticks: false,
        labelPadding: 8,
        labelFontSize: TAM_EIXO,
        labelColor: COR_SUAVE,
        labelFont: 'Segoe UI',
        encode: {
          labels: {
            update: {
              text: { signal: 'upper(slice(datum.value, 0, 1)) + slice(datum.value, 1)' },
            },
          },
        },
      },
    ],
    marks: [
      {
        name: 'legenda_fat_quad',
        type: 'rect',
        interactive: false,
        encode: {
          update: {
            x: { value: 0 },
            y: { value: 0 },
            width: { value: 10 },
            height: { value: 10 },
            fill: { value: COR.marca },
            cornerRadius: { value: 2 },
          },
        },
      },
      {
        name: 'legenda_fat_txt',
        type: 'text',
        interactive: false,
        encode: {
          update: {
            x: { value: 14 },
            y: { value: 9 },
            text: { value: 'Faturamento' },
            fill: { value: COR_SUAVE },
            fontSize: { value: TAM_EIXO },
            fontFamily: { value: 'Segoe UI' },
          },
        },
      },
      {
        name: 'legenda_meta_traco',
        type: 'rect',
        interactive: false,
        encode: {
          update: {
            x: { value: 104 },
            y: { value: 4 },
            width: { value: 14 },
            height: { value: 3 },
            fill: { value: COR.texto },
          },
        },
      },
      {
        name: 'legenda_meta_txt',
        type: 'text',
        interactive: false,
        encode: {
          update: {
            x: { value: 124 },
            y: { value: 9 },
            text: { value: 'Meta' },
            fill: { value: COR_SUAVE },
            fontSize: { value: TAM_EIXO },
            fontFamily: { value: 'Segoe UI' },
          },
        },
      },
      {
        name: 'barras_fat',
        type: 'rect',
        from: { data: 'dados' },
        encode: {
          update: {
            x: sinal("scale('x', datum['Mes'])"),
            width: sinal("bandwidth('x')"),
            y: sinal("scale('y', 0) - (scale('y', 0) - scale('y', datum['Valor'])) * k"),
            y2: sinal("scale('y', 0)"),
            fill: { value: COR.marca },
            cornerRadiusTopLeft: { value: 3 },
            cornerRadiusTopRight: { value: 3 },
            opacity: sinal(`isValid(datum['Valor']) ? ${esmaece('Mes')} : 0`),
            tooltip: sinal(
              dica(
                ['Faturamento mensal comparado à meta orçada', 'Traço preto indica a meta estabelecida para o mês'],
                [
                  ['Mês', "upper(slice(datum['Mes'], 0, 1)) + slice(datum['Mes'], 1)"],
                  ['Faturamento', fmtReaisMi("datum['Valor']", 1)],
                  ['Meta', `isValid(datum['Meta']) ? ${fmtReaisMi("datum['Meta']", 1)} : 'Sem meta'`],
                  [
                    'Atingimento',
                    `isValid(datum['Meta']) && datum['Meta'] > 0 ? ${fmtPct("datum['Valor'] / datum['Meta']", 1)} : '−'`,
                  ],
                ]
              )
            ),
          },
        },
      },
      {
        name: 'meta_fat',
        type: 'rect',
        from: { data: 'dados' },
        interactive: false,
        encode: {
          update: {
            x: sinal("scale('x', datum['Mes'])"),
            width: sinal("bandwidth('x')"),
            y: sinal("scale('y', datum['Meta']) - 1.5"),
            height: { value: 3 },
            fill: { value: COR.texto },
            opacity: sinal(`isValid(datum['Meta']) ? (k * ${esmaece('Mes')}) : 0`),
          },
        },
      },
      {
        name: 'rotulos_fat',
        type: 'text',
        from: { data: 'dados' },
        interactive: false,
        encode: {
          update: {
            x: sinal("scale('x', datum['Mes']) + bandwidth('x') / 2"),
            y: sinal(
              "(isValid(datum['Meta']) ? min(scale('y', 0) - (scale('y', 0) - scale('y', datum['Valor'])) * k, scale('y', datum['Meta'])) : scale('y', 0) - (scale('y', 0) - scale('y', datum['Valor'])) * k) - 6"
            ),
            text: sinal(`isValid(datum['Valor']) ? ${fmtReaisMi("datum['Valor']", 1)} : ''`),
            align: { value: 'center' },
            baseline: { value: 'bottom' },
            fontSize: { value: TAM_VALOR },
            fontWeight: { value: 'bold' },
            fontFamily: { value: 'Segoe UI' },
            fill: { value: COR.texto },
            opacity: sinal(`isValid(datum['Valor']) ? (k * ${esmaece('Mes')}) : 0`),
          },
        },
      },
    ],
    config: CONFIG_BASE,
  };

  return { campos, spec: aplicarSelecaoVega(spec, ['Mes']) };
}

export function graficoFunil() {
  const campos = [
    projCol('dEtapa', 'Etapa', 'Etapa'),
    projCol('dEtapa', 'Ordem', 'Ordem'),
    projMea('Funil Oportunidades', 'Valor'),
    projMea('Funil % Etapa Anterior', 'Pct'),
  ];

  const spec = {
    $schema: SCHEMA_VEGA,
    autosize: { type: 'fit', contains: 'padding' },
    padding: { top: 12, left: 100, right: 16, bottom: 12 },
    signals: movimento('barras_funil', 'Etapa'),
    data: [
      { name: 'dataset' },
      {
        name: 'dados',
        source: 'dataset',
        transform: [
          {
            type: 'filter',
            expr: "isValid(datum['Etapa']) && datum['Etapa'] != '' && isValid(datum['Valor'])",
          },
          { type: 'collect', sort: { field: 'Ordem', order: 'ascending' } },
          {
            type: 'formula',
            expr: "datum['Ordem'] > 1 && isValid(datum['Pct']) ? (datum['Pct'] > 1 ? datum['Pct'] / 100 : datum['Pct']) : null",
            as: 'pctValida',
          },
          {
            type: 'joinaggregate',
            fields: ['pctValida'],
            ops: ['min'],
            as: ['minPct'],
          },
        ],
      },
    ],
    scales: [
      {
        name: 'y',
        type: 'band',
        domain: { data: 'dados', field: 'Etapa', sort: { field: 'Ordem', op: 'min' } },
        range: [0, { signal: 'height' }],
        padding: 0.24,
      },
      {
        name: 'x',
        type: 'linear',
        domain: { data: 'dados', field: 'Valor' },
        range: [0, { signal: 'width - 150' }],
        zero: true,
        nice: true,
      },
    ],
    axes: [
      {
        orient: 'left',
        scale: 'y',
        domain: false,
        ticks: false,
        labelPadding: 10,
        labelFontSize: TAM_EIXO,
        labelColor: COR.texto,
        labelFont: 'Segoe UI',
      },
    ],
    marks: [
      {
        name: 'barras_funil',
        type: 'rect',
        from: { data: 'dados' },
        encode: {
          update: {
            x: { value: 0 },
            x2: sinal("scale('x', datum['Valor']) * k"),
            y: sinal("scale('y', datum['Etapa'])"),
            height: sinal("bandwidth('y')"),
            fill: sinal(
              `datum['Etapa'] == 'Fechado ganho' || datum['Ordem'] == 5 ? ${lit(COR.bom)} : ${lit(COR.marca)}`
            ),
            cornerRadiusTopRight: { value: 4 },
            cornerRadiusBottomRight: { value: 4 },
            opacity: sinal(
              `isValid(datum['Valor']) ? (datum['Etapa'] == 'Fechado ganho' || datum['Ordem'] == 5 ? 1 : max(0.5, 1 - (datum['Ordem'] - 1) * 0.15)) * ${esmaece('Etapa')} : 0`
            ),
            tooltip: sinal(
              dica(
                ['Funil comercial com taxa de passagem entre etapas', 'Etapa em destaque indica a menor conversão do processo'],
                [
                  ['Etapa', "datum['Etapa']"],
                  ['Oportunidades', fmtMilhar("datum['Valor']")],
                  [
                    'Conversão anterior',
                    "datum['Ordem'] > 1 && isValid(datum['pctValida']) ? replace(format(datum['pctValida'], '.1%'), '.', ',') : 'Etapa inicial'",
                  ],
                ]
              )
            ),
          },
        },
      },
      {
        name: 'rotulos_valor_funil',
        type: 'text',
        from: { data: 'dados' },
        interactive: false,
        encode: {
          update: {
            x: { value: 12 },
            y: sinal("scale('y', datum['Etapa']) + bandwidth('y') / 2"),
            text: sinal(`isValid(datum['Valor']) ? ${fmtMilhar("datum['Valor']")} : ''`),
            align: { value: 'left' },
            baseline: { value: 'middle' },
            fontSize: { value: 14 },
            fontWeight: { value: 'bold' },
            fontFamily: { value: 'Segoe UI' },
            fill: { value: '#FFFFFF' },
            opacity: sinal(`isValid(datum['Valor']) ? (k * ${esmaece('Etapa')}) : 0`),
          },
        },
      },
      {
        name: 'rotulos_pct_funil',
        type: 'text',
        from: { data: 'dados' },
        interactive: false,
        encode: {
          update: {
            x: sinal("scale('x', datum['Valor']) * k + 8"),
            y: sinal("scale('y', datum['Etapa']) + bandwidth('y') / 2"),
            text: sinal(
              "datum['Ordem'] > 1 && isValid(datum['pctValida']) ? replace(format(datum['pctValida'], '.0%'), '.', ',') + ' da etapa anterior' : ''"
            ),
            align: { value: 'left' },
            baseline: { value: 'middle' },
            fontSize: { value: 12 },
            fontWeight: sinal(
              "datum['Ordem'] > 1 && isValid(datum['pctValida']) && datum['pctValida'] == datum['minPct'] ? 'bold' : 'normal'"
            ),
            fontFamily: { value: 'Segoe UI' },
            fill: sinal(
              `datum['Ordem'] > 1 && isValid(datum['pctValida']) && datum['pctValida'] == datum['minPct'] ? ${lit(COR.atencao)} : ${lit(COR_SUAVE)}`
            ),
            opacity: sinal(`isValid(datum['Valor']) ? (k * ${esmaece('Etapa')}) : 0`),
          },
        },
      },
    ],
    config: CONFIG_BASE,
  };

  return { campos, spec: aplicarSelecaoVega(spec, ['Etapa']) };
}

export function graficoRankingVendedores() {
  const campos = [
    projCol('dVendedores', 'Vendedor', 'Vendedor'),
    projMea('Atingimento %', 'Valor'),
  ];

  const spec = {
    $schema: SCHEMA_VEGA,
    autosize: { type: 'fit', contains: 'padding' },
    padding: { top: 12, left: 140, right: 16, bottom: 12 },
    signals: movimento('barras_ranking', 'Vendedor'),
    data: [
      { name: 'dataset' },
      {
        name: 'dados',
        source: 'dataset',
        transform: [
          {
            type: 'filter',
            expr: "isValid(datum['Vendedor']) && datum['Vendedor'] != '' && isValid(datum['Valor'])",
          },
          {
            type: 'formula',
            expr: "datum['Valor'] > 2 ? datum['Valor'] / 100 : datum['Valor']",
            as: 'valNorm',
          },
          { type: 'collect', sort: { field: 'valNorm', order: 'descending' } },
        ],
      },
    ],
    scales: [
      {
        name: 'y',
        type: 'band',
        domain: { data: 'dados', field: 'Vendedor', sort: { field: 'valNorm', order: 'descending', op: 'max' } },
        range: [0, { signal: 'height' }],
        padding: 0.35,
      },
      {
        name: 'x',
        type: 'linear',
        domain: [0, 1.3],
        range: [0, { signal: 'width - 60' }],
        zero: true,
      },
    ],
    axes: [
      {
        orient: 'left',
        scale: 'y',
        domain: false,
        ticks: false,
        labelPadding: 12,
        labelFontSize: TAM_EIXO,
        labelColor: COR.texto,
        labelFont: 'Segoe UI',
      },
    ],
    marks: [
      {
        name: 'trilhos_ranking',
        type: 'rect',
        from: { data: 'dados' },
        interactive: false,
        encode: {
          update: {
            x: { value: 0 },
            x2: sinal("scale('x', 1.3)"),
            y: sinal("scale('y', datum['Vendedor']) + (bandwidth('y') - 8) / 2"),
            height: { value: 8 },
            fill: { value: COR_TRILHO },
            cornerRadius: { value: 4 },
            opacity: sinal(`isValid(datum['Valor']) ? ${esmaece('Vendedor')} : 0`),
          },
        },
      },
      {
        name: 'barras_ranking',
        type: 'rect',
        from: { data: 'dados' },
        encode: {
          update: {
            x: { value: 0 },
            x2: sinal("scale('x', min(1.3, datum['valNorm'])) * k"),
            y: sinal("scale('y', datum['Vendedor']) + (bandwidth('y') - 8) / 2"),
            height: { value: 8 },
            cornerRadius: { value: 4 },
            fill: sinal(
              `datum['valNorm'] >= 1.0 ? ${lit(COR.bom)} : (datum['valNorm'] >= 0.9 ? ${lit(COR.atencao)} : ${lit(COR.neg)})`
            ),
            opacity: sinal(`isValid(datum['Valor']) ? ${esmaece('Vendedor')} : 0`),
            tooltip: sinal(
              dica(
                ['Atingimento individual da meta de faturamento', 'Trilho cinza representa o teto de 130% · Verde ≥ 100% · Âmbar 90–99% · Vermelho < 90%'],
                [
                  ['Vendedor', "datum['Vendedor']"],
                  ['Atingimento', "replace(format(datum['valNorm'], '.1%'), '.', ',')"],
                  [
                    'Situação',
                    "datum['valNorm'] >= 1.0 ? 'Meta batida (≥ 100%)' : (datum['valNorm'] >= 0.9 ? 'Em atenção (90% a 99%)' : 'Abaixo da meta (< 90%)')",
                  ],
                ]
              )
            ),
          },
        },
      },
      {
        name: 'rotulos_ranking',
        type: 'text',
        from: { data: 'dados' },
        interactive: false,
        encode: {
          update: {
            x: sinal("scale('x', 1.3) + 8"),
            y: sinal("scale('y', datum['Vendedor']) + bandwidth('y') / 2"),
            text: sinal("isValid(datum['Valor']) ? replace(format(datum['valNorm'], '.0%'), '.', ',') : ''"),
            align: { value: 'left' },
            baseline: { value: 'middle' },
            fontSize: { value: TAM_VALOR },
            fontWeight: { value: 'bold' },
            fontFamily: { value: 'Segoe UI' },
            fill: sinal(
              `datum['valNorm'] >= 1.0 ? ${lit(COR.bom)} : (datum['valNorm'] >= 0.9 ? ${lit(COR.atencao)} : ${lit(COR.neg)})`
            ),
            opacity: sinal(`isValid(datum['Valor']) ? (k * ${esmaece('Vendedor')}) : 0`),
          },
        },
      },
    ],
    config: CONFIG_BASE,
  };

  return { campos, spec: aplicarSelecaoVega(spec, ['Vendedor']) };
}

export function graficoRegional() {
  const campos = [
    projCol('dVendedores', 'Regional', 'Regional'),
    projMea('Faturamento', 'Valor'),
  ];

  const spec = {
    $schema: SCHEMA_VEGA,
    autosize: { type: 'fit', contains: 'padding' },
    padding: { top: 24, left: 16, right: 16, bottom: 28 },
    signals: movimento('barras_regional', 'Regional'),
    data: [{ name: 'dataset' }, dadosValidos('Regional', ['Valor'])],
    scales: [
      {
        name: 'x',
        type: 'band',
        domain: { data: 'dados', field: 'Regional', sort: { field: 'Valor', order: 'descending', op: 'max' } },
        range: 'width',
        padding: 0.32,
        paddingOuter: 0.08,
      },
      {
        name: 'y',
        type: 'linear',
        domain: { data: 'dados', field: 'Valor' },
        range: [{ signal: 'height' }, 24],
        zero: true,
        nice: true,
      },
    ],
    axes: [
      {
        orient: 'bottom',
        scale: 'x',
        domain: false,
        ticks: false,
        labelPadding: 8,
        labelFontSize: TAM_EIXO,
        labelColor: COR_SUAVE,
        labelFont: 'Segoe UI',
      },
    ],
    marks: [
      {
        name: 'barras_regional',
        type: 'rect',
        from: { data: 'dados' },
        encode: {
          update: {
            x: sinal("scale('x', datum['Regional'])"),
            width: sinal("bandwidth('x')"),
            y: sinal("scale('y', 0) - (scale('y', 0) - scale('y', datum['Valor'])) * k"),
            y2: sinal("scale('y', 0)"),
            fill: { value: COR.marca },
            cornerRadiusTopLeft: { value: 3 },
            cornerRadiusTopRight: { value: 3 },
            opacity: sinal(`isValid(datum['Valor']) ? ${esmaece('Regional')} : 0`),
            tooltip: sinal(
              dica(
                ['Faturamento bruto por regional comercial', 'Clique na regional para filtrar o painel'],
                [
                  ['Regional', "datum['Regional']"],
                  ['Faturamento', fmtReaisMi("datum['Valor']", 1)],
                ]
              )
            ),
          },
        },
      },
      {
        name: 'rotulos_regional',
        type: 'text',
        from: { data: 'dados' },
        interactive: false,
        encode: {
          update: {
            x: sinal("scale('x', datum['Regional']) + bandwidth('x') / 2"),
            y: sinal("scale('y', 0) - (scale('y', 0) - scale('y', datum['Valor'])) * k - 6"),
            text: sinal(`isValid(datum['Valor']) ? ${fmtReaisMi("datum['Valor']", 1)} : ''`),
            align: { value: 'center' },
            baseline: { value: 'bottom' },
            fontSize: { value: TAM_VALOR },
            fontWeight: { value: 'bold' },
            fontFamily: { value: 'Segoe UI' },
            fill: { value: COR.texto },
            opacity: sinal(`isValid(datum['Valor']) ? (k * ${esmaece('Regional')}) : 0`),
          },
        },
      },
    ],
    config: CONFIG_BASE,
  };

  return { campos, spec: aplicarSelecaoVega(spec, ['Regional']) };
}

export function graficoCanal() {
  const campos = [
    projCol('dCanal', 'Canal', 'Canal'),
    projCol('dCanal', 'Ordem', 'Ordem'),
    projMea('Taxa de Conversão', 'Valor'),
  ];

  const spec = {
    $schema: SCHEMA_VEGA,
    autosize: { type: 'fit', contains: 'padding' },
    padding: { top: 16, left: 130, right: 16, bottom: 16 },
    signals: movimento('barras_canal', 'Canal'),
    data: [
      { name: 'dataset' },
      {
        name: 'dados',
        source: 'dataset',
        transform: [
          {
            type: 'filter',
            expr: "isValid(datum['Canal']) && datum['Canal'] != '' && isValid(datum['Valor'])",
          },
          {
            type: 'formula',
            expr: "datum['Valor'] > 1 ? datum['Valor'] / 100 : datum['Valor']",
            as: 'valNorm',
          },
          { type: 'collect', sort: { field: 'valNorm', order: 'descending' } },
        ],
      },
    ],
    scales: [
      {
        name: 'y',
        type: 'band',
        domain: { data: 'dados', field: 'Canal', sort: { field: 'valNorm', order: 'descending', op: 'max' } },
        range: [0, { signal: 'height' }],
        padding: 0.32,
      },
      {
        name: 'x',
        type: 'linear',
        domain: { data: 'dados', field: 'valNorm' },
        range: [0, { signal: 'width - 65' }],
        zero: true,
        nice: true,
      },
    ],
    axes: [
      {
        orient: 'left',
        scale: 'y',
        domain: false,
        ticks: false,
        labelPadding: 10,
        labelFontSize: TAM_EIXO,
        labelColor: COR.texto,
        labelFont: 'Segoe UI',
      },
    ],
    marks: [
      {
        name: 'barras_canal',
        type: 'rect',
        from: { data: 'dados' },
        encode: {
          update: {
            x: { value: 0 },
            x2: sinal("scale('x', datum['valNorm']) * k"),
            y: sinal("scale('y', datum['Canal'])"),
            height: sinal("bandwidth('y')"),
            fill: { value: COR.marca },
            cornerRadiusTopRight: { value: 3 },
            cornerRadiusBottomRight: { value: 3 },
            opacity: sinal(`isValid(datum['Valor']) ? ${esmaece('Canal')} : 0`),
            tooltip: sinal(
              dica(
                ['Taxa de conversão de oportunidades por canal', 'Mede o percentual de oportunidades ganhas sobre o total gerado'],
                [
                  ['Canal', "datum['Canal']"],
                  ['Conversão', "replace(format(datum['valNorm'], '.1%'), '.', ',')"],
                ]
              )
            ),
          },
        },
      },
      {
        name: 'rotulos_canal',
        type: 'text',
        from: { data: 'dados' },
        interactive: false,
        encode: {
          update: {
            x: sinal("scale('x', datum['valNorm']) * k + 8"),
            y: sinal("scale('y', datum['Canal']) + bandwidth('y') / 2"),
            text: sinal("isValid(datum['Valor']) ? replace(format(datum['valNorm'], '.1%'), '.', ',') : ''"),
            align: { value: 'left' },
            baseline: { value: 'middle' },
            fontSize: { value: TAM_VALOR },
            fontWeight: { value: 'bold' },
            fontFamily: { value: 'Segoe UI' },
            fill: { value: COR.texto },
            opacity: sinal(`isValid(datum['Valor']) ? (k * ${esmaece('Canal')}) : 0`),
          },
        },
      },
    ],
    config: CONFIG_BASE,
  };

  return { campos, spec: aplicarSelecaoVega(spec, ['Canal']) };
}

export function graficoPareto() {
  const campos = [
    projCol('dProdutos', 'Produto', 'Produto'),
    projMea('Faturamento', 'Valor'),
    projMea('Acumulado Produto %', 'Acum'),
    projMea('Classe ABC Produto', 'Classe'),
  ];

  const spec = {
    $schema: SCHEMA_VEGA,
    autosize: { type: 'fit', contains: 'padding' },
    padding: { top: 28, left: 16, right: 38, bottom: 28 },
    signals: movimento('barras_pareto', 'Produto'),
    data: [
      { name: 'dataset' },
      {
        name: 'dados',
        source: 'dataset',
        transform: [
          {
            type: 'filter',
            expr: "isValid(datum['Produto']) && datum['Produto'] != '' && isValid(datum['Valor'])",
          },
          {
            type: 'window',
            sort: { field: 'Valor', order: 'descending' },
            ops: ['row_number'],
            as: ['ranking'],
          },
          {
            type: 'filter',
            expr: 'datum.ranking <= 45',
          },
          {
            type: 'formula',
            expr: "isValid(datum['Acum']) ? (datum['Acum'] > 1 ? datum['Acum'] / 100 : datum['Acum']) : null",
            as: 'acumNorm',
          },
        ],
      },
    ],
    scales: [
      {
        name: 'x',
        type: 'band',
        domain: { data: 'dados', field: 'ranking', sort: true },
        range: 'width',
        padding: 0.28,
        paddingOuter: 0.05,
      },
      {
        name: 'y',
        type: 'linear',
        domain: { data: 'dados', field: 'Valor' },
        range: [{ signal: 'height' }, 28],
        zero: true,
        nice: true,
      },
      {
        name: 'yAcum',
        type: 'linear',
        domain: [0, 1],
        range: [{ signal: 'height' }, 28],
        zero: true,
      },
    ],
    axes: [
      {
        orient: 'bottom',
        scale: 'x',
        domain: false,
        ticks: false,
        labelPadding: 8,
        labelFontSize: TAM_EIXO,
        labelColor: COR_SUAVE,
        labelFont: 'Segoe UI',
        encode: {
          labels: {
            update: {
              text: { signal: 'datum.value == 1 || datum.value % 5 == 0 ? datum.value : \'\'' },
            },
          },
        },
      },
      {
        orient: 'right',
        scale: 'yAcum',
        domain: false,
        ticks: false,
        values: [0, 0.5, 0.8, 1],
        format: '.0%',
        labelPadding: 8,
        labelFontSize: TAM_EIXO,
        labelColor: COR_SUAVE,
        labelFont: 'Segoe UI',
      },
    ],
    marks: [
      {
        name: 'linha_pareto_80',
        type: 'rule',
        interactive: false,
        encode: {
          update: {
            x: { value: 0 },
            x2: { signal: 'width' },
            y: sinal("scale('yAcum', 0.8)"),
            stroke: sinal(lit(COR.atencao)),
            strokeWidth: { value: 1.5 },
            strokeDash: { value: [6, 4] },
          },
        },
      },
      {
        name: 'rotulo_pareto_80',
        type: 'text',
        interactive: false,
        encode: {
          update: {
            x: sinal('width * 0.5'),
            y: sinal("scale('yAcum', 0.8) - 6"),
            align: { value: 'center' },
            text: { value: '80% do faturamento' },
            fill: sinal(lit(COR.atencao)),
            fontSize: { value: 12 },
            fontWeight: { value: 'bold' },
            fontFamily: { value: 'Segoe UI' },
          },
        },
      },
      {
        name: 'barras_pareto',
        type: 'rect',
        from: { data: 'dados' },
        encode: {
          update: {
            x: sinal("scale('x', datum['ranking'])"),
            width: sinal("bandwidth('x')"),
            y: sinal("scale('y', 0) - (scale('y', 0) - scale('y', datum['Valor'])) * k"),
            y2: sinal("scale('y', 0)"),
            cornerRadiusTopLeft: { value: 2 },
            cornerRadiusTopRight: { value: 2 },
            fill: sinal(
              `datum['Classe'] == 'A' ? ${lit(COR.marca)} : (datum['Classe'] == 'B' ? ${lit(COR_SEC)} : ${lit(COR_CLASSE_C)})`
            ),
            opacity: sinal(`isValid(datum['Valor']) ? ${esmaece('Produto')} : 0`),
            tooltip: sinal(
              dica(
                ['Curva ABC de produtos por faturamento', 'Classe A (índigo): até 80% · Classe B (lilás): até 95% · Classe C (cinza): restante'],
                [
                  ['Posição', "datum['ranking'] + 'º'"],
                  ['Produto', "datum['Produto']"],
                  ['Classe', "'Classe ' + datum['Classe']"],
                  ['Faturamento', fmtReaisMi("datum['Valor']", 1)],
                  ['% Acumulado', "replace(format(datum['acumNorm'], '.1%'), '.', ',')"],
                ]
              )
            ),
          },
        },
      },
      {
        name: 'rotulos_pareto',
        type: 'text',
        from: { data: 'dados' },
        interactive: false,
        encode: {
          update: {
            x: sinal("scale('x', datum['ranking']) + bandwidth('x') / 2"),
            y: sinal("scale('y', 0) - (scale('y', 0) - scale('y', datum['Valor'])) * k - 6"),
            text: sinal(
              "(datum['ranking'] == 1 || datum['ranking'] % 5 == 0) && isValid(datum['Valor']) ? replace(format(datum['Valor'] / 1000000, '.1f'), '.', ',') : ''"
            ),
            align: { value: 'center' },
            baseline: { value: 'bottom' },
            fontSize: { value: TAM_VALOR },
            fontWeight: { value: 'bold' },
            fontFamily: { value: 'Segoe UI' },
            fill: { value: COR.texto },
            opacity: sinal(`(datum['ranking'] == 1 || datum['ranking'] % 5 == 0) && isValid(datum['Valor']) ? (k * ${esmaece('Produto')}) : 0`),
          },
        },
      },
      {
        name: 'pontos_pareto',
        type: 'symbol',
        from: { data: 'dados' },
        interactive: false,
        encode: {
          update: {
            x: sinal("scale('x', datum['ranking']) + bandwidth('x') / 2"),
            y: sinal("scale('yAcum', 0) - (scale('yAcum', 0) - scale('yAcum', datum['acumNorm'])) * k"),
            size: { value: 36 },
            shape: { value: 'circle' },
            fill: { value: COR.texto },
            opacity: sinal(`isValid(datum['acumNorm']) ? (k * ${esmaece('Produto')}) : 0`),
          },
        },
      },
    ],
    config: CONFIG_BASE,
  };

  return { campos, spec: aplicarSelecaoVega(spec, ['Produto']) };
}

export function graficoCobertura() {
  const campos = [
    projCol('dProdutos', 'Categoria', 'Categoria'),
    projMea('Cobertura Média (dias)', 'Valor'),
  ];

  const spec = {
    $schema: SCHEMA_VEGA,
    autosize: { type: 'fit', contains: 'padding' },
    padding: { top: 16, left: 135, right: 16, bottom: 16 },
    signals: movimento('barras_cobertura', 'Categoria'),
    data: [{ name: 'dataset' }, dadosValidos('Categoria', ['Valor'])],
    scales: [
      {
        name: 'y',
        type: 'band',
        domain: { data: 'dados', field: 'Categoria', sort: { field: 'Valor', order: 'ascending', op: 'min' } },
        range: [0, { signal: 'height' }],
        padding: 0.28,
      },
      {
        name: 'x',
        type: 'linear',
        domain: { data: 'dados', field: 'Valor' },
        range: [0, { signal: 'width - 65' }],
        zero: true,
        nice: true,
      },
    ],
    axes: [
      {
        orient: 'left',
        scale: 'y',
        domain: false,
        ticks: false,
        labelPadding: 10,
        labelFontSize: TAM_EIXO,
        labelColor: COR.texto,
        labelFont: 'Segoe UI',
      },
    ],
    marks: [
      {
        name: 'barras_cobertura',
        type: 'rect',
        from: { data: 'dados' },
        encode: {
          update: {
            x: { value: 0 },
            x2: sinal("scale('x', datum['Valor']) * k"),
            y: sinal("scale('y', datum['Categoria'])"),
            height: sinal("bandwidth('y')"),
            fill: sinal(
              `datum['Valor'] < 7 ? ${lit(COR.neg)} : (datum['Valor'] <= 120 ? ${lit(COR.marca)} : ${lit(COR.atencao)})`
            ),
            cornerRadiusTopRight: { value: 3 },
            cornerRadiusBottomRight: { value: 3 },
            opacity: sinal(`isValid(datum['Valor']) ? ${esmaece('Categoria')} : 0`),
            tooltip: sinal(
              dica(
                ['Cobertura média de estoque por categoria', '< 7 dias: risco de ruptura (vermelho) · 7–120 dias: normal (azul) · > 120 dias: excesso (âmbar)'],
                [
                  ['Categoria', "datum['Categoria']"],
                  ['Cobertura', `${fmtMilhar("datum['Valor']")} + ' dias'`],
                  [
                    'Situação',
                    "datum['Valor'] < 7 ? 'Risco de ruptura (< 7 dias)' : (datum['Valor'] > 120 ? 'Excesso de estoque (> 120 dias)' : 'Adequada (7 a 120 dias)')",
                  ],
                ]
              )
            ),
          },
        },
      },
      {
        name: 'rotulos_cobertura',
        type: 'text',
        from: { data: 'dados' },
        interactive: false,
        encode: {
          update: {
            x: sinal("scale('x', datum['Valor']) * k + 8"),
            y: sinal("scale('y', datum['Categoria']) + bandwidth('y') / 2"),
            text: sinal(`isValid(datum['Valor']) ? ${fmtMilhar("datum['Valor']")} + ' d' : ''`),
            align: { value: 'left' },
            baseline: { value: 'middle' },
            fontSize: { value: TAM_VALOR },
            fontWeight: { value: 'bold' },
            fontFamily: { value: 'Segoe UI' },
            fill: { value: COR.texto },
            opacity: sinal(`isValid(datum['Valor']) ? (k * ${esmaece('Categoria')}) : 0`),
          },
        },
      },
    ],
    config: CONFIG_BASE,
  };

  return { campos, spec: aplicarSelecaoVega(spec, ['Categoria']) };
}
