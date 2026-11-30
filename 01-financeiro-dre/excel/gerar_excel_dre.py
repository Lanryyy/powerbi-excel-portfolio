"""Gerador determinístico do arquivo Excel executivo do Projeto 1 (Financeiro e DRE).

Lê os CSVs de `../dados/csv/` (UTF-8 com BOM, separador `;`) e gera
`Dashboard_Financeiro_DRE_Executivo.xlsx` na mesma pasta deste script, com
Tabelas oficiais do Excel, nomes definidos e 100% das métricas, DRE e gráficos
alimentados por fórmulas vivas compatíveis com Excel 2016+.
"""
from __future__ import annotations

import csv
import datetime as dt
import io
import os
import re
import zipfile

import xlsxwriter

TIMESTAMP_ZIP = (2025, 12, 31, 0, 0, 0)
DATA_CRIACAO = dt.datetime(2025, 12, 31, 0, 0, 0)

# Paleta do tema escuro (idêntica ao protótipo do Projeto 1)
COR_FUNDO = "#0D1524"
COR_PAINEL = "#162236"
COR_ZEBRA = "#121C2E"
COR_BORDA = "#26344D"
COR_TEXTO = "#E8EDF5"
COR_TEXTO_SEC = "#9BA9BF"
COR_MARCA = "#5B9BEA"
COR_SEC = "#6F83A6"
COR_BOM = "#3DB48D"
COR_RUIM = "#E5737A"
COR_ATENCAO = "#DDA94E"

# Cores para planilhas analíticas/tabelas (DRE_Gerencial e bases)
COR_CAB_DRE = "#162236"
COR_SUB_DRE = "#1E2F4D"
COR_ZEBRA_CLARA = "#F4F7FB"
COR_BORDA_CLARA = "#D5DCE6"
COR_VERDE_FUNDO = "#E6F6F0"
COR_VERDE_TEXTO = "#16654E"
COR_VERM_FUNDO = "#FCEBEC"
COR_VERM_TEXTO = "#9E2A35"
COR_VERDE_ESCURO_BG = "#13332D"
COR_VERM_ESCURO_BG = "#381C26"

LINHAS_DRE = [
    ("Receita Bruta", False),
    ("(−) Deduções", False),
    ("Receita Líquida", True),
    ("(−) CMV", False),
    ("Lucro Bruto", True),
    ("(−) Despesas de Venda", False),
    ("(−) Despesas Fixas", False),
    ("EBITDA", True),
    ("(−) Depreciação e Financeiro", False),
    ("(−) IR/CSLL", False),
    ("Lucro Líquido", True),
]

MESES_ABREV = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]


