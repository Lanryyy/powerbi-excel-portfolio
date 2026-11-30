"""Gera os protótipos FigCraft dos projetos 1 (Financeiro/DRE, escuro) e 2 (Comercial/CRM, claro).

Cada arquivo tem telas 1920x1080 com barra lateral aberta e recolhida (mesmos nomes de camadas, para o
Smart Animate), uma segunda página do relatório e um quadro de estados de hover e clique.
Os valores são ILUSTRATIVOS (coerentes entre si, DRE e funil fecham); os reais vêm dos geradores de dados.

Uso: python -I -B gerar_prototipos.py <pasta_de_saida>
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared", "componentes"))
from figkit import Doc, NUM, UI, br  # noqa: E402

BRANCO = "#FFFFFF"
ASSINATURA = "Henry Santos | Power BI & Data Design"
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]

TEMAS = {
    # Escuro: ardósia azulada + um azul de marca; vermelho/verde/âmbar suaves só para bom/ruim/atenção.
    "fin": dict(canvas="#0D1524", panel="#162236", border="#26344D", ink="#E8EDF5", ink2="#9BA9BF", ink3="#66758E",
                a1="#5B9BEA", a2="#6F83A6", neg="#E5737A", warn="#DDA94E", good="#3DB48D", side="#0A111E",
                sidefill=BRANCO, input="#162236", inputink="#E8EDF5", zebra="#121C2E", chipa=0.16, escuro=True),
    # Claro: cinza-azulado frio + um índigo de marca; barra lateral em azul-ardósia neutro.
    "com": dict(canvas="#F4F6FA", panel="#FFFFFF", border="#E2E7EF", ink="#111A2E", ink2="#4B5A72", ink3="#8A97AB",
                a1="#4453D3", a2="#A8B1F0", neg="#C8455A", warn="#B87A14", good="#1E9468", side="#18213A",
                sidefill=BRANCO, input="#FFFFFF", inputink="#111A2E", zebra="#F7F9FC", chipa=0.10, escuro=False),
}


def tint(cor, a):
    return cor + "%02X" % int(a * 255)


class Ctx:
    def __init__(self, d, tema, aberto, marca, paginas, ativa, filtros, titulo, sub, chips):
        self.d, self.t, self.aberto = d, TEMAS[tema], aberto
        self.marca, self.paginas, self.ativa, self.filtros = marca, paginas, ativa, filtros
        self.titulo, self.sub, self.chips = titulo, sub, chips
        self.x0, self.W = (296, 1600) if aberto else (88, 1808)
        self.top = 96 if aberto else 76
        self.base = 1056


# ------------------------------------------------------------------ barra lateral, trilho, cabeçalho
def icone_painel(c, p, x, y, aberto):
    d = c.d
    f = d.frame(p, "Botão recolher", x, y, 32, 32, radius=8)
    d.nodes[f]["fills"] = [{"type": "solid", "color": {"r": 1, "g": 1, "b": 1, "a": 1}, "opacity": 0.14, "visible": True,
                            "blend": "normal"}]
    cx = d.rect(f, "caixa", 7, 9, 18, 14, None, radius=3)
    d.stroke(cx, BRANCO, 1.5)
    d.rect(f, "divisória", 13 if aberto else 19, 9, 1.5, 14, BRANCO)
    d.text(f, "seta", 13 if aberto else 5, 6, "‹" if aberto else "›", 14, 14, BRANCO, style="Semibold", align="center")
    return f


def barra(c, F):
    d, t, aberto = c.d, c.t, c.aberto
    w = 272 if aberto else 64
    vis = 1 if aberto else 0
    b = d.frame(F, "Barra lateral", 0, 0, w, 1080, fill=t["side"], clip=True)
    if t["escuro"]:
        d.line(b, "borda", w - 1, 0, 0.01, t["border"])
    icone_painel(c, b, 224 if aberto else 16, 18, aberto)

    d.text(b, "Seção páginas", 24, 92, "PÁGINAS", 11, 200, BRANCO, style="Semibold", opacity=0.7 * vis, spacing=8)
    for k, nome in enumerate(c.paginas):
        y = 116 + k * 48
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
        d.text(it, "rótulo", 48, 10, nome, 14, 190, BRANCO, style="Semibold" if ativo else "Regular", opacity=vis)

    d.text(b, "Seção filtros", 24, 232, "FILTROS", 11, 200, BRANCO, style="Semibold", opacity=0.7 * vis, spacing=8)
    tr = d.frame(b, "Ícone filtros", 8, 228, 48, 40, radius=8)
    d.opacidade(tr, 0 if aberto else 1)
    for k, ww in enumerate((16, 11, 6)):
        d.rect(tr, f"filtro traço {k}", 16 + (16 - ww) / 2, 13 + k * 5, ww, 2, BRANCO, radius=1)
    bd = d.frame(tr, "contador", 28, 4, 16, 16, fill=t["a1"], radius=8)
    d.text(bd, "valor", 0, 1, "1", 10, 16, "#0F172A", style="Bold", align="center")

    for k, (lab, val) in enumerate(c.filtros):
        y = 258 + k * 74
        g = d.frame(b, f"Filtro {lab}", 24 if aberto else 8, y, 224 if aberto else 48, 64, clip=True)
        d.opacidade(g, vis)
        d.text(g, "rótulo", 0, 0, lab, 11, 224, BRANCO, style="Semibold", opacity=0.75, spacing=6)
        box = d.frame(g, "caixa", 0, 20, 224, 40, fill=t["input"], radius=6, stroke=t["border"] if t["escuro"] else None)
        d.text(box, "valor", 12, 10, val, 14, 170, t["inputink"])
        d.text(box, "seta", 192, 9, "▾", 14, 20, t["ink2"], align="center")

    ly = 258 + len(c.filtros) * 74 + 8
    lim = d.frame(b, "Limpar filtros", 24 if aberto else 8, ly if aberto else 280, 224 if aberto else 48, 40, radius=8)
    d.nodes[lim]["fills"] = [{"type": "solid", "color": {"r": 1, "g": 1, "b": 1, "a": 1}, "opacity": 0.14,
                              "visible": True, "blend": "normal"}]
    d.text(lim, "ícone", 12 if aberto else 13, 8, "⟲", 17, 22, BRANCO, align="center")
    d.text(lim, "rótulo", 40, 10, "Limpar filtros", 14, 160, BRANCO, opacity=vis)

    d.text(b, "Atualização", 24, 966, "Dados até 31/12/2025", 12, 224, BRANCO, opacity=0.85 * vis)
    d.text(b, "Fontes", 24, 988, "Empresa fictícia · dados sintéticos\n" + ASSINATURA, 11, 224, BRANCO, opacity=0.7 * vis)


def topo(c, F):
    d, t, aberto = c.d, c.t, c.aberto
    cab = d.frame(F, "Cabeçalho", 64, 0, 1856, 60, fill=t["panel"])
    d.stroke(cab, t["border"])
    d.opacidade(cab, 0 if aberto else 1)
    if aberto:
        d.nodes[cab]["transform"] = [1, 0, 0, 1, 272, -60]

    logo = d.frame(F, "Logo", 24 if aberto else 84, 18 if aberto else 12, 200, 36)
    ic = d.frame(logo, "Logo ícone", 0, 0, 36, 36, fill=BRANCO if aberto else t["a1"], radius=9)
    d.text(ic, "Logo letras", 0, 8, c.marca[0], 15, 36, t["side"] if aberto else BRANCO, family=NUM, style="SemiBold",
           align="center")
    d.text(logo, "Logo nome", 46, 0, c.marca[1], 16, 150, BRANCO if aberto else t["ink"], style="Bold")
    d.text(logo, "Logo sub", 46, 20, c.marca[2], 10, 150, BRANCO if aberto else t["ink2"], opacity=0.8)

    if aberto:
        d.text(F, "Título", 296, 20, c.titulo, 24, 1300, t["ink"], style="Semibold")
        d.text(F, "Subtítulo", 296, 54, c.sub, 12, 1100, t["ink2"])
    else:
        d.text(F, "Título", 300, 17, c.titulo, 18, 900, t["ink"], style="Semibold")
        d.text(F, "Subtítulo", 300, 40, c.sub, 11, 900, t["ink2"], opacity=0)

    ch = d.frame(F, "Chips filtros", 1230 if not aberto else 1500, 14 if not aberto else -40, 666, 32)
    d.opacidade(ch, 0 if aberto else 1)
    cx = 0
    for lab in c.chips:
        cw = 16 + round(7.2 * len(lab))
        ativo = "2025" in lab
        chp = d.frame(ch, f"chip {lab}", cx, 2, cw, 28, fill=tint(t["a1"], t["chipa"]) if ativo else t["canvas"], radius=14)
        d.text(chp, "texto", 0, 6, lab, 12, cw, t["a1"] if ativo else t["ink2"], style="Semibold" if ativo else "Regular",
               align="center")
        cx += cw + 8


# ------------------------------------------------------------------ componentes
def painel(c, F, nome, x, y, w, h, titulo, sub, regua=None):
    d, t = c.d, c.t
    f = d.frame(F, nome, x, y, w, h, fill=t["panel"], clip=True, radius=8, stroke=t["border"], shadow=not t["escuro"])
    d.rect(f, "régua", 0, 0, w, 4, t["a1"])
    d.text(f, "título", 20, 16, titulo, 15, w - 40, t["ink"], style="Semibold")
    d.text(f, "subtítulo", 20, 38, sub, 12, w - 40, t["ink2"])
    return f


CARD_H = 164


def card(c, F, n, titulo, ref, cor, valor, chip, chip_cor, chip_lab, ctx, alerta, alerta_cor, serie, x, y, w, h=CARD_H):
    d, t = c.d, c.t
    f = d.frame(F, f"Card {n}", x, y, w, h, fill=t["panel"], clip=True, radius=8, stroke=t["border"], shadow=not t["escuro"])
    alerta_card = cor == t["neg"]
    valor_cor = cor if alerta_card else t["ink"]
    cor = cor if alerta_card else t["a1"]
    d.rect(f, "régua", 0, 0, w, 4, cor)
    bol = d.frame(f, "número", 14, 14, 24, 24, fill=cor, radius=12)
    d.text(bol, "n", 0, 4, str(n), 12, 24, "#0F172A" if t["escuro"] else BRANCO, style="Bold", align="center")
    d.text(f, "título", 46, 18, titulo, 12, w - 46 - 70, t["ink"], style="Semibold", spacing=2)
    d.text(f, "fonte", w - 76, 19, ref, 9, 62, t["ink3"], align="right")
    mx = max(serie) or 1
    sh, sw = 28, 56
    for i, v in enumerate(serie):
        bh = max(2, round(sh * v / mx))
        d.rect(f, f"mini {i}", w - 14 - sw + i * (sw / len(serie)) + 1, 48 + sh - bh, max(3, sw / len(serie) - 3), bh,
               cor, radius=1)
    d.text(f, "valor", 14, 44, valor, 30, w - 28 - 60, valor_cor, family=NUM, style="SemiBold")
    cw = 12 + round(7.4 * len(chip))
    ch = d.frame(f, "chip", 14, 88, cw, 22, fill=tint(chip_cor, t["chipa"]), radius=11)
    d.text(ch, "texto", 0, 3, chip, 12, cw, chip_cor, style="Bold", align="center")
    d.text(f, "chip rótulo", 14 + cw + 8, 91, chip_lab, 12, w - cw - 36, t["ink2"])
    d.line(f, "divisor", 14, 118, w - 28, t["border"])
    d.text(f, "contexto", 14, 124, ctx, 12, w - 28, t["ink2"])
    d.text(f, "alerta", 14, 143, alerta, 11, w - 28, alerta_cor, style="Semibold")
    return f


def colunas(c, P, x, y, w, h, vals, labs, cor, fmt, hi=None, sel=(), vmax=None, lab_size=12, nome="colunas", refs=None, cor_ref=None):
    d, t = c.d, c.t
    n = len(vals)
    slot = w / n
    bw = min(slot * 0.62, 46)
    base = y + h - 22
    area = h - 22 - 22
    vmax = vmax or max(vals) * 1.0
    for i, v in enumerate(vals):
        bh = max(2, area * v / vmax)
        dim = hi is not None and i != hi
        r = d.rect(P, f"{nome} {labs[i]}", x + i * slot + (slot - bw) / 2, base - bh, bw, bh, cor, radius=[3, 3, 0, 0],
                   opacity=0.35 if dim or (sel and i not in sel) else None)
        if i in sel:
            d.stroke(r, t["ink"], 2, "outside")
        topo_v = bh
        if refs:
            rh = area * refs[i] / vmax
            d.rect(P, f"{nome} meta {labs[i]}", x + i * slot + slot * 0.12, base - rh - 1.5, slot * 0.76, 3, cor_ref)
            topo_v = max(bh, rh)
        d.text(P, f"{nome} valor {labs[i]}", x + i * slot, base - topo_v - 19, fmt(v), lab_size, slot, t["ink"],
               style="Semibold", align="center", opacity=0.35 if dim else None)
        d.text(P, f"{nome} eixo {labs[i]}", x + i * slot, base + 4, labs[i], 12, slot, t["ink2"], align="center")
    d.line(P, f"{nome} base", x, base, w, t["border"])


def hbarras(c, P, x, y, w, h, itens, cor, fmt, rotulo_w=150, nome="barras", cores=None, hi=None):
    d, t = c.d, c.t
    n = len(itens)
    row = h / n
    vmax = max(v for _, v in itens)
    for i, (lab, v) in enumerate(itens):
        yy = y + i * row
        dim = hi is not None and i != hi
        d.text(P, f"{nome} rótulo {i}", x, yy + row / 2 - 9, lab, 13, rotulo_w - 8, t["ink"], opacity=0.35 if dim else None)
        bw = max(3, (w - rotulo_w - 80) * v / vmax)
        d.rect(P, f"{nome} barra {i}", x + rotulo_w, yy + row * 0.18, bw, row * 0.64, (cores or [cor] * n)[i], radius=[0, 3, 3, 0],
               opacity=0.35 if dim else None)
        d.text(P, f"{nome} valor {i}", x + rotulo_w + bw + 8, yy + row / 2 - 9, fmt(v), 12, 90, t["ink"], style="Semibold",
               opacity=0.35 if dim else None)


def tabela(c, P, x, y, w, colunas_, linhas, row=28, negrito=(), cab_cor=None):
    """colunas_: [(titulo, largura, alinhamento)]; linhas: lista de listas de str; negrito: índices de linhas."""
    d, t = c.d, c.t
    cx = x
    for tit, cw, al in colunas_:
        d.text(P, f"cab {tit}", cx, y, tit, 12, cw - 8, cab_cor or t["ink2"], style="Semibold", align=al)
        cx += cw
    d.line(P, "cab linha", x, y + 22, w, t["border"])
    for i, ln in enumerate(linhas):
        yy = y + 28 + i * row
        if i % 2 == 1:
            d.rect(P, f"zebra {i}", x - 6, yy - 4, w + 12, row, t["zebra"])
        cx = x
        for (tit, cw, al), val in zip(colunas_, ln):
            cor = t["ink"]
            if isinstance(val, tuple):
                val, cor = val
            d.text(P, f"{tit} {i}", cx, yy, val, 13, cw - 8, cor, style="Semibold" if i in negrito else "Regular", align=al)
            cx += cw


# ------------------------------------------------------------------ conteúdo do projeto 1
def p1_visao(c, F):
    d, t = c.d, c.t
    x0, W, top = c.x0, c.W, c.top
    gap = 16
    cw = (W - 4 * gap) / 5
    cards = [
        (1, "RECEITA LÍQUIDA", "ERP", t["a1"], "R$ 40,0 mi", "▲ 9,6%", t["good"], "vs 2024", "orçado R$ 41,6 mi · −3,8%",
         "! 4% abaixo do orçado no ano", t["warn"], [2.6, 2.7, 3.0, 3.1, 3.2, 3.2, 3.3, 3.4, 3.5, 3.7, 3.9, 4.4]),
        (2, "MARGEM BRUTA", "ERP", t["a2"], "34,0%", "▲ 2,1 p.p.", t["good"], "vs 2024", "lucro bruto R$ 13,6 mi",
         "■ reajuste de preço a partir de mar", t["ink2"], [31, 31, 32, 33, 33, 34, 34, 34, 35, 35, 35, 36]),
        (3, "EBITDA", "ERP", t["a1"], "R$ 5,5 mi", "▲ 6,2%", t["good"], "vs 2024", "margem EBITDA 13,8%",
         "! mar/25: energia +35% em Produção", t["warn"], [.3, .3, .1, .5, .5, .5, .5, .5, .5, .5, .6, .8]),
        (4, "LUCRO LÍQUIDO", "ERP", t["a2"], "R$ 2,7 mi", "▲ 4,0%", t["good"], "vs 2024", "margem líquida 6,8%",
         "▼ 12,9% abaixo do orçado", t["neg"], [.1, .1, 0.05, .2, .2, .2, .2, .2, .3, .3, .3, .5]),
        (5, "INADIMPLÊNCIA", "Títulos", t["neg"], "3,4%", "▲ 1,1 p.p.", t["neg"], "vs 2024", "R$ 0,27 mi vencidos há +30 dias",
         "! um cliente grande atrasa desde jul", t["neg"], [2, 2, 2, 2.2, 2.3, 2.4, 2.8, 3.1, 3.3, 3.4, 3.4, 3.4]),
    ]
    for i, cd in enumerate(cards):
        card(c, F, *cd, x0 + i * (cw + gap), c.top, cw)

    y1 = top + CARD_H + gap
    h1 = 370
    wl = (W - gap) * 0.5
    p = painel(c, F, "Painel DRE cascata", x0, y1, wl, h1, "Da receita ao lucro líquido — DRE em cascata",
               "R$ mi · 2025 · barras azuis = totais · vermelho = deduções e custos")
    steps = [("Rec. Bruta", 48.8, "t"), ("Deduções", -8.8, "d"), ("Rec. Líquida", 40.0, "t"), ("CMV", -26.4, "d"),
             ("Lucro Bruto", 13.6, "t"), ("Desp. venda", -2.4, "d"), ("Desp. fixas", -5.7, "d"), ("EBITDA", 5.5, "t"),
             ("Deprec./Fin.", -1.5, "d"), ("IR/CSLL", -1.3, "d"), ("Lucro Líq.", 2.7, "t")]
    ax, ay, aw, ah = 20, 76, wl - 40, h1 - 76 - 56
    slot = aw / len(steps)
    bw = slot * 0.62
    nivel = 0
    vmax = 50.0
    for i, (lab, v, tp) in enumerate(steps):
        if tp == "t":
            ini, fim = 0, v
            nivel = v
            cor = t["a1"]
        else:
            ini, fim = nivel, nivel + v
            nivel = fim
            cor = t["neg"]
        topv, botv = max(ini, fim), min(ini, fim)
        yb = ay + ah - ah * topv / vmax
        hb = max(2, ah * (topv - botv) / vmax)
        d.rect(p, f"cascata {lab}", ax + i * slot + (slot - bw) / 2, yb, bw, hb, cor, radius=2)
        txt = br(abs(v)) if tp == "t" else "−" + br(abs(v))
        d.text(p, f"cascata valor {lab}", ax + i * slot - 6, yb - 19, txt, 12, slot + 12, t["ink"], style="Semibold", align="center")
        d.text(p, f"cascata eixo {lab}", ax + i * slot - 4, ay + ah + 6, lab, 12, slot + 8, t["ink2"], align="center")
    d.line(p, "cascata base", ax, ay + ah, aw, t["border"])

    p = painel(c, F, "Painel Receita x Despesa", x0 + wl + gap, y1, wl, h1, "Receita líquida × despesa total por mês",
               "R$ mi · 2025 · mar/25 com estouro de energia em Produção", regua=t["a2"])
    rec = [2.6, 2.7, 3.0, 3.1, 3.2, 3.2, 3.3, 3.4, 3.5, 3.7, 3.9, 4.4]
    fat = [.95, .94, 1.0, .93, .93, .93, .93, .93, .92, .92, .92, .91]
    desp = [round(r * f, 2) for r, f in zip(rec, fat)]
    ax, ay, aw, ah = 20, 76, wl - 40, h1 - 76 - 56
    slot = aw / 12
    bw = slot * 0.36
    for i in range(12):
        hr, hd = ah * rec[i] / 4.6, ah * desp[i] / 4.6
        d.rect(p, f"rec {MESES[i]}", ax + i * slot + slot / 2 - bw - 1, ay + ah - hr, bw, hr, t["a1"], radius=[2, 2, 0, 0])
        d.rect(p, f"desp {MESES[i]}", ax + i * slot + slot / 2 + 1, ay + ah - hd, bw, hd, t["neg"] if i == 2 else t["a2"],
               radius=[2, 2, 0, 0])
        d.text(p, f"rec valor {MESES[i]}", ax + i * slot - 4, ay + ah - hr - 19, br(rec[i]), 11, slot + 8, t["ink"],
               style="Semibold", align="center")
        d.text(p, f"eixo {MESES[i]}", ax + i * slot, ay + ah + 6, MESES[i], 12, slot, t["ink2"], align="center")
    d.line(p, "base", ax, ay + ah, aw, t["border"])
    d.rect(p, "legenda rec", wl - 230, 20, 10, 10, t["a1"], radius=2)
    d.text(p, "legenda rec texto", wl - 214, 17, "Receita", 12, 60, t["ink2"])
    d.rect(p, "legenda desp", wl - 140, 20, 10, 10, t["a2"], radius=2)
    d.text(p, "legenda desp texto", wl - 124, 17, "Despesa", 12, 80, t["ink2"])

    y2 = y1 + h1 + gap
    h2 = c.base - y2
    w1 = (W - gap) * 0.38
    p = painel(c, F, "Painel Centro de custo", x0, y2, w1, h2, "Despesas por centro de custo",
               "R$ mi · 2025 · despesas fixas e de venda")
    hbarras(c, p, 20, 76, w1 - 40, h2 - 96,
            [("Produção", 2.7), ("Comercial", 1.6), ("Logística", 1.3), ("Administrativo", 1.0), ("TI", 0.5), ("Marketing", 0.4),
             ("Financeiro", 0.3), ("Diretoria", 0.3)], t["a1"], lambda v: "R$ " + br(v) + " mi", nome="cc")

    p = painel(c, F, "Painel DRE matriz", x0 + w1 + gap, y2, W - w1 - gap, h2, "DRE gerencial resumida",
               "R$ mi · 2025 · % AV sobre a receita líquida · desvio contra o orçado", regua=t["a2"])
    pw = W - w1 - gap - 40
    cols = [("Conta", pw * .34, "left"), ("Realizado", pw * .16, "right"), ("% AV", pw * .13, "right"),
            ("Orçado", pw * .16, "right"), ("Desvio", pw * .21, "right")]
    neg, ok = t["neg"], t["good"]
    linhas = [["Receita líquida", "40,0", "100,0%", "41,6", ("−3,8%", neg)],
              ["(−) CMV", "(26,4)", "66,0%", "(27,2)", ("+2,9%", ok)],
              ["Lucro bruto", "13,6", "34,0%", "14,4", ("−5,6%", neg)],
              ["(−) Despesas de venda", "(2,4)", "6,0%", "(2,5)", ("+4,0%", ok)],
              ["(−) Despesas fixas", "(5,7)", "14,3%", "(5,9)", ("+3,4%", ok)],
              ["EBITDA", "5,5", "13,8%", "6,0", ("−8,3%", neg)],
              ["Lucro líquido", "2,7", "6,8%", "3,1", ("−12,9%", neg)]]
    tabela(c, p, 20, 76, pw, cols, linhas, row=max(26, int((h2 - 130) / 7)), negrito=(2, 5, 6))


def p1_dre(c, F):
    d, t = c.d, c.t
    x0, W, top = c.x0, c.W, c.top
    gap = 16
    h1 = 470
    p = painel(c, F, "Painel DRE completa", x0, top, W, h1, "DRE gerencial — realizado × orçado × ano anterior",
               "R$ mi · 2025 · % AV sobre a receita líquida · % AH contra 2024")
    pw = W - 40
    cols = [("Conta", pw * .26, "left"), ("Realizado", pw * .11, "right"), ("% AV", pw * .09, "right"),
            ("Orçado", pw * .11, "right"), ("Desvio R$", pw * .11, "right"), ("Desvio %", pw * .10, "right"),
            ("2024", pw * .11, "right"), ("% AH", pw * .11, "right")]
    neg, ok = t["neg"], t["good"]
    L = [["Receita bruta", "48,8", "122,0%", "50,7", ("−1,9", neg), ("−3,7%", neg), "44,6", ("+9,4%", ok)],
         ["(−) Deduções", "(8,8)", "22,0%", "(9,1)", ("+0,3", ok), ("+3,3%", ok), "(8,0)", ("+10,0%", t["ink2"])],
         ["Receita líquida", "40,0", "100,0%", "41,6", ("−1,6", neg), ("−3,8%", neg), "36,5", ("+9,6%", ok)],
         ["(−) CMV", "(26,4)", "66,0%", "(27,2)", ("+0,8", ok), ("+2,9%", ok), "(24,9)", ("+6,0%", t["ink2"])],
         ["Lucro bruto", "13,6", "34,0%", "14,4", ("−0,8", neg), ("−5,6%", neg), "11,6", ("+17,2%", ok)],
         ["(−) Despesas de venda", "(2,4)", "6,0%", "(2,5)", ("+0,1", ok), ("+4,0%", ok), "(2,2)", ("+9,1%", t["ink2"])],
         ["(−) Despesas fixas", "(5,7)", "14,3%", "(5,9)", ("+0,2", ok), ("+3,4%", ok), "(5,4)", ("+5,6%", t["ink2"])],
         ["EBITDA", "5,5", "13,8%", "6,0", ("−0,5", neg), ("−8,3%", neg), "4,0", ("+37,5%", ok)],
         ["(−) Depreciação e financeiro", "(1,5)", "3,8%", "(1,5)", ("0,0", t["ink2"]), ("0,0%", t["ink2"]), "(1,4)", ("+7,1%", t["ink2"])],
         ["(−) IR/CSLL", "(1,3)", "3,3%", "(1,4)", ("+0,1", ok), ("+7,1%", ok), "(0,9)", ("+44,4%", t["ink2"])],
         ["Lucro líquido", "2,7", "6,8%", "3,1", ("−0,4", neg), ("−12,9%", neg), "1,7", ("+58,8%", ok)]]
    tabela(c, p, 20, 76, pw, cols, L, row=33, negrito=(2, 4, 7, 10))

    y2 = top + h1 + gap
    h2 = c.base - y2
    wl = (W - gap) * 0.5
    p = painel(c, F, "Painel Maiores desvios", x0, y2, wl, h2, "Maiores desvios contra o orçado",
               "R$ mil · 2025 · vermelho = pior que o orçado", regua=t["neg"])
    hbarras(c, p, 20, 76, wl - 40, h2 - 96,
            [("Energia elétrica", 412), ("Receita — Sul", 388), ("Fretes", 205), ("Matéria-prima resina", 164),
             ("Manutenção", 98), ("Comissões", -86), ("Viagens", -64)],
            t["neg"], lambda v: ("−" if v > 0 else "+") + f"{abs(v)}", nome="desvio",
            cores=[t["neg"]] * 5 + [t["good"]] * 2)
    p = painel(c, F, "Painel Aging", x0 + wl + gap, y2, wl, h2, "Aging dos recebíveis",
               "R$ mi · carteira a receber de R$ 8,0 mi em 31/12/2025 · inadimplência 3,4%", regua=t["warn"])
    colunas(c, p, 20, 76, wl - 40, h2 - 96, [7.20, 0.50, 0.15, 0.07, 0.05], ["A vencer", "1–30", "31–60", "61–90", "+90"],
            t["a1"], lambda v: br(v, 2), nome="aging")


# ------------------------------------------------------------------ conteúdo do projeto 2
VEND = [("Rafael Torres", 129), ("Camila Duarte", 108), ("Lucas Ferraz", 103), ("Mariana Souza", 99),
        ("Thiago Pires", 96), ("Juliana Costa", 92), ("Diego Moura", 88), ("Patrícia Lima", 81)]


def p2_visao(c, F):
    d, t = c.d, c.t
    x0, W, top = c.x0, c.W, c.top
    gap = 16
    cw = (W - 4 * gap) / 5
    fat = [2.2, 2.1, 2.4, 2.5, 2.6, 2.6, 2.7, 2.7, 2.8, 3.0, 3.2, 3.6]
    cards = [
        (1, "FATURAMENTO", "Vendas", t["a1"], "R$ 32,4 mi", "▲ 11,3%", t["good"], "vs 2024", "Q4 é o melhor trimestre da série",
         "■ R$ 9,8 mi só no 4º trimestre", t["ink2"], fat),
        (2, "MARGEM", "Vendas", t["a2"], "24,8%", "▼ 0,9 p.p.", t["neg"], "vs 2024", "margem R$ 8,0 mi",
         "! descontos altos em Higiene e Limpeza", t["warn"], [26, 26, 25, 25, 25, 25, 24, 24, 24, 24, 25, 24]),
        (3, "TICKET MÉDIO", "Vendas", t["a1"], "R$ 4.120", "▲ 3,2%", t["good"], "vs 2024", "7.860 pedidos no ano",
         "■ estável nos 4 trimestres", t["ink2"], [3.8, 3.9, 3.9, 4.0, 4.0, 4.0, 4.1, 4.1, 4.1, 4.2, 4.2, 4.3]),
        (4, "ATINGIMENTO DA META", "Metas", t["a2"], "96,2%", "▼ 1,4 p.p.", t["neg"], "vs 2024", "meta R$ 33,7 mi",
         "! Norte em 82% da meta", t["neg"], [98, 97, 99, 96, 95, 96, 97, 95, 96, 95, 96, 96]),
        (5, "CONVERSÃO DO FUNIL", "CRM", t["a1"], "18,4%", "▲ 1,7 p.p.", t["good"], "vs 2024", "272 ganhas de 1.480 leads",
         "! gargalo entre Proposta e Negociação", t["warn"], [15, 16, 16, 17, 17, 18, 18, 18, 18, 19, 19, 18]),
    ]
    for i, cd in enumerate(cards):
        card(c, F, *cd, x0 + i * (cw + gap), top, cw)

    y1 = top + CARD_H + gap
    h1 = 370
    wl = (W - gap) * 0.60
    p = painel(c, F, "Painel Faturamento x Meta", x0, y1, wl, h1, "Faturamento × meta por mês",
               "R$ mi · 2025 · risco = meta do mês")
    ax, ay, aw, ah = 20, 76, wl - 40, h1 - 76 - 56
    metas = [2.3, 2.3, 2.5, 2.6, 2.7, 2.7, 2.8, 2.8, 2.9, 3.1, 3.4, 3.7]
    colunas(c, p, ax, ay, aw, ah + 34, fat, MESES, t["a1"], lambda v: br(v), nome="fat", vmax=4.2, refs=metas, cor_ref=t["ink"])

    wr = W - wl - gap
    p = painel(c, F, "Painel Funil", x0 + wl + gap, y1, wr, h1, "Funil de vendas — CRM",
               "oportunidades · 2025 · conversão entre etapas", regua=t["a2"])
    etapas = [("Prospecção", 1480), ("Qualificação", 910), ("Proposta", 520), ("Negociação", 330), ("Fechado ganho", 272)]
    fw = wr - 40
    for i, (lab, v) in enumerate(etapas):
        yy = 80 + i * 56
        bw = max(60, (fw - 130) * v / 1480)
        cor = t["a1"] if i < 4 else t["good"]
        d.rect(p, f"funil {lab}", 20 + 130, yy, bw, 40, cor, radius=4, opacity=1 - i * 0.12 if i < 4 else None)
        d.text(p, f"funil rótulo {lab}", 20, yy + 11, lab, 13, 124, t["ink"])
        d.text(p, f"funil valor {lab}", 20 + 130 + 10, yy + 9, f"{v:,}".replace(",", "."), 16, 100, BRANCO, family=NUM,
               style="SemiBold")
        if i > 0:
            pct = round(100 * v / etapas[i - 1][1])
            alerta = i == 3
            d.text(p, f"funil conv {lab}", 20 + 130 + bw + 8, yy + 11, f"{pct}% da etapa anterior", 12, 160,
                   t["warn"] if alerta else t["ink2"], style="Semibold" if alerta else "Regular")

    y2 = y1 + h1 + gap
    h2 = c.base - y2
    w1 = (W - 2 * gap) * 0.42
    p = painel(c, F, "Painel Ranking", x0, y2, w1, h2, "Ranking de vendedores — atingimento da meta",
               "% da meta de 2025 · barra cheia = 100%")
    n = len(VEND)
    row = (h2 - 96) / n
    for i, (nome, pct) in enumerate(VEND):
        yy = 76 + i * row
        d.text(p, f"vend nome {i}", 20, yy + row / 2 - 9, nome, 13, 130, t["ink"])
        d.rect(p, f"vend trilho {i}", 160, yy + row / 2 - 5, w1 - 160 - 90, 10, t["canvas"], radius=5)
        cor = t["good"] if pct >= 100 else (t["warn"] if pct >= 90 else t["neg"])
        d.rect(p, f"vend barra {i}", 160, yy + row / 2 - 5, (w1 - 160 - 90) * min(pct, 130) / 130, 10, cor, radius=5)
        d.text(p, f"vend valor {i}", w1 - 76, yy + row / 2 - 9, f"{pct}%", 13, 56, cor, family=NUM, style="SemiBold", align="right")
    w2 = (W - 2 * gap) * 0.27
    p = painel(c, F, "Painel Regional", x0 + w1 + gap, y2, w2, h2, "Vendas por regional", "R$ mi · 2025", regua=t["a2"])
    colunas(c, p, 20, 76, w2 - 40, h2 - 96, [12.9, 8.1, 6.7, 4.7], ["Sudeste", "Sul", "Nordeste", "Norte"], t["a1"],
            lambda v: br(v), nome="reg")
    w3 = W - w1 - w2 - 2 * gap
    p = painel(c, F, "Painel Canal", x0 + w1 + w2 + 2 * gap, y2, w3, h2, "Conversão por canal de origem",
               "% de oportunidades ganhas · 2025")
    hbarras(c, p, 20, 76, w3 - 40, h2 - 96, [("Indicação", 31.0), ("Site", 19.5), ("Feiras", 16.2), ("Prospecção ativa", 11.8)],
            t["a1"], lambda v: br(v) + "%", rotulo_w=130, nome="canal")


def p2_abc(c, F):
    d, t = c.d, c.t
    x0, W, top = c.x0, c.W, c.top
    gap = 16
    cw = (W - 3 * gap) / 4
    cards = [
        (1, "PRODUTOS CLASSE A", "ABC", t["a1"], "42", "21%", t["ink2"], "do catálogo de 200", "geram 80,1% do faturamento",
         "■ regra 80/15/5", t["ink2"], [80, 80, 80, 80, 80, 80]),
        (2, "CLIENTES CLASSE A", "ABC", t["a2"], "38", "13%", t["ink2"], "de 300 clientes", "geram 79,4% do faturamento",
         "! top 5 = 31% das vendas", t["warn"], [28, 29, 29, 30, 30, 31]),
        (3, "COBERTURA MÉDIA", "Estoque", t["a1"], "46 dias", "▼ 6 dias", t["good"], "vs 2024", "giro 7,9× ao ano",
         "■ meta entre 30 e 60 dias", t["ink2"], [52, 50, 49, 48, 47, 46]),
        (4, "RISCO DE RUPTURA", "Estoque", t["neg"], "9 itens", "classe A", t["neg"], "cobertura < 7 dias", "R$ 1,4 mi de venda em risco",
         "! 3 deles sem pedido de compra", t["neg"], [4, 5, 5, 6, 8, 9]),
    ]
    for i, cd in enumerate(cards):
        card(c, F, *cd, x0 + i * (cw + gap), top, cw)

    y1 = top + CARD_H + gap
    h1 = 380
    wl = (W - gap) * 0.60
    p = painel(c, F, "Painel Pareto", x0, y1, wl, h1, "Curva ABC de produtos — Pareto",
               "% do faturamento por produto (45 maiores) e % acumulado · índigo = classe A · tom claro = classe B")
    # participação por produto: lei de potência calibrada para os 42 primeiros somarem 80,1% de 200 produtos
    lo, hi_ = 0.1, 6.0
    for _ in range(60):
        al = (lo + hi_) / 2
        pesos = [1 / ((i + 12) ** al) for i in range(1, 201)]
        r = sum(pesos[:42]) / sum(pesos)
        lo, hi_ = (al, hi_) if r < 0.801 else (lo, al)
    pesos = [100 * w / sum(pesos) for w in pesos]
    N = 45
    sh = pesos[:N]
    cum, acc = [], 0
    for v in sh:
        acc += v
        cum.append(acc)
    ax, ay, aw, ah = 20, 76, wl - 40, h1 - 76 - 40
    slot = aw / N
    for i, v in enumerate(sh):
        hb = ah * 0.50 * v / sh[0]
        cor = t["a1"] if i < 42 else t["a2"]
        d.rect(p, f"pareto barra {i + 1}", ax + i * slot + slot * 0.15, ay + ah - hb, slot * 0.70, hb, cor, radius=[2, 2, 0, 0])
        d.dot(p, f"pareto ponto {i + 1}", ax + i * slot + slot / 2 - 3, ay + ah - ah * cum[i] / 100 - 3, 6, t["ink"])
        if (i + 1) % 5 == 0 or i == 0:
            d.text(p, f"pareto eixo {i + 1}", ax + i * slot - 10, ay + ah + 6, str(i + 1), 12, slot + 20, t["ink2"], align="center")
    d.line(p, "pareto 80%", ax, ay + ah - ah * 0.80, aw, t["warn"], 1.5, dashes=[6, 4])
    d.text(p, "pareto 80% rótulo", ax + 8, ay + ah - ah * 0.80 - 20, "80% do faturamento = 42 produtos (classe A)", 12, 320, t["warn"],
           style="Semibold")
    d.line(p, "pareto base", ax, ay + ah, aw, t["border"])

    wr = W - wl - gap
    p = painel(c, F, "Painel Tabela ABC", x0 + wl + gap, y1, wr, h1, "Resumo da classificação ABC", "produtos e clientes · 2025",
               regua=t["a2"])
    pw = wr - 40
    cols = [("Classe", pw * .18, "left"), ("Produtos", pw * .20, "right"), ("% fat.", pw * .18, "right"),
            ("Clientes", pw * .20, "right"), ("% fat.", pw * .24, "right")]
    tabela(c, p, 20, 80, pw, cols, [["A", "42", "80,1%", "38", "79,4%"], ["B", "58", "15,0%", "74", "15,3%"],
                                    ["C", "100", "4,9%", "188", "5,3%"], ["Total", "200", "100%", "300", "100%"]],
           row=44, negrito=(3,))
    d.text(p, "nota", 20, h1 - 96, "Classe A: até 80% acumulado · B: até 95% · C: o restante.\nA classe é recalculada no filtro "
           "atual (ano, regional, vendedor).", 12, pw, t["ink2"])

    y2 = y1 + h1 + gap
    h2 = c.base - y2
    wl2 = (W - gap) * 0.5
    p = painel(c, F, "Painel Cobertura", x0, y2, wl2, h2, "Cobertura de estoque por categoria",
               "dias · vermelho < 7 dias (ruptura) · âmbar > 120 dias (excesso)", regua=t["a2"])
    itens = [("Bebidas", 21), ("Mercearia", 34), ("Higiene e Limpeza", 52), ("Laticínios", 6), ("Congelados", 39),
             ("Descartáveis", 128), ("Papelaria", 142)]
    cores = [t["a1"] if 7 <= v <= 120 else (t["neg"] if v < 7 else t["warn"]) for _, v in itens]
    hbarras(c, p, 20, 76, wl2 - 40, h2 - 96, itens, t["a1"], lambda v: f"{v} d", rotulo_w=150, nome="cob", cores=cores)
    p = painel(c, F, "Painel Alertas", x0 + wl2 + gap, y2, wl2, h2, "Alertas de estoque", "itens que pedem ação esta semana")
    pw = wl2 - 40
    cols = [("Produto", pw * .38, "left"), ("Classe", pw * .12, "left"), ("Saldo", pw * .14, "right"),
            ("Cobertura", pw * .18, "right"), ("Situação", pw * .18, "right")]
    neg, warn = t["neg"], t["warn"]
    tabela(c, p, 20, 76, pw, cols,
           [["Iogurte natural 170 g", "A", "180", ("4 d", neg), ("Ruptura", neg)],
            ["Leite integral 1 L", "A", "950", ("5 d", neg), ("Ruptura", neg)],
            ["Queijo mussarela 500 g", "A", "210", ("6 d", neg), ("Ruptura", neg)],
            ["Copo descartável 200 mL", "C", "48.000", ("148 d", warn), ("Excesso", warn)],
            ["Caderno universitário", "C", "6.200", ("163 d", warn), ("Excesso", warn)]],
           row=max(26, int((h2 - 110) / 5)))


# ------------------------------------------------------------------ quadro de estados
def estados(c, F):
    d, t = c.d, c.t
    d.text(F, "Título", 64, 40, "Estados de interação — hover e clique", 28, 1200, t["ink"], style="Semibold")
    d.text(F, "Subtítulo", 64, 80, "Regra do padrão visual: hover = categoria inteira e as demais a 35%; clique = contorno de 2 px + demais a 35%; "
           "Ctrl seleciona vários; clique no vazio limpa. Os gráficos filtram os outros visuais.", 13, 1500, t["ink2"])
    labs = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun"]
    vals = [3.1, 3.4, 4.0, 3.2, 3.6, 3.9]
    f = lambda v: br(v)  # noqa: E731

    def mini_painel(nome, x, titulo, sub):
        return painel(c, F, nome, x, 140, 540, 380, titulo, sub)

    p = mini_painel("Estado repouso", 64, "1. Repouso", "todas as colunas inteiras, valores visíveis")
    colunas(c, p, 20, 76, 500, 280, vals, labs, t["a1"], f, nome="rep")
    p = mini_painel("Estado hover", 64 + 580, "2. Hover (passar o mouse)", "coluna sob o cursor inteira · demais a 35%")
    colunas(c, p, 20, 76, 500, 280, vals, labs, t["a1"], f, hi=2, nome="hov")
    tip = d.frame(p, "Tooltip", 260, 96, 210, 84, fill=t["ink"], radius=6)
    d.sombra(tip, 0.25, 12, 4)
    d.text(tip, "tooltip título", 12, 9, "Março · valor 4,0", 13, 190, t["canvas"], style="Semibold")
    d.text(tip, "tooltip texto", 12, 32, "Pico do ano: 29% acima da\nmédia dos demais meses", 12, 190, t["canvas"], opacity=0.85)
    p = mini_painel("Estado clique", 64 + 1160, "3. Clique (seleção)", "Mar e Mai selecionadas · contorno 2 px · filtra a página")
    colunas(c, p, 20, 76, 500, 280, vals, labs, t["a1"], f, sel=(2, 4), nome="cli")

    # cards
    y = 560
    d.text(F, "Cards título", 64, y, "Cards e barra lateral", 18, 600, t["ink"], style="Semibold")
    cardw = 307
    d.text(F, "card repouso rótulo", 64, y + 36, "Card em repouso", 12, 300, t["ink2"])
    card(c, F, 1, "RECEITA LÍQUIDA", "ERP", t["a1"], "R$ 40,0 mi", "▲ 9,6%", t["good"], "vs 2024", "orçado R$ 41,6 mi",
         "! 4% abaixo do orçado", t["warn"], [2, 3, 3, 4, 4, 5], 64, y + 60, cardw)
    d.text(F, "card hover rótulo", 64 + 340, y + 36, "Card em hover — sombra de 220 ms, texto parado", 12, 400, t["ink2"])
    cc = card(c, F, 2, "RECEITA LÍQUIDA", "ERP", t["a1"], "R$ 40,0 mi", "▲ 9,6%", t["good"], "vs 2024", "orçado R$ 41,6 mi",
              "! 4% abaixo do orçado", t["warn"], [2, 3, 3, 4, 4, 5], 64 + 340, y + 60, cardw)
    d.sombra(cc, 0.35 if t["escuro"] else 0.18, 20, 6)

    # item da barra
    bx = 64 + 700
    d.text(F, "barra rótulo", bx, y + 36, "Itens da barra lateral", 12, 300, t["ink2"])
    base = d.frame(F, "Barra amostra", bx, y + 60, 272, 150, fill=t["side"], radius=8)
    for k, (nome, op, peso) in enumerate([("Página ativa", 0.16, "Semibold"), ("Página em hover", 0.08, "Regular"),
                                           ("Página em repouso", 0.0, "Regular")]):
        it = d.frame(base, f"item {k}", 16, 12 + k * 46, 240, 40, radius=8)
        d.nodes[it]["fills"] = [{"type": "solid", "color": {"r": 1, "g": 1, "b": 1, "a": 1}, "opacity": op, "visible": True,
                                 "blend": "normal"}]
        d.text(it, "rótulo", 16, 10, nome, 14, 200, BRANCO, style=peso)

    # tokens
    tx = 64 + 1040
    d.text(F, "tokens título", tx, y, "Movimento", 18, 600, t["ink"], style="Semibold")
    tokens = ["Entrada: 550 ms, sobe 8 px, 80 ms entre itens (teto 320 ms)", "Hover dos cards: sombra em 220 ms, sem mover o texto",
              "Barras crescem em 600 ms · minigráfico desenhado em até 1.100 ms", "Curva cubic-bezier(.2, .7, .2, 1)",
              "Barra lateral: Smart Animate de 450 ms entre aberta e recolhida", "Respeita prefers-reduced-motion"]
    for i, s in enumerate(tokens):
        d.text(F, f"token {i + 1}", tx, y + 40 + i * 30, "• " + s, 13, 820, t["ink2"])


# ------------------------------------------------------------------ montagem
def montar(tema, nome, marca, paginas, filtros, chips, titulos, subs, conteudos, saida):
    d = Doc(nome)
    ids = {}
    ordem = [(0, True), (0, False)] + [(k, True) for k in range(1, len(paginas))]
    for k, aberto in ordem:
        F = d.tela(f"{paginas[k]} - {'Aberto' if aberto else 'Recolhido'}", fill=TEMAS[tema]["canvas"])
        c = Ctx(d, tema, aberto, marca, paginas, k, filtros, titulos[k], subs[k], chips)
        barra(c, F)
        topo(c, F)
        conteudos[k](c, F)
        ids[(k, aberto)] = F
    F = d.tela("Estados de hover e clique", fill=TEMAS[tema]["canvas"])
    estados(Ctx(d, tema, True, marca, paginas, 0, filtros, "", "", chips), F)
    d.salvar(saida)
    return ids, d


def main(pasta):
    os.makedirs(pasta, exist_ok=True)
    r = {}
    r["fin"] = montar(
        "fin", "Financeiro DRE - protótipo", ("N", "Norte Embalagens", "Empresa fictícia"),
        ["Visão executiva", "DRE e Orçado × Realizado"],
        [("ANO", "2025"), ("MÊS", "Todos"), ("CENTRO DE CUSTO", "Todos")],
        ["Ano: 2025", "Mês: todos", "Centro de custo: todos"],
        ["2025 — receita líquida de R$ 40,0 mi e EBITDA de R$ 5,5 mi (13,8%)",
         "DRE gerencial 2025 — realizado, orçado e ano anterior"],
        ["Dados até 31/12/2025 · Empresa fictícia, dados sintéticos · valores ilustrativos do protótipo",
         "Dados até 31/12/2025 · % AV sobre a receita líquida · % AH contra 2024"],
        [p1_visao, p1_dre], os.path.join(pasta, "financeiro-dre-prototipo.figcraft"))
    r["com"] = montar(
        "com", "Comercial CRM - protótipo", ("V", "Vértice", "Distribuidora fictícia"),
        ["Visão comercial", "Curva ABC e Estoque"],
        [("ANO", "2025"), ("MÊS", "Todos"), ("REGIONAL", "Todas"), ("VENDEDOR", "Todos")],
        ["Ano: 2025", "Mês: todos", "Regional: todas", "Vendedor: todos"],
        ["2025 — R$ 32,4 mi faturados, 96,2% da meta e 18,4% de conversão",
         "Curva ABC e estoque — 42 produtos concentram 80% do faturamento"],
        ["Dados até 31/12/2025 · Empresa fictícia, dados sintéticos · valores ilustrativos do protótipo",
         "Posição de estoque em 31/12/2025 · classes recalculadas no filtro atual"],
        [p2_visao, p2_abc], os.path.join(pasta, "comercial-crm-prototipo.figcraft"))
    for k, (ids, d) in r.items():
        print(k, {f"{a}{'A' if b else 'R'}": v for (a, b), v in ids.items()}, "camadas:", len(d.nodes))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
