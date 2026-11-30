"""Gera os 6 gráficos SVG do Relatório Executivo Q4 2025 (Projeto 2 — Vértice Distribuidora).

Python 3.12 stdlib pura (sem matplotlib), determinístico, lendo diretamente os CSVs e `gabarito.json`.
Uso: python -I -B -X utf8 gerar_graficos_svg.py
"""
from __future__ import annotations

import csv
import json
import os
from collections import defaultdict
from html import escape

AQUI = os.path.dirname(os.path.abspath(__file__))
DADOS_DIR = os.path.join(AQUI, "..", "dados")
CSV_DIR = os.path.join(DADOS_DIR, "csv")
OUT_DIR = os.path.join(AQUI, "graficos")

C = {
    "bg": "#FFFFFF",
    "canvas": "#F4F6FA",
    "zebra": "#F7F9FC",
    "border": "#E2E7EF",
    "ink": "#111A2E",
    "ink2": "#4B5A72",
    "ink3": "#8A97AB",
    "marca": "#4453D3",
    "sec": "#A8B1F0",
    "bom": "#1E9468",
    "ruim": "#C8455A",
    "atencao": "#B87A14",
}
FONT = "Segoe UI, Arial, sans-serif"


def fmt_br(val: float, dec: int = 1) -> str:
    s = f"{val:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def ler_csv(nome: str) -> list[dict[str, str]]:
    with open(os.path.join(CSV_DIR, nome), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def carregar_dados() -> dict:
    gab = json.load(open(os.path.join(DADOS_DIR, "gabarito.json"), encoding="utf-8"))
    vendas = ler_csv("fVendas.csv")
    metas = ler_csv("fMetas.csv")
    produtos = ler_csv("dProdutos.csv")
    clientes = ler_csv("dClientes.csv")
    vendedores = ler_csv("dVendedores.csv")
    estoque = ler_csv("fEstoque.csv")

    metas_mes_2025 = defaultdict(float)
    vend_reg = {r["id_vendedor"]: r["regional"] for r in vendedores}
    reg_meta_2025 = defaultdict(float)
    for r in metas:
        if r["ano_mes"].startswith("2025-"):
            v = float(r["meta"])
            metas_mes_2025[r["ano_mes"]] += v
            reg_meta_2025[vend_reg[r["id_vendedor"]]] += v

    fat_prod_2025 = defaultdict(float)
    fat_cli_2025 = defaultdict(float)
    cat_fat_2025 = defaultdict(float)
    cat_custo_2025 = defaultdict(float)
    prod_cat = {r["id_produto"]: r["categoria"] for r in produtos}
    for r in vendas:
        if r["data"].startswith("2025-"):
            vl = float(r["valor_liquido"])
            ct = float(r["custo_total"])
            fat_prod_2025[r["id_produto"]] += vl
            fat_cli_2025[r["id_cliente"]] += vl
            cat = prod_cat[r["id_produto"]]
            cat_fat_2025[cat] += vl
            cat_custo_2025[cat] += ct

    return {
        "gab": gab,
        "metas_mes_2025": metas_mes_2025,
        "reg_meta_2025": reg_meta_2025,
        "produtos": produtos,
        "clientes": clientes,
        "vendedores": vendedores,
        "estoque": estoque,
        "fat_prod_2025": fat_prod_2025,
        "fat_cli_2025": fat_cli_2025,
        "cat_fat_2025": cat_fat_2025,
        "cat_custo_2025": cat_custo_2025,
    }


def svg_wrap(w: int, h: int, body: list[str]) -> str:
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}">',
        f'  <rect x="0" y="0" width="{w}" height="{h}" rx="8" fill="{C["bg"]}" stroke="{C["border"]}" stroke-width="1"/>',
        *body,
        "</svg>",
    ])


def text_el(x: float, y: float, txt: str, size: float = 11, fill: str = C["ink"],
            weight: str = "400", anchor: str = "start") -> str:
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}">{escape(txt)}</text>')