def ler_csv(caminho: str) -> list[dict[str, str]]:
    with open(caminho, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def carregar_bases(pasta_csv: str) -> dict[str, list[dict]]:
    plano = []
    for r in ler_csv(os.path.join(pasta_csv, "dPlanoContas.csv")):
        plano.append({
            "id_conta": int(r["id_conta"]),
            "conta": r["conta"],
            "grupo_dre": r["grupo_dre"],
            "linha_dre": r["linha_dre"],
            "ordem": int(r["ordem"]),
            "natureza": r["natureza"],
            "sinal": int(r["sinal"]),
        })

    centros = []
    for r in ler_csv(os.path.join(pasta_csv, "dCentroCusto.csv")):
        centros.append({
            "id_cc": int(r["id_cc"]),
            "centro_custo": r["centro_custo"],
        })

    lancamentos = []
    for r in ler_csv(os.path.join(pasta_csv, "fLancamentos.csv")):
        lancamentos.append({
            "data": dt.date.fromisoformat(r["data"]),
            "id_conta": int(r["id_conta"]),
            "id_cc": int(r["id_cc"]),
            "valor": float(r["valor"]),
            "historico": r["historico"],
            "documento": r["documento"],
        })

    orcamento = []
    for r in ler_csv(os.path.join(pasta_csv, "fOrcamento.csv")):
        orcamento.append({
            "ano_mes": r["ano_mes"],
            "id_conta": int(r["id_conta"]),
            "id_cc": int(r["id_cc"]),
            "valor_orcado": float(r["valor_orcado"]),
        })

    titulos = []
    for r in ler_csv(os.path.join(pasta_csv, "fTitulos.csv")):
        pag_str = r["pagamento"].strip()
        titulos.append({
            "id_titulo": int(r["id_titulo"]),
            "tipo": r["tipo"],
            "parceiro": r["parceiro"],
            "emissao": dt.date.fromisoformat(r["emissao"]),
            "vencimento": dt.date.fromisoformat(r["vencimento"]),
            "pagamento": dt.date.fromisoformat(pag_str) if pag_str else None,
            "valor": float(r["valor"]),
            "status": r["status"],
        })

    return {
        "plano": plano,
        "centros": centros,
        "lancamentos": lancamentos,
        "orcamento": orcamento,
        "titulos": titulos,
    }


def criar_formatos(wb: xlsxwriter.Workbook) -> dict[str, xlsxwriter.format.Format]:
    f = {}
    base = {"font_name": "Segoe UI"}

    # Formatos do Dashboard (tema escuro)
    f["dash_canvas"] = wb.add_format({**base, "bg_color": COR_FUNDO, "font_color": COR_TEXTO, "font_size": 10})
    f["dash_header_bg"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO, "border": 1, "border_color": COR_BORDA,
    })
    f["dash_title"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO, "font_size": 16, "bold": True,
        "valign": "vcenter", "top": 2, "top_color": COR_MARCA, "left": 1, "left_color": COR_BORDA,
    })
    f["dash_subtitle"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO_SEC, "font_size": 9.5,
        "valign": "vcenter", "bottom": 1, "bottom_color": COR_BORDA, "left": 1, "left_color": COR_BORDA,
    })
    f["ctrl_label"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO_SEC, "font_size": 8.5, "bold": True,
        "align": "center", "valign": "bottom", "top": 2, "top_color": COR_MARCA,
    })
    f["ctrl_val_int"] = wb.add_format({
        **base, "bg_color": COR_FUNDO, "font_color": COR_MARCA, "font_size": 11, "bold": True,
        "align": "center", "valign": "vcenter", "border": 1, "border_color": COR_MARCA, "num_format": "0",
    })
    f["ctrl_val_date"] = wb.add_format({
        **base, "bg_color": COR_FUNDO, "font_color": COR_MARCA, "font_size": 10.5, "bold": True,
        "align": "center", "valign": "vcenter", "border": 1, "border_color": COR_MARCA, "num_format": "dd/mm/yyyy",
    })
    f["ctrl_info_top"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO_SEC, "font_size": 8.5, "bold": True,
        "align": "right", "valign": "bottom", "top": 2, "top_color": COR_MARCA, "right": 1, "right_color": COR_BORDA,
    })
    f["ctrl_info_bot"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO, "font_size": 9.5, "bold": True,
        "align": "right", "valign": "vcenter", "bottom": 1, "bottom_color": COR_BORDA, "right": 1, "right_color": COR_BORDA,
    })

    # Cards de KPI (5 cards)
    for sufixo, cor_topo in (("azul", COR_MARCA), ("sec", COR_SEC), ("alerta", COR_RUIM)):
        f[f"card_lbl_{sufixo}"] = wb.add_format({
            **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO_SEC, "font_size": 9, "bold": True,
            "valign": "vcenter", "top": 2, "top_color": cor_topo, "left": 1, "left_color": COR_BORDA,
        })
        f[f"card_tag_{sufixo}"] = wb.add_format({
            **base, "bg_color": COR_PAINEL, "font_color": COR_SEC, "font_size": 8,
            "align": "right", "valign": "vcenter", "top": 2, "top_color": cor_topo, "right": 1, "right_color": COR_BORDA,
        })
        f[f"card_top_mid_{sufixo}"] = wb.add_format({
            **base, "bg_color": COR_PAINEL, "top": 2, "top_color": cor_topo,
        })

    f["card_val_curr"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO, "font_size": 16, "bold": True,
        "align": "left", "valign": "vcenter", "left": 1, "left_color": COR_BORDA, "right": 1, "right_color": COR_BORDA,
        "num_format": '"R$ "#,##0',
    })
    f["card_val_pct"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO, "font_size": 16, "bold": True,
        "align": "left", "valign": "vcenter", "left": 1, "left_color": COR_BORDA, "right": 1, "right_color": COR_BORDA,
        "num_format": "0.0%",
    })
    f["card_val_pct_alerta"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_RUIM, "font_size": 16, "bold": True,
        "align": "left", "valign": "vcenter", "left": 1, "left_color": COR_BORDA, "right": 1, "right_color": COR_BORDA,
        "num_format": "0.0%",
    })

    f["card_chip_pct"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO_SEC, "font_size": 9.5, "bold": True,
        "align": "left", "valign": "vcenter", "left": 1, "left_color": COR_BORDA,
        "num_format": '"▲ "0.0%;"▼ "0.0%;0.0%;@',
    })
    f["card_chip_pp"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO_SEC, "font_size": 9.5, "bold": True,
        "align": "left", "valign": "vcenter", "left": 1, "left_color": COR_BORDA,
        "num_format": '"▲ "0.0" p.p.";"▼ "0.0" p.p.";0.0" p.p.";@',
    })
    f["card_vs"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO_SEC, "font_size": 8.5,
        "align": "right", "valign": "vcenter", "right": 1, "right_color": COR_BORDA,
    })

    f["card_ctx_lbl"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO_SEC, "font_size": 8.5,
        "align": "left", "valign": "vcenter",
        "top": 1, "top_color": COR_BORDA, "bottom": 1, "bottom_color": COR_BORDA, "left": 1, "left_color": COR_BORDA,
    })
    f["card_ctx_curr"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO, "font_size": 8.5, "bold": True,
        "align": "right", "valign": "vcenter",
        "top": 1, "top_color": COR_BORDA, "bottom": 1, "bottom_color": COR_BORDA, "right": 1, "right_color": COR_BORDA,
        "num_format": '"R$ "#,##0',
    })
    f["card_ctx_pct"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO, "font_size": 8.5, "bold": True,
        "align": "right", "valign": "vcenter",
        "top": 1, "top_color": COR_BORDA, "bottom": 1, "bottom_color": COR_BORDA, "right": 1, "right_color": COR_BORDA,
        "num_format": "+0.0%;-0.0%;0.0%;@",
    })
    f["card_ctx_pct_plain"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO, "font_size": 8.5, "bold": True,
        "align": "right", "valign": "vcenter",
        "top": 1, "top_color": COR_BORDA, "bottom": 1, "bottom_color": COR_BORDA, "right": 1, "right_color": COR_BORDA,
        "num_format": "0.0%",
    })

    # Painéis de fundo para gráficos e DRE resumida no Dashboard
    f["panel_box"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO,
    })
    f["panel_hdr"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO, "font_size": 10.5, "bold": True,
        "valign": "vcenter", "top": 2, "top_color": COR_MARCA, "left": 1, "left_color": COR_BORDA, "right": 1, "right_color": COR_BORDA,
    })
    f["panel_sub"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO_SEC, "font_size": 8.5,
        "valign": "vcenter", "left": 1, "left_color": COR_BORDA, "right": 1, "right_color": COR_BORDA,
        "bottom": 1, "bottom_color": COR_BORDA,
    })

    # Tabela DRE Resumida no Dashboard
    f["dres_th_l"] = wb.add_format({
        **base, "bg_color": COR_ZEBRA, "font_color": COR_TEXTO_SEC, "font_size": 9, "bold": True,
        "align": "left", "valign": "vcenter", "bottom": 1, "bottom_color": COR_BORDA, "left": 1, "left_color": COR_BORDA,
    })
    f["dres_th_r"] = wb.add_format({
        **base, "bg_color": COR_ZEBRA, "font_color": COR_TEXTO_SEC, "font_size": 9, "bold": True,
        "align": "right", "valign": "vcenter", "bottom": 1, "bottom_color": COR_BORDA,
    })
    f["dres_th_r_end"] = wb.add_format({
        **base, "bg_color": COR_ZEBRA, "font_color": COR_TEXTO_SEC, "font_size": 9, "bold": True,
        "align": "right", "valign": "vcenter", "bottom": 1, "bottom_color": COR_BORDA, "right": 1, "right_color": COR_BORDA,
    })
    f["dres_lbl"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO, "font_size": 9,
        "align": "left", "valign": "vcenter", "left": 1, "left_color": COR_BORDA,
    })
    f["dres_lbl_sub"] = wb.add_format({
        **base, "bg_color": COR_ZEBRA, "font_color": COR_TEXTO, "font_size": 9, "bold": True,
        "align": "left", "valign": "vcenter", "top": 1, "top_color": COR_BORDA, "bottom": 1, "bottom_color": COR_BORDA,
        "left": 1, "left_color": COR_BORDA,
    })
    f["dres_val"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO, "font_size": 9,
        "align": "right", "valign": "vcenter", "num_format": "#,##0;(#,##0);\"–\";@",
    })
    f["dres_val_sub"] = wb.add_format({
        **base, "bg_color": COR_ZEBRA, "font_color": COR_TEXTO, "font_size": 9, "bold": True,
        "align": "right", "valign": "vcenter", "top": 1, "top_color": COR_BORDA, "bottom": 1, "bottom_color": COR_BORDA,
        "num_format": "#,##0;(#,##0);\"–\";@",
    })
    f["dres_pct"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO_SEC, "font_size": 9,
        "align": "right", "valign": "vcenter", "num_format": "0.0%;(0.0%);\"–\";@",
    })
    f["dres_pct_sub"] = wb.add_format({
        **base, "bg_color": COR_ZEBRA, "font_color": COR_TEXTO, "font_size": 9, "bold": True,
        "align": "right", "valign": "vcenter", "top": 1, "top_color": COR_BORDA, "bottom": 1, "bottom_color": COR_BORDA,
        "num_format": "0.0%;(0.0%);\"–\";@",
    })
    f["dres_desv"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO_SEC, "font_size": 9,
        "align": "right", "valign": "vcenter", "right": 1, "right_color": COR_BORDA,
        "num_format": "+0.0%;-0.0%;0.0%;@",
    })
    f["dres_desv_sub"] = wb.add_format({
        **base, "bg_color": COR_ZEBRA, "font_color": COR_TEXTO, "font_size": 9, "bold": True,
        "align": "right", "valign": "vcenter", "top": 1, "top_color": COR_BORDA, "bottom": 1, "bottom_color": COR_BORDA,
        "right": 1, "right_color": COR_BORDA, "num_format": "+0.0%;-0.0%;0.0%;@",
    })
    f["dres_foot"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO_SEC, "font_size": 8, "italic": True,
        "align": "left", "valign": "vcenter", "bottom": 1, "bottom_color": COR_BORDA,
        "left": 1, "left_color": COR_BORDA, "right": 1, "right_color": COR_BORDA,
    })

    # Formatação condicional no tema escuro (Dashboard)
    f["cf_dark_good"] = wb.add_format({"font_color": COR_BOM, "bg_color": COR_VERDE_ESCURO_BG, "bold": True})
    f["cf_dark_bad"] = wb.add_format({"font_color": COR_RUIM, "bg_color": COR_VERM_ESCURO_BG, "bold": True})

    # Formatos da aba DRE_Gerencial
    f["dre_banner_title"] = wb.add_format({
        **base, "bg_color": COR_CAB_DRE, "font_color": COR_TEXTO, "font_size": 14, "bold": True, "valign": "vcenter",
    })
    f["dre_banner_sub"] = wb.add_format({
        **base, "bg_color": COR_CAB_DRE, "font_color": COR_TEXTO_SEC, "font_size": 9.5, "valign": "vcenter",
    })
    f["dre_grp_mensal"] = wb.add_format({
        **base, "bg_color": "#1E3352", "font_color": COR_TEXTO, "font_size": 9.5, "bold": True,
        "align": "center", "valign": "vcenter", "border": 1, "border_color": COR_BORDA,
    })
    f["dre_grp_acum"] = wb.add_format({
        **base, "bg_color": "#1D4ED8", "font_color": "#FFFFFF", "font_size": 9.5, "bold": True,
        "align": "center", "valign": "vcenter", "border": 1, "border_color": COR_BORDA,
    })
    f["dre_grp_ano"] = wb.add_format({
        **base, "bg_color": "#162236", "font_color": COR_TEXTO, "font_size": 9.5, "bold": True,
        "align": "center", "valign": "vcenter", "border": 1, "border_color": COR_BORDA,
    })
    f["dre_th_l"] = wb.add_format({
        **base, "bg_color": COR_CAB_DRE, "font_color": COR_TEXTO, "font_size": 9, "bold": True,
        "align": "left", "valign": "vcenter", "border": 1, "border_color": COR_BORDA,
    })
    f["dre_th_r"] = wb.add_format({
        **base, "bg_color": COR_CAB_DRE, "font_color": COR_TEXTO, "font_size": 9, "bold": True,
        "align": "right", "valign": "vcenter", "border": 1, "border_color": COR_BORDA,
    })
    f["dre_lbl"] = wb.add_format({
        **base, "font_color": "#1E293B", "font_size": 9.5,
        "align": "left", "valign": "vcenter", "bottom": 1, "bottom_color": COR_BORDA_CLARA,
        "left": 1, "left_color": COR_BORDA_CLARA, "right": 1, "right_color": COR_BORDA_CLARA,
    })
    f["dre_lbl_sub"] = wb.add_format({
        **base, "bg_color": "#E8EEF7", "font_color": "#0F172A", "font_size": 9.5, "bold": True,
        "align": "left", "valign": "vcenter", "top": 1, "top_color": "#64748B", "bottom": 2, "bottom_color": "#475569",
        "left": 1, "left_color": COR_BORDA_CLARA, "right": 1, "right_color": COR_BORDA_CLARA,
    })
    f["dre_num"] = wb.add_format({
        **base, "font_color": "#1E293B", "font_size": 9,
        "align": "right", "valign": "vcenter", "bottom": 1, "bottom_color": COR_BORDA_CLARA,
        "right": 1, "right_color": COR_BORDA_CLARA, "num_format": "#,##0.00;(#,##0.00);\"–\";@",
    })
    f["dre_num_sub"] = wb.add_format({
        **base, "bg_color": "#E8EEF7", "font_color": "#0F172A", "font_size": 9, "bold": True,
        "align": "right", "valign": "vcenter", "top": 1, "top_color": "#64748B", "bottom": 2, "bottom_color": "#475569",
        "right": 1, "right_color": COR_BORDA_CLARA, "num_format": "#,##0.00;(#,##0.00);\"–\";@",
    })
    f["dre_desv_r"] = wb.add_format({
        **base, "font_color": "#1E293B", "font_size": 9,
        "align": "right", "valign": "vcenter", "bottom": 1, "bottom_color": COR_BORDA_CLARA,
        "right": 1, "right_color": COR_BORDA_CLARA, "num_format": "+#,##0.00;-#,##0.00;0.00;@",
    })
    f["dre_desv_r_sub"] = wb.add_format({
        **base, "bg_color": "#E8EEF7", "font_color": "#0F172A", "font_size": 9, "bold": True,
        "align": "right", "valign": "vcenter", "top": 1, "top_color": "#64748B", "bottom": 2, "bottom_color": "#475569",
        "right": 1, "right_color": COR_BORDA_CLARA, "num_format": "+#,##0.00;-#,##0.00;0.00;@",
    })
    f["dre_pct"] = wb.add_format({
        **base, "font_color": "#334155", "font_size": 9,
        "align": "right", "valign": "vcenter", "bottom": 1, "bottom_color": COR_BORDA_CLARA,
        "right": 1, "right_color": COR_BORDA_CLARA, "num_format": "0.0%;(0.0%);\"–\";@",
    })
    f["dre_pct_sub"] = wb.add_format({
        **base, "bg_color": "#E8EEF7", "font_color": "#0F172A", "font_size": 9, "bold": True,
        "align": "right", "valign": "vcenter", "top": 1, "top_color": "#64748B", "bottom": 2, "bottom_color": "#475569",
        "right": 1, "right_color": COR_BORDA_CLARA, "num_format": "0.0%;(0.0%);\"–\";@",
    })
    f["dre_desv_pct"] = wb.add_format({
        **base, "font_color": "#334155", "font_size": 9,
        "align": "right", "valign": "vcenter", "bottom": 1, "bottom_color": COR_BORDA_CLARA,
        "right": 1, "right_color": COR_BORDA_CLARA, "num_format": "+0.0%;-0.0%;0.0%;@",
    })
    f["dre_desv_pct_sub"] = wb.add_format({
        **base, "bg_color": "#E8EEF7", "font_color": "#0F172A", "font_size": 9, "bold": True,
        "align": "right", "valign": "vcenter", "top": 1, "top_color": "#64748B", "bottom": 2, "bottom_color": "#475569",
        "right": 1, "right_color": COR_BORDA_CLARA, "num_format": "+0.0%;-0.0%;0.0%;@",
    })

    # Formatação condicional suave para DRE_Gerencial
    f["cf_light_good"] = wb.add_format({"bg_color": COR_VERDE_FUNDO, "font_color": COR_VERDE_TEXTO})
    f["cf_light_bad"] = wb.add_format({"bg_color": COR_VERM_FUNDO, "font_color": COR_VERM_TEXTO})

    # Formatos para abas de Tabelas de Base e Cadastros
    f["sheet_title"] = wb.add_format({
        **base, "font_size": 12, "bold": True, "font_color": "#0F172A", "valign": "vcenter",
    })
    f["sheet_sub"] = wb.add_format({
        **base, "font_size": 9, "font_color": "#475569", "valign": "vcenter",
    })
    f["tbl_date"] = wb.add_format({**base, "font_size": 9, "align": "center", "num_format": "dd/mm/yyyy"})
    f["tbl_int"] = wb.add_format({**base, "font_size": 9, "align": "center", "num_format": "0"})
    f["tbl_curr"] = wb.add_format({**base, "font_size": 9, "align": "right", "num_format": "#,##0.00"})
    f["tbl_text"] = wb.add_format({**base, "font_size": 9, "align": "left"})
    f["tbl_text_c"] = wb.add_format({**base, "font_size": 9, "align": "center"})

    # Formatos da aba Apoio
    f["apoio_sec"] = wb.add_format({**base, "font_size": 10, "bold": True, "bg_color": "#E2E8F0", "font_color": "#0F172A"})
    f["apoio_th"] = wb.add_format({**base, "font_size": 9, "bold": True, "bottom": 1})
    f["apoio_num"] = wb.add_format({**base, "font_size": 9, "num_format": "#,##0.00"})
    f["apoio_mi"] = wb.add_format({**base, "font_size": 9, "num_format": "0.00"})
    f["apoio_pct"] = wb.add_format({**base, "font_size": 9, "num_format": "0.00%"})
    f["apoio_date"] = wb.add_format({**base, "font_size": 9, "num_format": "dd/mm/yyyy"})
    f["apoio_rot"] = wb.add_format({**base, "font_size": 9, "num_format": '0.0;"−"0.0'})

    return f


