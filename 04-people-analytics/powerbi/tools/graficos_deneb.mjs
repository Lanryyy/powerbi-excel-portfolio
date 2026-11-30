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
  num,
  pct,
  projCol,
  projMea,
  sinal,
} from '../../../shared/componentes/deneb_kit.mjs';

const COR_SUAVE = '#4B5A72';
const COR_SEC = '#C3B6EE';
const COR_TRILHO = '#E5E2EF';

export function graficoQuadroTurnover() {
  const campos = [
    projCol('dCompetencia', 'Mês Número', 'Ordem'),
    projCol('dCompetencia', 'Mês', 'Mes'),
    projMea('Quadro Fim Mês', 'Quadro'),
    projMea('Turnover Mensal %', 'Turnover'),
  ];

  const spec = {
    $schema: SCHEMA_VEGA,
    autosize: { type: 'fit', contains: 'padding' },
    padding: { top: 24, left: 12, right: 12, bottom: 26 },
    signals: movimento('barras_qd', 'Mes'),
    data: [{ name: 'dataset' }, dadosValidos('Mes', ['Quadro'])],
    scales: [
      {
        name: 'x', type: 'band',
        domain: { data: 'dados', field: 'Mes', sort: { field: 'Ordem', op: 'min' } },
        range: 'width', padding: 0.28, paddingOuter: 0.06,
      },
      { name: 'y', type: 'linear', domain: { data: 'dados', field: 'Quadro' }, range: [{ signal: 'height' }, 30], zero: true, nice: true },
      { name: 'yt', type: 'linear', domain: [0, 0.06], range: [{ signal: 'height' }, 30], zero: true },
    ],
    axes: [
      {
        orient: 'bottom', scale: 'x', domain: false, ticks: false, labelPadding: 8,
        labelFontSize: TAM_EIXO, labelColor: COR_SUAVE, labelFont: 'Segoe UI',
        encode: { labels: { update: { text: { signal: 'upper(slice(datum.value, 0, 1)) + slice(datum.value, 1)' } } } },
      },
    ],
    marks: [
      {
        name: 'barras_qd', type: 'rect', from: { data: 'dados' },
        encode: {
          update: {
            x: { scale: 'x', field: 'Mes' }, width: { scale: 'x', band: 1 },
            y: sinal("scale('y', datum['Quadro'] * k)"), y2: { scale: 'y', value: 0 },
            fill: { value: COR_SEC }, cornerRadiusTopLeft: { value: 3 }, cornerRadiusTopRight: { value: 3 },
            opacity: sinal(esmaece('Mes')),
            tooltip: sinal(dica(['Quadro ativo e turnover mensal'], [['Mês', "datum['Mes']"], ['Quadro', num("datum['Quadro']")], ['Turnover', pct("datum['Turnover']", 2)]])),
          },
        },
      },
      {
        type: 'line', from: { data: 'dados' }, interactive: false,
        encode: {
          update: {
            x: { scale: 'x', field: 'Mes', band: 0.5 },
            y: { scale: 'yt', field: 'Turnover' },
            stroke: { value: COR.marca }, strokeWidth: { value: 2.5 },
          },
        },
      },
      {
        type: 'symbol', from: { data: 'dados' }, interactive: false,
        encode: {
          update: {
            x: { scale: 'x', field: 'Mes', band: 0.5 },
            y: { scale: 'yt', field: 'Turnover' },
            fill: { value: COR.marca }, size: { value: 36 },
          },
        },
      },
      {
        type: 'text', from: { data: 'dados' }, interactive: false,
        encode: {
          update: {
            x: { scale: 'x', field: 'Mes', band: 0.5 },
            y: { scale: 'y', field: 'Quadro', offset: -6 },
            text: sinal(num("datum['Quadro']")), align: { value: 'center' },
            fill: { value: COR.texto }, fontSize: { value: 11 }, fontWeight: { value: 600 }, font: { value: 'Segoe UI' },
            opacity: sinal(esmaece('Mes')),
          },
        },
      },
    ],
  };
  return { campos, spec: aplicarSelecaoVega(spec, ['Mês'], { 'Mês': 'Mes' }) };
}

