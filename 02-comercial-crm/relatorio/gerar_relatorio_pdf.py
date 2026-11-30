"""Gera o Relatório Executivo Q4 2025 do Projeto 2 (Vértice Distribuidora) via DesignCraft CLI.

Cria `Relatorio_Executivo_Q4.designcraft` e exporta `Relatorio_Executivo_Q4.pdf` (10 páginas A4 retrato),
lendo os números diretamente de `../dados/csv/*.csv`, `../dados/gabarito.json` e os gráficos de `graficos/*.svg`.

Uso: python -I -B -X utf8 gerar_relatorio_pdf.py
"""
from __future__ import annotations

import csv
import json
import os
import subprocess
from collections import defaultdict

AQUI = os.path.dirname(os.path.abspath(__file__))
DADOS_DIR = os.path.join(AQUI, "..", "dados")
CSV_DIR = os.path.join(DADOS_DIR, "csv")
GRAF_DIR = os.path.join(AQUI, "graficos")

DESIGNCRAFT_CLI = os.path.expandvars(
    r"%USERPROFILE%\AppData\Local\Programs\DesignCraft\0.6.0\designcraft-0.6.0-windows-x64-portable\designcraft-cli.exe"
)
PDFCRAFT_CLI = os.path.expandvars(
    r"%USERPROFILE%\AppData\Local\Programs\PdfCraft\0.7.1\pdfcraft-0.7.1-windows-x64-portable\pdfcraft-cli.exe"
)

W, H = 595.28, 841.89
ML, MR = 38.0, 38.0
CW = W - ML - MR  # 519.28 pt
FONT = "Segoe UI"


def fmt_br(val: float, dec: int = 1) -> str:
    return f"{val:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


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
    q4_fat_calc = 0.0
    q4_custo_calc = 0.0
    q4_pedidos: set[str] = set()
    for r in vendas:
        if r["data"].startswith("2025-"):
            vl = float(r["valor_liquido"])
            ct = float(r["custo_total"])
            fat_prod_2025[r["id_produto"]] += vl
            fat_cli_2025[r["id_cliente"]] += vl
            if r["data"][:7] in ("2025-10", "2025-11", "2025-12"):
                q4_fat_calc += vl
                q4_custo_calc += ct
                q4_pedidos.add(r["id_pedido"])

    q4_margem_pct = (q4_fat_calc - q4_custo_calc) / q4_fat_calc * 100.0
    q4_num_pedidos = len(q4_pedidos)
    q4_ticket = q4_fat_calc / q4_num_pedidos

    tot_2025 = sum(fat_prod_2025.values())
    prod_map = {r["id_produto"]: r for r in produtos}
    cli_map = {r["id_cliente"]: r for r in clientes}

    ordered_p = sorted(prod_map.keys(), key=lambda p: fat_prod_2025.get(p, 0.0), reverse=True)
    cum = 0.0
    cls_p = {}
    for p in ordered_p:
        cls_p[p] = "A" if cum / tot_2025 < 0.80 else ("B" if cum / tot_2025 < 0.95 else "C")
        cum += fat_prod_2025.get(p, 0.0)

    ruptura_itens = [
        r for r in estoque if cls_p[r["id_produto"]] == "A" and float(r["cobertura_dias"]) < 7.0
    ]
    ruptura_itens.sort(key=lambda r: float(r["cobertura_dias"]))
    excesso_pareto = [
        r for r in estoque if cls_p[r["id_produto"]] == "C" and float(r["cobertura_dias"]) > 120.0
    ]

    top5_cli = sorted(fat_cli_2025.items(), key=lambda x: x[1], reverse=True)[:5]

    return {
        "gab": gab,
        "metas_mes_2025": metas_mes_2025,
        "reg_meta_2025": reg_meta_2025,
        "prod_map": prod_map,
        "cli_map": cli_map,
        "tot_2025": tot_2025,
        "ruptura_itens": ruptura_itens,
        "excesso_pareto_n": len(excesso_pareto),
        "top5_cli": top5_cli,
        "q4_margem_pct": q4_margem_pct,
        "q4_pedidos": q4_num_pedidos,
        "q4_ticket": q4_ticket,
    }