def configurar_pagina(ws: xlsxwriter.worksheet.Worksheet, ajuste_altura: int = 0) -> None:
    ws.set_landscape()
    ws.set_paper(9)  # A4
    ws.fit_to_pages(1, ajuste_altura)
    ws.set_margins(left=0.3, right=0.3, top=0.35, bottom=0.35)


def construir_aba_cadastros(
    wb: xlsxwriter.Workbook,
    ws: xlsxwriter.worksheet.Worksheet,
    f: dict[str, xlsxwriter.format.Format],
    plano: list[dict],
    centros: list[dict],
) -> None:
    configurar_pagina(ws, 1)
    ws.set_zoom(95)
    ws.freeze_panes(3, 0)

    ws.set_row(0, 22)
    ws.set_row(1, 16)
    ws.set_row(2, 22)
    ws.write("A1", "Cadastros e Dimensões — Plano de Contas (tPlanoContas) e Centros de Custo (tCentroCusto)", f["sheet_title"])
    ws.write("A2", "Tabelas oficiais utilizadas via ÍNDICE/CORRESP nas abas Base_Lancamentos e Base_Orcamento.", f["sheet_sub"])

    dados_plano = [
        [c["id_conta"], c["conta"], c["grupo_dre"], c["linha_dre"], c["ordem"], c["natureza"], c["sinal"]]
        for c in plano
    ]
    ws.add_table(2, 0, 2 + len(dados_plano), 6, {
        "name": "tPlanoContas",
        "style": "Table Style Medium 2",
        "data": dados_plano,
        "columns": [
            {"header": "ID Conta", "format": f["tbl_int"]},
            {"header": "Conta", "format": f["tbl_text"]},
            {"header": "Grupo DRE", "format": f["tbl_text"]},
            {"header": "Linha DRE", "format": f["tbl_text"]},
            {"header": "Ordem", "format": f["tbl_int"]},
            {"header": "Natureza", "format": f["tbl_text_c"]},
            {"header": "Sinal", "format": f["tbl_int"]},
        ],
    })

    dados_cc = [[c["id_cc"], c["centro_custo"]] for c in centros]
    ws.add_table(2, 8, 2 + len(dados_cc), 9, {
        "name": "tCentroCusto",
        "style": "Table Style Medium 2",
        "data": dados_cc,
        "columns": [
            {"header": "ID CC", "format": f["tbl_int"]},
            {"header": "Centro de Custo", "format": f["tbl_text"]},
        ],
    })

    larguras = {0: 11, 1: 36, 2: 32, 3: 28, 4: 9, 5: 12, 6: 9, 7: 4, 8: 10, 9: 22}
    for col, w in larguras.items():
        ws.set_column(col, col, w)


def construir_aba_lancamentos(
    wb: xlsxwriter.Workbook,
    ws: xlsxwriter.worksheet.Worksheet,
    f: dict[str, xlsxwriter.format.Format],
    lancamentos: list[dict],
) -> None:
    configurar_pagina(ws, 0)
    ws.set_zoom(95)
    ws.freeze_panes(3, 0)

    ws.set_row(0, 22)
    ws.set_row(1, 16)
    ws.set_row(2, 22)
    ws.write("A1", "Base de Lançamentos Contábeis ERP (Tabela: tLancamentos)", f["sheet_title"])
    ws.write(
        "A2",
        "Colunas A:F = dados de entrada (cole novos lançamentos aqui) · Colunas G:L = colunas calculadas automaticamente.",
        f["sheet_sub"],
    )

    f_ano = "=YEAR([@[Data]])"
    f_mes = "=MONTH([@[Data]])"
    f_ano_mes = '=YEAR([@[Data]])&"-"&TEXT(MONTH([@[Data]]),"00")'
    f_conta = "=INDEX(tPlanoContas[Conta],MATCH([@[ID Conta]],tPlanoContas[ID Conta],0))"
    f_linha = "=INDEX(tPlanoContas[Linha DRE],MATCH([@[ID Conta]],tPlanoContas[ID Conta],0))"
    f_cc = "=INDEX(tCentroCusto[Centro de Custo],MATCH([@[ID CC]],tCentroCusto[ID CC],0))"

    dados = [
        [
            l["data"], l["id_conta"], l["id_cc"], l["valor"], l["historico"], l["documento"],
            None, None, None, None, None, None,
        ]
        for l in lancamentos
    ]

    ws.add_table(2, 0, 2 + len(dados), 11, {
        "name": "tLancamentos",
        "style": "Table Style Medium 2",
        "data": dados,
        "columns": [
            {"header": "Data", "format": f["tbl_date"]},
            {"header": "ID Conta", "format": f["tbl_int"]},
            {"header": "ID CC", "format": f["tbl_int"]},
            {"header": "Valor", "format": f["tbl_curr"]},
            {"header": "Histórico", "format": f["tbl_text"]},
            {"header": "Documento", "format": f["tbl_text_c"]},
            {"header": "Ano", "formula": f_ano, "format": f["tbl_int"]},
            {"header": "Mês", "formula": f_mes, "format": f["tbl_int"]},
            {"header": "Ano-Mês", "formula": f_ano_mes, "format": f["tbl_text_c"]},
            {"header": "Conta", "formula": f_conta, "format": f["tbl_text"]},
            {"header": "Linha DRE", "formula": f_linha, "format": f["tbl_text"]},
            {"header": "Centro de Custo", "formula": f_cc, "format": f["tbl_text"]},
        ],
    })

    larguras = {0: 13, 1: 11, 2: 9, 3: 16, 4: 48, 5: 14, 6: 8, 7: 8, 8: 12, 9: 34, 10: 28, 11: 18}
    for col, w in larguras.items():
        ws.set_column(col, col, w)


def construir_aba_orcamento(
    wb: xlsxwriter.Workbook,
    ws: xlsxwriter.worksheet.Worksheet,
    f: dict[str, xlsxwriter.format.Format],
    orcamento: list[dict],
) -> None:
    configurar_pagina(ws, 0)
    ws.set_zoom(95)
    ws.freeze_panes(3, 0)

    ws.set_row(0, 22)
    ws.set_row(1, 16)
    ws.set_row(2, 22)
    ws.write("A1", "Base de Orçamento Anual por Conta e Centro de Custo (Tabela: tOrcamento)", f["sheet_title"])
    ws.write(
        "A2",
        "Colunas A:D = dados de entrada · Colunas E:H = colunas calculadas automaticamente.",
        f["sheet_sub"],
    )

    f_ano = "=VALUE(LEFT([@[Ano-Mês]],4))"
    f_mes = "=VALUE(RIGHT([@[Ano-Mês]],2))"
    f_linha = "=INDEX(tPlanoContas[Linha DRE],MATCH([@[ID Conta]],tPlanoContas[ID Conta],0))"
    f_cc = "=INDEX(tCentroCusto[Centro de Custo],MATCH([@[ID CC]],tCentroCusto[ID CC],0))"

    dados = [
        [o["ano_mes"], o["id_conta"], o["id_cc"], o["valor_orcado"], None, None, None, None]
        for o in orcamento
    ]

    ws.add_table(2, 0, 2 + len(dados), 7, {
        "name": "tOrcamento",
        "style": "Table Style Medium 2",
        "data": dados,
        "columns": [
            {"header": "Ano-Mês", "format": f["tbl_text_c"]},
            {"header": "ID Conta", "format": f["tbl_int"]},
            {"header": "ID CC", "format": f["tbl_int"]},
            {"header": "Valor Orçado", "format": f["tbl_curr"]},
            {"header": "Ano", "formula": f_ano, "format": f["tbl_int"]},
            {"header": "Mês", "formula": f_mes, "format": f["tbl_int"]},
            {"header": "Linha DRE", "formula": f_linha, "format": f["tbl_text"]},
            {"header": "Centro de Custo", "formula": f_cc, "format": f["tbl_text"]},
        ],
    })

    larguras = {0: 12, 1: 11, 2: 9, 3: 18, 4: 8, 5: 8, 6: 28, 7: 18}
    for col, w in larguras.items():
        ws.set_column(col, col, w)


def construir_aba_titulos(
    wb: xlsxwriter.Workbook,
    ws: xlsxwriter.worksheet.Worksheet,
    f: dict[str, xlsxwriter.format.Format],
    titulos: list[dict],
) -> None:
    configurar_pagina(ws, 0)
    ws.set_zoom(95)
    ws.freeze_panes(3, 0)

    ws.set_row(0, 22)
    ws.set_row(1, 16)
    ws.set_row(2, 22)
    ws.write("A1", "Base de Títulos Financeiros a Receber e a Pagar (Tabela: tTitulos)", f["sheet_title"])
    ws.write(
        "A2",
        "Datas reais de emissão, vencimento e pagamento para apuração dinâmica de carteira em aberto e aging em pDataRef.",
        f["sheet_sub"],
    )

    dados = [
        [
            t["id_titulo"], t["tipo"], t["parceiro"],
            t["emissao"], t["vencimento"], t["pagamento"],
            t["valor"], t["status"],
        ]
        for t in titulos
    ]

    ws.add_table(2, 0, 2 + len(dados), 7, {
        "name": "tTitulos",
        "style": "Table Style Medium 2",
        "data": dados,
        "columns": [
            {"header": "ID Título", "format": f["tbl_int"]},
            {"header": "Tipo", "format": f["tbl_text_c"]},
            {"header": "Parceiro", "format": f["tbl_text"]},
            {"header": "Emissão", "format": f["tbl_date"]},
            {"header": "Vencimento", "format": f["tbl_date"]},
            {"header": "Pagamento", "format": f["tbl_date"]},
            {"header": "Valor", "format": f["tbl_curr"]},
            {"header": "Status", "format": f["tbl_text_c"]},
        ],
    })

    larguras = {0: 11, 1: 12, 2: 38, 3: 13, 4: 13, 5: 13, 6: 16, 7: 14}
    for col, w in larguras.items():
        ws.set_column(col, col, w)


