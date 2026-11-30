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

const fmtReaisMi = (e, casas = 1) =>
  `(${e} < 0 ? '−R$ ' : 'R$ ') + replace(format(abs(${e}) / 1000000, '.${casas}f'), '.', ',') + ' mi'`;

const fmtMiRotulo = (e, casas = 1) =>
  `(${e} < 0 ? '−' : '') + replace(format(abs(${e}) / 1000000, '.${casas}f'), '.', ',')`;

const fmtMilRotulo = (e) =>
  `(${e} < 0 ? '−' : '+') + join(split(format(abs(${e}) / 1000, ',.0f'), ','), '.')`;

export function graficoCascataDRE() {
  const campos = [
    projCol('dDRE', 'Linha DRE', 'Linha'),
    projCol('dDRE', 'Ordem', 'Ordem'),
    projCol('dDRE', 'Tipo', 'Tipo'),
    projMea('Valor DRE', 'Valor'),
  ];

  const exprRotuloEixo =
    "datum.value == 'Receita Bruta' ? 'Rec. Bruta' : " +
    "(datum.value == '(−) Deduções' || datum.value == '(-) Deduções') ? 'Deduções' : " +
    "datum.value == 'Receita Líquida' ? 'Rec. Líquida' : " +
    "(datum.value == '(−) CMV' || datum.value == '(-) CMV') ? 'CMV' : " +
    "datum.value == 'Lucro Bruto' ? 'Lucro Bruto' : " +
    "(datum.value == '(−) Despesas de Venda' || datum.value == '(-) Despesas de Venda') ? 'Desp. venda' : " +
    "(datum.value == '(−) Despesas Fixas' || datum.value == '(-) Despesas Fixas') ? 'Desp. fixas' : " +
    "datum.value == 'EBITDA' ? 'EBITDA' : " +
    "(datum.value == '(−) Depreciação e Financeiro' || datum.value == '(-) Depreciação e Financeiro') ? 'Deprec./Fin.' : " +
    "(datum.value == '(−) IR/CSLL' || datum.value == '(-) IR/CSLL') ? 'IR/CSLL' : " +
    "datum.value == 'Lucro Líquido' ? 'Lucro Líq.' : datum.value";

  const spec = {
    $schema: SCHEMA_VEGA,
    autosize: { type: 'fit', contains: 'padding' },
    padding: { top: 24, left: 16, right: 16, bottom: 28 },
    signals: movimento('barras_cascata', 'Linha'),
    data: [
      { name: 'dataset' },
      {
        name: 'dados',
        source: 'dataset',
        transform: [
          {
            type: 'filter',
            expr: "isValid(datum['Linha']) && datum['Linha'] != '' && isValid(datum['Valor'])",
          },
          { type: 'collect', sort: { field: 'Ordem', order: 'ascending' } },
          {
            type: 'formula',
            expr: "datum['Ordem'] == 1 ? datum['Valor'] : (datum['Tipo'] == 'Subtotal' ? 0 : datum['Valor'])",
            as: 'delta',
          },
          {
            type: 'window',
            sort: { field: 'Ordem', order: 'ascending' },
            ops: ['sum'],
            fields: ['delta'],
            as: ['somaAcum'],
          },
          {
            type: 'formula',
            expr: "datum['Ordem'] == 1 || datum['Tipo'] == 'Subtotal' ? 0 : datum['somaAcum'] - datum['delta']",
            as: 'nivelInicio',
          },
          {
            type: 'formula',
            expr: "datum['Ordem'] == 1 || datum['Tipo'] == 'Subtotal' ? datum['Valor'] : datum['somaAcum']",
            as: 'nivelFim',
          },
          {
            type: 'formula',
            expr: "max(datum['nivelInicio'], datum['nivelFim'])",
            as: 'topo',
          },
          {
            type: 'formula',
            expr: "min(datum['nivelInicio'], datum['nivelFim'])",
            as: 'base',
          },
        ],
      },
    ],
    scales: [
      {
        name: 'x',
        type: 'band',
        domain: { data: 'dados', field: 'Linha', sort: { field: 'Ordem', op: 'min' } },
        range: 'width',
        padding: 0.22,
        paddingOuter: 0.04,
      },
      {
        name: 'y',
        type: 'linear',
        domain: { data: 'dados', fields: ['base', 'topo'] },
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
        labelColor: COR.suave,
        labelFont: 'Segoe UI',
        labelAngle: 0,
        encode: { labels: { update: { text: { signal: exprRotuloEixo } } } },
      },
    ],
    marks: [
      {
        name: 'barras_cascata',
        type: 'rect',
        from: { data: 'dados' },
        encode: {
          update: {
            x: sinal("scale('x', datum['Linha'])"),
            width: sinal("bandwidth('x')"),
            y: sinal(
              "datum['Ordem'] == 1 || datum['Tipo'] == 'Subtotal' ? scale('y', 0) - (scale('y', 0) - scale('y', datum['topo'])) * k : scale('y', datum['topo'])"
            ),
            y2: sinal(
              "datum['Ordem'] == 1 || datum['Tipo'] == 'Subtotal' ? scale('y', 0) : scale('y', datum['topo']) + (scale('y', datum['base']) - scale('y', datum['topo'])) * k"
            ),
            fill: sinal(
              `datum['Ordem'] == 1 || datum['Tipo'] == 'Subtotal' ? ${lit(COR.marca)} : ${lit(COR.neg)}`
            ),
            cornerRadius: { value: 3 },
            opacity: sinal(`isValid(datum['Valor']) ? ${esmaece('Linha')} : 0`),
            tooltip: sinal(
              dica(
                ['Composição da DRE da receita ao lucro líquido', 'Barras azuis são totais; vermelhas reduzem o resultado'],
                [
                  ['Linha', "datum['Linha']"],
                  ['Tipo', "datum['Tipo']"],
                  ['Valor', fmtReaisMi("datum['Valor']")],
                ]
              )
            ),
          },
        },
      },
      {
        name: 'rotulos_cascata',
        type: 'text',
        from: { data: 'dados' },
        interactive: false,
        encode: {
          update: {
            x: sinal("scale('x', datum['Linha']) + bandwidth('x') / 2"),
            y: sinal(
              "(datum['Ordem'] == 1 || datum['Tipo'] == 'Subtotal' ? scale('y', 0) - (scale('y', 0) - scale('y', datum['topo'])) * k : scale('y', datum['topo'])) - 6"
            ),
            text: sinal(fmtMiRotulo("datum['Valor']")),
            align: { value: 'center' },
            baseline: { value: 'bottom' },
            fontSize: { value: TAM_VALOR },
            fontWeight: { value: 'bold' },
            fontFamily: { value: 'Segoe UI' },
            fill: sinal(lit(COR.texto)),
            opacity: sinal(`isValid(datum['Valor']) ? (k * ${esmaece('Linha')}) : 0`),
          },
        },
      },
    ],
    config: CONFIG_BASE,
  };

  return { campos, spec: aplicarSelecaoVega(spec, ['Linha']) };
}