def salvar_svg(nome: str, conteudo: str) -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    p = os.path.join(OUT_DIR, nome)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(conteudo + "\n")


def g01_vendas_mensais_q4(d: dict) -> None:
    w, h = 760, 310
    gab = d["gab"]
    meses_lbl = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
    fat25 = [gab["faturamento_mensal_2025"][f"2025-{m:02d}"] / 1e6 for m in range(1, 13)]
    fat24 = [gab["faturamento_mensal_2024"][f"2024-{m:02d}"] / 1e6 for m in range(1, 13)]
    meta25 = [d["metas_mes_2025"][f"2025-{m:02d}"] / 1e6 for m in range(1, 13)]

    pad_l, pad_r, pad_t, pad_b = 54, 24, 52, 42
    cw, ch = w - pad_l - pad_r, h - pad_t - pad_b
    y_max = 4.2

    def sy(v: float) -> float:
        return pad_t + ch * (1.0 - v / y_max)

    body = [
        text_el(20, 26, "Faturamento mensal 2025 × meta e comparação com 2024 (R$ mi)", 13, C["ink"], "700"),
        # Legenda
        f'<rect x="440" y="16" width="12" height="10" rx="2" fill="{C["sec"]}"/>',
        text_el(457, 25, "Jan–Set 25", 10, C["ink2"]),
        f'<rect x="520" y="16" width="12" height="10" rx="2" fill="{C["marca"]}"/>',
        text_el(537, 25, "Q4 25", 10, C["ink2"], "600"),
        f'<line x1="582" y1="21" x2="600" y2="21" stroke="{C["ink"]}" stroke-width="2" stroke-dasharray="4,2"/>',
        text_el(605, 25, "Meta 25", 10, C["ink2"]),
        f'<line x1="658" y1="21" x2="676" y2="21" stroke="{C["ink3"]}" stroke-width="1.8"/>',
        text_el(681, 25, "Real 24", 10, C["ink2"]),
        # Destaque Q4
        f'<rect x="{pad_l + cw * 9 / 12:.1f}" y="{pad_t - 6}" width="{cw * 3 / 12:.1f}" height="{ch + 12}" rx="6" fill="{C["canvas"]}"/>',
        text_el(pad_l + cw * 10.5 / 12, pad_t + 8, "Q4: R$ 9,80 mi (+11,3% YoY)", 9.5, C["marca"], "700", "middle"),
    ]

    for tick in [0, 1, 2, 3, 4]:
        yy = sy(tick)
        body.append(f'<line x1="{pad_l}" y1="{yy:.1f}" x2="{w - pad_r}" y2="{yy:.1f}" stroke="{C["border"]}" stroke-width="1"/>')
        body.append(text_el(pad_l - 8, yy + 4, f"{tick}", 10, C["ink3"], anchor="end"))

    slot = cw / 12
    bw = slot * 0.56
    pts24, pts_m = [], []
    for i in range(12):
        cx = pad_l + slot * (i + 0.5)
        bx = cx - bw / 2
        by = sy(fat25[i])
        bh = pad_t + ch - by
        cor = C["marca"] if i >= 9 else C["sec"]
        body.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="3" fill="{cor}"/>')
        txt_cor = "#FFFFFF" if i >= 9 else C["ink"]
        body.append(text_el(cx, by + 14, fmt_br(fat25[i], 2), 8.6, txt_cor, "700", "middle"))
        body.append(text_el(cx, h - 18, meses_lbl[i], 10, C["ink"] if i >= 9 else C["ink2"], "700" if i >= 9 else "400", "middle"))
        pts24.append(f"{cx:.1f},{sy(fat24[i]):.1f}")
        pts_m.append(f"{cx:.1f},{sy(meta25[i]):.1f}")

    body.append(f'<polyline fill="none" stroke="{C["ink3"]}" stroke-width="1.8" points="{" ".join(pts24)}"/>')
    body.append(f'<polyline fill="none" stroke="{C["ink"]}" stroke-width="2" stroke-dasharray="4,3" points="{" ".join(pts_m)}"/>')
    for i in range(12):
        cx = pad_l + slot * (i + 0.5)
        body.append(f'<circle cx="{cx:.1f}" cy="{sy(meta25[i]):.1f}" r="2.8" fill="{C["ink"]}"/>')

    salvar_svg("01_vendas_mensais_q4.svg", svg_wrap(w, h, body))