def construir_aba_dre(
    wb: xlsxwriter.Workbook,
    ws: xlsxwriter.worksheet.Worksheet,
    f: dict[str, xlsxwriter.format.Format],
) -> None:
    """Constrói a aba DRE_Gerencial com 3 blocos:
    1) Mensal (Col B:M = Jan..Dez, Col N = Total Ano)
    2) Acumulado até pMesCorte (Col P:V = Realizado, % AV, Orçado, Desvio R$, Desvio %, Ano Ant., % AH)
    3) Ano Fechado (Col X:AD = Realizado, % AV, Orçado, Desvio R$, Desvio %, Ano Ant., % AH)
    """
    configurar_pagina(ws, 1)
    ws.hide_gridlines(2)
    ws.set_zoom(90)
    ws.freeze_panes(5, 1)  # Congela cabeçalhos (linhas 1-5) e coluna A

    ws.set_row(0, 24)
    ws.set_row(1, 18)
    ws.set_row(2, 8)
    ws.set_row(3, 22)
    ws.set_row(4, 24)

    ws.merge_range("A1:AD1", "Norte Embalagens — Demonstrativo do Resultado do Exercício (DRE Gerencial)", f["dre_banner_title"])
    ws.write_formula(
        "A2",
        '="Ano selecionado (pAno): "&pAno&"  |  Mês de corte acumulado (pMesCorte): "&pMesCorte&"  |  Valores em R$ (receitas positivas, deduções/custos/despesas negativos)"',
        f["dre_banner_sub"],
    )
    for col_idx in range(1, 30):
        ws.write_blank(1, col_idx, None, f["dre_banner_sub"])

    # Cabeçalhos de bloco (Linha 4, índice 3)
    ws.write("A4", "Bloco Analítico", f["dre_th_l"])
    ws.merge_range("B4:N4", "1. Realizado Mensal e Total do Ano (pAno)", f["dre_grp_mensal"])
    ws.merge_range("P4:V4", "2. Acumulado até Mês de Corte (1 a pMesCorte)", f["dre_grp_acum"])
    ws.merge_range("X4:AD4", "3. Ano Fechado (12 Meses de pAno)", f["dre_grp_ano"])

    # Cabeçalhos de coluna (Linha 5, índice 4)
    ws.write("A5", "Linha DRE", f["dre_th_l"])
    for m_idx, nome_m in enumerate(MESES_ABREV):
        ws.write(4, 1 + m_idx, nome_m, f["dre_th_r"])
    ws.write("N5", "Total Ano", f["dre_th_r"])

    cab_comparativo = ["Realizado", "% AV", "Orçado", "Desvio R$", "Desvio %", "Ano Anterior", "% AH"]
    for idx, tit in enumerate(cab_comparativo):
        ws.write(4, 15 + idx, tit, f["dre_th_r"])
        ws.write(4, 23 + idx, tit, f["dre_th_r"])

    # Mapa de fórmulas de subtotais (linhas 6 a 16 no Excel, índices 5 a 15)
    # Row 6 = Receita Bruta, Row 7 = Deduções, Row 8 = Receita Líquida (6+7)
    # Row 9 = CMV, Row 10 = Lucro Bruto (8+9)
    # Row 11 = Desp. Venda, Row 12 = Desp. Fixas, Row 13 = EBITDA (10+11+12)
    # Row 14 = Deprec./Fin., Row 15 = IR/CSLL, Row 16 = Lucro Líquido (13+14+15)
    subtotais_soma = {
        8: ("{col}6+{col}7"),
        10: ("{col}8+{col}9"),
        13: ("SUM({col}10:{col}12)"),
        16: ("SUM({col}13:{col}15)"),
    }

    def escreve_soma(r, c, formula, fmt):
        """Arredonda a centavos as fórmulas de soma (folhas e subtotais), evitando que o erro de ponto
        flutuante (ex.: 5.499.999,999999999) contamine margens e percentuais."""
        if re.match(r"^=(SUM\(|SUMIFS\(|[A-Z]+\d+\+[A-Z]+\d+$)", formula):
            formula = "=ROUND(" + formula[1:] + ",2)"
        ws.write_formula(r, c, formula, fmt)

    for i, (nome_linha, eh_subtotal) in enumerate(LINHAS_DRE):
        r_idx = 5 + i
        r_num = r_idx + 1  # 6..16
        ws.set_row(r_idx, 21 if eh_subtotal else 19)

        fmt_lbl = f["dre_lbl_sub"] if eh_subtotal else f["dre_lbl"]
        fmt_num = f["dre_num_sub"] if eh_subtotal else f["dre_num"]
        fmt_desv_r = f["dre_desv_r_sub"] if eh_subtotal else f["dre_desv_r"]
        fmt_pct = f["dre_pct_sub"] if eh_subtotal else f["dre_pct"]
        fmt_desv_pct = f["dre_desv_pct_sub"] if eh_subtotal else f["dre_desv_pct"]

        ws.write(r_idx, 0, nome_linha, fmt_lbl)

        # 1. Bloco Mensal (Col B..M = meses 1..12, Col N = Total Ano)
        for m in range(1, 13):
            col_idx = m
            col_letra = xlsxwriter.utility.xl_col_to_name(col_idx)
            if eh_subtotal:
                expr = subtotais_soma[r_num].format(col=col_letra)
                escreve_soma(r_idx, col_idx, f"={expr}", fmt_num)
            else:
                ws.write_formula(
                    r_idx,
                    col_idx,
                    f"=SUMIFS(tLancamentos[Valor],tLancamentos[Linha DRE],$A{r_num},tLancamentos[Ano],pAno,tLancamentos[Mês],{m})",
                    fmt_num,
                )

        # Total Ano (Col N)
        escreve_soma(r_idx, 13, f"=SUM(B{r_num}:M{r_num})", fmt_num)

        # 2. Bloco Acumulado até pMesCorte (Cols P..V -> índices 15..21)
        # P: Realizado Acumulado
        if eh_subtotal:
            expr_p = subtotais_soma[r_num].format(col="P")
            escreve_soma(r_idx, 15, f"={expr_p}", fmt_num)
        else:
            ws.write_formula(
                r_idx,
                15,
                f'=SUMIFS(tLancamentos[Valor],tLancamentos[Linha DRE],$A{r_num},tLancamentos[Ano],pAno,tLancamentos[Mês],"<="&pMesCorte)',
                fmt_num,
            )

        # Q: % AV Acumulado (sobre Receita Líquida em $P$8; linhas de custo em magnitude positiva como no protótipo)
        num_av_p = f"P{r_num}" if (eh_subtotal or r_num == 6) else f"ABS(P{r_num})"
        escreve_soma(r_idx, 16, f'=IF($P$8=0,"–",{num_av_p}/$P$8)', fmt_pct)

        # R: Orçado Acumulado (só existe para 2025; para 2024 mostra "–")
        if eh_subtotal:
            expr_r = subtotais_soma[r_num].format(col="R")
            escreve_soma(r_idx, 17, f'=IF(COUNTIFS(tOrcamento[Ano],pAno)=0,"–",{expr_r})', fmt_num)
        else:
            ws.write_formula(
                r_idx,
                17,
                f'=IF(COUNTIFS(tOrcamento[Ano],pAno)=0,"–",SUMIFS(tOrcamento[Valor Orçado],tOrcamento[Linha DRE],$A{r_num},tOrcamento[Ano],pAno,tOrcamento[Mês],"<="&pMesCorte))',
                fmt_num,
            )

        # S: Desvio R$ Acumulado = Realizado - Orçado
        escreve_soma(r_idx, 18, f'=IF(ISNUMBER(R{r_num}),P{r_num}-R{r_num},"–")', fmt_desv_r)

        # T: Desvio % Acumulado = (Realizado - Orçado) / ABS(Orçado)
        ws.write_formula(
            r_idx,
            19,
            f'=IF(NOT(ISNUMBER(R{r_num})),"–",IF(R{r_num}=0,"–",(P{r_num}-R{r_num})/ABS(R{r_num})))',
            fmt_desv_pct,
        )

        # U: Mesmo período do ano anterior (pAno - 1, Mês <= pMesCorte)
        if eh_subtotal:
            expr_u = subtotais_soma[r_num].format(col="U")
            escreve_soma(r_idx, 20, f'=IF(COUNTIFS(tLancamentos[Ano],pAno-1)=0,"–",{expr_u})', fmt_num)
        else:
            ws.write_formula(
                r_idx,
                20,
                f'=IF(COUNTIFS(tLancamentos[Ano],pAno-1)=0,"–",SUMIFS(tLancamentos[Valor],tLancamentos[Linha DRE],$A{r_num},tLancamentos[Ano],pAno-1,tLancamentos[Mês],"<="&pMesCorte))',
                fmt_num,
            )

        # V: % AH Acumulado = (Realizado - Ano anterior) / ABS(Ano anterior)
        ws.write_formula(
            r_idx,
            21,
            f'=IF(NOT(ISNUMBER(U{r_num})),"–",IF(U{r_num}=0,"–",(P{r_num}-U{r_num})/ABS(U{r_num})))',
            fmt_desv_pct,
        )

        # 3. Bloco Ano Fechado (Cols X..AD -> índices 23..29)
        # X: Realizado Ano Fechado
        if eh_subtotal:
            expr_x = subtotais_soma[r_num].format(col="X")
            escreve_soma(r_idx, 23, f"={expr_x}", fmt_num)
        else:
            ws.write_formula(
                r_idx,
                23,
                f"=SUMIFS(tLancamentos[Valor],tLancamentos[Linha DRE],$A{r_num},tLancamentos[Ano],pAno)",
                fmt_num,
            )

        # Y: % AV Ano Fechado
        num_av_x = f"X{r_num}" if (eh_subtotal or r_num == 6) else f"ABS(X{r_num})"
        escreve_soma(r_idx, 24, f'=IF($X$8=0,"–",{num_av_x}/$X$8)', fmt_pct)

        # Z: Orçado Ano Fechado
        if eh_subtotal:
            expr_z = subtotais_soma[r_num].format(col="Z")
            escreve_soma(r_idx, 25, f'=IF(COUNTIFS(tOrcamento[Ano],pAno)=0,"–",{expr_z})', fmt_num)
        else:
            ws.write_formula(
                r_idx,
                25,
                f'=IF(COUNTIFS(tOrcamento[Ano],pAno)=0,"–",SUMIFS(tOrcamento[Valor Orçado],tOrcamento[Linha DRE],$A{r_num},tOrcamento[Ano],pAno))',
                fmt_num,
            )

        # AA: Desvio R$ Ano Fechado
        escreve_soma(r_idx, 26, f'=IF(ISNUMBER(Z{r_num}),X{r_num}-Z{r_num},"–")', fmt_desv_r)

        # AB: Desvio % Ano Fechado
        ws.write_formula(
            r_idx,
            27,
            f'=IF(NOT(ISNUMBER(Z{r_num})),"–",IF(Z{r_num}=0,"–",(X{r_num}-Z{r_num})/ABS(Z{r_num})))',
            fmt_desv_pct,
        )

        # AC: Ano Anterior Fechado (pAno - 1)
        if eh_subtotal:
            expr_ac = subtotais_soma[r_num].format(col="AC")
            escreve_soma(r_idx, 28, f'=IF(COUNTIFS(tLancamentos[Ano],pAno-1)=0,"–",{expr_ac})', fmt_num)
        else:
            ws.write_formula(
                r_idx,
                28,
                f'=IF(COUNTIFS(tLancamentos[Ano],pAno-1)=0,"–",SUMIFS(tLancamentos[Valor],tLancamentos[Linha DRE],$A{r_num},tLancamentos[Ano],pAno-1))',
                fmt_num,
            )

        # AD: % AH Ano Fechado
        ws.write_formula(
            r_idx,
            29,
            f'=IF(NOT(ISNUMBER(AC{r_num})),"–",IF(AC{r_num}=0,"–",(X{r_num}-AC{r_num})/ABS(AC{r_num})))',
            fmt_desv_pct,
        )

    # Formatação condicional nas colunas de Desvio R$, Desvio % e % AH (S, T, V, AA, AB, AD)
    # Usa critério "between" 0.00001 e 1e15 para positivo para não colorir strings "–"
    for col_letra in ("S", "T", "V", "AA", "AB", "AD"):
        rng = f"{col_letra}6:{col_letra}16"
        ws.conditional_format(rng, {
            "type": "cell", "criteria": "between", "minimum": 0.00001, "maximum": 1e15, "format": f["cf_light_good"],
        })
        ws.conditional_format(rng, {
            "type": "cell", "criteria": "<", "value": -0.00001, "format": f["cf_light_bad"],
        })

    # Larguras e agrupamento de colunas (B:M agrupadas em nível 1 para permitir recolher meses)
    ws.set_column("A:A", 28)
    ws.set_column("B:M", 13.5, None, {"level": 1})
    ws.set_column("N:N", 15.5)
    ws.set_column("O:O", 2.2)
    ws.set_column("P:P", 15.5)
    ws.set_column("Q:Q", 9.5)
    ws.set_column("R:S", 15.5)
    ws.set_column("T:T", 10.5)
    ws.set_column("U:U", 15.5)
    ws.set_column("V:V", 10.5)
    ws.set_column("W:W", 2.2)
    ws.set_column("X:X", 15.5)
    ws.set_column("Y:Y", 9.5)
    ws.set_column("Z:AA", 15.5)
    ws.set_column("AB:AB", 10.5)
    ws.set_column("AC:AC", 15.5)
    ws.set_column("AD:AD", 10.5)