export function graficoReceitaDespesa() {
  const campos = [
    projCol('dCalendario', 'Mês Número', 'Ordem'),
    projCol('dCalendario', 'Mês', 'Mes'),
    projMea('Receita Líquida', 'Receita'),
    projMea('Despesa Total', 'Despesa'),
  ];

  const spec = {
    $schema: SCHEMA_VEGA,
    autosize: { type: 'fit', contains: 'padding' },
    padding: { top: 24, left: 16, right: 16, bottom: 28 },
    signals: movimento('barras_rec_desp', 'Mes'),
    data: [
      { name: 'dataset' },
      {
        name: 'dados',
        source: 'dataset',
        transform: [
          {
            type: 'filter',
            expr: "isValid(datum['Mes']) && datum['Mes'] != '' && (isValid(datum['Receita']) || isValid(datum['Despesa']))",
          },
          {
            type: 'fold',
            fields: ['Receita', 'Despesa'],
            as: ['Serie', 'Valor'],
          },
        ],
      },
    ],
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
        name: 'xSerie',
        type: 'band',
        domain: ['Receita', 'Despesa'],
        range: [0, { signal: "bandwidth('x')" }],
        padding: 0.1,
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
        labelColor: COR.suave,
        labelFont: 'Segoe UI',
        labelAngle: 0,
      },
    ],
    marks: [
      {
        name: 'barras_rec_desp',
        type: 'rect',
        from: { data: 'dados' },
        encode: {
          update: {
            x: sinal("scale('x', datum['Mes']) + scale('xSerie', datum['Serie'])"),
            width: sinal("bandwidth('xSerie')"),
            y: sinal("scale('y', 0) - (scale('y', 0) - scale('y', datum['Valor'])) * k"),
            y2: sinal("scale('y', 0)"),
            fill: sinal(`datum['Serie'] == 'Receita' ? ${lit(COR.marca)} : '#6F83A6'`),
            cornerRadiusTopLeft: { value: 3 },
            cornerRadiusTopRight: { value: 3 },
            opacity: sinal(`isValid(datum['Valor']) ? ${esmaece('Mes')} : 0`),
            tooltip: sinal(
              dica(
                ['Comparativo mensal de receita líquida e despesa operacional', 'Clique no mês para filtrar o painel'],
                [
                  ['Mês', "datum['Mes']"],
                  ['Série', "datum['Serie']"],
                  ['Valor', fmtReaisMi("datum['Valor']")],
                ]
              )
            ),
          },
        },
      },
      {
        name: 'rotulos_rec_desp',
        type: 'text',
        from: { data: 'dados' },
        interactive: false,
        encode: {
          update: {
            x: sinal("scale('x', datum['Mes']) + scale('xSerie', datum['Serie']) + bandwidth('xSerie') / 2"),
            y: sinal("scale('y', 0) - (scale('y', 0) - scale('y', datum['Valor'])) * k - 6"),
            text: sinal("isValid(datum['Valor']) ? replace(format(datum['Valor'] / 1000000, '.1f'), '.', ',') : ''"),
            align: { value: 'center' },
            baseline: { value: 'bottom' },
            fontSize: sinal(`datum['Serie'] == 'Receita' ? ${TAM_VALOR} : 12`),
            fontWeight: sinal("datum['Serie'] == 'Receita' ? 'bold' : 'normal'"),
            fontFamily: { value: 'Segoe UI' },
            fill: sinal(`datum['Serie'] == 'Receita' ? ${lit(COR.texto)} : ${lit(COR.suave)}`),
            opacity: sinal(`isValid(datum['Valor']) ? (k * ${esmaece('Mes')}) : 0`),
          },
        },
      },
      {
        name: 'legenda_rec_quad',
        type: 'rect',
        interactive: false,
        encode: {
          update: {
            x: sinal('0'),
            y: { value: 0 },
            width: { value: 10 },
            height: { value: 10 },
            fill: sinal(lit(COR.marca)),
            cornerRadius: { value: 2 },
          },
        },
      },
      {
        name: 'legenda_rec_txt',
        type: 'text',
        interactive: false,
        encode: {
          update: {
            x: sinal('14'),
            y: { value: 9 },
            text: { value: 'Receita' },
            fill: sinal(lit(COR.suave)),
            fontSize: { value: TAM_EIXO },
            fontFamily: { value: 'Segoe UI' },
          },
        },
      },
      {
        name: 'legenda_desp_quad',
        type: 'rect',
        interactive: false,
        encode: {
          update: {
            x: sinal('76'),
            y: { value: 0 },
            width: { value: 10 },
            height: { value: 10 },
            fill: { value: '#6F83A6' },
            cornerRadius: { value: 2 },
          },
        },
      },
      {
        name: 'legenda_desp_txt',
        type: 'text',
        interactive: false,
        encode: {
          update: {
            x: sinal('90'),
            y: { value: 9 },
            text: { value: 'Despesa' },
            fill: sinal(lit(COR.suave)),
            fontSize: { value: TAM_EIXO },
            fontFamily: { value: 'Segoe UI' },
          },
        },
      },
    ],
    config: CONFIG_BASE,
  };

  return { campos, spec: aplicarSelecaoVega(spec, ['Mes']) };
}