class DocBuilder:
    def __init__(self) -> None:
        self.cmds: list[dict] = []

    def add(self, command: str, params: dict | None = None) -> None:
        self.cmds.append({"command": command, "params": params or {}})

    def init_doc(self, pages: int = 10) -> None:
        self.add("file.new", {
            "preset": "A4",
            "pages": pages,
            "facingPages": False,
            "margins": {"top": 36, "bottom": 36, "inside": 38, "outside": 38},
            "title": "Relatório de Performance Comercial & BI — Q4 2025",
        })
        swatches = [
            ("Canvas", "#F4F6FA"),
            ("Branco", "#FFFFFF"),
            ("Zebra", "#F7F9FC"),
            ("Borda", "#E2E7EF"),
            ("Side", "#18213A"),
            ("Texto", "#111A2E"),
            ("Texto2", "#4B5A72"),
            ("Texto3", "#8A97AB"),
            ("Marca", "#4453D3"),
            ("Secundario", "#A8B1F0"),
            ("Bom", "#1E9468"),
            ("Ruim", "#C8455A"),
            ("Atencao", "#B87A14"),
        ]
        for nome, hex_cor in swatches:
            self.add("swatch.create", {"name": nome, "color": hex_cor})

    def rect(self, spread: int, x: float, y: float, w: float, h: float,
             fill: str | None = None, stroke: str | None = None,
             stroke_w: float = 0.75, radius: float = 0.0) -> None:
        self.add("frame.create", {
            "spread": spread,
            "rect": [round(x, 2), round(y, 2), round(x + w, 2), round(y + h, 2)],
            "shape": "rectangle",
            "content": "unassigned",
        })
        if fill:
            self.add("object.fill", {"swatch": fill})
        if stroke:
            self.add("object.stroke", {"swatch": stroke, "weight": stroke_w})
        else:
            self.add("object.stroke", {"swatch": "[None]", "weight": 0})
        if radius > 0:
            self.add("object.cornerOptions", {"shape": "rounded", "size": radius})

    def text(self, spread: int, x: float, y: float, w: float, h: float,
             txt: str, size: float = 10, style: str = "Regular",
             color: str = "Texto", align: str = "left",
             leading: float | None = None, vj: str = "top",
             inset: list[float] | float = 0) -> None:
        self.add("frame.create", {
            "spread": spread,
            "rect": [round(x, 2), round(y, 2), round(x + w, 2), round(y + h, 2)],
            "content": "text",
            "text": txt,
            "caret": True,
        })
        self.add("text.move", {"dir": "storyStart"})
        self.add("text.move", {"dir": "storyEnd", "extend": True})
        attrs: dict = {
            "fontFamily": FONT,
            "fontStyle": style,
            "size": size,
            "fill": color,
        }
        if leading is not None:
            attrs["leading"] = {"kind": "points", "value": leading}
        self.add("type.char", {"attrs": attrs})
        if align != "left":
            self.add("type.para", {"attrs": {"align": align}})
        self.add("text.exitToFrame", {})
        if inset or vj != "top":
            self.add("object.textFrameOptions", {"inset": inset, "verticalJustification": vj})

    def svg(self, spread: int, x: float, y: float, w: float, h: float, svg_name: str) -> None:
        p = os.path.join(GRAF_DIR, svg_name).replace("\\", "/")
        self.add("frame.create", {
            "spread": spread,
            "rect": [round(x, 2), round(y, 2), round(x + w, 2), round(y + h, 2)],
            "content": "graphic",
        })
        self.add("object.stroke", {"swatch": "[None]", "weight": 0})
        self.add("file.place", {"path": p})
        self.add("object.fit", {"mode": "fitProportionally"})

    def header_footer(self, spread: int, secao: str, titulo: str, subtitulo: str) -> float:
        # Fundo sutil de topo + faixa marca
        self.rect(spread, 0, 0, W, 6, fill="Marca")
        self.text(spread, ML, 22, CW - 110, 14, f"VÉRTICE DISTRIBUIDORA · {secao.upper()}",
                  size=7.5, style="Bold", color="Marca")
        self.text(spread, W - MR - 105, 22, 105, 14, "Q4 2025 · BI COMERCIAL",
                  size=7.5, style="Semibold", color="Texto3", align="right")
        self.text(spread, ML, 36, CW, 24, titulo, size=17, style="Bold", color="Texto")
        self.text(spread, ML, 59, CW, 16, subtitulo, size=9.5, style="Regular", color="Texto2")
        self.rect(spread, ML, 78, CW, 1, fill="Borda")

        # Rodapé
        self.rect(spread, ML, H - 36, CW, 0.75, fill="Borda")
        self.text(spread, ML, H - 28, 320, 14,
                  "Empresa fictícia · dados sintéticos · Henry Santos | Power BI & Data Design",
                  size=7.5, style="Regular", color="Texto3")
        self.text(spread, W - MR - 80, H - 28, 80, 14, f"Página {spread + 1} de 10",
                  size=7.5, style="Semibold", color="Texto2", align="right")
        return 90.0

    def kpi_card(self, spread: int, x: float, y: float, w: float, h: float,
                 rotulo: str, valor: str, detalhe: str, cor_barra: str = "Marca",
                 cor_valor: str = "Texto") -> None:
        self.rect(spread, x, y, w, h, fill="Branco", stroke="Borda", stroke_w=0.75, radius=5)
        self.rect(spread, x, y, w, 3.5, fill=cor_barra)
        self.text(spread, x + 8, y + 10, w - 16, 12, rotulo.upper(), size=7.0, style="Bold", color="Texto2")
        self.text(spread, x + 8, y + 25, w - 16, 20, valor, size=12.4, style="Bold", color=cor_valor)
        self.text(spread, x + 8, y + 48, w - 16, 24, detalhe, size=7.7, style="Regular", color="Texto2", leading=10)

    def draw_table(self, spread: int, x: float, y: float, w: float,
                   cols: list[tuple[str, float, str]], rows: list[list[tuple[str, str]]],
                   row_h: float = 19.0, head_h: float = 21.0, font_size: float = 8.3) -> float:
        # Cabeçalho
        self.rect(spread, x, y, w, head_h, fill="Side", radius=0)
        cx = x
        for titulo, cw, align in cols:
            self.text(spread, cx + 6, y + 4, cw - 12, head_h - 6, titulo,
                      size=font_size - 0.3, style="Bold", color="Branco", align=align, vj="center")
            cx += cw
        cy = y + head_h
        for r_idx, row in enumerate(rows):
            bg = "Branco" if r_idx % 2 == 0 else "Zebra"
            self.rect(spread, x, cy, w, row_h, fill=bg)
            self.rect(spread, x, cy + row_h - 0.5, w, 0.5, fill="Borda")
            cx = x
            for c_idx, (_, cw, align) in enumerate(cols):
                txt, cor = row[c_idx]
                st = "Bold" if cor != "Texto" else "Regular"
                self.text(spread, cx + 6, cy + 3, cw - 12, row_h - 5, txt,
                          size=font_size, style=st, color=cor, align=align, vj="center")
                cx += cw
            cy += row_h
        return cy

    def callout(self, spread: int, x: float, y: float, w: float, h: float,
                titulo: str, corpo: str, cor_barra: str = "Marca", bg: str = "Canvas") -> None:
        self.rect(spread, x, y, w, h, fill=bg, stroke="Borda", stroke_w=0.6, radius=4)
        self.rect(spread, x, y, 3.5, h, fill=cor_barra)
        self.text(spread, x + 12, y + 8, w - 20, 15, titulo, size=9.5, style="Bold", color="Texto")
        self.text(spread, x + 12, y + 24, w - 20, h - 30, corpo, size=8.6, style="Regular", color="Texto2", leading=12)