def g02_regionais_vendedores(d: dict) -> None:
    w, h = 760, 360
    gab = d["gab"]
    regs = sorted(gab["regional_2025"].items(), key=lambda kv: kv[1], reverse=True)
    vends = sorted(gab["vendedores_2025"].items(), key=lambda kv: kv[1]["atingimento_pct"], reverse=True)

    body = [
        text_el(20, 26, "Faturamento por regional (R$ mi) e atingimento da meta por vendedor (%)", 13, C["ink"], "700"),
        f'<line x1="278" y1="46" x2="278" y2="{h - 18}" stroke="{C["border"]}" stroke-width="1"/>',
        text_el(20, 52, "Faturamento 2025 por regional", 11, C["ink2"], "600"),
        text_el(296, 52, "Ranking de atingimento da meta (linha tracejada = 100%)", 11, C["ink2"], "600"),
    ]

    # Esquerda: Regionais
    max_reg = max(v for _, v in regs)
    for idx, (reg, fat) in enumerate(regs):
        meta_r = d["reg_meta_2025"][reg]
        ating = fat / meta_r * 100.0
        y0 = 76 + idx * 66
        cor = C["bom"] if ating >= 100 else (C["ruim"] if ating < 85 else C["marca"])
        body.append(text_el(20, y0 + 12, reg, 11, C["ink"], "700"))
        body.append(text_el(258, y0 + 12, f"R$ {fmt_br(fat / 1e6, 2)} mi ({fmt_br(ating, 1)}%)", 10.5, cor, "700", "end"))
        body.append(f'<rect x="20" y="{y0 + 20}" width="238" height="16" rx="4" fill="{C["canvas"]}"/>')
        bw = 238 * (fat / max_reg)
        body.append(f'<rect x="20" y="{y0 + 20}" width="{bw:.1f}" height="16" rx="4" fill="{cor}"/>')
        body.append(text_el(20, y0 + 48, f"Meta: R$ {fmt_br(meta_r / 1e6, 2)} mi", 9.5, C["ink3"]))

    # Direita: 12 Vendedores
    x_bar = 415
    w_bar = 275
    max_at = 140.0
    x100 = x_bar + w_bar * (100.0 / max_at)
    body.append(f'<line x1="{x100:.1f}" y1="64" x2="{x100:.1f}" y2="{h - 20}" stroke="{C["ink"]}" stroke-width="1.3" stroke-dasharray="4,3"/>')
    body.append(text_el(x100, h - 8, "100%", 9.5, C["ink"], "600", "middle"))

    for i, (nome, info) in enumerate(vends):
        at = info["atingimento_pct"]
        y = 70 + i * 22.5
        cor = C["bom"] if at >= 100 else (C["atencao"] if at >= 90 else C["ruim"])
        body.append(text_el(296, y + 12, nome, 10, C["ink"], "600" if at >= 100 or at < 85 else "400"))
        body.append(f'<rect x="{x_bar}" y="{y + 2:.1f}" width="{w_bar}" height="13" rx="3" fill="{C["canvas"]}"/>')
        bw = w_bar * min(at, max_at) / max_at
        body.append(f'<rect x="{x_bar}" y="{y + 2:.1f}" width="{bw:.1f}" height="13" rx="3" fill="{cor}"/>')
        body.append(text_el(x_bar + bw + 6, y + 12, f"{fmt_br(at, 1)}%", 9.8, cor, "700"))

    salvar_svg("02_regionais_vendedores.svg", svg_wrap(w, h, body))