export function graficoAdmDesl() {
  const campos = [
    projCol('dCompetencia', 'Mês Número', 'Ordem'),
    projCol('dCompetencia', 'Mês', 'Mes'),
    projMea('Admissões', 'Adm'),
    projMea('Desligamentos', 'Desl'),
  ];
  const spec = {
    $schema: SCHEMA_VEGA,
    autosize: { type: 'fit', contains: 'padding' },
    padding: { top: 24, left: 12, right: 12, bottom: 26 },
    signals: movimento('grp_adm', 'Mes'),
    data: [{ name: 'dataset' }, dadosValidos('Mes', ['Adm', 'Desl'])],
    scales: [
      { name: 'x', type: 'band', domain: { data: 'dados', field: 'Mes', sort: { field: 'Ordem', op: 'min' } }, range: 'width', padding: 0.24 },
      { name: 'y', type: 'linear', domain: { data: 'dados', fields: ['Adm', 'Desl'] }, range: [{ signal: 'height' }, 26], zero: true, nice: true },
    ],
    axes: [
      {
        orient: 'bottom', scale: 'x', domain: false, ticks: false, labelPadding: 8,
        labelFontSize: TAM_EIXO, labelColor: COR_SUAVE, labelFont: 'Segoe UI',
        encode: { labels: { update: { text: { signal: 'upper(slice(datum.value, 0, 1)) + slice(datum.value, 1)' } } } },
      },
    ],
    marks: [
      {
        name: 'grp_adm', type: 'rect', from: { data: 'dados' },
        encode: {
          update: {
            x: { scale: 'x', field: 'Mes' }, width: sinal("bandwidth('x') * 0.45"),
            y: sinal("scale('y', datum['Adm'] * k)"), y2: { scale: 'y', value: 0 },
            fill: { value: COR.marca }, cornerRadiusTopLeft: { value: 2 }, cornerRadiusTopRight: { value: 2 },
            opacity: sinal(esmaece('Mes')),
            tooltip: sinal(dica(['Admissões e desligamentos no mês'], [['Mês', "datum['Mes']"], ['Admissões', num("datum['Adm']")], ['Desligamentos', num("datum['Desl']")]])),
          },
        },
      },
      {
        name: 'grp_desl', type: 'rect', from: { data: 'dados' },
        encode: {
          update: {
            x: sinal("scale('x', datum['Mes']) + bandwidth('x') * 0.52"), width: sinal("bandwidth('x') * 0.45"),
            y: sinal("scale('y', datum['Desl'] * k)"), y2: { scale: 'y', value: 0 },
            fill: { value: COR.neg }, cornerRadiusTopLeft: { value: 2 }, cornerRadiusTopRight: { value: 2 },
            opacity: sinal(esmaece('Mes')),
            tooltip: sinal(dica(['Admissões e desligamentos no mês'], [['Mês', "datum['Mes']"], ['Admissões', num("datum['Adm']")], ['Desligamentos', num("datum['Desl']")]])),
          },
        },
      },
      {
        type: 'text', from: { data: 'dados' }, interactive: false,
        encode: {
          update: {
            x: sinal("scale('x', datum['Mes']) + bandwidth('x') * 0.22"),
            y: { scale: 'y', field: 'Adm', offset: -6 },
            text: sinal(num("datum['Adm']")), align: { value: 'center' },
            fill: { value: COR.texto }, fontSize: { value: 10.5 }, fontWeight: { value: 600 }, font: { value: 'Segoe UI' },
            opacity: sinal(esmaece('Mes')),
          },
        },
      },
    ],
  };
  return { campos, spec: aplicarSelecaoVega(spec, ['Mês'], { 'Mês': 'Mes' }) };
}

