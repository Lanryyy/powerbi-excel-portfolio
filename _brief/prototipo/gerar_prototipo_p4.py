"""Gera o protótipo FigCraft do Projeto 4 (People Analytics & DP — Horizonte Facilities, tema claro violeta).

Cinco telas 1920x1080:
1. Visão de pessoas - Aberto
2. Visão de pessoas - Recolhido (mesmos nomes de camadas para Smart Animate)
3. Jornada, ausências e conformidade - Aberto
4. Solicitações e SLA - Aberto
5. Estados de hover e clique

Valores ILUSTRATIVOS e coerentes com as 6 histórias de negócio; os valores finais vêm do gerador de dados.
Uso: python -I -B gerar_prototipo_p4.py <saida.figcraft>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "componentes"))
import gerar_prototipos as g  # noqa: E402
from figkit import Doc, NUM, br  # noqa: E402

BRANCO = "#FFFFFF"
MESES = g.MESES

g.TEMAS["p4"] = dict(
    canvas="#F6F5FA", panel="#FFFFFF", border="#E5E2EF", ink="#111A2E", ink2="#4B5A72", ink3="#8A97AB",
    a1="#6B4FC8", a2="#C3B6EE", neg="#C8455A", warn="#B87A14", good="#1E9468", side="#18213A",
    sidefill=BRANCO, input="#FFFFFF", inputink="#111A2E", zebra="#F8F7FC", chipa=0.10, escuro=False,
)


def barra_p4(c, F):
    """Barra lateral para 3 páginas e 5 filtros sem colisão vertical."""
    d, t, aberto = c.d, c.t, c.aberto
    w = 272 if aberto else 64
    vis = 1 if aberto else 0
    b = d.frame(F, "Barra lateral", 0, 0, w, 1080, fill=t["side"], clip=True)
    g.icone_painel(c, b, 224 if aberto else 16, 18, aberto)

    d.text(b, "Seção páginas", 24, 90, "PÁGINAS", 11, 200, BRANCO, style="Semibold", opacity=0.7 * vis, spacing=8)
    for k, nome in enumerate(c.paginas):
        y = 114 + k * 46
        ativo = k == c.ativa
        it = d.frame(b, f"Página {k + 1}", 16 if aberto else 8, y, 240 if aberto else 48, 40, radius=8)
        d.nodes[it]["fills"] = [{"type": "solid", "color": {"r": 1, "g": 1, "b": 1, "a": 1},
                                 "opacity": 0.16 if ativo else 0, "visible": True, "blend": "normal"}]
        if k == 0:
            for i in range(2):
                for j in range(2):
                    d.rect(it, f"grade {i}{j}", 16 + i * 9, 12 + j * 9, 7, 7, BRANCO, radius=1.5)
        else:
            for kk, ww in enumerate((18, 18, 12)):
                d.rect(it, f"linha {kk}", 16, 13 + kk * 6, ww, 2.5, BRANCO, radius=1)
        d.text(it, "rótulo", 48, 10, nome, 13, 192, BRANCO, style="Semibold" if ativo else "Regular", opacity=vis)

    y_fil_lbl = 270
    d.text(b, "Seção filtros", 24, y_fil_lbl, "FILTROS", 11, 200, BRANCO, style="Semibold", opacity=0.7 * vis, spacing=8)
    tr = d.frame(b, "Ícone filtros", 8, 266, 48, 40, radius=8)
    d.opacidade(tr, 0 if aberto else 1)
    for k, ww in enumerate((16, 11, 6)):
        d.rect(tr, f"filtro traço {k}", 16 + (16 - ww) / 2, 13 + k * 5, ww, 2, BRANCO, radius=1)
    bd = d.frame(tr, "contador", 28, 4, 16, 16, fill=t["a1"], radius=8)
    d.text(bd, "valor", 0, 1, "1", 10, 16, BRANCO, style="Bold", align="center")

    for k, (lab, val) in enumerate(c.filtros):
        y = 296 + k * 70
        fg = d.frame(b, f"Filtro {lab}", 24 if aberto else 8, y, 224 if aberto else 48, 62, clip=True)
        d.opacidade(fg, vis)
        d.text(fg, "rótulo", 0, 0, lab, 11, 224, BRANCO, style="Semibold", opacity=0.75, spacing=6)
        box = d.frame(fg, "caixa", 0, 20, 224, 38, fill=t["input"], radius=6)
        d.text(box, "valor", 12, 9, val, 13, 174, t["inputink"])
        d.text(box, "seta", 192, 8, "▾", 14, 20, t["ink2"], align="center")

    ly = 296 + len(c.filtros) * 70 + 10
    lim = d.frame(b, "Limpar filtros", 24 if aberto else 8, ly if aberto else 318, 224 if aberto else 48, 40, radius=8)
    d.nodes[lim]["fills"] = [{"type": "solid", "color": {"r": 1, "g": 1, "b": 1, "a": 1}, "opacity": 0.14,
                              "visible": True, "blend": "normal"}]
    d.text(lim, "ícone", 12 if aberto else 13, 8, "⟲", 17, 22, BRANCO, align="center")
    d.text(lim, "rótulo", 40, 10, "Limpar filtros", 14, 160, BRANCO, opacity=vis)

    d.text(b, "Atualização", 24, 966, "Competência até 12/2025", 12, 224, BRANCO, opacity=0.85 * vis)
    d.text(b, "Fontes", 24, 988, "Empresa fictícia · dados sintéticos\n" + g.ASSINATURA, 11, 224, BRANCO, opacity=0.7 * vis)


def p4_visao(c, F):
    d, t = c.d, c.t
    x0, W, top = c.x0, c.W, c.top
    gap = 16
    cw = (W - 4 * gap) / 5
    cards = [
        (1, "QUADRO ATIVO", "Quadro", t["a1"], "1.204", "▲ +3,2%", t["good"], "vs dez/2024", "36 centros · 6 filiais",
         "■ 2 empresas (Serviços e Manut.)", t["ink2"], [1165, 1170, 1176, 1180, 1185, 1190, 1192, 1194, 1198, 1200, 1202, 1204]),
        (2, "TURNOVER MENSAL", "Movim.", t["a2"], "2,4%", "▼ −0,7 p.p.", t["good"], "vs 2024", "acumulado 12M: 28,8%",
         "! Campinas caiu de 5,0% → 2,1%", t["good"], [3.1, 3.0, 2.8, 2.7, 2.6, 2.5, 2.5, 2.4, 2.4, 2.3, 2.4, 2.4]),
        (3, "ABSENTEÍSMO", "Ponto", t["a1"], "3,6%", "▲ +0,3 p.p.", t["warn"], "vs meta 3,3%", "8.140 h ausentes / mês",
         "! pico jun–ago no Sul (4,9%)", t["warn"], [3.1, 3.0, 3.2, 3.3, 3.5, 4.7, 4.9, 4.6, 3.4, 3.2, 3.1, 3.6]),
        (4, "CUSTO DE HE / HE %", "Folha", t["neg"], "R$ 342 mil", "4,8% h", t["neg"], "s/ trabalhadas", "média mensal R$ 265 mil",
         "! dez/25 em Recife: 2,1× a média", t["neg"], [240, 235, 250, 245, 255, 260, 265, 258, 260, 270, 285, 342]),
        (5, "CUSTO DE FOLHA", "Folha", t["a1"], "R$ 4,82 mi", "▲ +4,5%", t["ink2"], "vs dez/2024", "custo/colaborador R$ 4.003",
         "■ encargos + provisões inclusos", t["ink2"], [4.55, 4.58, 4.62, 4.64, 4.66, 4.68, 4.70, 4.72, 4.74, 4.76, 4.79, 4.82]),
    ]
    for i, cd in enumerate(cards):
        g.card(c, F, *cd, x0 + i * (cw + gap), top, cw)

    y1 = top + g.CARD_H + gap
    h1 = 370
    wl = (W - gap) * 0.54
    p = g.painel(c, F, "Painel Quadro x Turnover", x0, y1, wl, h1, "Quadro ativo e turnover mensal (2025)",
                 "colaboradores ativos no fim do mês · linha = turnover mensal %")
    to = [2.8, 2.7, 2.6, 2.5, 2.4, 2.4, 2.3, 2.4, 2.3, 2.2, 2.4, 2.4]
    qd = [1168, 1171, 1175, 1180, 1184, 1188, 1191, 1193, 1197, 1200, 1202, 1204]
    g.colunas(c, p, 20, 76, wl - 40, h1 - 96, qd, MESES, t["a2"], lambda v: str(v), vmax=1450, nome="qd",
              refs=[v * 420 for v in to], cor_ref=t["a1"])

    wr = W - wl - gap
    p = g.painel(c, F, "Painel Admissões x Desligamentos", x0 + wl + gap, y1, wr, h1, "Admissões × desligamentos por mês",
                 "vínculos em 2025 · roxo = admissões · coral = desligamentos", regua=t["a2"])
    adm = [38, 32, 86, 29, 31, 28, 30, 32, 29, 34, 33, 30]
    des = [34, 29, 31, 24, 27, 24, 27, 30, 25, 31, 31, 28]
    ax, ay, aw, ah = 20, 76, wr - 40, h1 - 76 - 56
    slot = aw / 12
    bw = slot * 0.34
    for i in range(12):
        ha, hd = ah * adm[i] / 95, ah * des[i] / 95
        d.rect(p, f"adm {MESES[i]}", ax + i * slot + slot / 2 - bw - 1, ay + ah - ha, bw, ha, t["a1"], radius=[2, 2, 0, 0])
        d.rect(p, f"des {MESES[i]}", ax + i * slot + slot / 2 + 1, ay + ah - hd, bw, hd, t["neg"], radius=[2, 2, 0, 0])
        if adm[i] >= 40 or i in (0, 6, 11):
            d.text(p, f"adm val {MESES[i]}", ax + i * slot - 4, ay + ah - ha - 18, str(adm[i]), 11, slot + 8, t["ink"],
                   style="Semibold", align="center")
        d.text(p, f"eixo {MESES[i]}", ax + i * slot, ay + ah + 6, MESES[i], 12, slot, t["ink2"], align="center")
    d.line(p, "base", ax, ay + ah, aw, t["border"])

    y2 = y1 + h1 + gap
    h2 = c.base - y2
    w1 = (W - 2 * gap) * 0.34
    w2 = (W - 2 * gap) * 0.34
    w3 = W - w1 - w2 - 2 * gap

    p = g.painel(c, F, "Painel Motivos", x0, y2, w1, h2, "Desligamentos por motivo", "acumulado 2025 · voluntário × involuntário")
    g.hbarras(c, p, 20, 76, w1 - 40, h2 - 96,
              [("Pedido de demissão", 138), ("Sem justa causa", 112), ("Término de contrato", 54),
               ("Acordo / outros", 26), ("Justa causa", 11)],
              t["a1"], lambda v: str(v), rotulo_w=155, nome="mot",
              cores=[t["warn"], t["a1"], t["a2"], t["ink3"], t["neg"]])

    p = g.painel(c, F, "Painel Filiais", x0 + w1 + gap, y2, w2, h2, "Quadro ativo por filial",
                 "dez/2025 · 1.204 colaboradores", regua=t["a2"])
    g.hbarras(c, p, 20, 76, w2 - 40, h2 - 96,
              [("São Paulo", 390), ("Campinas", 215), ("Curitiba", 188), ("Belo Horizonte", 156),
               ("Recife", 145), ("Porto Alegre", 110)],
              t["a1"], lambda v: str(v), rotulo_w=120, nome="fil")

    p = g.painel(c, F, "Painel Pirâmide", x0 + w1 + w2 + 2 * gap, y2, w3, h2, "Pirâmide de perfil (faixa etária × sexo)",
                 "dez/2025 · % sobre quadro ativo · Feminino 54% · Masculino 46%")
    faixas = ["50+ anos", "40–49", "30–39", "25–29", "18–24"]
    fem = [10, 14, 16, 9, 5]
    mas = [8, 11, 14, 8, 5]
    cx_mid = w3 / 2
    row = (h2 - 104) / len(faixas)
    for i, f_lbl in enumerate(faixas):
        yy = 82 + i * row
        d.text(p, f"fx {i}", cx_mid - 42, yy + row / 2 - 9, f_lbl, 11, 84, t["ink2"], style="Semibold", align="center")
        wf = (w3 / 2 - 70) * fem[i] / 18
        wm = (w3 / 2 - 70) * mas[i] / 18
        d.rect(p, f"fem {i}", cx_mid - 46 - wf, yy + row * 0.2, wf, row * 0.56, t["a1"], radius=[3, 0, 0, 3])
        d.rect(p, f"mas {i}", cx_mid + 46, yy + row * 0.2, wm, row * 0.56, t["a2"], radius=[0, 3, 3, 0])
        d.text(p, f"fem v {i}", cx_mid - 46 - wf - 36, yy + row / 2 - 8, f"{fem[i]}%", 11, 32, t["ink"], align="right")
        d.text(p, f"mas v {i}", cx_mid + 46 + wm + 5, yy + row / 2 - 8, f"{mas[i]}%", 11, 32, t["ink"])


def p4_jornada(c, F):
    d, t = c.d, c.t
    x0, W, top = c.x0, c.W, c.top
    gap = 16
    cw = (W - 3 * gap) / 4
    cards = [
        (1, "HORAS EXTRAS %", "Ponto", t["a1"], "4,8%", "▲ +0,9 p.p.", t["neg"], "vs meta 3,9%", "11.420 h extras no ano em Recife",
         "! pico dez/25: custo HE 2,1× média", t["neg"], [3.8, 3.7, 3.9, 4.0, 4.1, 4.2, 4.3, 4.1, 4.2, 4.4, 4.5, 5.9]),
        (2, "ABSENTEÍSMO", "Ponto", t["a2"], "3,6%", "▲ +0,3 p.p.", t["warn"], "vs meta 3,3%", "atestados = 68% das ausências",
         "! Sul atingiu 4,9% em jun–ago", t["warn"], [3.1, 3.0, 3.2, 3.3, 3.5, 4.7, 4.9, 4.6, 3.4, 3.2, 3.1, 3.6]),
        (3, "FÉRIAS VENCIDAS", "DP", t["neg"], "46", "3,8%", t["neg"], "do quadro ativo", "84 a vencer nos próximos 60 dias",
         "! 68% em Manutenção Industrial", t["neg"], [28, 30, 31, 34, 36, 38, 40, 41, 43, 44, 45, 46]),
        (4, "EXAMES OCUPACIONAIS", "SESMT", t["warn"], "31", "vencidos", t["warn"], "+142 a vencer", "bloco crítico em mar/2026 (96)",
         "! reflexo de admissões mar/2025", t["warn"], [18, 19, 20, 21, 22, 24, 25, 26, 28, 29, 30, 31]),
    ]
    for i, cd in enumerate(cards):
        g.card(c, F, *cd, x0 + i * (cw + gap), top, cw)

    y1 = top + g.CARD_H + gap
    h1 = 370
    wl = (W - gap) * 0.50
    p = g.painel(c, F, "Painel HE Centro Custo", x0, y1, wl, h1, "Custo de horas extras por mês (R$ mil)",
                 "2025 · coral = dezembro com pico em Recife (~2× média mensal)")
    he_vals = [240, 235, 250, 245, 255, 260, 265, 258, 260, 270, 285, 342]
    ax, ay, aw, ah = 20, 76, wl - 40, h1 - 76 - 52
    slot = aw / 12
    bw = slot * 0.58
    for i, v in enumerate(he_vals):
        bh = ah * v / 380
        cor = t["neg"] if i == 11 else t["a1"]
        d.rect(p, f"he {MESES[i]}", ax + i * slot + (slot - bw) / 2, ay + ah - bh, bw, bh, cor, radius=[3, 3, 0, 0])
        d.text(p, f"he v {MESES[i]}", ax + i * slot, ay + ah - bh - 18, str(v), 11, slot, t["ink"], style="Semibold", align="center")
        d.text(p, f"he x {MESES[i]}", ax + i * slot, ay + ah + 6, MESES[i], 12, slot, t["ink2"], align="center")
    d.line(p, "base", ax, ay + ah, aw, t["border"])

    p = g.painel(c, F, "Painel Absenteísmo", x0 + wl + gap, y1, wl, h1, "Absenteísmo % por mês e efeito inverno no Sul",
                 "2025 · atestados médicos × faltas injustificadas × licenças", regua=t["a2"])
    abs_vals = [3.1, 3.0, 3.2, 3.3, 3.5, 4.7, 4.9, 4.6, 3.4, 3.2, 3.1, 3.6]
    for i, v in enumerate(abs_vals):
        bh = ah * v / 5.6
        cor = t["warn"] if i in (5, 6, 7) else t["a1"]
        d.rect(p, f"abs {MESES[i]}", ax + i * slot + (slot - bw) / 2, ay + ah - bh, bw, bh, cor, radius=[3, 3, 0, 0])
        d.text(p, f"abs v {MESES[i]}", ax + i * slot, ay + ah - bh - 18, br(v), 11, slot, t["ink"], style="Semibold", align="center")
        d.text(p, f"abs x {MESES[i]}", ax + i * slot, ay + ah + 6, MESES[i], 12, slot, t["ink2"], align="center")
    d.line(p, "base", ax, ay + ah, aw, t["border"])

    y2 = y1 + h1 + gap
    h2 = c.base - y2
    w1 = (W - gap) * 0.40
    p = g.painel(c, F, "Painel Conformidade", x0, y2, w1, h2, "Férias e exames por situação",
                 "posição em 31/12/2025 · colaboradores ativos")
    g.hbarras(c, p, 20, 76, w1 - 40, h2 - 96,
              [("Férias em dia", 1074), ("Férias a vencer 60d", 84), ("Férias vencidas", 46),
               ("Exames em dia", 1031), ("Exames a vencer 90d", 142), ("Exames vencidos", 31)],
              t["a1"], lambda v: str(v), rotulo_w=160, nome="conf",
              cores=[t["good"], t["warn"], t["neg"], t["good"], t["warn"], t["neg"]])

    p = g.painel(c, F, "Painel Pendências", x0 + w1 + gap, y2, W - w1 - gap, h2, "Pendências críticas por colaborador",
                 "nomes e matrículas sintéticos · prioridade imediata de DP e SESMT", regua=t["neg"])
    pw = W - w1 - gap - 40
    cols = [("Matrícula", pw * .13, "left"), ("Colaborador", pw * .28, "left"), ("Centro de custo", pw * .27, "left"),
            ("Pendência", pw * .16, "left"), ("Prazo / Limite", pw * .16, "right")]
    neg, warn = t["neg"], t["warn"]
    g.tabela(c, p, 20, 76, pw, cols,
             [["H000142", "Carlos Eduardo Lima", "Manutenção Industrial", ("Férias vencidas", neg), ("14/11/2025", neg)],
              ["H000318", "Fernanda Souza Rocha", "Manutenção Industrial", ("Férias vencidas", neg), ("02/12/2025", neg)],
              ["H000509", "Marcos Vinícius Dias", "Shopping Leste", ("Exame vencido", neg), ("19/12/2025", neg)],
              ["H000784", "Juliana Alves Costa", "Hospital Central", ("Exame mar/2026", warn), ("15/03/2026", warn)],
              ["H000912", "Rafael Santos Pereira", "Limpeza Campinas", ("Férias 60d", warn), ("28/01/2026", warn)]],
             row=max(28, int((h2 - 110) / 5)))


def p4_solicitacoes(c, F):
    d, t = c.d, c.t
    x0, W, top = c.x0, c.W, c.top
    gap = 16
    cw = (W - 4 * gap) / 5
    cards = [
        (1, "SOLICITAÇÕES", "Ponto", t["a1"], "6.120", "2024–2025", t["ink2"], "3.240 em 2025", "marcações 58% · abonos 42%",
         "■ 92% concluídas no ciclo", t["ink2"], [240, 250, 255, 260, 270, 280, 275, 290, 285, 295, 300, 310]),
        (2, "PENDENTE GESTOR", "Fila", t["neg"], "184", "67%", t["neg"], "da fila aberta", "SLA limite: 2 dias úteis",
         "! 71% dos atrasos nesta etapa", t["neg"], [140, 145, 150, 155, 160, 165, 170, 172, 175, 178, 180, 184]),
        (3, "PENDENTE RH", "Fila", t["a2"], "91", "33%", t["ink2"], "da fila aberta", "tempo médio RH: 1,4 d útil",
         "■ dentro do SLA na maioria", t["good"], [80, 82, 85, 84, 86, 88, 89, 88, 90, 90, 91, 91]),
        (4, "% NO PRAZO (SLA)", "SLA", t["warn"], "74,2%", "▼ −3,1 p.p.", t["warn"], "meta 85,0%", "marcações 83% · abonos 62%",
         "! abonos atrasam 2× mais", t["warn"], [78, 77, 77, 76, 76, 75, 75, 74, 74, 74, 74, 74]),
        (5, "APROVADAS / REPROV.", "SLA", t["good"], "88,4%", "5.167 ok", t["good"], "678 reprovadas", "motivo líder: sem comprovante",
         "■ 275 em aberto agora", t["ink2"], [86, 87, 87, 88, 88, 88, 88, 89, 88, 88, 89, 88]),
    ]
    for i, cd in enumerate(cards):
        g.card(c, F, *cd, x0 + i * (cw + gap), top, cw)

    y1 = top + g.CARD_H + gap
    h1 = 350
    wl = (W - gap) * 0.46
    p = g.painel(c, F, "Painel Tempo Etapa", x0, y1, wl, h1, "Tempo médio por etapa e tipo (dias úteis)",
                 "SLA limite = 2,0 dias úteis por etapa · coral = acima do SLA")
    g.hbarras(c, p, 20, 76, wl - 40, h1 - 96,
              [("Gestor — Abono", 3.4), ("Gestor — Marcação", 2.3), ("RH — Abono", 1.6), ("RH — Marcação", 1.2)],
              t["a1"], lambda v: br(v) + " d", rotulo_w=160, nome="etp",
              cores=[t["neg"], t["warn"], t["a1"], t["good"]])

    p = g.painel(c, F, "Painel Atrasos CC", x0 + wl + gap, y1, W - wl - gap, h1, "Atrasos por centro de custo e etapa",
                 "quantidade fora do SLA · ~70% concentrados na aprovação do gestor", regua=t["neg"])
    g.hbarras(c, p, 20, 76, W - wl - gap - 40, h1 - 96,
              [("Manutenção Industrial", 214), ("Shopping Leste", 186), ("Hospital Central", 162),
               ("Limpeza Campinas", 148), ("Logística Recife", 131), ("Atacado Curitiba", 112)],
              t["neg"], lambda v: f"{v} fora SLA", rotulo_w=175, nome="atr")

    y2 = y1 + h1 + gap
    h2 = c.base - y2
    w1 = (W - gap) * 0.36
    p = g.painel(c, F, "Painel Abonos x Marcações", x0, y2, w1, h2, "Abonos × inclusões de marcação",
                 "% no prazo e participação por tipo")
    g.colunas(c, p, 20, 76, w1 - 40, h2 - 96, [83.4, 61.6], ["Marcação (58%)", "Abono (42%)"],
              t["a1"], lambda v: br(v) + "%", vmax=100, nome="tipo")

    p = g.painel(c, F, "Painel Fila Atual", x0 + w1 + gap, y2, W - w1 - gap, h2, "Fila atual em aberto (top pendências)",
                 "solicitações aguardando aprovação em 31/12/2025", regua=t["a2"])
    pw = W - w1 - gap - 40
    cols = [("ID", pw * .12, "left"), ("Colaborador", pw * .26, "left"), ("Tipo", pw * .18, "left"),
            ("Etapa atual", pw * .22, "left"), ("Dias úteis", pw * .22, "right")]
    neg, warn = t["neg"], t["warn"]
    g.tabela(c, p, 20, 76, pw, cols,
             [["SOL-5981", "Patrícia Gomes Silva", "Abono", ("Pendente gestor", neg), ("5 d (atraso)", neg)],
              ["SOL-5994", "Bruno Henrique Costa", "Abono", ("Pendente gestor", neg), ("4 d (atraso)", neg)],
              ["SOL-6012", "Aline Ferreira Dias", "Marcação", ("Pendente gestor", warn), ("3 d (atraso)", warn)],
              ["SOL-6045", "Lucas Martins Souza", "Abono", ("Pendente RH", t["a1"]), ("2 d (no prazo)", t["good"])],
              ["SOL-6088", "Mariana Oliveira", "Marcação", ("Pendente RH", t["a1"]), ("1 d (no prazo)", t["good"])]],
             row=max(28, int((h2 - 110) / 5)))


def main(pasta):
    os.makedirs(pasta, exist_ok=True)
    saida = os.path.join(pasta, "people-analytics-prototipo.figcraft")
    d = Doc("People Analytics - protótipo")
    marca = ("H", "Horizonte", "Facilities · fictícia")
    paginas = ["Visão de pessoas", "Jornada e conformidade", "Solicitações e SLA"]
    filtros = [("ANO", "2025"), ("COMPETÊNCIA", "12/2025"), ("EMPRESA", "Todas"), ("FILIAL", "Todas"), ("CENTRO DE CUSTO", "Todos")]
    chips = ["Ano: 2025", "Comp.: 12/2025", "Empresa: todas", "Filial: todas"]
    titulos = [
        "2025 — 1.204 colaboradores ativos, turnover 2,4%/mês e folha de R$ 4,82 mi",
        "Jornada e conformidade — HE 4,8% (pico Recife), 46 férias e 31 exames vencidos",
        "Solicitações e SLA — 74,2% no prazo · 71% dos atrasos concentrados no gestor",
    ]
    subs = [
        "Dados até 31/12/2025 · Empresa fictícia, dados sintéticos · valores ilustrativos do protótipo",
        "Posição de ponto, férias e saúde ocupacional em 31/12/2025",
        "SLA: 2 dias úteis gestor + 2 dias úteis RH · fila em aberto em 31/12/2025",
    ]
    conteudos = [p4_visao, p4_jornada, p4_solicitacoes]
    ordem = [(0, True), (0, False), (1, True), (2, True)]
    for k, aberto in ordem:
        F = d.tela(f"{paginas[k]} - {'Aberto' if aberto else 'Recolhido'}", fill=g.TEMAS["p4"]["canvas"])
        c = g.Ctx(d, "p4", aberto, marca, paginas, k, filtros, titulos[k], subs[k], chips)
        barra_p4(c, F)
        g.topo(c, F)
        conteudos[k](c, F)
    F = d.tela("Estados de hover e clique", fill=g.TEMAS["p4"]["canvas"])
    g.estados(g.Ctx(d, "p4", True, marca, paginas, 0, filtros, "", "", chips), F)
    d.salvar(saida)
    print("p4 prototipo:", saida, "camadas:", len(d.nodes))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)))