def montar_relatorio(d: dict) -> list[dict]:
    doc = DocBuilder()
    doc.init_doc(10)
    gab = d["gab"]
    res25 = gab["resumo_anual"]["2025"]
    res24 = gab["resumo_anual"]["2024"]
    q4_25 = sum(gab["faturamento_mensal_2025"][k] for k in ["2025-10", "2025-11", "2025-12"])
    q4_24 = sum(gab["faturamento_mensal_2024"][k] for k in ["2024-10", "2024-11", "2024-12"])
    q4_meta = sum(d["metas_mes_2025"][k] for k in ["2025-10", "2025-11", "2025-12"])

    # ---------------- PÁGINA 1: CAPA ----------------
    p = 0
    doc.rect(p, 0, 0, W, H, fill="Canvas")
    doc.rect(p, 0, 0, 18, H, fill="Side")
    doc.rect(p, 18, 0, 6, H, fill="Marca")
    doc.rect(p, 56, 70, 96, 22, fill="Marca", radius=3)
    doc.text(p, 56, 74, 96, 15, "PORTFÓLIO BI", size=8.5, style="Bold", color="Branco", align="center")

    doc.text(p, 56, 128, 480, 18, "VÉRTICE DISTRIBUIDORA · EXERCÍCIO 2025", size=10.5, style="Bold", color="Marca")
    doc.text(p, 56, 158, 485, 110, "Relatório de Performance\nComercial & BI — Q4 2025",
             size=30, style="Bold", color="Texto", leading=36)
    doc.text(p, 56, 256, 465, 50,
             "Análise executiva do fechamento do 4º trimestre e consolidado anual: faturamento × meta, desempenho regional, Curva ABC de produtos e clientes, funil CRM e saúde de estoques.",
             size=11.5, style="Regular", color="Texto2", leading=16.5)

    # Quadro de destaques na capa
    doc.rect(p, 56, 344, 480, 178, fill="Branco", stroke="Borda", stroke_w=0.8, radius=8)
    doc.rect(p, 56, 344, 480, 4, fill="Marca")
    doc.text(p, 76, 362, 440, 16, "NÚMEROS-CHAVE DO FECHAMENTO", size=8.5, style="Bold", color="Texto3")

    capa_stats = [
        ("Faturamento 2025", f"R$ {fmt_br(res25['faturamento'] / 1e6, 2)} mi", f"+{fmt_br((res25['faturamento'] / res24['faturamento'] - 1) * 100, 1)}% vs 2024"),
        ("Recorde Q4 2025", f"R$ {fmt_br(q4_25 / 1e6, 2)} mi", f"+{fmt_br((q4_25 / q4_24 - 1) * 100, 1)}% vs Q4/24"),
        ("Margem Bruta", f"{fmt_br(res25['margem_bruta_pct'], 2)}%", "pressão em Higiene (-7 p.p.)"),
        ("Conversão Funil", f"{fmt_br(gab['funil_crm_2025']['conversao_global_pct'], 1)}%", "272 ganhos de 1.480 ops."),
    ]
    for idx, (lbl, val, sub) in enumerate(capa_stats):
        col_i = idx % 2
        row_i = idx // 2
        kx = 76 + col_i * 225
        ky = 388 + row_i * 64
        doc.text(p, kx, ky, 210, 14, lbl, size=9, style="Semibold", color="Texto2")
        doc.text(p, kx, ky + 16, 210, 24, val, size=18, style="Bold", color="Marca" if idx < 2 else "Texto")
        doc.text(p, kx, ky + 41, 210, 14, sub, size=8.5, style="Regular", color="Texto3")

    # Rodapé de capa
    doc.rect(p, 56, H - 115, 480, 1, fill="Borda")
    doc.text(p, 56, H - 96, 340, 18, "Henry Santos | Power BI & Data Design", size=11, style="Bold", color="Texto")
    doc.text(p, 56, H - 76, 380, 16, "Data de referência: 31/12/2025 · Paridade integral com Excel e Power BI",
             size=9, style="Regular", color="Texto2")
    doc.text(p, 56, H - 56, 380, 14, "Empresa fictícia · dados sintéticos (semente 20251231)",
             size=8.5, style="Semibold", color="Texto3")

    # ---------------- PÁGINA 2: SUMÁRIO EXECUTIVO ----------------
    p = 1
    y = doc.header_footer(p, "Sumário Executivo", "Visão geral de resultados — 2025 e Q4",
                          "Síntese dos 5 indicadores principais e das 3 mensagens estratégicas para a diretoria")
    cw5 = (CW - 4 * 8) / 5
    kpis2 = [
        ("Faturamento 2025", f"R$ {fmt_br(res25['faturamento'] / 1e6, 2)} mi", f"Q4: R$ {fmt_br(q4_25 / 1e6, 2)} mi\n+11,3% YoY", "Marca", "Texto"),
        ("Margem Bruta", f"{fmt_br(res25['margem_bruta_pct'], 2)}%", "-0,85 p.p. vs 2024\n(25,69%)", "Atencao", "Texto"),
        ("Atingimento Meta", f"{fmt_br(res25['atingimento_pct'], 1)}%", f"Meta: R$ {fmt_br(res25['meta'] / 1e6, 2)} mi\n7.860 pedidos", "Marca", "Texto"),
        ("Conversão Funil", f"{fmt_br(gab['funil_crm_2025']['conversao_global_pct'], 1)}%", "272 ganhas / 1.480\nCiclo 24,3 dias", "Bom", "Texto"),
        ("Ruptura Classe A", f"{gab['estoque_31_12_2025']['ruptura_classe_A']['contagem']} itens", "3 sem pedido aberto\nR$ 1,34 mi em risco", "Ruim", "Ruim"),
    ]
    for i, (rot, val, det, cb, cv) in enumerate(kpis2):
        doc.kpi_card(p, ML + i * (cw5 + 8), y, cw5, 76, rot, val, det, cb, cv)

    y += 94
    doc.text(p, ML, y, CW, 18, "Três mensagens-chave do trimestre", size=12, style="Bold", color="Texto")
    y += 24
    msgs = [
        ("1. Crescimento sólido com pico no Q4, mas erosão pontual de margem em Higiene e Limpeza",
         "A Vértice encerrou 2025 com R$ 32,40 mi (+11,3% sobre 2024), impulsionada pelo 4º trimestre recorde de R$ 9,80 mi (30,2% do faturamento anual). Entretanto, descontos crescentes na categoria Higiene e Limpeza (de ~6% em jan para ~21% em dez) derrubaram a margem da categoria em ~7 p.p. e reduziram a margem global de 25,69% para 24,84%.",
         "Marca"),
        ("2. Desempenho desigual entre regionais e gargalo comercial na passagem para Proposta",
         "O Sudeste superou a meta anual (108,3%) puxado por Rafael Torres (128,3%), Camila Duarte (107,1%) e Lucas Ferraz (102,2%), enquanto a regional Norte fechou em 80,95% (Larissa Nunes 78,2% e Patrícia Lima 80,2%). No CRM, 42,9% das oportunidades qualificadas não avançam para proposta (passagem de 57,1%), tornando a qualificação o maior ponto de alavancagem comercial.",
         "Atencao"),
        ("3. Risco imediato de ruptura em itens Classe A contrasta com capital imobilizado na Classe C",
         "Em 31/12/2025, 9 produtos da Classe A estavam abaixo de 7 dias de cobertura (4 em Laticínios), colocando R$ 1,34 mi de receita em risco nos próximos 30 dias — sendo 3 itens sem pedido de compra aberto (Iogurte natural 170 g, Leite integral 1 L e Queijo mussarela 500 g). Em paralelo, itens Classe C acima de 120 dias imobilizam capital de giro.",
         "Ruim"),
    ]
    for titulo_m, corpo_m, cor_m in msgs:
        doc.callout(p, ML, y, CW, 92, titulo_m, corpo_m, cor_barra=cor_m, bg="Branco")
        y += 104

    y += 6
    doc.text(p, ML, y, CW, 18, "Quadro consolidado: 2024 × 2025 × Q4 2025", size=11.5, style="Bold", color="Texto")
    y += 22
    doc.draw_table(p, ML, y, CW,
        cols=[("Indicador", 219.28, "left"), ("2024", 100, "right"), ("2025", 100, "right"), ("Q4 2025", 100, "right")],
        rows=[
            [("Faturamento líquido (R$ mi)", "Texto"), (fmt_br(res24["faturamento"] / 1e6, 2), "Texto"), (fmt_br(res25["faturamento"] / 1e6, 2), "Marca"), (fmt_br(q4_25 / 1e6, 2), "Marca")],
            [("Meta planejada (R$ mi)", "Texto"), (fmt_br(res24["meta"] / 1e6, 2), "Texto"), (fmt_br(res25["meta"] / 1e6, 2), "Texto"), (fmt_br(q4_meta / 1e6, 2), "Texto")],
            [("Atingimento da meta (%)", "Texto"), (f"{fmt_br(res24['atingimento_pct'], 1)}%", "Texto"), (f"{fmt_br(res25['atingimento_pct'], 1)}%", "Texto"), (f"{fmt_br(q4_25 / q4_meta * 100, 1)}%", "Texto")],
            [("Margem bruta (%)", "Texto"), (f"{fmt_br(res24['margem_bruta_pct'], 2)}%", "Bom"), (f"{fmt_br(res25['margem_bruta_pct'], 2)}%", "Atencao"), (f"{fmt_br(d['q4_margem_pct'], 2)}%", "Atencao")],
            [("Pedidos únicos", "Texto"), (fmt_br(res24["pedidos"], 0), "Texto"), (fmt_br(res25["pedidos"], 0), "Texto"), (fmt_br(d["q4_pedidos"], 0), "Texto")],
            [("Ticket médio (R$)", "Texto"), (f"R$ {fmt_br(res24['ticket_medio'], 2)}", "Texto"), (f"R$ {fmt_br(res25['ticket_medio'], 2)}", "Texto"), (f"R$ {fmt_br(d['q4_ticket'], 2)}", "Texto")],
        ],
        row_h=20, head_h=22, font_size=8.6,
    )

    # ---------------- PÁGINA 3: VENDAS Q4 × META × Q4/2024 ----------------
    p = 2
    y = doc.header_footer(p, "Desempenho de Vendas", "Vendas do 4º trimestre × meta × Q4/2024",
                          "Evolução mensal da receita, sazonalidade de fim de ano e compressão de margem por descontos")
    doc.svg(p, ML, y, CW, 212, "01_vendas_mensais_q4.svg")
    y += 224

    doc.text(p, ML, y, CW, 16, "Detalhamento mensal do Q4 2025 vs meta e Q4 2024", size=11, style="Bold", color="Texto")
    y += 20
    q4_rows = []
    for m_num, m_nome in [(10, "Outubro"), (11, "Novembro"), (12, "Dezembro")]:
        k25, k24 = f"2025-{m_num:02d}", f"2024-{m_num:02d}"
        f25 = gab["faturamento_mensal_2025"][k25]
        f24 = gab["faturamento_mensal_2024"][k24]
        mt = d["metas_mes_2025"][k25]
        yoy = (f25 / f24 - 1) * 100
        at = f25 / mt * 100
        q4_rows.append([
            (m_nome, "Texto"),
            (f"R$ {fmt_br(f24 / 1e6, 2)} mi", "Texto2"),
            (f"R$ {fmt_br(f25 / 1e6, 2)} mi", "Marca"),
            (f"R$ {fmt_br(mt / 1e6, 2)} mi", "Texto"),
            (f"{fmt_br(at, 1)}%", "Atencao" if at < 97 else "Bom"),
            (f"+{fmt_br(yoy, 1)}%", "Bom"),
        ])
    q4_rows.append([
        ("Total Q4", "Texto"),
        (f"R$ {fmt_br(q4_24 / 1e6, 2)} mi", "Texto"),
        (f"R$ {fmt_br(q4_25 / 1e6, 2)} mi", "Marca"),
        (f"R$ {fmt_br(q4_meta / 1e6, 2)} mi", "Texto"),
        (f"{fmt_br(q4_25 / q4_meta * 100, 1)}%", "Texto"),
        (f"+{fmt_br((q4_25 / q4_24 - 1) * 100, 1)}%", "Bom"),
    ])
    y = doc.draw_table(p, ML, y, CW,
        cols=[("Mês", 95, "left"), ("Q4 2024", 82, "right"), ("Q4 2025", 85, "right"),
              ("Meta 2025", 85, "right"), ("Ating. %", 86, "right"), ("YoY %", 86.28, "right")],
        rows=q4_rows, row_h=21, head_h=22, font_size=8.6,
    )
    y += 18
    doc.callout(p, ML, y, CW, 102, "Leitura de sazonalidade e efeito de descontos",
                "• Pico sazonal confirmado: dezembro alcançou R$ 3,60 mi (+71% acima de fevereiro, R$ 2,10 mi), mantendo o mesmo ganho de +11,3% sobre dez/2024.\n"
                "• Aderência à meta: o Q4 entregou 96,2% da meta trimestral (R$ 9,80 mi vs R$ 10,19 mi), em linha com a média anual.\n"
                "• Alerta de rentabilidade: o crescimento de volume em Higiene e Limpeza veio acompanhado de descontos crescentes ao longo de 2025, exigindo revisão de alçadas de desconto antes do ciclo Q1/2026.",
                cor_barra="Atencao", bg="Canvas")

    # ---------------- PÁGINA 4: REGIONAIS E VENDEDORES ----------------
    p = 3
    y = doc.header_footer(p, "Estrutura Comercial", "Desempenho por regional e equipe de vendas",
                          "Concentração geográfica no Sudeste/Sul e dispersão de atingimento entre 128,3% e 78,2%")
    doc.svg(p, ML, y, CW, 246, "02_regionais_vendedores.svg")
    y += 258

    doc.text(p, ML, y, CW, 16, "Consolidado das 4 regionais em 2025", size=11, style="Bold", color="Texto")
    y += 20
    reg_notes = {
        "Sudeste": ("3 vendedores · líder em volume", "Bom"),
        "Sul": ("3 vendedores · estável", "Texto"),
        "Nordeste": ("3 vendedores · atenção", "Atencao"),
        "Norte": ("3 vendedores · abaixo do piso", "Ruim"),
    }
    reg_rows = []
    for reg, fat in sorted(gab["regional_2025"].items(), key=lambda kv: kv[1], reverse=True):
        mt = d["reg_meta_2025"][reg]
        at = fat / mt * 100
        part = fat / res25["faturamento"] * 100
        nota, cor_n = reg_notes[reg]
        reg_rows.append([
            (reg, "Texto"),
            (f"R$ {fmt_br(fat / 1e6, 2)} mi", "Texto"),
            (f"{fmt_br(part, 1)}%", "Texto2"),
            (f"R$ {fmt_br(mt / 1e6, 2)} mi", "Texto"),
            (f"{fmt_br(at, 1)}%", "Bom" if at >= 100 else ("Ruim" if at < 85 else "Atencao")),
            (nota, cor_n),
        ])
    y = doc.draw_table(p, ML, y, CW,
        cols=[("Regional", 78, "left"), ("Faturamento", 85, "right"), ("Share %", 60, "right"),
              ("Meta", 85, "right"), ("Ating. %", 65, "right"), ("Diagnóstico", 146.28, "left")],
        rows=reg_rows, row_h=21, head_h=22, font_size=8.4,
    )
    y += 16
    doc.callout(p, ML, y, CW, 108, "Destaques individuais e plano de recuperação regional",
                "• Acima da meta: apenas os 3 vendedores do Sudeste bateram 100% da cota — Rafael Torres (128,3%), Camila Duarte (107,1%) e Lucas Ferraz (102,2%).\n"
                "• Faixa intermediária (90%–99%): Sul (Mariana 98,2%, Thiago 95,2%, Gustavo 93,1%) e parte do Nordeste (Juliana 91,1%, André 90,1%).\n"
                "• Regional Norte (80,95%): Fernanda Rocha (84,2%), Patrícia Lima (80,2%) e Larissa Nunes (78,2%) operaram consistentemente abaixo da meta, demandando revisão de carteira, metas regionais e cobertura logística.",
                cor_barra="Marca", bg="Canvas")

    # ---------------- PÁGINA 5: CURVA ABC DE PRODUTOS ----------------
    p = 4
    y = doc.header_footer(p, "Portfólio e Margens", "Curva ABC de produtos e análise de categorias",
                          "Classificação dinâmica Pareto 80/15/5 (200 SKUs) e rentabilidade por linha de produto")
    doc.svg(p, ML, y, CW, 219, "03_curva_abc_produtos.svg")
    y += 230

    doc.text(p, ML, y, CW, 16, "Desempenho das 8 categorias de produtos em 2025", size=11, style="Bold", color="Texto")
    y += 20
    cat_rows = []
    for cat, info in sorted(gab["categorias_2025"].items(), key=lambda kv: kv[1]["faturamento"], reverse=True):
        fat = info["faturamento"]
        mg = info["margem_bruta_pct"]
        share = fat / res25["faturamento"] * 100
        status = ("Margem comprimida", "Ruim") if cat == "Higiene e Limpeza" else (("Alta margem", "Bom") if mg >= 30 else ("Estável", "Texto2"))
        cat_rows.append([
            (cat, "Ruim" if cat == "Higiene e Limpeza" else "Texto"),
            (f"R$ {fmt_br(fat / 1e6, 2)} mi", "Texto"),
            (f"{fmt_br(share, 1)}%", "Texto2"),
            (f"{fmt_br(mg, 2)}%", "Ruim" if cat == "Higiene e Limpeza" else ("Bom" if mg >= 30 else "Texto")),
            status,
        ])
    y = doc.draw_table(p, ML, y, CW,
        cols=[("Categoria", 145, "left"), ("Faturamento 2025", 105, "right"), ("Share %", 70, "right"),
              ("Margem Bruta %", 95, "right"), ("Leitura", 104.28, "left")],
        rows=cat_rows, row_h=19.5, head_h=21, font_size=8.4,
    )
    y += 14
    doc.callout(p, ML, y, CW, 76, "Regra Pareto 80/15/5 aplicada ao mix de produtos",
                "42 SKUs Classe A (21% do catálogo) geram 80,18% do faturamento (R$ 25,98 mi); 55 SKUs Classe B respondem por 14,91%; e 103 SKUs Classe C (102 com venda + 1 sem giro em 2025) representam 4,91%.",
                cor_barra="Marca", bg="Canvas")

    # ---------------- PÁGINA 6: CLIENTES ABC E CONCENTRAÇÃO ----------------
    p = 5
    y = doc.header_footer(p, "Carteira de Clientes", "Curva ABC de clientes e risco de concentração",
                          "Distribuição dos 300 clientes B2B ativos e dependência dos 5 maiores compradores (31,0%)")
    doc.svg(p, ML, y, CW, 198, "04_curva_abc_clientes.svg")
    y += 210

    doc.text(p, ML, y, CW, 16, "Top 5 clientes em 2025 (31,0% da receita total)", size=11, style="Bold", color="Texto")
    y += 20
    top5_rows = []
    for idx, (cid, val) in enumerate(d["top5_cli"], start=1):
        c = d["cli_map"][cid]
        pct = val / d["tot_2025"] * 100
        top5_rows.append([
            (f"{idx}º", "Texto2"),
            (c["cliente"], "Texto"),
            (c["regional"], "Texto2"),
            (c["segmento"], "Texto2"),
            (f"R$ {fmt_br(val / 1e6, 2)} mi", "Marca"),
            (f"{fmt_br(pct, 2)}%", "Texto"),
        ])
    y = doc.draw_table(p, ML, y, CW,
        cols=[("#", 30, "left"), ("Cliente B2B", 185, "left"), ("Regional", 68, "left"),
              ("Segmento", 82, "left"), ("Faturamento", 84, "right"), ("Share %", 70.28, "right")],
        rows=top5_rows, row_h=20, head_h=21, font_size=8.3,
    )
    y += 18

    doc.text(p, ML, y, CW, 16, "Resumo da Curva ABC de clientes", size=11, style="Bold", color="Texto")
    y += 20
    abc_c = gab["curva_abc_clientes_2025"]
    y = doc.draw_table(p, ML, y, CW,
        cols=[("Classe", 85, "left"), ("Clientes", 85, "right"), ("% da Base", 85, "right"),
              ("Faturamento 2025", 132, "right"), ("% do Faturamento", 132.28, "right")],
        rows=[
            [("Classe A", "Marca"), (str(abc_c["classe_A"]["contagem"]), "Texto"), (f"{fmt_br(abc_c['classe_A']['contagem'] / 300 * 100, 1)}%", "Texto2"), (f"R$ {fmt_br(abc_c['classe_A']['faturamento'] / 1e6, 2)} mi", "Texto"), (f"{fmt_br(abc_c['classe_A']['pct_faturamento'], 2)}%", "Marca")],
            [("Classe B", "Texto"), (str(abc_c["classe_B"]["contagem"]), "Texto"), (f"{fmt_br(abc_c['classe_B']['contagem'] / 300 * 100, 1)}%", "Texto2"), (f"R$ {fmt_br(abc_c['classe_B']['faturamento'] / 1e6, 2)} mi", "Texto"), (f"{fmt_br(abc_c['classe_B']['pct_faturamento'], 2)}%", "Texto")],
            [("Classe C", "Texto2"), (str(abc_c["classe_C"]["contagem"]), "Texto"), (f"{fmt_br(abc_c['classe_C']['contagem'] / 300 * 100, 1)}%", "Texto2"), (f"R$ {fmt_br(abc_c['classe_C']['faturamento'] / 1e6, 2)} mi", "Texto"), (f"{fmt_br(abc_c['classe_C']['pct_faturamento'], 2)}%", "Texto")],
        ],
        row_h=20, head_h=21, font_size=8.4,
    )
    y += 16
    doc.callout(p, ML, y, CW, 76, "Gestão de risco na carteira",
                "40 clientes Classe A (13,3% da base) respondem por 80,18% da receita e os 5 maiores somam 31,0% (R$ 10,04 mi), todos concentrados no Sudeste e Sul. A perda de qualquer conta Top 5 requer proteção via SLA de entrega e prevenção de ruptura.",
                cor_barra="Atencao", bg="Canvas")

    # ---------------- PÁGINA 7: FUNIL E CRM ----------------
    p = 6
    y = doc.header_footer(p, "Funil e Aquisição", "Funil comercial CRM e eficiência por canal (2025)",
                          "Conversão por etapa, gargalo Qualificação → Proposta (57,1%), ciclo médio de 24,3 dias e CAC")
    doc.svg(p, ML, y, CW, 219, "05_funil_crm_canais.svg")
    y += 230

    doc.text(p, ML, y, CW, 16, "Taxas de passagem do funil e desempenho por canal de aquisição", size=11, style="Bold", color="Texto")
    y += 20
    et = gab["funil_crm_2025"]["etapas"]
    y = doc.draw_table(p, ML, y, CW,
        cols=[("Etapa do Funil", 145, "left"), ("Oportunidades", 95, "right"),
              ("Passagem etapa anterior", 140, "right"), ("Conversão acumulada", 139.28, "right")],
        rows=[
            [("1. Prospecção", "Texto"), (fmt_br(et["Prospecção"], 0), "Texto"), ("—", "Texto3"), ("100,0%", "Texto2")],
            [("2. Qualificação", "Texto"), (fmt_br(et["Qualificação"], 0), "Texto"), ("61,5%", "Texto"), ("61,5%", "Texto2")],
            [("3. Proposta", "Ruim"), (fmt_br(et["Proposta"], 0), "Ruim"), ("57,1% (maior gargalo)", "Ruim"), ("35,1%", "Texto2")],
            [("4. Negociação", "Texto"), (fmt_br(et["Negociação"], 0), "Texto"), ("63,5%", "Texto"), ("22,3%", "Texto2")],
            [("5. Fechado ganho", "Bom"), (fmt_br(et["Fechado ganho"], 0), "Bom"), ("82,4%", "Bom"), ("18,4%", "Bom")],
        ],
        row_h=19.5, head_h=21, font_size=8.4,
    )
    y += 14

    canal_rows = []
    for canal, info in sorted(gab["funil_crm_2025"]["por_canal"].items(), key=lambda kv: kv[1]["conversao_pct"], reverse=True):
        cor_c = "Bom" if canal == "Indicação" else ("Ruim" if canal == "Prospecção ativa" else "Texto")
        canal_rows.append([
            (canal, cor_c if canal in ("Indicação", "Prospecção ativa") else "Texto"),
            (str(info["oportunidades"]), "Texto"),
            (str(info["ganhas"]), "Texto"),
            (f"{fmt_br(info['conversao_pct'], 2)}%", cor_c),
            (f"R$ {fmt_br(info['investimento'], 0)}", "Texto2"),
            (f"R$ {fmt_br(info['cac'], 0)}", cor_c),
        ])
    y = doc.draw_table(p, ML, y, CW,
        cols=[("Canal de Origem", 125, "left"), ("Ops.", 55, "right"), ("Ganhas", 58, "right"),
              ("Conversão %", 85, "right"), ("Investimento", 105, "right"), ("CAC", 91.28, "right")],
        rows=canal_rows, row_h=19.5, head_h=21, font_size=8.4,
    )
    y += 12
    doc.callout(p, ML, y, CW, 62, "Síntese de CRM (ciclo médio de venda: 24,3 dias)",
                "Indicação entrega a maior conversão (30,9%) com o menor CAC (R$ 900), 3,2× mais eficiente que Prospecção ativa (R$ 2.900). Padronizar o checklist de qualificação reduzirá a perda de 390 oportunidades antes do envio de proposta.",
                cor_barra="Bom", bg="Canvas")

    # ---------------- PÁGINA 8: ESTOQUE (RUPTURA E EXCESSO) ----------------
    p = 7
    y = doc.header_footer(p, "Gestão de Estoques", "Saúde do estoque em 31/12/2025: ruptura e excesso",
                          "Cobertura média de 46,1 dias · giro anual de 7,89× · 9 itens Classe A em ruptura (< 7 dias)")
    doc.svg(p, ML, y, CW, 202, "06_cobertura_estoque.svg")
    y += 212

    doc.text(p, ML, y, CW, 16, "Os 9 produtos Classe A em ruptura crítica (< 7 dias de cobertura)", size=11, style="Bold", color="Texto")
    y += 20
    rup_rows = []
    for r in d["ruptura_itens"]:
        pr = d["prod_map"][r["id_produto"]]
        v30 = float(r["venda_media_diaria"]) * float(pr["preco_tabela"]) * 30.0
        sem_pc = r["pedido_compra_aberto"] == "não"
        rup_rows.append([
            (pr["produto"], "Ruim" if sem_pc else "Texto"),
            (pr["categoria"], "Texto2"),
            (fmt_br(float(r["saldo"]), 0), "Texto"),
            (f"{fmt_br(float(r['cobertura_dias']), 1)} d", "Ruim"),
            ("NÃO (urgente)" if sem_pc else "Sim", "Ruim" if sem_pc else "Bom"),
            (f"R$ {fmt_br(v30 / 1e3, 1)} mil", "Texto"),
        ])
    y = doc.draw_table(p, ML, y, CW,
        cols=[("Produto Classe A", 185, "left"), ("Categoria", 78, "left"), ("Saldo", 48, "right"),
              ("Cobertura", 58, "right"), ("Pedido Aberto", 76, "left"), ("Risco 30d", 74.28, "right")],
        rows=rup_rows, row_h=18.5, head_h=20, font_size=8.0,
    )
    y += 14
    doc.callout(p, ML, y, CW, 114, "Prioridade imediata de compras e redução de excesso",
                "• Ruptura imediata (R$ 1,34 mi em risco em 30 dias): 3 itens críticos não têm pedido de compra aberto — Iogurte natural 170 g (4,0 d), Leite integral 1 L (5,0 d) e Queijo mussarela 500 g (6,0 d; saldo 210 un).\n"
                "• Excesso de giro lento (> 120 dias): pela regra Pareto 80/15/5 são 19 itens Classe C acima de 120 dias (20 no recorte por ID do gabarito, que inclui Copo descartável 200 mL com 148 d / 48.000 un — Classe B em 2025 — além de Caderno universitário com 163 d / 6.200 un).\n"
                "• Ação dupla: emitir pedidos emergenciais para os 3 lácteos descobertos e promover liquidação/combo para Papelaria (142 d) e Descartáveis (127,9 d).",
                cor_barra="Ruim", bg="Canvas")

    # ---------------- PÁGINA 9: RECOMENDAÇÕES E PRÓXIMOS PASSOS ----------------
    p = 8
    y = doc.header_footer(p, "Plano de Ação", "Recomendações priorizadas e próximos passos",
                          "Agenda executiva Q1 2026 organizada por horizonte de execução, responsável e indicador-alvo")

    acoes = [
        [("1. Reposição imediata Classe A", "Ruim"), ("0–15 dias", "Ruim"), ("Compras", "Texto"),
         ("Emitir pedido para Iogurte 170 g, Leite 1 L e Mussarela 500 g e acelerar entrega dos demais 6 itens.", "Texto"),
         ("Zerar itens < 7 d sem PC", "Bom")],
        [("2. Trava de desconto em Higiene", "Atencao"), ("0–15 dias", "Ruim"), ("Comercial / Fin.", "Texto"),
         ("Definir alçada máxima de desconto em Higiene e Limpeza (teto 12%) e aprovar exceções por margem mínima.", "Texto"),
         ("Recuperar +4 p.p. margem", "Bom")],
        [("3. Qualificação no CRM", "Marca"), ("30 dias", "Atencao"), ("Gestão CRM", "Texto"),
         ("Implementar checklist de qualificação (decisor, volume, prazo) para destravar passagem Qualificação → Proposta.", "Texto"),
         ("Elevar passagem 57%→68%", "Bom")],
        [("4. Escalar Indicação e rever Norte", "Marca"), ("30–60 dias", "Atencao"), ("Vendas / Mkt", "Texto"),
         ("Criar programa de indicação B2B (CAC R$ 900) e revisar carteira/roteiros da equipe Norte (80,95%).", "Texto"),
         ("Norte ≥ 92% em Q2/26", "Bom")],
        [("5. Desmobilizar excesso > 120 d", "Texto"), ("90 dias", "Texto2"), ("Compras / Com.", "Texto"),
         ("Campanha de giro para Papelaria (142 d) e Descartáveis (128 d) com foco em Copo 200 mL e Caderno.", "Texto"),
         ("Reduzir excesso em 35%", "Bom")],
    ]
    y = doc.draw_table(p, ML, y, CW,
        cols=[("Iniciativa", 118, "left"), ("Prazo", 56, "left"), ("Dono", 64, "left"),
              ("Ação prática", 174, "left"), ("Meta-alvo", 107.28, "left")],
        rows=acoes, row_h=58, head_h=24, font_size=8.1,
    )
    y += 22

    doc.text(p, ML, y, CW, 16, "Governança de acompanhamento (ritual semanal e mensal)", size=11.5, style="Bold", color="Texto")
    y += 22
    blocos = [
        ("Semanal (Segunda-feira)", "Painel Power BI — página Curva ABC e Estoque",
         "Conferir tabela de alertas de ruptura Classe A e fila de oportunidades paradas há mais de 7 dias na etapa de Qualificação.", "Marca"),
        ("Quinzenal", "Comitê Comercial × Margem",
         "Auditar descontos concedidos por categoria e vendedor no Dashboard Excel e no Power BI, garantindo preservação da margem bruta acima de 25%.", "Atencao"),
        ("Mensal (Fechamento)", "Revisão de Metas e CAC por Canal",
         "Comparar faturamento realizado vs meta por regional, redistribuir verba de aquisição priorizando Indicação e Site, e recalcular cobertura de estoque.", "Bom"),
    ]
    for tit, sub, desc, cor in blocos:
        doc.callout(p, ML, y, CW, 74, f"{tit} · {sub}", desc, cor_barra=cor, bg="Branco")
        y += 84

    # ---------------- PÁGINA 10: CONTRACAPA ----------------
    p = 9
    doc.rect(p, 0, 0, W, H, fill="Side")
    doc.rect(p, 0, 0, 18, H, fill="Marca")
    doc.text(p, 64, 145, 460, 16, "NOTA METODOLÓGICA & PARIDADE DE FONTES", size=9.5, style="Bold", color="Secundario")
    doc.text(p, 64, 174, 460, 42, "Arquitetura do Projeto 2", size=24, style="Bold", color="Branco")
    doc.text(p, 64, 224, 455, 110,
             "Este relatório executivo compõe o Projeto 2 (Inteligência Comercial, Funil CRM & Estoque) do portfólio de demonstração. Todos os indicadores, séries históricas, rankings e alertas são gerados deterministicamente a partir da mesma base sintética consumida pelo Dashboard Excel (fórmulas vivas) e pelo modelo semântico Power BI (82 medidas DAX).",
             size=11, style="Regular", color="Canvas", leading=17)

    doc.rect(p, 64, 344, 455, 165, fill="Texto", stroke="Marca", stroke_w=0.8, radius=6)
    doc.text(p, 84, 362, 415, 16, "DETALHES TÉCNICOS DE ENTREGA", size=8.5, style="Bold", color="Secundario")
    ficha = [
        "• Empresa fictícia: Vértice Distribuidora (4 regionais, 12 vendedores, 300 clientes, 200 produtos)",
        "• Período fechado: 01/01/2024 a 31/12/2025 · Semente determinística: 20251231",
        "• Regra Curva ABC (Pareto 80/15/5): acumulado anterior < 80% (A), < 95% (B), restante (C)",
        "• Gráficos: SVG vetorial nativo gerado em Python 3.12 · Diagramação: DesignCraft · Validação: PdfCraft",
        "• Política de dados: 100% sintéticos, sem qualquer dado, marca ou identificador real",
    ]
    doc.text(p, 84, 386, 415, 112, "\n".join(ficha), size=9.2, style="Regular", color="Branco", leading=17)

    doc.rect(p, 64, H - 135, 455, 1, fill="Marca")
    doc.text(p, 64, H - 114, 455, 22, "Henry Santos | Power BI & Data Design", size=14, style="Bold", color="Branco")
    doc.text(p, 64, H - 88, 455, 16, "Portfólio Freelancer · Power BI, Excel e Design Executivo", size=10, style="Regular", color="Secundario")
    doc.text(p, 64, H - 64, 455, 14, "Empresa fictícia · dados sintéticos", size=9, style="Semibold", color="Texto3")

    return doc.cmds