function graficoBarrasHoriz(entidade, coluna, aliasCat, medida, tituloDica, corBarra, fmtExpr, maxCatLen = 22) {
  const campos = [projCol(entidade, coluna, aliasCat), projMea(medida, 'Valor')];
  const spec = {
    $schema: SCHEMA_VEGA,
    autosize: { type: 'fit', contains: 'padding' },
    padding: { top: 8, left: 10, right: 56, bottom: 8 },
    signals: movimento('hbars', aliasCat),
    data: [
      { name: 'dataset' },
      {
        name: 'dados',
        source: 'dataset',
        transform: [
          { type: 'filter', expr: `isValid(datum[${lit(aliasCat)}]) && datum[${lit(aliasCat)}] != '' && isValid(datum['Valor']) && datum['Valor'] > 0` },
          { type: 'window', ops: ['row_number'], sort: { field: 'Valor', order: 'descending' }, as: ['__rk'] },
          { type: 'filter', expr: 'datum.__rk <= 8' },
        ],
      },
    ],
    scales: [
      { name: 'y', type: 'band', domain: { data: 'dados', field: aliasCat, sort: { field: 'Valor', op: 'max', order: 'descending' } }, range: 'height', padding: 0.28 },
      { name: 'x', type: 'linear', domain: { data: 'dados', field: 'Valor' }, range: 'width', zero: true, nice: true },
    ],
    axes: [
      {
        orient: 'left', scale: 'y', domain: false, ticks: false, labelPadding: 8,
        labelFontSize: TAM_EIXO, labelColor: COR.texto, labelFont: 'Segoe UI', labelLimit: 185,
      },
    ],
    marks: [
      {
        name: 'hbars', type: 'rect', from: { data: 'dados' },
        encode: {
          update: {
            y: { scale: 'y', field: aliasCat }, height: { scale: 'y', band: 1 },
            x: { scale: 'x', value: 0 }, x2: sinal("scale('x', datum['Valor'] * k)"),
            fill: { value: corBarra }, cornerRadiusTopRight: { value: 3 }, cornerRadiusBottomRight: { value: 3 },
            opacity: sinal(esmaece(aliasCat)),
            tooltip: sinal(dica([tituloDica], [['Item', `datum[${lit(aliasCat)}]`], ['Valor', fmtExpr]])),
          },
        },
      },
      {
        type: 'text', from: { data: 'dados' }, interactive: false,
        encode: {
          update: {
            y: { scale: 'y', field: aliasCat, band: 0.5 }, x: { scale: 'x', field: 'Valor', offset: 6 },
            baseline: { value: 'middle' }, text: sinal(fmtExpr),
            fill: { value: COR.texto }, fontSize: { value: TAM_VALOR }, fontWeight: { value: 600 }, font: { value: 'Segoe UI' },
            opacity: sinal(esmaece(aliasCat)),
          },
        },
      },
    ],
  };
  return { campos, spec: aplicarSelecaoVega(spec, [coluna], { [coluna]: aliasCat }) };
}

export function graficoMotivos() {
  return graficoBarrasHoriz('dColaboradores', 'Motivo Desligamento', 'Motivo', 'Desligamentos',
    'Desligamentos por motivo', COR.atencao, num("datum['Valor']"));
}

export function graficoFiliais() {
  return graficoBarrasHoriz('dFilial', 'Filial', 'Filial', 'Quadro Ativo',
    'Quadro ativo por filial', COR.marca, num("datum['Valor']"));
}