def construir_aba_apoio(
    wb: xlsxwriter.Workbook,
    ws: xlsxwriter.worksheet.Worksheet,
    f: dict[str, xlsxwriter.format.Format],
    centros: list[dict],
) -> None:
    """Constrói a aba Apoio (oculta) com todas as tabelas auxiliares por fórmula para os 4 gráficos e KPIs."""
    configurar_pagina(ws, 1)
    ws.set_zoom(90)
    ws.hide()

    ws.write("A1", "Apoio Analítico dos Gráficos e KPIs (Alimentado 100% por Fórmulas Vivas)", f["sheet_title"])
    ws.write_formula("A2", '="Parâmetros ativos: pAno="&pAno&" | pMesCorte="&pMesCorte&" | pDataRef="&TEXT(DAY(pDataRef),"00")&"/"&TEXT(MONTH(pDataRef),"00")&"/"&YEAR(pDataRef)', f["sheet_sub"])

    # ------------------------------------------------------------------
    # BLOCO 1 (Linhas 4..15): Cascata da DRE do Ano (pAno)
    # ------------------------------------------------------------------
    ws.write("A3", "1. Dados do Gráfico de Cascata da DRE (pAno)", f["apoio_sec"])
    headers_cascata = [
        "Linha DRE", "Rótulo Eixo", "Valor Real (R$)", "Saldo Acumulado (R$)",
        "Base Invisível (R$ mi)", "Totais e Subtotais (R$ mi)", "Reduções (R$ mi)",
        "Topo da Barra (R$ mi)", "Rótulo (R$ mi)",
    ]
    for c_idx, h in enumerate(headers_cascata):
        ws.write(3, c_idx, h, f["apoio_th"])

    passos_cascata = [
        ("Receita Bruta", "Rec. Bruta", True),
        ("(−) Deduções", "Deduções", False),
        ("Receita Líquida", "Rec. Líquida", True),
        ("(−) CMV", "CMV", False),
        ("Lucro Bruto", "Lucro Bruto", True),
        ("(−) Despesas de Venda", "Desp. venda", False),
        ("(−) Despesas Fixas", "Desp. fixas", False),
        ("EBITDA", "EBITDA", True),
        ("(−) Depreciação e Financeiro", "Deprec./Fin.", False),
        ("(−) IR/CSLL", "IR/CSLL", False),
        ("Lucro Líquido", "Lucro Líq.", True),
    ]
    for idx, (nome_dre, rotulo_eixo, eh_total) in enumerate(passos_cascata):
        r_idx = 4 + idx      # 4..14 (linhas 5..15 do Excel)
        r_num = r_idx + 1    # 5..15
        dre_row = 6 + idx    # 6..16 em DRE_Gerencial

        ws.write(r_idx, 0, nome_dre, f["tbl_text"])
        ws.write(r_idx, 1, rotulo_eixo, f["tbl_text_c"])
        ws.write_formula(r_idx, 2, f"=DRE_Gerencial!X{dre_row}", f["apoio_num"])

        if eh_total:
            ws.write_formula(r_idx, 3, f"=C{r_num}", f["apoio_num"])
            ws.write_formula(r_idx, 4, "=0", f["apoio_mi"])
            ws.write_formula(r_idx, 5, f"=C{r_num}/1000000", f["apoio_mi"])
            ws.write_formula(r_idx, 6, "=0", f["apoio_mi"])
        else:
            ws.write_formula(r_idx, 3, f"=D{r_num-1}+C{r_num}", f["apoio_num"])
            ws.write_formula(r_idx, 4, f"=MAX(0,D{r_num}/1000000)", f["apoio_mi"])
            ws.write_formula(r_idx, 5, "=0", f["apoio_mi"])
            ws.write_formula(r_idx, 6, f"=ABS(C{r_num})/1000000", f["apoio_mi"])
        # série auxiliar invisível: rótulos acima de cada barra (topo = base + total + redução)
        ws.write_formula(r_idx, 7, f"=E{r_num}+F{r_num}+G{r_num}", f["apoio_mi"])
        ws.write_formula(r_idx, 8, f"=C{r_num}/1000000", f["apoio_rot"])

    # ------------------------------------------------------------------
    # BLOCO 2 (Linhas 19..31): Receita Líquida × Despesa Total por Mês (pAno)
    # ------------------------------------------------------------------
    ws.write("A18", "2. Receita Líquida × Despesa Total por Mês (pAno)", f["apoio_sec"])
    headers_mensal = [
        "Mês Nº", "Mês", "Receita Líquida (R$)", "Despesa Total (R$)",
        "Receita Líquida (R$ mi)", "Despesa Total (R$ mi)",
    ]
    for c_idx, h in enumerate(headers_mensal):
        ws.write(18, c_idx, h, f["apoio_th"])

    for m in range(1, 13):
        r_idx = 18 + m       # 19..30 (linhas 20..31 do Excel)
        r_num = r_idx + 1    # 20..31
        col_dre = xlsxwriter.utility.xl_col_to_name(m)  # B..M em DRE_Gerencial

        ws.write(r_idx, 0, m, f["tbl_int"])
        ws.write(r_idx, 1, MESES_ABREV[m - 1].lower(), f["tbl_text_c"])
        # Receita Líquida mensal = linha 8 da DRE_Gerencial
        ws.write_formula(r_idx, 2, f"=DRE_Gerencial!{col_dre}8", f["apoio_num"])
        # Despesa Total mensal = ABS(CMV + Desp. Venda + Desp. Fixas + Deprec./Fin. + IR/CSLL)
        ws.write_formula(
            r_idx,
            3,
            f"=ABS(DRE_Gerencial!{col_dre}9+DRE_Gerencial!{col_dre}11+DRE_Gerencial!{col_dre}12+DRE_Gerencial!{col_dre}14+DRE_Gerencial!{col_dre}15)",
            f["apoio_num"],
        )
        ws.write_formula(r_idx, 4, f"=C{r_num}/1000000", f["apoio_mi"])
        ws.write_formula(r_idx, 5, f"=D{r_num}/1000000", f["apoio_mi"])

    # ------------------------------------------------------------------
    # BLOCO 3 (Linhas 34..53): Despesas por Centro de Custo (pAno) — Ordenadas do maior para o menor por fórmula
    # ------------------------------------------------------------------
    ws.write("A33", "3A. Despesas por Centro de Custo — Apuração Bruta (pAno)", f["apoio_sec"])
    for c_idx, h in enumerate(["ID CC", "Centro de Custo", "Despesa Operacional (R$)", "Posição Ranking"]):
        ws.write(33, c_idx, h, f["apoio_th"])

    for idx in range(len(centros)):
        r_idx = 34 + idx     # 34..41 (linhas 35..42 do Excel)
        r_num = r_idx + 1    # 35..42
        cad_row = 4 + idx    # 4..11 em Cadastros (tCentroCusto em I3:J11)

        ws.write_formula(r_idx, 0, f"=Cadastros!I{cad_row}", f["tbl_int"])
        ws.write_formula(r_idx, 1, f"=Cadastros!J{cad_row}", f["tbl_text"])
        ws.write_formula(
            r_idx,
            2,
            f'=ROUND(ABS(SUMIFS(tLancamentos[Valor],tLancamentos[Centro de Custo],B{r_num},tLancamentos[Ano],pAno,tLancamentos[Linha DRE],"(−) Despesas de Venda")+SUMIFS(tLancamentos[Valor],tLancamentos[Centro de Custo],B{r_num},tLancamentos[Ano],pAno,tLancamentos[Linha DRE],"(−) Despesas Fixas")),2)',
            f["apoio_num"],
        )
        # Ranking decrescente com desempate determinístico por linha (compatível com Excel 2016+)
        ws.write_formula(r_idx, 3, f"=RANK(C{r_num},$C$35:$C$42,0)+COUNTIF($C$35:C{r_num},C{r_num})-1", f["tbl_int"])

    ws.write("A44", "3B. Despesas por Centro de Custo — Ordenadas do Maior para o Menor (pAno)", f["apoio_sec"])
    for c_idx, h in enumerate(["Ordem", "Centro de Custo", "Despesa (R$)", "Despesa (R$ mi)"]):
        ws.write(44, c_idx, h, f["apoio_th"])

    for pos in range(1, len(centros) + 1):
        r_idx = 44 + pos     # 45..52 (linhas 46..53 do Excel)
        r_num = r_idx + 1    # 46..53
        ws.write(r_idx, 0, pos, f["tbl_int"])
        ws.write_formula(r_idx, 1, f"=INDEX($B$35:$B$42,MATCH(A{r_num},$D$35:$D$42,0))", f["tbl_text"])
        ws.write_formula(r_idx, 2, f"=INDEX($C$35:$C$42,MATCH(A{r_num},$D$35:$D$42,0))", f["apoio_num"])
        ws.write_formula(r_idx, 3, f"=C{r_num}/1000000", f["apoio_mi"])

    # ------------------------------------------------------------------
    # BLOCO 4 (Linhas 57..70): Aging dos Recebíveis e Inadimplência em pDataRef
    # ------------------------------------------------------------------
    ws.write("A56", "4. Aging dos Recebíveis e Inadimplência em pDataRef", f["apoio_sec"])
    for c_idx, h in enumerate(["Faixa", "Rótulo Eixo", "Saldo em Aberto (R$)", "Saldo em Aberto (R$ mi)"]):
        ws.write(56, c_idx, h, f["apoio_th"])

    base_aberto_vazio = 'tTitulos[Valor],tTitulos[Tipo],"Receber",tTitulos[Emissão],"<="&pDataRef,tTitulos[Pagamento],""'
    base_aberto_apos = 'tTitulos[Valor],tTitulos[Tipo],"Receber",tTitulos[Emissão],"<="&pDataRef,tTitulos[Pagamento],">"&pDataRef'

    faixas_aging = [
        (
            "A vencer",
            "A vencer",
            f'=SUMIFS({base_aberto_vazio},tTitulos[Vencimento],">="&pDataRef)+SUMIFS({base_aberto_apos},tTitulos[Vencimento],">="&pDataRef)',
        ),
        (
            "1–30 dias",
            "1–30",
            f'=SUMIFS({base_aberto_vazio},tTitulos[Vencimento],"<"&pDataRef,tTitulos[Vencimento],">="&(pDataRef-30))+SUMIFS({base_aberto_apos},tTitulos[Vencimento],"<"&pDataRef,tTitulos[Vencimento],">="&(pDataRef-30))',
        ),
        (
            "31–60 dias",
            "31–60",
            f'=SUMIFS({base_aberto_vazio},tTitulos[Vencimento],"<"&(pDataRef-30),tTitulos[Vencimento],">="&(pDataRef-60))+SUMIFS({base_aberto_apos},tTitulos[Vencimento],"<"&(pDataRef-30),tTitulos[Vencimento],">="&(pDataRef-60))',
        ),
        (
            "61–90 dias",
            "61–90",
            f'=SUMIFS({base_aberto_vazio},tTitulos[Vencimento],"<"&(pDataRef-60),tTitulos[Vencimento],">="&(pDataRef-90))+SUMIFS({base_aberto_apos},tTitulos[Vencimento],"<"&(pDataRef-60),tTitulos[Vencimento],">="&(pDataRef-90))',
        ),
        (
            "+90 dias",
            "+90",
            f'=SUMIFS({base_aberto_vazio},tTitulos[Vencimento],"<"&(pDataRef-90))+SUMIFS({base_aberto_apos},tTitulos[Vencimento],"<"&(pDataRef-90))',
        ),
    ]

    for idx, (nome_faixa, rotulo, form_Aging) in enumerate(faixas_aging):
        r_idx = 57 + idx     # 57..61 (linhas 58..62 do Excel)
        r_num = r_idx + 1    # 58..62
        ws.write(r_idx, 0, nome_faixa, f["tbl_text"])
        ws.write(r_idx, 1, rotulo, f["tbl_text_c"])
        ws.write_formula(r_idx, 2, form_Aging, f["apoio_num"])
        ws.write_formula(r_idx, 3, f"=C{r_num}/1000000", f["apoio_mi"])

    # Linha 63: Carteira a Receber em aberto em pDataRef
    ws.write(62, 0, "Carteira a Receber em Aberto (pDataRef)", f["tbl_text"])
    ws.write_formula(62, 2, "=SUM(C58:C62)", f["apoio_num"])
    # Linha 64: Vencidos há mais de 30 dias em pDataRef (vencimento < pDataRef - 30)
    ws.write(63, 0, "Vencidos > 30 dias (pDataRef)", f["tbl_text"])
    ws.write_formula(63, 2, "=SUM(C60:C62)", f["apoio_num"])
    # Linha 65: Inadimplência % em pDataRef
    ws.write(64, 0, "Inadimplência % (pDataRef)", f["tbl_text"])
    ws.write_formula(64, 2, "=IF(C63=0,0,C64/C63)", f["apoio_pct"])

    # Linha 66: Data de referência do ano anterior (pDataRef - 1 ano)
    ws.write(65, 0, "Data Ref. Ano Anterior", f["tbl_text"])
    ws.write_formula(65, 2, "=DATE(YEAR(pDataRef)-1,MONTH(pDataRef),DAY(pDataRef))", f["apoio_date"])
    # Linha 67: Carteira em aberto na data de referência do ano anterior
    ws.write(66, 0, "Carteira em Aberto Ano Anterior", f["tbl_text"])
    ws.write_formula(
        66,
        2,
        '=SUMIFS(tTitulos[Valor],tTitulos[Tipo],"Receber",tTitulos[Emissão],"<="&C66,tTitulos[Pagamento],"")+SUMIFS(tTitulos[Valor],tTitulos[Tipo],"Receber",tTitulos[Emissão],"<="&C66,tTitulos[Pagamento],">"&C66)',
        f["apoio_num"],
    )
    # Linha 68: Vencidos > 30 dias na data de referência do ano anterior
    ws.write(67, 0, "Vencidos > 30 dias Ano Anterior", f["tbl_text"])
    ws.write_formula(
        67,
        2,
        '=SUMIFS(tTitulos[Valor],tTitulos[Tipo],"Receber",tTitulos[Emissão],"<="&C66,tTitulos[Pagamento],"",tTitulos[Vencimento],"<"&(C66-30))+SUMIFS(tTitulos[Valor],tTitulos[Tipo],"Receber",tTitulos[Emissão],"<="&C66,tTitulos[Pagamento],">"&C66,tTitulos[Vencimento],"<"&(C66-30))',
        f["apoio_num"],
    )
    # Linha 69: Inadimplência % no ano anterior
    ws.write(68, 0, "Inadimplência % Ano Anterior", f["tbl_text"])
    ws.write_formula(68, 2, '=IF(C67=0,"–",C68/C67)', f["apoio_pct"])
    # Linha 70: Variação da Inadimplência em p.p.
    ws.write(69, 0, "Variação Inadimplência (p.p.)", f["tbl_text"])
    ws.write_formula(69, 2, '=IF(NOT(ISNUMBER(C69)),"–",(C65-C69)*100)', f["apoio_mi"])

    ws.set_column("A:B", 28)
    ws.set_column("C:G", 20)