export function graficoCentroCusto() {
  const campos = [
    projCol('dCentroCusto', 'Centro de Custo', 'Centro'),
    projMea('Despesas Operacionais', 'Valor'),
  ];

  const spec = {
    $schema: SCHEMA_VEGA,
    autosize: { type: 'fit', contains: 'padding' },
    padding: { top: 12, left: 100, right: 16, bottom: 12 },
    signals: movimento('barras_centro', 'Centro'),
    data: [{ name: 'dataset' }, dadosValidos('Centro', ['Valor'])],
    scales: [
      {
        name: 'y',
        type: 'band',
        domain: { data: 'dados', field: 'Centro', sort: { field: 'Valor', order: 'descending', op: 'max' } },
        range: [0, { signal: 'height' }],
        padding: 0.28,
      },
      {
        name: 'x',
        type: 'linear',
        domain: { data: 'dados', field: 'Valor' },
        range: [0, { signal: 'width - 75' }],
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
        name: 'barras_centro',
        type: 'rect',
        from: { data: 'dados' },
        encode: {
          update: {
            x: { value: 0 },
            x2: sinal("scale('x', datum['Valor']) * k"),
            y: sinal("scale('y', datum['Centro'])"),
            height: sinal("bandwidth('y')"),
            fill: sinal(lit(COR.marca)),
            cornerRadiusTopRight: { value: 3 },
            cornerRadiusBottomRight: { value: 3 },
            opacity: sinal(`isValid(datum['Valor']) ? ${esmaece('Centro')} : 0`),
            tooltip: sinal(
              dica(
                ['Despesas operacionais acumuladas por centro de custo', 'Clique no centro de custo para filtrar o painel'],
                [
                  ['Centro de Custo', "datum['Centro']"],
                  ['Despesas', fmtReaisMi("datum['Valor']")],
                ]
              )
            ),
          },
        },
      },
      {
        name: 'rotulos_centro',
        type: 'text',
        from: { data: 'dados' },
        interactive: false,
        encode: {
          update: {
            x: sinal("scale('x', datum['Valor']) * k + 8"),
            y: sinal("scale('y', datum['Centro']) + bandwidth('y') / 2"),
            text: sinal(`isValid(datum['Valor']) ? ${fmtReaisMi("datum['Valor']")} : ''`),
            align: { value: 'left' },
            baseline: { value: 'middle' },
            fontSize: { value: TAM_VALOR },
            fontWeight: { value: 'bold' },
            fontFamily: { value: 'Segoe UI' },
            fill: sinal(lit(COR.texto)),
            opacity: sinal(`isValid(datum['Valor']) ? (k * ${esmaece('Centro')}) : 0`),
          },
        },
      },
    ],
    config: CONFIG_BASE,
  };

  return { campos, spec: aplicarSelecaoVega(spec, ['Centro']) };
}