export function graficoPiramide() {
  const campos = [
    projCol('dColaboradores', 'Faixa Etária', 'Faixa'),
    projMea('Quadro Pirâmide Fem %', 'Fem'),
    projMea('Quadro Pirâmide Masc %', 'Masc'),
  ];
  const spec = {
    $schema: SCHEMA_VEGA,
    autosize: { type: 'fit', contains: 'padding' },
    padding: { top: 24, left: 48, right: 48, bottom: 20 },
    signals: movimento('pir_f', 'Faixa'),
    data: [{ name: 'dataset' }, dadosValidos('Faixa', ['Fem', 'Masc'])],
    scales: [
      { name: 'y', type: 'band', domain: ['50+', '40-49', '30-39', '25-29', '18-24'], range: 'height', padding: 0.28 },
      { name: 'x', type: 'linear', domain: [-0.22, 0.22], range: 'width', zero: true },
    ],
    axes: [
      { orient: 'left', scale: 'y', domain: false, ticks: false, labelPadding: 8, labelFontSize: TAM_EIXO, labelColor: COR_SUAVE, labelFont: 'Segoe UI' },
    ],
    marks: [
      {
        name: 'pir_f', type: 'rect', from: { data: 'dados' },
        encode: {
          update: {
            y: { scale: 'y', field: 'Faixa' }, height: { scale: 'y', band: 1 },
            x: sinal("scale('x', datum['Fem'] * k)"), x2: { scale: 'x', value: 0 },
            fill: { value: COR.marca }, cornerRadiusTopLeft: { value: 3 }, cornerRadiusBottomLeft: { value: 3 },
            opacity: sinal(esmaece('Faixa')),
            tooltip: sinal(dica(['Distribuição Feminino × Masculino'], [['Faixa', "datum['Faixa']"], ['Feminino', pct("abs(datum['Fem'])")], ['Masculino', pct("datum['Masc']")]]))
          },
        },
      },
      {
        name: 'pir_m', type: 'rect', from: { data: 'dados' },
        encode: {
          update: {
            y: { scale: 'y', field: 'Faixa' }, height: { scale: 'y', band: 1 },
            x: { scale: 'x', value: 0 }, x2: sinal("scale('x', datum['Masc'] * k)"),
            fill: { value: COR_SEC }, cornerRadiusTopRight: { value: 3 }, cornerRadiusBottomRight: { value: 3 },
            opacity: sinal(esmaece('Faixa')),
            tooltip: sinal(dica(['Distribuição Feminino × Masculino'], [['Faixa', "datum['Faixa']"], ['Feminino', pct("abs(datum['Fem'])")], ['Masculino', pct("datum['Masc']")]]))
          },
        },
      },
      {
        type: 'text', from: { data: 'dados' }, interactive: false,
        encode: {
          update: {
            y: { scale: 'y', field: 'Faixa', band: 0.5 }, x: { scale: 'x', field: 'Fem', offset: -6 },
            align: { value: 'right' }, baseline: { value: 'middle' },
            text: sinal(pct("abs(datum['Fem'])", 0)), fill: { value: COR.texto }, fontSize: { value: 11 }, fontWeight: { value: 600 }, font: { value: 'Segoe UI' },
          },
        },
      },
      {
        type: 'text', from: { data: 'dados' }, interactive: false,
        encode: {
          update: {
            y: { scale: 'y', field: 'Faixa', band: 0.5 }, x: { scale: 'x', field: 'Masc', offset: 6 },
            align: { value: 'left' }, baseline: { value: 'middle' },
            text: sinal(pct("datum['Masc']", 0)), fill: { value: COR.texto }, fontSize: { value: 11 }, fontWeight: { value: 600 }, font: { value: 'Segoe UI' },
          },
        },
      },
    ],
  };
  return { campos, spec: aplicarSelecaoVega(spec, ['Faixa Etária'], { 'Faixa Etária': 'Faixa' }) };
}

export function graficoCustoHE() {
  const campos = [
    projCol('dCompetencia', 'Mês Número', 'Ordem'),
    projCol('dCompetencia', 'Mês', 'Mes'),
    projMea('Custo HE', 'Valor'),
  ];
  const spec = {
    $schema: SCHEMA_VEGA,
    autosize: { type: 'fit', contains: 'padding' },
    padding: { top: 24, left: 12, right: 12, bottom: 26 },
    signals: movimento('bars_he', 'Mes'),
    data: [{ name: 'dataset' }, dadosValidos('Mes', ['Valor'])],
    scales: [
      { name: 'x', type: 'band', domain: { data: 'dados', field: 'Mes', sort: { field: 'Ordem', op: 'min' } }, range: 'width', padding: 0.28 },
      { name: 'y', type: 'linear', domain: { data: 'dados', field: 'Valor' }, range: [{ signal: 'height' }, 24], zero: true, nice: true },
    ],
    axes: [{ orient: 'bottom', scale: 'x', domain: false, ticks: false, labelPadding: 8, labelFontSize: TAM_EIXO, labelColor: COR_SUAVE, labelFont: 'Segoe UI' }],
    marks: [
      {
        name: 'bars_he', type: 'rect', from: { data: 'dados' },
        encode: {
          update: {
            x: { scale: 'x', field: 'Mes' }, width: { scale: 'x', band: 1 },
            y: sinal("scale('y', datum['Valor'] * k)"), y2: { scale: 'y', value: 0 },
            fill: sinal(`datum['Mes'] == 'dez' ? ${lit(COR.neg)} : ${lit(COR.marca)}`),
            cornerRadiusTopLeft: { value: 3 }, cornerRadiusTopRight: { value: 3 },
            opacity: sinal(esmaece('Mes')),
            tooltip: sinal(dica(['Custo de horas extras por mês'], [['Mês', "datum['Mes']"], ['Custo HE', "'R$ ' + " + num("datum['Valor'] / 1000", 1) + " + ' mil'"]])),
          },
        },
      },
      {
        type: 'text', from: { data: 'dados' }, interactive: false,
        encode: {
          update: {
            x: { scale: 'x', field: 'Mes', band: 0.5 }, y: { scale: 'y', field: 'Valor', offset: -6 },
            align: { value: 'center' }, text: sinal(num("datum['Valor'] / 1000", 0) + " + 'k'"),
            fill: { value: COR.texto }, fontSize: { value: 11 }, fontWeight: { value: 600 }, font: { value: 'Segoe UI' },
            opacity: sinal(esmaece('Mes')),
          },
        },
      },
    ],
  };
  return { campos, spec: aplicarSelecaoVega(spec, ['Mês'], { 'Mês': 'Mes' }) };
}