def g03_curva_abc_produtos(d: dict) -> None:
    w, h = 760, 320
    gab = d["gab"]
    abc = gab["curva_abc_produtos_2025"]
    cats = sorted(gab["categorias_2025"].items(), key=lambda kv: kv[1]["faturamento"], reverse=True)

    body = [
        text_el(20, 26, "Curva ABC de produtos (Pareto 80/15/5) e margem bruta por categoria", 13, C["ink"], "700"),
        f'<line x1="336" y1="46" x2="336" y2="{h - 18}" stroke="{C["border"]}" stroke-width="1"/>',
        text_el(20, 52, "Concentração Pareto 2025 (200 produtos)", 11, C["ink2"], "600"),
        text_el(354, 52, "Margem bruta % por categoria (2025)", 11, C["ink2"], "600"),
    ]

    # Esquerda: Pareto A/B/C
    classes = [
        ("Classe A", abc["classe_A"]["contagem"], abc["classe_A"]["pct_faturamento"], abc["classe_A"]["faturamento"], C["marca"]),
        ("Classe B", abc["classe_B"]["contagem"], abc["classe_B"]["pct_faturamento"], abc["classe_B"]["faturamento"], C["sec"]),
        ("Classe C*", abc["classe_C"]["contagem"] + 1, abc["classe_C"]["pct_faturamento"], abc["classe_C"]["faturamento"], C["ink3"]),
    ]
    pad_l, pad_b, ch, cw = 46, 52, 185, 268
    pad_t = 70

    def sy(p: float) -> float:
        return pad_t + ch * (1.0 - p / 100.0)

    for p in [0, 25, 50, 75, 100]:
        yy = sy(p)
        body.append(f'<line x1="{pad_l}" y1="{yy:.1f}" x2="{pad_l + cw}" y2="{yy:.1f}" stroke="{C["border"]}" stroke-width="1"/>')
        body.append(text_el(pad_l - 6, yy + 3.5, f"{p}%", 9.5, C["ink3"], anchor="end"))

    cum = 0.0
    pts = []
    for idx, (lbl, qtd, pct, fat, cor) in enumerate(classes):
        cx = pad_l + (idx + 0.5) * (cw / 3)
        bw = 54
        by = sy(pct)
        bh = pad_t + ch - by
        body.append(f'<rect x="{cx - bw / 2:.1f}" y="{by:.1f}" width="{bw}" height="{bh:.1f}" rx="4" fill="{cor}"/>')
        if idx == 0:
            body.append(text_el(cx, by + 18, f"{fmt_br(pct, 1)}%", 10, "#FFFFFF", "700", "middle"))
        elif idx == 1:
            body.append(text_el(cx, by + 17, f"{fmt_br(pct, 1)}%", 9.8, C["ink"], "700", "middle"))
        else:
            body.append(text_el(cx, by - 5, f"{fmt_br(pct, 1)}%", 9.8, C["ink2"], "700", "middle"))
        body.append(text_el(cx, pad_t + ch + 16, lbl, 10.5, C["ink"], "700", "middle"))
        body.append(text_el(cx, pad_t + ch + 30, f"{qtd} itens · {fmt_br(fat / 1e6, 2)} mi", 9, C["ink2"], anchor="middle"))
        cum += pct
        pts.append((cx, sy(cum), cum))

    body.append(f'<polyline fill="none" stroke="{C["ink"]}" stroke-width="2" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y, _ in pts)}"/>')
    for idx, (x, y, c_val) in enumerate(pts):
        body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{C["ink"]}"/>')
        dx, dy, anch = (0, -9, "middle") if idx < 2 else (0, -8, "middle")
        body.append(text_el(x + dx, y + dy, f"{fmt_br(c_val, 1)}%", 9, C["ink"], "700", anch))
    body.append(text_el(20, h - 10, "*102 com venda + 1 sem giro em 2025", 8.8, C["ink3"]))

    # Direita: Margem por categoria
    x_bar = 478
    w_bar = 212
    for i, (cat, info) in enumerate(cats):
        m = info["margem_bruta_pct"]
        y = 72 + i * 28.5
        destaque = cat == "Higiene e Limpeza"
        cor = C["ruim"] if destaque else (C["bom"] if m >= 30 else C["marca"])
        body.append(text_el(354, y + 13, cat, 10, C["ruim"] if destaque else C["ink"], "700" if destaque else "400"))
        body.append(f'<rect x="{x_bar}" y="{y + 3:.1f}" width="{w_bar}" height="14" rx="3" fill="{C["canvas"]}"/>')
        bw = w_bar * (m / 40.0)
        body.append(f'<rect x="{x_bar}" y="{y + 3:.1f}" width="{bw:.1f}" height="14" rx="3" fill="{cor}"/>')
        body.append(text_el(x_bar + bw + 6, y + 13, f"{fmt_br(m, 1)}%", 10, cor, "700"))
    body.append(text_el(354, h - 10, "Higiene e Limpeza caiu ~7 p.p. no ano por escalada de descontos", 9, C["ruim"], "600"))

    salvar_svg("03_curva_abc_produtos.svg", svg_wrap(w, h, body))


