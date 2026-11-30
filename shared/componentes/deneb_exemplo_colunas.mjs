// Exemplo completo e funcional de gráfico de colunas Deneb (Vega) com entrada animada, hover, tooltip e seleção com filtro
// cruzado. Use como modelo dos demais gráficos (barras horizontais, cascata, agrupado...): mantenha sempre
//   1. data: [{ name: 'dataset' }, dadosValidos(...)]   -> as marcas usam 'dados' (sem "(Em branco)")
//   2. signals: movimento(<nome da marca>, <campo da categoria>)
//   3. opacity das marcas = esmaece('<campo>'); alturas/larguras multiplicadas por `k` (entrada em 600 ms)
//   4. tooltip nas marcas selecionáveis (rect) e rótulos de dados em todas as barras (fonte TAM_VALOR)
//   5. return aplicarSelecaoVega(spec, ['<campo>'])
import { COR, SCHEMA_VEGA, TAM_EIXO, TAM_VALOR, aplicarSelecaoVega, dadosValidos, dica, esmaece, lit, movimento, sinal } from './deneb_kit.mjs';

// campoCat: nome do campo da categoria (alias da projeção); campoOrdem: campo numérico que ordena as categorias;
// campoValor: campo numérico; formatoRotulo: expressão Vega que devolve o texto do rótulo.
export function especificacaoColunas({
  campoCat = 'Categoria',
  campoOrdem = 'Ordem',
  campoValor = 'Valor',
  tituloValor = 'Valor',
  formatoRotulo = "replace(format(datum['Valor'], ',.0f'), ',', '.')",
  explicacao = '',
  cor = COR.marca,
}) {
  const x = `scale('x', datum[${lit(campoCat)}])`;
  const yZero = "scale('y', 0)";
  const topoBarra = `(${yZero} - (${yZero} - scale('y', datum[${lit(campoValor)}])) * k)`;
  const spec = {
    $schema: SCHEMA_VEGA,
    autosize: { type: 'fit', contains: 'padding' },
    padding: { top: 20, left: 12, right: 12, bottom: 24 },
    signals: movimento('barras', campoCat),
    data: [{ name: 'dataset' }, dadosValidos(campoCat, [campoValor])],
    scales: [
      { name: 'x', type: 'band', domain: { data: 'dados', field: campoCat, sort: { field: campoOrdem, op: 'min' } }, range: 'width', padding: 0.28, paddingOuter: 0.06 },
      { name: 'y', type: 'linear', domain: { data: 'dados', field: campoValor }, range: [{ signal: 'height' }, 24], zero: true, nice: true },
    ],
    axes: [{ orient: 'bottom', scale: 'x', domain: false, ticks: false, labelPadding: 8, labelFontSize: TAM_EIXO, labelColor: COR.suave, labelFont: 'Segoe UI', labelAngle: 0 }],
    marks: [
      {
        name: 'barras',
        type: 'rect',
        from: { data: 'dados' },
        encode: {
          update: {
            x: sinal(x),
            width: sinal("bandwidth('x')"),
            y: sinal(topoBarra),
            y2: sinal(yZero),
            fill: { value: cor },
            opacity: sinal(`isValid(datum[${lit(campoValor)}]) ? ${esmaece(campoCat)} : 0`),
            cornerRadiusTopLeft: { value: 3 },
            cornerRadiusTopRight: { value: 3 },
            tooltip: sinal(dica(explicacao ? [explicacao] : [], [[campoCat, `datum[${lit(campoCat)}]`], [tituloValor, formatoRotulo]])),
          },
        },
      },
      {
        name: 'rotulos',
        type: 'text',
        from: { data: 'dados' },
        interactive: false,
        encode: {
          update: {
            x: sinal(`${x} + bandwidth('x') / 2`),
            y: sinal(`${topoBarra} - 6`),
            text: sinal(`isValid(datum[${lit(campoValor)}]) ? ${formatoRotulo} : ''`),
            align: { value: 'center' },
            baseline: { value: 'bottom' },
            fontSize: { value: TAM_VALOR },
            fontWeight: { value: 'bold' },
            fontFamily: { value: 'Segoe UI' },
            fill: { value: COR.texto },
            opacity: sinal(`isValid(datum[${lit(campoValor)}]) ? (k * ${esmaece(campoCat)}) : 0`),
          },
        },
      },
    ],
    config: { font: 'Segoe UI', view: { stroke: null } },
  };
  return aplicarSelecaoVega(spec, [campoCat]);
}