export function graficoAbsenteismo() {
  const campos = [
    projCol('dCompetencia', 'Mês Número', 'Ordem'),
    projCol('dCompetencia', 'Mês', 'Mes'),
    projMea('Absenteísmo %', 'Valor'),
  ];
  const spec = {
    $schema: SCHEMA_VEGA,
    autosize: { type: 'fit', contains: 'padding' },
    padding: { top: 24, left: 12, right: 12, bottom: 26 },
    signals: movimento('bars_abs', 'Mes'),
    data: [{ name: 'dataset' }, dadosValidos('Mes', ['Valor'])],
    scales: [
      { name: 'x', type: 'band', domain: { data: 'dados', field: 'Mes', sort: { field: 'Ordem', op: 'min' } }, range: 'width', padding: 0.28 },
      { name: 'y', type: 'linear', domain: { data: 'dados', field: 'Valor' }, range: [{ signal: 'height' }, 24], zero: true, nice: true },
    ],
    axes: [{ orient: 'bottom', scale: 'x', domain: false, ticks: false, labelPadding: 8, labelFontSize: TAM_EIXO, labelColor: COR_SUAVE, labelFont: 'Segoe UI' }],
    marks: [
      {
        name: 'bars_abs', type: 'rect', from: { data: 'dados' },
        encode: {
          update: {
            x: { scale: 'x', field: 'Mes' }, width: { scale: 'x', band: 1 },
            y: sinal("scale('y', datum['Valor'] * k)"), y2: { scale: 'y', value: 0 },
            fill: sinal(`indexof(['jun','jul','ago'], datum['Mes']) >= 0 ? ${lit(COR.atencao)} : ${lit(COR.marca)}`),
            cornerRadiusTopLeft: { value: 3 }, cornerRadiusTopRight: { value: 3 },
            opacity: sinal(esmaece('Mes')),
            tooltip: sinal(dica(['Absenteísmo mensal (horas ausentes ÷ previstas)'], [['Mês', "datum['Mes']"], ['Absenteísmo', pct("datum['Valor']", 2)]])),
          },
        },
      },
      {
        type: 'text', from: { data: 'dados' }, interactive: false,
        encode: {
          update: {
            x: { scale: 'x', field: 'Mes', band: 0.5 }, y: { scale: 'y', field: 'Valor', offset: -6 },
            align: { value: 'center' }, text: sinal(pct("datum['Valor']", 1)),
            fill: { value: COR.texto }, fontSize: { value: 11 }, fontWeight: { value: 600 }, font: { value: 'Segoe UI' },
            opacity: sinal(esmaece('Mes')),
          },
        },
      },
    ],
  };
  return { campos, spec: aplicarSelecaoVega(spec, ['Mês'], { 'Mês': 'Mes' }) };
}