def g04_curva_abc_clientes(d: dict) -> None:
    w, h = 760, 290
    gab = d["gab"]
    abc = gab["curva_abc_clientes_2025"]
    tot_2025 = gab["resumo_anual"]["2025"]["faturamento"]
    cli_map = {r["id_cliente"]: r for r in d["clientes"]}
    top5 = sorted(d["fat_cli_2025"].items(), key=lambda x: x[1], reverse=True)[:5]

    body = [
        text_el(20, 26, "Curva ABC de clientes e concentração nos 5 maiores compradores (2025)", 13, C["ink"], "700"),
        f'<line x1="336" y1="46" x2="336" y2="{h - 18}" stroke="{C["border"]}" stroke-width="1"/>',
        text_el(20, 52, "Distribuição ABC (300 clientes ativos)", 11, C["ink2"], "600"),
        text_el(354, 52, "Top 5 clientes concentram 31,0% do faturamento", 11, C["ink2"], "600"),
    ]

    rows_abc = [
        ("Classe A", abc["classe_A"]["contagem"], abc["classe_A"]["pct_faturamento"], abc["classe_A"]["faturamento"], C["marca"]),
        ("Classe B", abc["classe_B"]["contagem"], abc["classe_B"]["pct_faturamento"], abc["classe_B"]["faturamento"], C["sec"]),
        ("Classe C", abc["classe_C"]["contagem"], abc["classe_C"]["pct_faturamento"], abc["classe_C"]["faturamento"], C["ink3"]),
    ]
    for idx, (lbl, qtd, pct, fat, cor) in enumerate(rows_abc):
        y = 76 + idx * 62
        body.append(text_el(20, y + 12, f"{lbl} ({qtd} clientes · {fmt_br(qtd / 300 * 100, 1)}% da base)", 10.5, C["ink"], "700"))
        body.append(text_el(316, y + 12, f"{fmt_br(pct, 2)}% · R$ {fmt_br(fat / 1e6, 2)} mi", 10, C["ink2"], "600", "end"))
        body.append(f'<rect x="20" y="{y + 20}" width="296" height="16" rx="4" fill="{C["canvas"]}"/>')
        bw = 296 * (pct / 100.0)
        body.append(f'<rect x="20" y="{y + 20}" width="{bw:.1f}" height="16" rx="4" fill="{cor}"/>')

    # Direita: Top 5 clientes
    x_bar = 545
    w_bar = 140
    for i, (cid, val) in enumerate(top5):
        c = cli_map[cid]
        pct = val / tot_2025 * 100.0
        y = 76 + i * 38
        nome_curto = c["cliente"] if len(c["cliente"]) <= 27 else c["cliente"][:25] + "…"
        body.append(text_el(354, y + 11, f"{i + 1}. {nome_curto}", 10, C["ink"], "700"))
        body.append(text_el(354, y + 24, f"{c['regional']} · {c['segmento']}", 9, C["ink3"]))
        body.append(f'<rect x="{x_bar}" y="{y + 4}" width="{w_bar}" height="14" rx="3" fill="{C["canvas"]}"/>')
        bw = w_bar * (pct / 10.0)
        body.append(f'<rect x="{x_bar}" y="{y + 4}" width="{bw:.1f}" height="14" rx="3" fill="{C["marca"]}"/>')
        body.append(text_el(x_bar + bw + 6, y + 15, f"{fmt_br(pct, 1)}%", 10, C["marca"], "700"))

    salvar_svg("04_curva_abc_clientes.svg", svg_wrap(w, h, body))


