/**
 * Kit de estilos CSS para os visuais HTML Content do Projeto 2 (Comercial, CRM e Estoque).
 * Paleta clara: fundo #FFFFFF, borda #E2E7EF, texto #111A2E, secundário #4B5A72, terciário #8A97AB,
 * marca #4453D3, secundário da marca #A8B1F0, bom #1E9468, ruim #C8455A, atenção #B87A14;
 * barra lateral e trilho escuros #18213A; cabeçalho no estado recolhido branco com borda #E2E7EF.
 *
 * Exporta cssHtml(medida, { estado, indice }) injetado na propriedade stylesheet
 * de cada visual HTML Content.
 */

export const PALETA = {
  fundo: '#FFFFFF',
  painel: '#FFFFFF',
  borda: '#E2E7EF',
  bordaHover: '#CBD5E1',
  texto: '#111A2E',
  secundario: '#4B5A72',
  terciario: '#8A97AB',
  marca: '#4453D3',
  marcaSecundaria: '#A8B1F0',
  marcaTrans: 'rgba(68, 83, 211, 0.12)',
  bom: '#1E9468',
  bomTrans: 'rgba(30, 148, 104, 0.12)',
  ruim: '#C8455A',
  ruimTrans: 'rgba(200, 69, 90, 0.12)',
  atencao: '#B87A14',
  atencaoTrans: 'rgba(184, 122, 20, 0.12)',
  barraFundo: '#18213A',
  branco14: 'rgba(255, 255, 255, 0.14)',
  branco16: 'rgba(255, 255, 255, 0.16)',
  branco70: 'rgba(255, 255, 255, 0.70)',
  branco75: 'rgba(255, 255, 255, 0.75)',
  branco85: 'rgba(255, 255, 255, 0.85)',
};

export const FONTES = {
  ui: "'Segoe UI', wf_segoe-ui_normal, helvetica, arial, sans-serif",
  num: "'Bahnschrift', 'Segoe UI', sans-serif",
};

/**
 * Retorna a folha de estilos CSS completa para a medida solicitada.
 * @param {string} medida - Nome ou identificador da medida (ex.: 'Card Faturamento', 'Barra Lateral HTML', etc.)
 * @param {Object} [opcoes] - Opções de estado e índice
 * @param {'aberto'|'recolhido'} [opcoes.estado='aberto'] - Estado da barra lateral no relatório
 * @param {number} [opcoes.indice=0] - Índice do card (0 a 4) para cálculo do atraso de entrada
 * @returns {string} Folha de estilo CSS
 */