export function graficoAging() {
  const campos = [
    projCol('dAging', 'Faixa', 'Faixa'),
    projCol('dAging', 'Ordem', 'Ordem'),
    projMea('Recebíveis por Faixa', 'Valor'),
  ];

  const spec = {
    $schema: SCHEMA_VEGA,
    autosize: { type: 'fit', contains: 'padding' },
    padding: { top: 24, left: 16, right: 16, bottom: 28 },
    signals: movimento('barras_aging', 'Faixa'),
    data: [{ name: 'dataset' }, dadosValidos('Faixa', ['Valor'])],
    scales: [
      {
        name: 'x',
        type: 'band',
        domain: { data: 'dados', field: 'Faixa', sort: { field: 'Ordem', op: 'min' } },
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
        labelColor: COR.suave,
        labelFont: 'Segoe UI',
        labelAngle: 0,
      },
    ],
    marks: [
      {
        name: 'barras_aging',
        type: 'rect',
        from: { data: 'dados' },
        encode: {
          update: {
            x: sinal("scale('x', datum['Faixa'])"),
            width: sinal("bandwidth('x')"),
            y: sinal("scale('y', 0) - (scale('y', 0) - scale('y', datum['Valor'])) * k"),
            y2: sinal("scale('y', 0)"),
            fill: sinal(
              `datum['Ordem'] == 1 || datum['Faixa'] == 'A vencer' ? ${lit(COR.marca)} : (datum['Ordem'] == 2 || datum['Faixa'] == '1–30' || datum['Faixa'] == '1-30' ? ${lit(COR.atencao)} : ${lit(COR.neg)})`
            ),
            cornerRadiusTopLeft: { value: 3 },
            cornerRadiusTopRight: { value: 3 },
            opacity: sinal(`isValid(datum['Valor']) ? ${esmaece('Faixa')} : 0`),
            tooltip: sinal(
              dica(
                ['Carteira de títulos a receber por faixa de vencimento', 'Faixas vencidas há mais de 30 dias compõem a taxa de inadimplência'],
                [
                  ['Faixa', "datum['Faixa']"],
                  ['Recebíveis', fmtReaisMi("datum['Valor']", 2)],
                ]
              )
            ),
          },
        },
      },
      {
        name: 'rotulos_aging',
        type: 'text',
        from: { data: 'dados' },
        interactive: false,
        encode: {
          update: {
            x: sinal("scale('x', datum['Faixa']) + bandwidth('x') / 2"),
            y: sinal("scale('y', 0) - (scale('y', 0) - scale('y', datum['Valor'])) * k - 6"),
            text: sinal("isValid(datum['Valor']) ? replace(format(datum['Valor'] / 1000000, '.2f'), '.', ',') : ''"),
            align: { value: 'center' },
            baseline: { value: 'bottom' },
            fontSize: { value: TAM_VALOR },
            fontWeight: { value: 'bold' },
            fontFamily: { value: 'Segoe UI' },
            fill: sinal(lit(COR.texto)),
            opacity: sinal(`isValid(datum['Valor']) ? (k * ${esmaece('Faixa')}) : 0`),
          },
        },
      },
    ],
    config: CONFIG_BASE,
  };

  return { campos, spec: aplicarSelecaoVega(spec, ['Faixa']) };
}