def pintar_fundo_painel(
    ws: xlsxwriter.worksheet.Worksheet,
    r1: int,
    c1: int,
    r2: int,
    c2: int,
    f: dict[str, xlsxwriter.format.Format],
    titulo: str,
    formula_subtitulo: str,
) -> None:
    """Desenha um card/painel escuro (#162236) com cabeçalho e subtítulo para abrigar gráficos ou tabelas."""
    ws.merge_range(r1, c1, r1, c2, titulo, f["panel_hdr"])
    ws.merge_range(r1 + 1, c1, r1 + 1, c2, "", f["panel_sub"])
    ws.write_formula(r1 + 1, c1, formula_subtitulo, f["panel_sub"])
    for r in range(r1 + 2, r2 + 1):
        for c in range(c1, c2 + 1):
            ws.write_blank(r, c, None, f["panel_box"])


def construir_aba_dashboard(
    wb: xlsxwriter.Workbook,
    ws: xlsxwriter.worksheet.Worksheet,
    f: dict[str, xlsxwriter.format.Format],
) -> None:
    """Constrói a aba principal Dashboard (tema escuro, 5 KPIs, 4 gráficos nativos e DRE resumida)."""
    configurar_pagina(ws, 1)
    ws.hide_gridlines(2)
    ws.set_zoom(90)
    ws.freeze_panes(4, 0)
    ws.activate()

    # Preenche a tela inteira (linhas 1 a 36, colunas A a Z) com o fundo escuro #0D1524
    for r in range(38):
        ws.set_row(r, 20, f["dash_canvas"])
    ws.set_row(0, 8, f["dash_canvas"])
    ws.set_row(1, 24, f["dash_canvas"])
    ws.set_row(2, 22, f["dash_canvas"])
    ws.set_row(3, 8, f["dash_canvas"])
    ws.set_row(4, 18, f["dash_canvas"])
    ws.set_row(5, 28, f["dash_canvas"])
    ws.set_row(6, 19, f["dash_canvas"])
    ws.set_row(7, 19, f["dash_canvas"])
    ws.set_row(8, 8, f["dash_canvas"])
    ws.set_row(9, 20, f["dash_canvas"])
    ws.set_row(10, 16, f["dash_canvas"])
    ws.set_row(21, 8, f["dash_canvas"])
    ws.set_row(22, 20, f["dash_canvas"])
    ws.set_row(23, 16, f["dash_canvas"])

    # Larguras das colunas (A..R cabendo em ~1720 px)
    larguras = {
        0: 2.0,   # A: margem esquerda
        1: 19.0,  # B: Card 1 esq
        2: 19.0,  # C: Card 1 dir
        3: 2.0,   # D: espaço
        4: 19.0,  # E: Card 2 esq
        5: 19.0,  # F: Card 2 dir
        6: 2.0,   # G: espaço
        7: 21.0,  # H: Card 3 esq
        8: 21.0,  # I: Card 3 dir
        9: 2.0,   # J: espaço central
        10: 19.0, # K: Card 4 esq
        11: 19.0, # L: Card 4 dir
        12: 2.0,  # M: espaço
        13: 14.5, # N: Card 5 col 1 / DRE Realizado
        14: 9.5,  # O: Card 5 col 2 / DRE % AV
        15: 14.5, # P: Card 5 col 3 / DRE Orçado
        16: 11.0, # Q: Card 5 col 4 / DRE Desvio %
        17: 2.0,  # R: margem direita
    }
    for c_idx, w in larguras.items():
        ws.set_column(c_idx, c_idx, w, f["dash_canvas"])
    ws.set_column(18, 26, 2.0, f["dash_canvas"])

    # ------------------------------------------------------------------
    # CABEÇALHO E CONTROLES (Linhas 2 e 3 -> índices 1 e 2)
    # ------------------------------------------------------------------
    ws.merge_range("B2:J2", "Norte Embalagens — Dashboard financeiro", f["dash_title"])
    ws.merge_range(
        "B3:J3",
        "Empresa fictícia · dados sintéticos · Henry Santos | Power BI & Data Design",
        f["dash_subtitle"],
    )

    # Controle 1: Ano (pAno em K3)
    ws.write("K2", "ANO (pAno)", f["ctrl_label"])
    ws.write_number("K3", 2025, f["ctrl_val_int"])
    wb.define_name("pAno", "=Dashboard!$K$3")
    ws.data_validation("K3", {
        "validate": "list",
        "source": ["2024", "2025"],
        "input_title": "Ano da DRE",
        "input_message": "Selecione 2024 ou 2025",
    })

    # Controle 2: Mês de corte (pMesCorte em L3)
    ws.write("L2", "MÊS CORTE (pMesCorte)", f["ctrl_label"])
    ws.write_number("L3", 12, f["ctrl_val_int"])
    wb.define_name("pMesCorte", "=Dashboard!$L$3")
    ws.data_validation("L3", {
        "validate": "list",
        "source": [str(m) for m in range(1, 13)],
        "input_title": "Mês de Corte",
        "input_message": "Selecione o mês limite (1 a 12) para o acumulado",
    })

    # Espaçador M2:M3 no cabeçalho
    ws.write_blank("M2", None, f["ctrl_label"])
    ws.write_blank("M3", None, f["dash_subtitle"])

    # Controle 3: Data de referência dos recebíveis (pDataRef em N3)
    ws.merge_range("N2:O2", "DATA REF. (pDataRef)", f["ctrl_label"])
    ws.write_datetime("N3", dt.date(2025, 12, 31), f["ctrl_val_date"])
    ws.write_blank("O3", None, f["dash_subtitle"])
    wb.define_name("pDataRef", "=Dashboard!$N$3")
    ws.data_validation("N3", {
        "validate": "date",
        "criteria": "between",
        "minimum": dt.date(2024, 1, 1),
        "maximum": dt.date(2026, 12, 31),
        "input_title": "Data de Referência",
        "input_message": "Informe uma data entre 01/01/2024 e 31/12/2026",
    })

    # Indicador de escopo ativo em P2:Q3
    ws.merge_range("P2:Q2", "ESCOPO ATIVO", f["ctrl_info_top"])
    ws.merge_range("P3:Q3", "", f["ctrl_info_bot"])
    ws.write_formula("P3", '="Ano "&pAno&" · Acum. 1–"&pMesCorte', f["ctrl_info_bot"])

    # ------------------------------------------------------------------
    # 5 CARDS DE KPI (Linhas 5 a 8 -> índices 4 a 7)
    # ------------------------------------------------------------------
    # Card 1 (B5:C8): Receita Líquida
    ws.write("B5", "1  RECEITA LÍQUIDA", f["card_lbl_azul"])
    ws.write("C5", "ERP · pAno", f["card_tag_azul"])
    ws.merge_range("B6:C6", "", f["card_val_curr"])
    ws.write_formula("B6", "=DRE_Gerencial!X8", f["card_val_curr"])
    ws.write_formula("B7", "=DRE_Gerencial!AD8", f["card_chip_pct"])
    ws.write_formula("C7", '="vs "&(pAno-1)', f["card_vs"])
    ws.write("B8", "Desvio vs Orçado:", f["card_ctx_lbl"])
    ws.write_formula("C8", "=DRE_Gerencial!AB8", f["card_ctx_pct"])

    # Card 2 (E5:F8): Margem Bruta %
    ws.write("E5", "2  MARGEM BRUTA %", f["card_lbl_sec"])
    ws.write("F5", "ERP · pAno", f["card_tag_sec"])
    ws.merge_range("E6:F6", "", f["card_val_pct"])
    ws.write_formula("E6", "=IF(DRE_Gerencial!X8=0,0,DRE_Gerencial!X10/DRE_Gerencial!X8)", f["card_val_pct"])
    ws.write_formula(
        "E7",
        '=IF(NOT(ISNUMBER(DRE_Gerencial!AC8)),"–",IF(OR(DRE_Gerencial!X8=0,DRE_Gerencial!AC8=0),"–",(DRE_Gerencial!X10/DRE_Gerencial!X8-DRE_Gerencial!AC10/DRE_Gerencial!AC8)*100))',
        f["card_chip_pp"],
    )
    ws.write_formula("F7", '="vs "&(pAno-1)', f["card_vs"])
    ws.write("E8", "Lucro Bruto:", f["card_ctx_lbl"])
    ws.write_formula("F8", "=DRE_Gerencial!X10", f["card_ctx_curr"])

    # Card 3 (H5:I8): EBITDA (com margem %)
    ws.write("H5", "3  EBITDA", f["card_lbl_azul"])
    ws.write("I5", "ERP · pAno", f["card_tag_azul"])
    ws.merge_range("H6:I6", "", f["card_val_curr"])
    ws.write_formula("H6", "=DRE_Gerencial!X13", f["card_val_curr"])
    ws.write_formula("H7", "=DRE_Gerencial!AD13", f["card_chip_pct"])
    ws.write_formula("I7", '="vs "&(pAno-1)', f["card_vs"])
    ws.write("H8", "Margem EBITDA:", f["card_ctx_lbl"])
    ws.write_formula("I8", "=IF(DRE_Gerencial!X8=0,0,DRE_Gerencial!X13/DRE_Gerencial!X8)", f["card_ctx_pct_plain"])

    # Card 4 (K5:L8): Lucro Líquido (com margem %)
    ws.write("K5", "4  LUCRO LÍQUIDO", f["card_lbl_sec"])
    ws.write("L5", "ERP · pAno", f["card_tag_sec"])
    ws.merge_range("K6:L6", "", f["card_val_curr"])
    ws.write_formula("K6", "=DRE_Gerencial!X16", f["card_val_curr"])
    ws.write_formula("K7", "=DRE_Gerencial!AD16", f["card_chip_pct"])
    ws.write_formula("L7", '="vs "&(pAno-1)', f["card_vs"])
    ws.write("K8", "Margem Líquida:", f["card_ctx_lbl"])
    ws.write_formula("L8", "=IF(DRE_Gerencial!X8=0,0,DRE_Gerencial!X16/DRE_Gerencial!X8)", f["card_ctx_pct_plain"])

    # Card 5 (N5:Q8): Inadimplência % (>30 dias em pDataRef)
    ws.merge_range("N5:O5", "5  INADIMPLÊNCIA %", f["card_lbl_alerta"])
    ws.write_blank("P5", None, f["card_top_mid_alerta"])
    ws.write("Q5", "Títulos · pDataRef", f["card_tag_alerta"])
    ws.merge_range("N6:Q6", "", f["card_val_pct_alerta"])
    ws.write_formula("N6", "=Apoio!C65", f["card_val_pct_alerta"])
    ws.merge_range("N7:O7", "", f["card_chip_pp"])
    ws.write_formula("N7", "=Apoio!C70", f["card_chip_pp"])
    ws.merge_range("P7:Q7", "", f["card_vs"])
    ws.write_formula("P7", '="vs "&TEXT(DAY(Apoio!C66),"00")&"/"&TEXT(MONTH(Apoio!C66),"00")&"/"&YEAR(Apoio!C66)', f["card_vs"])
    ws.merge_range("N8:O8", "Vencidos > 30 dias:", f["card_ctx_lbl"])
    ws.merge_range("P8:Q8", "", f["card_ctx_curr"])
    ws.write_formula("P8", "=Apoio!C64", f["card_ctx_curr"])

    # Formatação condicional nos chips dos Cards 1 a 4 (positivo = verde, negativo = vermelho)
    for cel_chip in ("B7", "E7", "H7", "K7", "C8"):
        ws.conditional_format(cel_chip, {
            "type": "cell", "criteria": "between", "minimum": 0.00001, "maximum": 1e15, "format": f["cf_dark_good"],
        })
        ws.conditional_format(cel_chip, {
            "type": "cell", "criteria": "<", "value": -0.00001, "format": f["cf_dark_bad"],
        })

    # No Card 5 (Inadimplência), aumento (>0) é ruim (vermelho) e queda (<0) é bom (verde)
    ws.conditional_format("N7:O7", {
        "type": "cell", "criteria": "between", "minimum": 0.00001, "maximum": 1e15, "format": f["cf_dark_bad"],
    })
    ws.conditional_format("N7:O7", {
        "type": "cell", "criteria": "<", "value": -0.00001, "format": f["cf_dark_good"],
    })

    # ------------------------------------------------------------------
    # LINHA VISUAL 1 (Linhas 10 a 21 -> índices 9 a 20): Gráficos 1 e 2
    # ------------------------------------------------------------------
    pintar_fundo_painel(
        ws, 9, 1, 20, 8, f,
        "Da receita ao lucro líquido — DRE em cascata (R$ mi)",
        '="Ano "&pAno&" · barras azuis = totais e subtotais · barras vermelhas = deduções, custos e despesas"',
    )
    pintar_fundo_painel(
        ws, 9, 10, 20, 16, f,
        "Receita líquida × despesa total por mês (R$ mi)",
        '="Evolução mensal em "&pAno&" · azul = Receita Líquida · cinza-azulado = Custos + Despesas"',
    )

    # Gráfico 1: Cascata da DRE do ano (colunas empilhadas)
    ch_cascata = wb.add_chart({"type": "column", "subtype": "stacked"})
    ch_cascata.add_series({
        "name": "Base",
        "categories": "=Apoio!$B$5:$B$15",
        "values": "=Apoio!$E$5:$E$15",
        "fill": {"none": True},
        "border": {"none": True},
        "gap": 45,
    })
    ch_cascata.add_series({
        "name": "Totais / Subtotais",
        "categories": "=Apoio!$B$5:$B$15",
        "values": "=Apoio!$F$5:$F$15",
        "fill": {"color": COR_MARCA},
        "border": {"none": True},
    })
    ch_cascata.add_series({
        "name": "Deduções / Custos / Despesas",
        "categories": "=Apoio!$B$5:$B$15",
        "values": "=Apoio!$G$5:$G$15",
        "fill": {"color": COR_RUIM},
        "border": {"none": True},
    })
    ln = wb.add_chart({"type": "line"})
    ln.add_series({
        "name": "Rótulos",
        "categories": "=Apoio!$B$5:$B$15",
        "values": "=Apoio!$H$5:$H$15",
        "line": {"none": True},
        "marker": {"type": "none"},
        "data_labels": {
            "value": True,
            "position": "above",
            "custom": [{"value": f"=Apoio!$I${r}"} for r in range(5, 16)],
            "font": {"name": "Segoe UI", "size": 9, "bold": True, "color": COR_TEXTO},
        },
    })
    ch_cascata.combine(ln)
    ch_cascata.set_title({"none": True})
    ch_cascata.set_legend({
        "position": "top",
        "delete_series": [0, 3],
        "font": {"name": "Segoe UI", "size": 8, "color": COR_TEXTO_SEC},
    })
    ch_cascata.set_x_axis({
        "num_font": {"name": "Segoe UI", "size": 8, "color": COR_TEXTO_SEC},
        "line": {"color": COR_BORDA},
        "major_gridlines": {"visible": False},
    })
    ch_cascata.set_y_axis({
        "num_font": {"name": "Segoe UI", "size": 8, "color": COR_TEXTO_SEC},
        "num_format": "0",
        "line": {"none": True},
        "major_gridlines": {"visible": True, "line": {"color": COR_BORDA, "dash_type": "dash"}},
    })
    ch_cascata.set_chartarea({"fill": {"color": COR_PAINEL}, "border": {"none": True}})
    ch_cascata.set_plotarea({"fill": {"color": COR_PAINEL}, "border": {"none": True}})
    ws.insert_chart("B12", ch_cascata, {"x_offset": 4, "y_offset": 2, "x_scale": 1.80, "y_scale": 0.72})

    # Gráfico 2: Receita Líquida × Despesa Total por Mês (colunas agrupadas)
    ch_mensal = wb.add_chart({"type": "column"})
    ch_mensal.add_series({
        "name": "Receita Líquida",
        "categories": "=Apoio!$B$20:$B$31",
        "values": "=Apoio!$E$20:$E$31",
        "fill": {"color": COR_MARCA},
        "border": {"none": True},
        "gap": 75,
        "overlap": -12,
        "data_labels": {
            "value": True,
            "num_format": "0.0",
            "font": {"name": "Segoe UI", "size": 7.5, "bold": True, "color": COR_TEXTO},
        },
    })
    ch_mensal.add_series({
        "name": "Despesa Total",
        "categories": "=Apoio!$B$20:$B$31",
        "values": "=Apoio!$F$20:$F$31",
        "fill": {"color": COR_SEC},
        "border": {"none": True},
        "data_labels": {
            "value": True,
            "num_format": "0.0",
            "font": {"name": "Segoe UI", "size": 7, "color": COR_TEXTO_SEC},
        },
    })
    ch_mensal.set_title({"none": True})
    ch_mensal.set_legend({
        "position": "top",
        "font": {"name": "Segoe UI", "size": 8, "color": COR_TEXTO_SEC},
    })
    ch_mensal.set_x_axis({
        "num_font": {"name": "Segoe UI", "size": 8, "color": COR_TEXTO_SEC},
        "line": {"color": COR_BORDA},
        "major_gridlines": {"visible": False},
    })
    ch_mensal.set_y_axis({
        "num_font": {"name": "Segoe UI", "size": 8, "color": COR_TEXTO_SEC},
        "num_format": "0.0",
        "line": {"none": True},
        "major_gridlines": {"visible": True, "line": {"color": COR_BORDA, "dash_type": "dash"}},
    })
    ch_mensal.set_chartarea({"fill": {"color": COR_PAINEL}, "border": {"none": True}})
    ch_mensal.set_plotarea({"fill": {"color": COR_PAINEL}, "border": {"none": True}})
    ws.insert_chart("K12", ch_mensal, {"x_offset": 4, "y_offset": 2, "x_scale": 1.38, "y_scale": 0.72})

    # ------------------------------------------------------------------
    # LINHA VISUAL 2 (Linhas 23 a 34 -> índices 22 a 33): Gráfico 3, Gráfico 4 e DRE Resumida
    # ------------------------------------------------------------------
    pintar_fundo_painel(
        ws, 22, 1, 33, 5, f,
        "Despesas por centro de custo (R$ mi)",
        '="Ano "&pAno&" · Despesas de Venda + Fixas (ordenadas por fórmula)"',
    )
    pintar_fundo_painel(
        ws, 22, 7, 33, 8, f,
        "Aging dos recebíveis (R$ mi)",
        '="Carteira aberta em "&TEXT(DAY(pDataRef),"00")&"/"&TEXT(MONTH(pDataRef),"00")&"/"&YEAR(pDataRef)',
    )
    pintar_fundo_painel(
        ws, 22, 10, 33, 16, f,
        "DRE gerencial resumida (R$)",
        '="Acumulado 1–"&pMesCorte&" de "&pAno&" · % AV sobre Receita Líquida · Desvio % contra o Orçado"',
    )

    # Gráfico 3: Despesas por centro de custo (barras horizontais ordenadas)
    ch_cc = wb.add_chart({"type": "bar"})
    ch_cc.add_series({
        "name": "Despesas (R$ mi)",
        "categories": "=Apoio!$B$46:$B$53",
        "values": "=Apoio!$D$46:$D$53",
        "fill": {"color": COR_MARCA},
        "border": {"none": True},
        "gap": 55,
        "data_labels": {
            "value": True,
            "num_format": "0.00",
            "font": {"name": "Segoe UI", "size": 8, "bold": True, "color": COR_TEXTO},
        },
    })
    ch_cc.set_title({"none": True})
    ch_cc.set_legend({"none": True})
    ch_cc.set_y_axis({
        "reverse": True,
        "num_font": {"name": "Segoe UI", "size": 8, "color": COR_TEXTO},
        "line": {"color": COR_BORDA},
        "major_gridlines": {"visible": False},
    })
    ch_cc.set_x_axis({
        "num_font": {"name": "Segoe UI", "size": 7.5, "color": COR_TEXTO_SEC},
        "num_format": "0.0",
        "line": {"none": True},
        "major_gridlines": {"visible": True, "line": {"color": COR_BORDA, "dash_type": "dash"}},
    })
    ch_cc.set_chartarea({"fill": {"color": COR_PAINEL}, "border": {"none": True}})
    ch_cc.set_plotarea({"fill": {"color": COR_PAINEL}, "border": {"none": True}})
    ws.insert_chart("B25", ch_cc, {"x_offset": 4, "y_offset": 2, "x_scale": 1.15, "y_scale": 0.72})

    # Gráfico 4: Aging dos recebíveis em pDataRef
    ch_aging = wb.add_chart({"type": "column"})
    ch_aging.add_series({
        "name": "Recebíveis (R$ mi)",
        "categories": "=Apoio!$B$58:$B$62",
        "values": "=Apoio!$D$58:$D$62",
        "fill": {"color": COR_MARCA},
        "border": {"none": True},
        "gap": 55,
        "data_labels": {
            "value": True,
            "num_format": "0.00",
            "font": {"name": "Segoe UI", "size": 8, "bold": True, "color": COR_TEXTO},
        },
    })
    ch_aging.set_title({"none": True})
    ch_aging.set_legend({"none": True})
    ch_aging.set_x_axis({
        "num_font": {"name": "Segoe UI", "size": 7.5, "color": COR_TEXTO_SEC},
        "line": {"color": COR_BORDA},
        "major_gridlines": {"visible": False},
    })
    ch_aging.set_y_axis({
        "num_font": {"name": "Segoe UI", "size": 7.5, "color": COR_TEXTO_SEC},
        "num_format": "0.0",
        "line": {"none": True},
        "major_gridlines": {"visible": True, "line": {"color": COR_BORDA, "dash_type": "dash"}},
    })
    ch_aging.set_chartarea({"fill": {"color": COR_PAINEL}, "border": {"none": True}})
    ch_aging.set_plotarea({"fill": {"color": COR_PAINEL}, "border": {"none": True}})
    ws.insert_chart("H25", ch_aging, {"x_offset": 4, "y_offset": 2, "x_scale": 0.64, "y_scale": 0.72})

    # ------------------------------------------------------------------
    # DRE RESUMIDA (7 LINHAS) AO PÉ DO PAINEL (K25:Q33 -> índices 24 a 32)
    # ------------------------------------------------------------------
    ws.merge_range("K25:M25", "Conta DRE", f["dres_th_l"])
    ws.write("N25", "Realizado", f["dres_th_r"])
    ws.write("O25", "% AV", f["dres_th_r"])
    ws.write("P25", "Orçado", f["dres_th_r"])
    ws.write("Q25", "Desvio %", f["dres_th_r_end"])

    # 7 linhas da DRE resumida (apontando para o bloco Acumulado 1..pMesCorte em DRE_Gerencial)
    linhas_resumo = [
        ("Receita Líquida", 8, False),
        ("(−) CMV", 9, False),
        ("Lucro Bruto", 10, True),
        ("(−) Despesas de Venda", 11, False),
        ("(−) Despesas Fixas", 12, False),
        ("EBITDA", 13, True),
        ("Lucro Líquido", 16, True),
    ]
    for idx, (rotulo, dre_r, eh_sub) in enumerate(linhas_resumo):
        r_idx = 25 + idx  # linhas 26..32 do Excel
        ws.merge_range(r_idx, 10, r_idx, 12, rotulo, f["dres_lbl_sub"] if eh_sub else f["dres_lbl"])
        ws.write_formula(r_idx, 13, f"=DRE_Gerencial!P{dre_r}", f["dres_val_sub"] if eh_sub else f["dres_val"])
        ws.write_formula(r_idx, 14, f"=DRE_Gerencial!Q{dre_r}", f["dres_pct_sub"] if eh_sub else f["dres_pct"])
        ws.write_formula(r_idx, 15, f"=DRE_Gerencial!R{dre_r}", f["dres_val_sub"] if eh_sub else f["dres_val"])
        ws.write_formula(r_idx, 16, f"=DRE_Gerencial!T{dre_r}", f["dres_desv_sub"] if eh_sub else f["dres_desv"])

    ws.merge_range(
        "K33:Q33",
        "Convenção de sinal: receitas (+), custos e despesas (−) · Desvio % > 0 favorável (verde) / < 0 desfavorável (vermelho)",
        f["dres_foot"],
    )

    ws.conditional_format("Q26:Q32", {
        "type": "cell", "criteria": "between", "minimum": 0.00001, "maximum": 1e15, "format": f["cf_dark_good"],
    })
    ws.conditional_format("Q26:Q32", {
        "type": "cell", "criteria": "<", "value": -0.00001, "format": f["cf_dark_bad"],
    })