export function cssHtml(medida = '', { estado = 'aberto', indice = 0 } = {}) {
  const atraso = Math.min(320, Math.max(0, (indice || 0) * 80));

  return `
/* Reset e tipografia */
*, *::before, *::after {
  box-sizing: border-box;
}

html, body {
  margin: 0;
  padding: 0;
  width: 100%;
  height: 100%;
  background: transparent;
  overflow: hidden;
  font-family: ${FONTES.ui};
  color: ${PALETA.texto};
  -webkit-font-smoothing: antialiased;
}

/* Animações e kit de movimento */
@keyframes kpiEntrada {
  from {
    opacity: 0;
    transform: translateY(8px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes barraCrescer {
  from {
    transform: scaleY(0);
  }
  to {
    transform: scaleY(1);
  }
}

/* ==========================================================================
   CARDS DE KPI
   ========================================================================== */
.kpi {
  position: relative;
  width: 100%;
  height: 100%;
  background-color: ${PALETA.fundo};
  border: 1px solid ${PALETA.borda};
  border-radius: 8px;
  overflow: hidden;
  padding: 14px 16px 12px 16px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  box-sizing: border-box;
  animation: kpiEntrada 550ms cubic-bezier(.2,.7,.2,1) ${atraso}ms both;
  transition: box-shadow 220ms ease, border-color 220ms ease;
  user-select: none;
}

/* Hover suave sem mover o texto */
.kpi:hover {
  box-shadow: 0 8px 24px rgba(17, 26, 46, 0.08);
  border-color: ${PALETA.bordaHover};
}

/* Régua superior de destaque */
.kpi-regua {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background-color: ${PALETA.marca};
}

.kpi-alerta .kpi-regua {
  background-color: ${PALETA.ruim};
}

/* Cabeçalho do Card */
.kpi-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 24px;
  gap: 8px;
}

.kpi-header-left {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}

.kpi-bolinha {
  width: 24px;
  height: 24px;
  border-radius: 12px;
  background-color: ${PALETA.marca};
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.kpi-alerta .kpi-bolinha {
  background-color: ${PALETA.ruim};
}

.kpi-num {
  font-family: ${FONTES.ui};
  font-weight: 700;
  font-size: 12px;
  color: #FFFFFF;
  line-height: 1;
}

.kpi-titulo {
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.5px;
  color: ${PALETA.texto};
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.kpi-origem {
  font-size: 9px;
  font-weight: 500;
  color: ${PALETA.terciario};
  text-align: right;
  flex-shrink: 0;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

/* Corpo: Valor + Chip à esquerda e Minigráfico à direita */
.kpi-body {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  margin-top: 4px;
  gap: 12px;
}

.kpi-dados {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 0;
}

.kpi-valor {
  font-family: ${FONTES.num};
  font-size: 30px;
  font-weight: 600;
  line-height: 1.1;
  color: ${PALETA.texto};
  white-space: nowrap;
}

.kpi-alerta .kpi-valor {
  color: ${PALETA.ruim};
}

.kpi-linha-chip {
  display: flex;
  align-items: center;
  gap: 8px;
  white-space: nowrap;
}

.kpi-chip {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 2px 8px;
  height: 22px;
  border-radius: 11px;
  font-size: 12px;
  font-weight: 700;
  line-height: 1;
}

.kpi-bom {
  background-color: ${PALETA.bomTrans};
  color: ${PALETA.bom};
}

.kpi-ruim {
  background-color: ${PALETA.ruimTrans};
  color: ${PALETA.ruim};
}

.kpi-chip-lab {
  font-size: 12px;
  color: ${PALETA.secundario};
}

/* Minigráfico de 12 barras com escala e atraso escalonado */
.kpi-mini {
  display: flex;
  align-items: flex-end;
  gap: 2px;
  width: 56px;
  height: 28px;
  flex-shrink: 0;
  padding-bottom: 2px;
}

.kpi-bar {
  flex: 1;
  min-width: 2px;
  background-color: ${PALETA.marca};
  border-radius: 1px 1px 0 0;
  transform-origin: bottom;
  animation: barraCrescer 600ms cubic-bezier(.2,.7,.2,1) both;
}

.kpi-alerta .kpi-bar {
  background-color: ${PALETA.ruim};
}

.kpi-bar:nth-child(1)  { animation-delay: 0ms; }
.kpi-bar:nth-child(2)  { animation-delay: 45ms; }
.kpi-bar:nth-child(3)  { animation-delay: 90ms; }
.kpi-bar:nth-child(4)  { animation-delay: 135ms; }
.kpi-bar:nth-child(5)  { animation-delay: 180ms; }
.kpi-bar:nth-child(6)  { animation-delay: 225ms; }
.kpi-bar:nth-child(7)  { animation-delay: 270ms; }
.kpi-bar:nth-child(8)  { animation-delay: 315ms; }
.kpi-bar:nth-child(9)  { animation-delay: 360ms; }
.kpi-bar:nth-child(10) { animation-delay: 405ms; }
.kpi-bar:nth-child(11) { animation-delay: 450ms; }
.kpi-bar:nth-child(12) { animation-delay: 495ms; }

/* Linhas inferiores */
.kpi-divisor {
  height: 1px;
  background-color: ${PALETA.borda};
  margin: 6px 0 4px 0;
}

.kpi-contexto {
  font-size: 12px;
  color: ${PALETA.secundario};
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  line-height: 1.2;
}

.kpi-alerta-texto {
  font-size: 11px;
  font-weight: 600;
  line-height: 1.2;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.kpi-aviso-warn {
  color: ${PALETA.atencao};
}

.kpi-aviso-neg {
  color: ${PALETA.ruim};
}

.kpi-aviso-good {
  color: ${PALETA.bom};
}

.kpi-aviso-neutro {
  color: ${PALETA.secundario};
}

/* Estado vazio */
.kpi-vazio {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 90px;
  font-size: 13px;
  color: ${PALETA.terciario};
  font-style: italic;
}

/* ==========================================================================
   BARRA LATERAL HTML (272x1080 px)
   ========================================================================== */
.sidebar-container {
  position: relative;
  width: 272px;
  height: 1080px;
  background-color: ${PALETA.barraFundo};
  border-right: 1px solid ${PALETA.borda};
  overflow: hidden;
  user-select: none;
}

.side-logo {
  position: absolute;
  left: 24px;
  top: 18px;
  display: flex;
  align-items: center;
  gap: 10px;
}

.side-logo-icon {
  width: 36px;
  height: 36px;
  border-radius: 9px;
  background-color: ${PALETA.marca};
  color: #FFFFFF;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: ${FONTES.num};
  font-size: 17px;
  font-weight: 700;
  line-height: 1;
}

.side-logo-text {
  display: flex;
  flex-direction: column;
}

.side-logo-nome {
  font-size: 16px;
  font-weight: 700;
  color: #FFFFFF;
  line-height: 1.2;
}

.side-logo-sub {
  font-size: 10px;
  color: rgba(255, 255, 255, 0.8);
  line-height: 1.2;
}

.side-btn-recolher {
  position: absolute;
  left: 224px;
  top: 18px;
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background-color: ${PALETA.branco14};
  display: flex;
  align-items: center;
  justify-content: center;
}

.side-btn-icon {
  position: relative;
  width: 18px;
  height: 14px;
  border: 1.5px solid #FFFFFF;
  border-radius: 3px;
}

.side-btn-div {
  position: absolute;
  left: 6px;
  top: 0;
  width: 1.5px;
  height: 100%;
  background-color: #FFFFFF;
}

.side-btn-arrow {
  position: absolute;
  left: 6px;
  top: -3px;
  font-size: 14px;
  font-weight: 600;
  color: #FFFFFF;
  line-height: 1;
}

.side-sec-paginas {
  position: absolute;
  left: 24px;
  top: 92px;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 2px;
  color: ${PALETA.branco70};
}

.side-item {
  position: absolute;
  left: 16px;
  width: 240px;
  height: 40px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0 16px;
  font-size: 14px;
  color: rgba(255, 255, 255, 0.8);
  background-color: transparent;
  transition: background-color 150ms ease;
}

.side-item-ativo {
  background-color: ${PALETA.branco16};
  color: #FFFFFF;
  font-weight: 600;
}

.side-icon-grade {
  display: grid;
  grid-template-columns: 7px 7px;
  gap: 2px;
  width: 16px;
  height: 16px;
  align-content: center;
}

.side-icon-grade span {
  width: 7px;
  height: 7px;
  background-color: #FFFFFF;
  border-radius: 1.5px;
}

.side-icon-linhas {
  display: flex;
  flex-direction: column;
  gap: 3.5px;
  width: 18px;
  justify-content: center;
}

.side-icon-linhas span:nth-child(1),
.side-icon-linhas span:nth-child(2) {
  width: 18px;
  height: 2.5px;
  background-color: #FFFFFF;
  border-radius: 1px;
}

.side-icon-linhas span:nth-child(3) {
  width: 12px;
  height: 2.5px;
  background-color: #FFFFFF;
  border-radius: 1px;
}

.side-item-label {
  white-space: nowrap;
}

.side-sec-filtros {
  position: absolute;
  left: 24px;
  top: 232px;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 2px;
  color: ${PALETA.branco70};
}

.side-label-filtro {
  position: absolute;
  left: 24px;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 1.5px;
  color: ${PALETA.branco75};
}

.side-btn-limpar {
  position: absolute;
  left: 24px;
  top: 562px;
  width: 224px;
  height: 40px;
  border-radius: 8px;
  background-color: ${PALETA.branco14};
  display: flex;
  align-items: center;
  padding-left: 14px;
  gap: 12px;
  font-size: 14px;
  color: #FFFFFF;
}

.side-icon-limpar {
  font-size: 17px;
  line-height: 1;
}

.side-rodape {
  position: absolute;
  left: 24px;
  top: 966px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.side-rodape-data {
  font-size: 12px;
  font-weight: 500;
  color: ${PALETA.branco85};
}

.side-rodape-sub {
  font-size: 11px;
  color: ${PALETA.branco70};
}

.side-rodape-assina {
  font-size: 11px;
  color: ${PALETA.branco70};
}

/* ==========================================================================
   TRILHO HTML (64x1080 px)
   ========================================================================== */
.trilho-container {
  position: relative;
  width: 64px;
  height: 1080px;
  background-color: ${PALETA.barraFundo};
  border-right: 1px solid ${PALETA.borda};
  overflow: hidden;
  user-select: none;
}

.trilho-btn-expandir {
  position: absolute;
  left: 16px;
  top: 18px;
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background-color: ${PALETA.branco14};
  display: flex;
  align-items: center;
  justify-content: center;
}

.side-btn-div-dir {
  position: absolute;
  left: 10px;
  top: 0;
  width: 1.5px;
  height: 100%;
  background-color: #FFFFFF;
}

.side-btn-arrow-dir {
  position: absolute;
  left: 2px;
  top: -3px;
  font-size: 14px;
  font-weight: 600;
  color: #FFFFFF;
  line-height: 1;
}

.trilho-item {
  position: absolute;
  left: 8px;
  width: 48px;
  height: 40px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: transparent;
}

.trilho-item-ativo {
  background-color: ${PALETA.branco16};
}

.trilho-btn-limpar {
  background-color: ${PALETA.branco14};
}

.trilho-icon-limpar {
  font-size: 17px;
  color: #FFFFFF;
  line-height: 1;
}

.trilho-icon-funil {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 3px;
  width: 16px;
}

.trilho-icon-funil .funil-l1 { width: 16px; height: 2px; background-color: #FFFFFF; border-radius: 1px; }
.trilho-icon-funil .funil-l2 { width: 11px; height: 2px; background-color: #FFFFFF; border-radius: 1px; }
.trilho-icon-funil .funil-l3 { width: 6px;  height: 2px; background-color: #FFFFFF; border-radius: 1px; }

.trilho-badge {
  position: absolute;
  right: 6px;
  top: 4px;
  width: 16px;
  height: 16px;
  border-radius: 8px;
  background-color: ${PALETA.marca};
  color: #FFFFFF;
  font-size: 10px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  line-height: 1;
}

/* ==========================================================================
   CABEÇALHO HTML (1856x60 px - tema claro recolhido)
   ========================================================================== */
.header-container {
  width: 100%;
  height: 60px;
  background-color: ${PALETA.painel};
  border-bottom: 1px solid ${PALETA.borda};
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  box-sizing: border-box;
  user-select: none;
}

.header-logo {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-shrink: 0;
}

.header-logo-icon {
  width: 36px;
  height: 36px;
  border-radius: 9px;
  background-color: ${PALETA.marca};
  color: #FFFFFF;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: ${FONTES.num};
  font-size: 17px;
  font-weight: 700;
  line-height: 1;
}

.header-logo-text {
  display: flex;
  flex-direction: column;
}

.header-logo-nome {
  font-size: 16px;
  font-weight: 700;
  color: ${PALETA.texto};
  line-height: 1.2;
}

.header-logo-sub {
  font-size: 10px;
  color: ${PALETA.secundario};
  line-height: 1.2;
}

.header-espaco-vazio {
  flex: 1;
  min-width: 200px;
}

.header-chips {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.header-chip {
  display: inline-flex;
  align-items: center;
  height: 28px;
  padding: 0 12px;
  border-radius: 14px;
  font-size: 12px;
  color: ${PALETA.secundario};
  background-color: #F4F6FA;
  white-space: nowrap;
}

.header-chip-ativo {
  background-color: ${PALETA.marcaTrans};
  color: ${PALETA.marca};
  font-weight: 600;
}

.header-data {
  font-size: 12px;
  color: ${PALETA.terciario};
  margin-left: 8px;
  white-space: nowrap;
}

/* ==========================================================================
   ACESSIBILIDADE: REDUCED MOTION
   ========================================================================== */
@media (prefers-reduced-motion: reduce) {
  * {
    animation: none !important;
    transition: none !important;
  }
}
`.trim();
}