export function graficoDesvios() {
  const campos = [
    projCol('dPlanoContas', 'Conta', 'Conta'),
    projMea('Desvio Conta', 'Valor'),
  ];

  const spec = {
    $schema: SCHEMA_VEGA,
    autosize: { type: 'fit', contains: 'padding' },
    padding: { top: 16, left: 145, right: 50, bottom: 16 },
    signals: movimento('barras_desvio', 'Conta'),
    data: [
      { name: 'dataset' },
      {
        name: 'dados',
        source: 'dataset',
        transform: [
          {
            type: 'filter',
            expr: "isValid(datum['Conta']) && datum['Conta'] != '' && isValid(datum['Valor']) && datum['Valor'] != 0",
          },
          { type: 'formula', expr: "abs(datum['Valor'])", as: 'absValor' },
          {
            type: 'window',
            sort: { field: 'absValor', order: 'descending' },
            ops: ['rank'],
            as: ['ranking'],
          },
          { type: 'filter', expr: 'datum.ranking <= 8' },
        ],
      },
    ],
    scales: [
      {
        name: 'y',
        type: 'band',
        domain: { data: 'dados', field: 'Conta', sort: { field: 'Valor', order: 'ascending', op: 'min' } },
        range: [0, { signal: 'height' }],
        padding: 0.28,
      },
      {
        name: 'x',
        type: 'linear',
        domain: { data: 'dados', field: 'Valor' },
        range: [50, { signal: 'width - 50' }],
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
        labelPadding: 12,
        labelFontSize: TAM_EIXO,
        labelColor: COR.texto,
        labelFont: 'Segoe UI',
      },
    ],
    marks: [
      {
        name: 'linha_zero',
        type: 'rule',
        interactive: false,
        encode: {
          update: {
            x: sinal("scale('x', 0)"),
            y: { value: 0 },
            y2: { signal: 'height' },
            stroke: sinal(lit(COR.suave)),
            strokeWidth: { value: 1 },
            strokeDash: { value: [2, 2] },
            opacity: { value: 0.4 },
          },
        },
      },
      {
        name: 'barras_desvio',
        type: 'rect',
        from: { data: 'dados' },
        encode: {
          update: {
            x: sinal(
              "datum['Valor'] < 0 ? scale('x', 0) - (scale('x', 0) - scale('x', datum['Valor'])) * k : scale('x', 0)"
            ),
            x2: sinal(
              "datum['Valor'] < 0 ? scale('x', 0) : scale('x', 0) + (scale('x', datum['Valor']) - scale('x', 0)) * k"
            ),
            y: sinal("scale('y', datum['Conta'])"),
            height: sinal("bandwidth('y')"),
            fill: sinal(`datum['Valor'] < 0 ? ${lit(COR.neg)} : ${lit(COR.bom)}`),
            cornerRadiusTopLeft: sinal("datum['Valor'] < 0 ? 3 : 0"),
            cornerRadiusBottomLeft: sinal("datum['Valor'] < 0 ? 3 : 0"),
            cornerRadiusTopRight: sinal("datum['Valor'] > 0 ? 3 : 0"),
            cornerRadiusBottomRight: sinal("datum['Valor'] > 0 ? 3 : 0"),
            opacity: sinal(`isValid(datum['Valor']) ? ${esmaece('Conta')} : 0`),
            tooltip: sinal(
              dica(
                ['Desvio orçado contra realizado por conta contábil', 'Valores negativos em vermelho pioram o resultado; positivos em verde favorecem'],
                [
                  ['Conta', "datum['Conta']"],
                  ['Desvio', "(datum['Valor'] < 0 ? '−R$ ' : '+R$ ') + join(split(format(abs(datum['Valor']) / 1000, ',.0f'), ','), '.') + ' mil'"],
                ]
              )
            ),
          },
        },
      },
      {
        name: 'rotulos_desvio',
        type: 'text',
        from: { data: 'dados' },
        interactive: false,
        encode: {
          update: {
            x: sinal(
              "datum['Valor'] < 0 ? (scale('x', 0) - (scale('x', 0) - scale('x', datum['Valor'])) * k - 6) : (scale('x', 0) + (scale('x', datum['Valor']) - scale('x', 0)) * k + 6)"
            ),
            y: sinal("scale('y', datum['Conta']) + bandwidth('y') / 2"),
            text: sinal(fmtMilRotulo("datum['Valor']")),
            align: sinal("datum['Valor'] < 0 ? 'right' : 'left'"),
            baseline: { value: 'middle' },
            fontSize: { value: TAM_VALOR },
            fontWeight: { value: 'bold' },
            fontFamily: { value: 'Segoe UI' },
            fill: sinal(lit(COR.texto)),
            opacity: sinal(`isValid(datum['Valor']) ? (k * ${esmaece('Conta')}) : 0`),
          },
        },
      },
    ],
    config: CONFIG_BASE,
  };

  return { campos, spec: aplicarSelecaoVega(spec, ['Conta']) };
}