def g05_funil_crm_canais(d: dict) -> None:
    w, h = 760, 320
    fun = d["gab"]["funil_crm_2025"]
    etapas = [
        ("Prospecção", fun["etapas"]["Prospecção"], None),
        ("Qualificação", fun["etapas"]["Qualificação"], fun["etapas"]["Qualificação"] / fun["etapas"]["Prospecção"] * 100),
        ("Proposta", fun["etapas"]["Proposta"], fun["etapas"]["Proposta"] / fun["etapas"]["Qualificação"] * 100),
        ("Negociação", fun["etapas"]["Negociação"], fun["etapas"]["Negociação"] / fun["etapas"]["Proposta"] * 100),
        ("Fechado ganho", fun["etapas"]["Fechado ganho"], fun["etapas"]["Fechado ganho"] / fun["etapas"]["Negociação"] * 100),
    ]
    canais = sorted(fun["por_canal"].items(), key=lambda kv: kv[1]["conversao_pct"], reverse=True)

    body = [
        text_el(20, 26, "Funil comercial CRM e eficiência por canal de aquisição (2025)", 13, C["ink"], "700"),
        f'<line x1="392" y1="46" x2="392" y2="{h - 18}" stroke="{C["border"]}" stroke-width="1"/>',
        text_el(20, 52, "Funil de oportunidades (conversão global: 18,4%)", 11, C["ink2"], "600"),
        text_el(410, 52, "Conversão % vs CAC (R$) por canal", 11, C["ink2"], "600"),
    ]

    # Esquerda: Funil centralizado
    cx = 210
    max_w = 240
    for i, (nome, qtd, passo) in enumerate(etapas):
        y = 74 + i * 44
        bw = max_w * (qtd / 1480.0)
        bw = max(bw, 56)
        gargalo = nome == "Proposta"
        cor = C["ruim"] if gargalo else (C["bom"] if nome == "Fechado ganho" else C["marca"])
        body.append(text_el(20, y + 19, nome, 10.5, C["ruim"] if gargalo else C["ink"], "700" if gargalo or nome == "Fechado ganho" else "600"))
        body.append(f'<rect x="{cx - bw / 2 + 40:.1f}" y="{y + 2}" width="{bw:.1f}" height="24" rx="4" fill="{cor}"/>')
        body.append(text_el(cx + 40, y + 18, fmt_br(qtd, 0), 10.5, "#FFFFFF", "700", "middle"))
        if passo is not None:
            nota = f"({fmt_br(passo, 1)}%)"
            if gargalo:
                nota = f"Gargalo: {fmt_br(passo, 1)}%"
            body.append(text_el(cx + 40 + bw / 2 + 8, y + 18, nota, 9.5, C["ruim"] if gargalo else C["ink2"], "700" if gargalo else "400"))

    body.append(text_el(20, h - 12, "Maior perda no funil: Qualificação → Proposta (-42,9% / 390 oportunidades)", 9, C["ruim"], "600"))

    # Direita: Canais (Conversão e CAC)
    for i, (canal, info) in enumerate(canais):
        y = 78 + i * 56
        conv = info["conversao_pct"]
        cac = info["cac"]
        cor = C["bom"] if canal == "Indicação" else (C["ruim"] if canal == "Prospecção ativa" else C["marca"])
        body.append(text_el(410, y + 12, canal, 10.5, C["ink"], "700"))
        body.append(text_el(740, y + 12, f"Conv. {fmt_br(conv, 1)}% · CAC R$ {fmt_br(cac, 0)}", 10, cor, "700", "end"))
        body.append(f'<rect x="410" y="{y + 20}" width="330" height="14" rx="3" fill="{C["canvas"]}"/>')
        bw = 330 * (conv / 35.0)
        body.append(f'<rect x="410" y="{y + 20}" width="{bw:.1f}" height="14" rx="3" fill="{cor}"/>')

    salvar_svg("05_funil_crm_canais.svg", svg_wrap(w, h, body))


