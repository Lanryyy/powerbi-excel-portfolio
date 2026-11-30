"""Rascunho da capa 1 (PT e EN, 1280x720) para aprovação: o dashboard do projeto 1 dentro de um notebook.

O dashboard é redesenhado (as mesmas funções do protótipo) dentro de um quadro reduzido, então a
"tela do notebook" é o layout real. A versão final é composta no VectorCraft e finalizada no PhotoCraft.
Uso: python -I -B gerar_capa.py <saida.figcraft>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gerar_prototipos as g  # noqa: E402
from figkit import Doc, NUM  # noqa: E402

TEXTOS = {
    "PT": dict(tag="POWER BI  ·  EXCEL", t1="Dashboards Executivos", t2="em Power BI & Excel", sub="Do Caos à Decisão",
               chips=["DAX", "Power Query", "UI/UX"], cta="Entrega rápida e automatizada"),
    "EN": dict(tag="POWER BI  ·  EXCEL", t1="Executive Dashboards", t2="in Power BI & Excel", sub="From Chaos to Decisions",
               chips=["DAX", "Power Query", "UI/UX"], cta="Fast, automated delivery"),
}


def capa(d, idioma):
    tx = TEXTOS[idioma]
    t = g.TEMAS["fin"]
    F = d.tela(f"Capa 1 - {idioma} - 1280x720", 1280, 720, fill=t["canvas"])
    # brilhos de fundo
    for i, (x, y, r, cor, a) in enumerate([(760, -120, 560, "#5B9BEA", 0.10), (980, 380, 460, "#5B9BEA", 0.06)]):
        e = d.dot(F, f"brilho {i}", x, y, r, cor)
        d.nodes[e]["opacity"] = a
    # texto
    d.text(F, "tag", 64, 74, tx["tag"], 14, 400, t["a1"], style="Semibold", spacing=14)
    d.text(F, "título 1", 64, 108, tx["t1"], 44, 540, t["ink"], style="Bold")
    d.text(F, "título 2", 64, 164, tx["t2"], 44, 540, t["ink"], style="Bold")
    d.rect(F, "traço", 64, 250, 84, 5, t["a1"], radius=3)
    d.text(F, "subtítulo", 64, 274, tx["sub"], 32, 520, t["a1"], style="Semibold")
    cx = 64
    for lab in tx["chips"]:
        w = 28 + 11 * len(lab)
        c = d.frame(F, f"chip {lab}", cx, 372, w, 38, fill=t["panel"], radius=19, stroke=t["border"])
        d.text(c, "texto", 0, 9, lab, 16, w, t["ink"], style="Semibold", align="center")
        cx += w + 12
    d.text(F, "entrega", 64, 452, tx["cta"], 18, 520, t["ink2"])
    d.line(F, "divisor assinatura", 64, 632, 380, t["border"])
    d.text(F, "assinatura", 64, 646, "Henry Santos", 22, 400, t["ink"], style="Bold")
    d.text(F, "assinatura sub", 64, 676, "Power BI & Data Design", 14, 400, t["ink2"])

    # notebook: moldura + tela reduzida
    s = 0.34
    sw, sh = round(1920 * s), round(1080 * s)
    nx, ny = 1280 - sw - 36, 215
    d.rect(F, "notebook sombra", nx - 14, ny - 14 + 18, sw + 28, sh + 28, "#000000", radius=22, opacity=0.35)
    body = d.frame(F, "notebook corpo", nx - 14, ny - 14, sw + 28, sh + 28, fill="#1F2937", radius=20, stroke="#374151")
    d.rect(F, "notebook base", nx - 54, ny + sh + 14, sw + 108, 14, "#374151", radius=[0, 0, 14, 14])
    d.rect(F, "notebook base sombra", nx - 54, ny + sh + 14, sw + 108, 3, "#4B5563")
    tela = d.frame(F, "tela do notebook", nx, ny, sw, sh, fill=t["canvas"], clip=True, radius=6)
    inner = d.frame(tela, "dashboard", 0, 0, 1920, 1080, fill=t["canvas"], clip=True)
    d.nodes[inner]["transform"] = [s, 0, 0, s, 0, 0]
    c = g.Ctx(d, "fin", True, ("N", "Norte Embalagens", "Empresa fictícia"), ["Visão executiva", "DRE e Orçado × Realizado"], 0,
              [("ANO", "2025"), ("MÊS", "Todos"), ("CENTRO DE CUSTO", "Todos")], "2025 — receita líquida de R$ 40,0 mi e EBITDA de R$ 5,5 mi (13,8%)",
              "Dados até 31/12/2025 · Empresa fictícia, dados sintéticos", ["Ano: 2025"])
    g.barra(c, inner)
    g.topo(c, inner)
    g.p1_visao(c, inner)
    # cartão flutuante
    fl = d.frame(F, "cartão flutuante", nx - 70, ny + sh - 80, 210, 92, fill=t["panel"], radius=14, stroke=t["a1"])
    d.sombra(fl, 0.5, 24, 8)
    d.text(fl, "rótulo", 16, 12, "EBITDA", 12, 170, t["ink2"], style="Semibold", spacing=6)
    d.text(fl, "valor", 16, 30, "R$ 5,5 mi", 30, 180, t["a1"], family=NUM, style="SemiBold")
    d.text(fl, "delta", 16, 66, "▲ 6,2% vs 2024", 12, 180, t["good"], style="Semibold")
    return F


def main(saida):
    d = Doc("Vitrine - rascunho de capa")
    for idioma in ("PT", "EN"):
        capa(d, idioma)
    d.salvar(saida)


if __name__ == "__main__":
    main(sys.argv[1])