export function graficoConformidade() {
  const campos = [
    projMea('Férias Em Dia', 'Férias em dia'),
    projMea('Férias a Vencer', 'Férias a vencer 60d'),
    projMea('Férias Vencidas', 'Férias vencidas'),
    projMea('Exames Em Dia', 'Exames em dia'),
    projMea('Exames a Vencer', 'Exames a vencer 90d'),
    projMea('Exames Vencidos', 'Exames vencidos'),
  ];
  const lista = ['Férias em dia', 'Férias a vencer 60d', 'Férias vencidas', 'Exames em dia', 'Exames a vencer 90d', 'Exames vencidos'];
  const spec = {
    $schema: SCHEMA_VEGA,
    autosize: { type: 'fit', contains: 'padding' },
    padding: { top: 8, left: 10, right: 48, bottom: 8 },
    signals: movimento('bars_conf', 'Sit'),
    data: [
      { name: 'dataset' },
      {
        name: 'dados',
        source: 'dataset',
        transform: [{ type: 'fold', fields: lista, as: ['Sit', 'Valor'] }],
      },
    ],
    scales: [
      { name: 'y', type: 'band', domain: lista, range: 'height', padding: 0.28 },
      { name: 'x', type: 'linear', domain: { data: 'dados', field: 'Valor' }, range: 'width', zero: true, nice: true },
    ],
    axes: [{ orient: 'left', scale: 'y', domain: false, ticks: false, labelPadding: 8, labelFontSize: TAM_EIXO, labelColor: COR.texto, labelFont: 'Segoe UI', labelLimit: 165 }],
    marks: [
      {
        name: 'bars_conf', type: 'rect', from: { data: 'dados' },
        encode: {
          update: {
            y: { scale: 'y', field: 'Sit' }, height: { scale: 'y', band: 1 },
            x: { scale: 'x', value: 0 }, x2: sinal("scale('x', datum['Valor'] * k)"),
            fill: sinal(`indexof(['Férias vencidas','Exames vencidos'], datum['Sit']) >= 0 ? ${lit(COR.neg)} : (indexof(['Férias em dia','Exames em dia'], datum['Sit']) >= 0 ? ${lit(COR.bom)} : ${lit(COR.atencao)})`),
            cornerRadiusTopRight: { value: 3 }, cornerRadiusBottomRight: { value: 3 },
            opacity: sinal(esmaece('Sit')),
            tooltip: sinal(dica(['Posição de férias e exames em 31/12/2025'], [['Situação', "datum['Sit']"], ['Colaboradores', num("datum['Valor']")]])),
          },
        },
      },
      {
        type: 'text', from: { data: 'dados' }, interactive: false,
        encode: {
          update: {
            y: { scale: 'y', field: 'Sit', band: 0.5 }, x: { scale: 'x', field: 'Valor', offset: 6 },
            baseline: { value: 'middle' }, text: sinal(num("datum['Valor']")),
            fill: { value: COR.texto }, fontSize: { value: TAM_VALOR }, fontWeight: { value: 600 }, font: { value: 'Segoe UI' },
          },
        },
      },
    ],
  };
  return { campos, spec };
}

export function graficoTempoEtapa() {
  const campos = [
    projCol('fSolicitacoes', 'Tipo', 'Tipo'),
    projMea('Tempo Médio Gestor', 'Gestor'),
    projMea('Tempo Médio RH', 'RH'),
  ];
  const spec = {
    $schema: SCHEMA_VEGA,
    autosize: { type: 'fit', contains: 'padding' },
    padding: { top: 8, left: 10, right: 48, bottom: 20 },
    signals: movimento('bars_etapa', 'Tipo'),
    data: [
      { name: 'dataset' },
      {
        name: 'dados',
        source: 'dataset',
        transform: [
          { type: 'filter', expr: "isValid(datum['Tipo']) && datum['Tipo'] != ''" },
          { type: 'fold', fields: ['Gestor', 'RH'], as: ['Etapa', 'Dias'] },
          { type: 'formula', expr: "datum['Etapa'] + ' — ' + datum['Tipo']", as: 'Rotulo' },
        ],
      },
    ],
    scales: [
      { name: 'y', type: 'band', domain: { data: 'dados', field: 'Rotulo', sort: { field: 'Dias', op: 'max', order: 'descending' } }, range: 'height', padding: 0.28 },
      { name: 'x', type: 'linear', domain: [0, 3.5], range: 'width', zero: true },
    ],
    axes: [{ orient: 'left', scale: 'y', domain: false, ticks: false, labelPadding: 8, labelFontSize: TAM_EIXO, labelColor: COR.texto, labelFont: 'Segoe UI', labelLimit: 195 }],
    marks: [
      {
        type: 'rule', interactive: false,
        encode: { update: { x: { scale: 'x', value: 2.0 }, y: { value: 0 }, y2: { signal: 'height' }, stroke: { value: COR.neg }, strokeDash: { value: [4, 3] }, strokeWidth: { value: 1.5 } } },
      },
      {
        name: 'bars_etapa', type: 'rect', from: { data: 'dados' },
        encode: {
          update: {
            y: { scale: 'y', field: 'Rotulo' }, height: { scale: 'y', band: 1 },
            x: { scale: 'x', value: 0 }, x2: sinal("scale('x', datum['Dias'] * k)"),
            fill: sinal(`datum['Dias'] > 2 ? ${lit(COR.neg)} : (datum['Etapa'] == 'Gestor' ? ${lit(COR.atencao)} : ${lit(COR.marca)})`),
            cornerRadiusTopRight: { value: 3 }, cornerRadiusBottomRight: { value: 3 },
            opacity: sinal(esmaece('Tipo')),
            tooltip: sinal(dica(['Tempo médio por etapa (SLA = 2,0 dias úteis)'], [['Etapa / Tipo', "datum['Rotulo']"], ['Média (d)', num("datum['Dias']", 2)]])),
          },
        },
      },
      {
        type: 'text', from: { data: 'dados' }, interactive: false,
        encode: {
          update: {
            y: { scale: 'y', field: 'Rotulo', band: 0.5 }, x: { scale: 'x', field: 'Dias', offset: 6 },
            baseline: { value: 'middle' }, text: sinal(num("datum['Dias']", 1) + " + ' d'"),
            fill: { value: COR.texto }, fontSize: { value: TAM_VALOR }, fontWeight: { value: 600 }, font: { value: 'Segoe UI' },
          },
        },
      },
    ],
  };
  return { campos, spec: aplicarSelecaoVega(spec, ['Tipo'], { Tipo: 'Tipo' }) };
}