def main() -> None:
    d = carregar_dados()
    cmds = montar_relatorio(d)
    script_path = os.path.join(AQUI, "_script_designcraft.json")
    dc_path = os.path.join(AQUI, "Relatorio_Executivo_Q4.designcraft")
    pdf_path = os.path.join(AQUI, "Relatorio_Executivo_Q4.pdf")

    cmds.append({
        "command": "file.exportPdf",
        "params": {
            "path": pdf_path.replace("\\", "/"),
            "title": "Relatório de Performance Comercial & BI — Q4 2025",
            "author": "Henry Santos",
        },
    })
    with open(script_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(cmds, f, ensure_ascii=False, indent=2)

    try:
        res = subprocess.run(
            [DESIGNCRAFT_CLI, "script", script_path, "--save", dc_path],
            capture_output=True, text=True, encoding="utf-8",
        )
        if res.returncode != 0:
            print("DesignCraft STDOUT:", res.stdout)
            print("DesignCraft STDERR:", res.stderr)
            raise SystemExit(res.returncode)
        out = json.loads(res.stdout)
        print(f"DesignCraft OK: {out.get('completed')} comandos executados.")
    finally:
        if os.path.exists(script_path):
            os.remove(script_path)

    info = subprocess.run([PDFCRAFT_CLI, "info", pdf_path], capture_output=True, text=True, encoding="utf-8", check=True)
    print(info.stdout)
    chk = subprocess.run([PDFCRAFT_CLI, "check", pdf_path], capture_output=True, text=True, encoding="utf-8", check=True)
    print(chk.stdout)


if __name__ == "__main__":
    main()