def normalizar_xlsx_deterministico(buf: io.BytesIO, caminho_saida: str) -> None:
    """Normaliza timestamps e metadados do ZIP (.xlsx) para reprodutibilidade byte a byte."""
    buf.seek(0)
    with zipfile.ZipFile(buf, "r") as zin, zipfile.ZipFile(caminho_saida, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in sorted(zin.infolist(), key=lambda x: x.filename):
            dados = zin.read(info.filename)
            if info.filename == "docProps/core.xml":
                dados = re.sub(
                    rb"(<dcterms:(?:created|modified)[^>]*>)[^<]+(</dcterms:(?:created|modified)>)",
                    rb"\g<1>2025-12-31T00:00:00Z\g<2>",
                    dados,
                )
            novo_info = zipfile.ZipInfo(filename=info.filename, date_time=TIMESTAMP_ZIP)
            novo_info.compress_type = zipfile.ZIP_DEFLATED
            novo_info.external_attr = info.external_attr
            zout.writestr(novo_info, dados)


def main() -> None:
    pasta_script = os.path.dirname(os.path.abspath(__file__))
    pasta_csv = os.path.normpath(os.path.join(pasta_script, "..", "dados", "csv"))
    caminho_saida = os.path.join(pasta_script, "Dashboard_Financeiro_DRE_Executivo.xlsx")

    bases = carregar_bases(pasta_csv)

    buf = io.BytesIO()
    wb = xlsxwriter.Workbook(buf, {"in_memory": True})
    wb.set_properties({
        "title": "Norte Embalagens — Dashboard Financeiro e DRE Executivo",
        "subject": "Demonstrativo de Resultado (DRE), Orçado x Realizado e Recebíveis",
        "author": "Henry Santos",
        "company": "",
        "created": DATA_CRIACAO,
    })

    f = criar_formatos(wb)

    # Criação das 7 abas na ordem exata especificada
    ws_dash = wb.add_worksheet("Dashboard")
    ws_dre = wb.add_worksheet("DRE_Gerencial")
    ws_lanc = wb.add_worksheet("Base_Lancamentos")
    ws_orc = wb.add_worksheet("Base_Orcamento")
    ws_tit = wb.add_worksheet("Base_Titulos")
    ws_cad = wb.add_worksheet("Cadastros")
    ws_apoio = wb.add_worksheet("Apoio")

    construir_aba_cadastros(wb, ws_cad, f, bases["plano"], bases["centros"])
    construir_aba_lancamentos(wb, ws_lanc, f, bases["lancamentos"])
    construir_aba_orcamento(wb, ws_orc, f, bases["orcamento"])
    construir_aba_titulos(wb, ws_tit, f, bases["titulos"])
    construir_aba_dre(wb, ws_dre, f)
    construir_aba_apoio(wb, ws_apoio, f, bases["centros"])
    construir_aba_dashboard(wb, ws_dash, f)

    wb.close()
    normalizar_xlsx_deterministico(buf, caminho_saida)
    print("Arquivo Excel gerado com sucesso:", caminho_saida)


if __name__ == "__main__":
    main()