def g06_cobertura_estoque(d: dict) -> None:
    w, h = 760, 295
    cob_cats = sorted(d["gab"]["estoque_31_12_2025"]["cobertura_media_por_categoria"].items(), key=lambda kv: kv[1])
    media_geral = d["gab"]["estoque_31_12_2025"]["cobertura_media_dias"]

    body = [
        text_el(20, 26, "Cobertura média de estoque por categoria em 31/12/2025 (dias)", 13, C["ink"], "700"),
        f'<rect x="480" y="16" width="10" height="10" rx="2" fill="{C["ruim"]}"/>',
        text_el(495, 25, "Ruptura <7d", 9.5, C["ink2"]),
        f'<rect x="572" y="16" width="10" height="10" rx="2" fill="{C["marca"]}"/>',
        text_el(587, 25, "Normal", 9.5, C["ink2"]),
        f'<rect x="638" y="16" width="10" height="10" rx="2" fill="{C["atencao"]}"/>',
        text_el(653, 25, "Excesso >120d", 9.5, C["ink2"]),
    ]

    x_bar = 154
    w_bar = 520
    max_d = 160.0
    x_med = x_bar + w_bar * (media_geral / max_d)
    x_120 = x_bar + w_bar * (120.0 / max_d)
    body.append(f'<line x1="{x_med:.1f}" y1="46" x2="{x_med:.1f}" y2="{h - 28}" stroke="{C["ink"]}" stroke-width="1.3" stroke-dasharray="4,3"/>')
    body.append(text_el(x_med, h - 12, f"Média: {fmt_br(media_geral, 1)} d", 9.5, C["ink"], "600", "middle"))
    body.append(f'<line x1="{x_120:.1f}" y1="46" x2="{x_120:.1f}" y2="{h - 28}" stroke="{C["atencao"]}" stroke-width="1" stroke-dasharray="2,3"/>')
    body.append(text_el(x_120, h - 12, "120 d", 9.5, C["atencao"], "600", "middle"))

    for i, (cat, dias) in enumerate(cob_cats):
        y = 54 + i * 26.5
        cor = C["ruim"] if dias < 7 else (C["atencao"] if dias > 120 else C["marca"])
        body.append(text_el(20, y + 13, cat, 10.5, C["ink"], "700" if dias < 7 or dias > 120 else "400"))
        body.append(f'<rect x="{x_bar}" y="{y + 3:.1f}" width="{w_bar}" height="15" rx="3" fill="{C["canvas"]}"/>')
        bw = max(6.0, w_bar * (dias / max_d))
        body.append(f'<rect x="{x_bar}" y="{y + 3:.1f}" width="{bw:.1f}" height="15" rx="3" fill="{cor}"/>')
        body.append(text_el(x_bar + bw + 8, y + 14, f"{fmt_br(dias, 1)} dias", 10, cor, "700"))

    salvar_svg("06_cobertura_estoque.svg", svg_wrap(w, h, body))


def main() -> None:
    d = carregar_dados()
    g01_vendas_mensais_q4(d)
    g02_regionais_vendedores(d)
    g03_curva_abc_produtos(d)
    g04_curva_abc_clientes(d)
    g05_funil_crm_canais(d)
    g06_cobertura_estoque(d)
    print("6 graficos SVG gerados em", os.path.normpath(OUT_DIR))


if __name__ == "__main__":
    main()