export function graficoAtrasosCC() {
  return graficoBarrasHoriz('dCentroCusto', 'Centro de Custo', 'Centro', 'Solicitações Fora SLA',
    'Solicitações fora do SLA por centro de custo', COR.neg, num("datum['Valor']") + " + ' fora SLA'");
}

export function graficoTipoSLA() {
  const campos = [
    projCol('fSolicitacoes', 'Tipo', 'Tipo'),
    projMea('% no Prazo', 'SLA'),
    projMea('Solicitações', 'Qtd'),
  ];
  const spec = {
    $schema: SCHEMA_VEGA,
    autosize: { type: 'fit', contains: 'padding' },
    padding: { top: 24, left: 20, right: 20, bottom: 28 },
    signals: movimento('bars_tipo', 'Tipo'),
    data: [{ name: 'dataset' }, dadosValidos('Tipo', ['SLA'])],
    scales: [
      { name: 'x', type: 'band', domain: { data: 'dados', field: 'Tipo', sort: { field: 'SLA', op: 'max', order: 'descending' } }, range: 'width', padding: 0.44 },
      { name: 'y', type: 'linear', domain: [0, 1], range: [{ signal: 'height' }, 24], zero: true },
    ],
    axes: [{ orient: 'bottom', scale: 'x', domain: false, ticks: false, labelPadding: 8, labelFontSize: TAM_EIXO, labelColor: COR_SUAVE, labelFont: 'Segoe UI' }],
    marks: [
      {
        name: 'bars_tipo', type: 'rect', from: { data: 'dados' },
        encode: {
          update: {
            x: { scale: 'x', field: 'Tipo' }, width: { scale: 'x', band: 1 },
            y: sinal("scale('y', datum['SLA'] * k)"), y2: { scale: 'y', value: 0 },
            fill: sinal(`datum['Tipo'] == 'Abono' ? ${lit(COR.atencao)} : ${lit(COR.marca)}`),
            cornerRadiusTopLeft: { value: 4 }, cornerRadiusTopRight: { value: 4 },
            opacity: sinal(esmaece('Tipo')),
            tooltip: sinal(dica(['Taxa de atendimento dentro do SLA por tipo'], [['Tipo', "datum['Tipo']"], ['% no prazo', pct("datum['SLA']", 1)], ['Solicitações', num("datum['Qtd']")]])),
          },
        },
      },
      {
        type: 'text', from: { data: 'dados' }, interactive: false,
        encode: {
          update: {
            x: { scale: 'x', field: 'Tipo', band: 0.5 }, y: { scale: 'y', field: 'SLA', offset: -8 },
            align: { value: 'center' }, text: sinal(pct("datum['SLA']", 1)),
            fill: { value: COR.texto }, fontSize: { value: TAM_VALOR }, fontWeight: { value: 700 }, font: { value: 'Segoe UI' },
          },
        },
      },
    ],
  };
  return { campos, spec: aplicarSelecaoVega(spec, ['Tipo'], { Tipo: 'Tipo' }) };
}
