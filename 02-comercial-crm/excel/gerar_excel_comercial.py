"""Gerador determinístico do arquivo Excel executivo do Projeto 2 (Comercial, CRM e Curva ABC).

Lê os CSVs de `../dados/csv/` (UTF-8 com BOM, separador `;`) e gera
`Dashboard_Comercial_Curva_ABC.xlsx` na mesma pasta deste script, com
Tabelas oficiais do Excel, nomes definidos e 100% das métricas, rankings e gráficos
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

# Paleta do tema claro (idêntica ao protótipo do Projeto 2 - seções 4 e 6.2 do report-spec.md)
COR_FUNDO = "#F4F6FA"
COR_PAINEL = "#FFFFFF"
COR_BORDA = "#E2E7EF"
COR_TEXTO = "#111A2E"
COR_TEXTO_SEC = "#4B5A72"
COR_TEXTO_TERC = "#8A97AB"
COR_MARCA = "#4453D3"
COR_MARCA_SEC = "#A8B1F0"
COR_BOM = "#1E9468"
COR_RUIM = "#C8455A"
COR_ATENCAO = "#B87A14"

# Barra superior / cabeçalho escuro executivo
COR_CAB_DARK = "#18213A"
COR_CAB_DARK_TEXT = "#FFFFFF"

# Cores de destaque e formatação condicional (estilo soft corporativo)
COR_VERDE_FUNDO = "#E6F6F0"
COR_VERDE_TEXTO = "#16654E"
COR_VERM_FUNDO = "#FCEBEC"
COR_VERM_TEXTO = "#9E2A35"
COR_AMBAR_FUNDO = "#FEF3D6"
COR_AMBAR_TEXTO = "#8F5B00"
COR_INDIGO_FUNDO = "#EEF0FC"
COR_INDIGO_TEXTO = "#2C3AA8"
COR_ZEBRA_CLARA = "#F8FAFC"
COR_BORDA_CLARA = "#E2E7EF"

MESES_ABREV = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
REGIONAIS = ["Sudeste", "Sul", "Nordeste", "Norte"]
CATEGORIAS = [
    "Bebidas", "Mercearia", "Higiene e Limpeza", "Laticínios",
    "Congelados", "Descartáveis", "Papelaria", "Utilidades"
]
CANAIS = ["Indicação", "Site", "Feiras", "Prospecção ativa"]


def ler_csv(caminho: str) -> list[dict[str, str]]:
    with open(caminho, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def carregar_bases(pasta_csv: str) -> dict[str, list[dict]]:
    calendario = []
    for r in ler_csv(os.path.join(pasta_csv, "dCalendario.csv")):
        calendario.append({
            "data": dt.date.fromisoformat(r["data"]),
            "ano": int(r["ano"]),
            "trimestre": int(r["trimestre"]),
            "mes": int(r["mes"]),
            "nome_mes": r["nome_mes"],
            "ano_mes": r["ano_mes"],
            "dia_semana": r["dia_semana"],
        })

    vendedores = []
    for r in ler_csv(os.path.join(pasta_csv, "dVendedores.csv")):
        vendedores.append({
            "id_vendedor": int(r["id_vendedor"]),
            "vendedor": r["vendedor"],
            "regional": r["regional"],
        })

    clientes = []
    for r in ler_csv(os.path.join(pasta_csv, "dClientes.csv")):
        clientes.append({
            "id_cliente": int(r["id_cliente"]),
            "cliente": r["cliente"],
            "regional": r["regional"],
            "uf": r["uf"],
            "segmento": r["segmento"],
            "canal_origem": r["canal_origem"],
            "data_primeira_compra": dt.date.fromisoformat(r["data_primeira_compra"]),
        })

    produtos = []
    for r in ler_csv(os.path.join(pasta_csv, "dProdutos.csv")):
        produtos.append({
            "id_produto": int(r["id_produto"]),
            "produto": r["produto"],
            "categoria": r["categoria"],
            "custo_unitario": float(r["custo_unitario"]),
            "preco_tabela": float(r["preco_tabela"]),
        })

    vendas = []
    for r in ler_csv(os.path.join(pasta_csv, "fVendas.csv")):
        vendas.append({
            "id_item": int(r["id_item"]),
            "id_pedido": int(r["id_pedido"]),
            "data": dt.date.fromisoformat(r["data"]),
            "id_cliente": int(r["id_cliente"]),
            "id_vendedor": int(r["id_vendedor"]),
            "id_produto": int(r["id_produto"]),
            "quantidade": int(r["quantidade"]),
            "preco_unitario": float(r["preco_unitario"]),
            "desconto_pct": float(r["desconto_pct"]),
            "valor_liquido": float(r["valor_liquido"]),
            "custo_total": float(r["custo_total"]),
        })

    metas = []
    for r in ler_csv(os.path.join(pasta_csv, "fMetas.csv")):
        metas.append({
            "ano_mes": r["ano_mes"],
            "id_vendedor": int(r["id_vendedor"]),
            "meta": float(r["meta"]),
        })

    pipeline = []
    for r in ler_csv(os.path.join(pasta_csv, "fPipeline.csv")):
        pipeline.append({
            "id_oportunidade": int(r["id_oportunidade"]),
            "id_cliente": int(r["id_cliente"]) if r["id_cliente"] else None,
            "canal_origem": r["canal_origem"],
            "id_vendedor": int(r["id_vendedor"]),
            "data_criacao": dt.date.fromisoformat(r["data_criacao"]) if r["data_criacao"] else None,
            "data_qualificacao": dt.date.fromisoformat(r["data_qualificacao"]) if r["data_qualificacao"] else None,
            "data_proposta": dt.date.fromisoformat(r["data_proposta"]) if r["data_proposta"] else None,
            "data_negociacao": dt.date.fromisoformat(r["data_negociacao"]) if r["data_negociacao"] else None,
            "data_fechamento": dt.date.fromisoformat(r["data_fechamento"]) if r["data_fechamento"] else None,
            "resultado": r["resultado"],
            "valor": float(r["valor"]),
            "motivo_perda": r["motivo_perda"],
        })

    marketing = []
    for r in ler_csv(os.path.join(pasta_csv, "fMarketing.csv")):
        marketing.append({
            "ano_mes": r["ano_mes"],
            "canal_origem": r["canal_origem"],
            "investimento": float(r["investimento"]),
        })

    estoque = []
    for r in ler_csv(os.path.join(pasta_csv, "fEstoque.csv")):
        estoque.append({
            "id_produto": int(r["id_produto"]),
            "saldo": int(r["saldo"]),
            "custo_unitario": float(r["custo_unitario"]),
            "venda_media_diaria": float(r["venda_media_diaria"]),
            "cobertura_dias": float(r["cobertura_dias"]),
            "giro_anual": float(r["giro_anual"]),
            "pedido_compra_aberto": r["pedido_compra_aberto"],
        })

    return {
        "calendario": calendario,
        "vendedores": vendedores,
        "clientes": clientes,
        "produtos": produtos,
        "vendas": vendas,
        "metas": metas,
        "pipeline": pipeline,
        "marketing": marketing,
        "estoque": estoque,
    }


def criar_formatos(wb: xlsxwriter.Workbook) -> dict[str, xlsxwriter.format.Format]:
    f = {}
    base = {"font_name": "Segoe UI"}

    # Formatos gerais de canvas e cabeçalho do Dashboard
    f["dash_canvas"] = wb.add_format({**base, "bg_color": COR_FUNDO, "font_color": COR_TEXTO, "font_size": 10})
    f["dash_title"] = wb.add_format({
        **base, "bg_color": COR_CAB_DARK, "font_color": COR_CAB_DARK_TEXT, "font_size": 15, "bold": True,
        "valign": "vcenter", "left": 1, "left_color": COR_CAB_DARK,
    })
    f["dash_subtitle"] = wb.add_format({
        **base, "bg_color": COR_CAB_DARK, "font_color": "#D0D6E2", "font_size": 9.5,
        "valign": "vcenter", "left": 1, "left_color": COR_CAB_DARK, "bottom": 1, "bottom_color": COR_CAB_DARK,
    })
    f["ctrl_label"] = wb.add_format({
        **base, "bg_color": COR_CAB_DARK, "font_color": "#A8B4C9", "font_size": 8.5, "bold": True,
        "align": "center", "valign": "bottom",
    })
    f["ctrl_val_int"] = wb.add_format({
        **base, "bg_color": "#FFFFFF", "font_color": COR_MARCA, "font_size": 11, "bold": True,
        "align": "center", "valign": "vcenter", "border": 1, "border_color": COR_MARCA, "num_format": "0",
    })
    f["ctrl_info_top"] = wb.add_format({
        **base, "bg_color": COR_CAB_DARK, "font_color": "#A8B4C9", "font_size": 8.5, "bold": True,
        "align": "right", "valign": "bottom", "right": 1, "right_color": COR_CAB_DARK,
    })
    f["ctrl_info_bot"] = wb.add_format({
        **base, "bg_color": COR_CAB_DARK, "font_color": "#FFFFFF", "font_size": 9.5, "bold": True,
        "align": "right", "valign": "vcenter", "bottom": 1, "bottom_color": COR_CAB_DARK, "right": 1, "right_color": COR_CAB_DARK,
    })

    # Cards de KPI (5 cards)
    for sufixo, cor_topo in (("marca", COR_MARCA), ("sec", COR_TEXTO_SEC), ("bom", COR_BOM), ("alerta", COR_RUIM)):
        f[f"card_lbl_{sufixo}"] = wb.add_format({
            **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO_SEC, "font_size": 9, "bold": True,
            "valign": "vcenter", "top": 2, "top_color": cor_topo, "left": 1, "left_color": COR_BORDA,
        })
        f[f"card_tag_{sufixo}"] = wb.add_format({
            **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO_TERC, "font_size": 8,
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
    f["card_val_curr_mi"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO, "font_size": 16, "bold": True,
        "align": "left", "valign": "vcenter", "left": 1, "left_color": COR_BORDA, "right": 1, "right_color": COR_BORDA,
        "num_format": '"R$ "#,##0.0,," mi"',
    })
    f["card_val_pct"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO, "font_size": 16, "bold": True,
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
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO_TERC, "font_size": 8.5,
        "align": "right", "valign": "vcenter", "right": 1, "right_color": COR_BORDA,
    })

    f["card_ctx_lbl"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO_SEC, "font_size": 8.5,
        "align": "left", "valign": "vcenter",
        "top": 1, "top_color": COR_BORDA, "bottom": 1, "bottom_color": COR_BORDA, "left": 1, "left_color": COR_BORDA,
    })
    f["card_ctx_val"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO, "font_size": 8.5, "bold": True,
        "align": "right", "valign": "vcenter",
        "top": 1, "top_color": COR_BORDA, "bottom": 1, "bottom_color": COR_BORDA, "right": 1, "right_color": COR_BORDA,
    })
    f["card_ctx_curr"] = wb.add_format({
        **base, "bg_color": COR_PAINEL, "font_color": COR_TEXTO, "font_size": 8.5, "bold": True,
        "align": "right", "valign": "vcenter",
        "top": 1, "top_color": COR_BORDA, "bottom": 1, "bottom_color": COR_BORDA, "right": 1, "right_color": COR_BORDA,
        "num_format": '"R$ "#,##0',
    })

    # Painéis de fundo para gráficos e resumos no Dashboard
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

    # Formatos de Tabelas Oficiais e Planilhas Analíticas
    f["sheet_title"] = wb.add_format({**base, "font_size": 14, "bold": True, "font_color": COR_CAB_DARK})
    f["sheet_sub"] = wb.add_format({**base, "font_size": 9.5, "font_color": COR_TEXTO_SEC})
    f["sec_header"] = wb.add_format({
        **base, "bg_color": COR_CAB_DARK, "font_color": "#FFFFFF", "font_size": 10, "bold": True,
        "valign": "vcenter", "border": 1, "border_color": COR_CAB_DARK,
    })
    f["sec_sub"] = wb.add_format({
        **base, "bg_color": COR_INDIGO_FUNDO, "font_color": COR_INDIGO_TEXTO, "font_size": 9, "bold": True,
        "valign": "vcenter", "border": 1, "border_color": COR_BORDA,
    })

    f["tbl_hdr"] = wb.add_format({
        **base, "bg_color": COR_CAB_DARK, "font_color": "#FFFFFF", "font_size": 9, "bold": True,
        "align": "center", "valign": "vcenter", "border": 1, "border_color": COR_BORDA,
    })
    f["tbl_int"] = wb.add_format({**base, "num_format": "#,##0", "align": "right", "font_size": 9.5})
    f["tbl_int_c"] = wb.add_format({**base, "num_format": "0", "align": "center", "font_size": 9.5})
    f["tbl_curr"] = wb.add_format({**base, "num_format": '"R$ "#,##0.00', "align": "right", "font_size": 9.5})
    f["tbl_curr_int"] = wb.add_format({**base, "num_format": '"R$ "#,##0', "align": "right", "font_size": 9.5})
    f["tbl_curr_mi"] = wb.add_format({**base, "num_format": '"R$ "#,##0.00" mi"', "align": "right", "font_size": 9.5})
    f["tbl_pct"] = wb.add_format({**base, "num_format": "0.0%", "align": "right", "font_size": 9.5})
    f["tbl_pct_2"] = wb.add_format({**base, "num_format": "0.00%", "align": "right", "font_size": 9.5})
    f["tbl_date"] = wb.add_format({**base, "num_format": "dd/mm/yyyy", "align": "center", "font_size": 9.5})
    f["tbl_text"] = wb.add_format({**base, "align": "left", "font_size": 9.5})
    f["tbl_text_c"] = wb.add_format({**base, "align": "center", "font_size": 9.5})
    f["tbl_num_dec"] = wb.add_format({**base, "num_format": "#,##0.0", "align": "right", "font_size": 9.5})
    f["tbl_num_dec2"] = wb.add_format({**base, "num_format": "#,##0.00", "align": "right", "font_size": 9.5})

    # Células de total e destaque
    f["tbl_tot_curr"] = wb.add_format({
        **base, "bold": True, "top": 1, "top_color": COR_BORDA, "bottom": 2, "bottom_color": COR_CAB_DARK,
        "num_format": '"R$ "#,##0.00', "align": "right", "font_size": 9.5,
    })
    f["tbl_tot_int"] = wb.add_format({
        **base, "bold": True, "top": 1, "top_color": COR_BORDA, "bottom": 2, "bottom_color": COR_CAB_DARK,
        "num_format": "#,##0", "align": "right", "font_size": 9.5,
    })
    f["tbl_tot_pct"] = wb.add_format({
        **base, "bold": True, "top": 1, "top_color": COR_BORDA, "bottom": 2, "bottom_color": COR_CAB_DARK,
        "num_format": "0.0%", "align": "right", "font_size": 9.5,
    })
    f["tbl_tot_lbl"] = wb.add_format({
        **base, "bold": True, "top": 1, "top_color": COR_BORDA, "bottom": 2, "bottom_color": COR_CAB_DARK,
        "align": "left", "font_size": 9.5,
    })

    # Tags de Classe ABC
    f["tag_classe_A"] = wb.add_format({
        **base, "bg_color": COR_VERDE_FUNDO, "font_color": COR_VERDE_TEXTO, "bold": True,
        "align": "center", "valign": "vcenter", "border": 1, "border_color": "#BCE3D4", "font_size": 9.5,
    })
    f["tag_classe_B"] = wb.add_format({
        **base, "bg_color": COR_INDIGO_FUNDO, "font_color": COR_INDIGO_TEXTO, "bold": True,
        "align": "center", "valign": "vcenter", "border": 1, "border_color": "#D3D9FA", "font_size": 9.5,
    })
    f["tag_classe_C"] = wb.add_format({
        **base, "bg_color": "#F1F4F9", "font_color": COR_TEXTO_SEC, "bold": True,
        "align": "center", "valign": "vcenter", "border": 1, "border_color": COR_BORDA, "font_size": 9.5,
    })

    # Tags de Estoque
    f["tag_ruptura"] = wb.add_format({
        **base, "bg_color": COR_VERM_FUNDO, "font_color": COR_VERM_TEXTO, "bold": True,
        "align": "center", "valign": "vcenter", "border": 1, "border_color": "#F5C2C7", "font_size": 9,
    })
    f["tag_excesso"] = wb.add_format({
        **base, "bg_color": COR_AMBAR_FUNDO, "font_color": COR_AMBAR_TEXTO, "bold": True,
        "align": "center", "valign": "vcenter", "border": 1, "border_color": "#FBE192", "font_size": 9,
    })
    f["tag_normal"] = wb.add_format({
        **base, "bg_color": COR_VERDE_FUNDO, "font_color": COR_VERDE_TEXTO,
        "align": "center", "valign": "vcenter", "border": 1, "border_color": "#BCE3D4", "font_size": 9,
    })

    # Formatação condicional
    f["cf_good"] = wb.add_format({**base, "bg_color": COR_VERDE_FUNDO, "font_color": COR_VERDE_TEXTO})
    f["cf_bad"] = wb.add_format({**base, "bg_color": COR_VERM_FUNDO, "font_color": COR_VERM_TEXTO})
    f["cf_amber"] = wb.add_format({**base, "bg_color": COR_AMBAR_FUNDO, "font_color": COR_AMBAR_TEXTO})

    # Formatos de Apoio (oculta)
    f["apoio_th"] = wb.add_format({
        **base, "bg_color": "#EAEFF6", "font_color": COR_TEXTO, "font_size": 8.5, "bold": True,
        "border": 1, "border_color": COR_BORDA, "align": "center",
    })
    f["apoio_sec"] = wb.add_format({
        **base, "bg_color": COR_CAB_DARK, "font_color": "#FFFFFF", "font_size": 9, "bold": True,
    })
    f["apoio_num"] = wb.add_format({**base, "num_format": "#,##0.00", "font_size": 8.5, "align": "right"})
    f["apoio_mi"] = wb.add_format({**base, "num_format": "0.000", "font_size": 8.5, "align": "right"})

    return f


def configurar_pagina(ws: xlsxwriter.worksheet.Worksheet, ajuste_altura: int = 0) -> None:
    ws.set_paper(9)  # A4
    ws.set_landscape()
    ws.fit_to_pages(1, ajuste_altura)
    ws.set_margins(left=0.4, right=0.4, top=0.5, bottom=0.5)


def _px_coluna(largura: float) -> int:
    return int(largura * 7 + 0.5) + 5 if largura >= 1 else int(largura * 12 + 0.5)


def inserir_no_painel(ws, chart, r0, c0, r1, c1, larguras, altura_linha=20):
    """Insere o gráfico dentro do painel (linhas r0..r1, colunas c0..c1, base 0), logo abaixo do título e do subtítulo,
    com o tamanho exato em pixels calculado da largura real das colunas e da altura das linhas."""
    topo = r0 + 2
    largura = sum(_px_coluna(larguras.get(c, 8.43)) for c in range(c0, c1 + 1)) - 10
    altura = (r1 - topo + 1) * altura_linha - 8
    chart.set_size({"width": largura, "height": altura})
    ws.insert_chart(topo, c0, chart, {"x_offset": 5, "y_offset": 4, "object_position": 1})


def pintar_fundo_painel(
    ws: xlsxwriter.worksheet.Worksheet,
    r_ini: int, c_ini: int, r_fim: int, c_fim: int,
    f: dict[str, xlsxwriter.format.Format],
    titulo: str, subtitulo: str = "",
) -> None:
    for r in range(r_ini, r_fim + 1):
        for c in range(c_ini, c_fim + 1):
            ws.write_blank(r, c, None, f["panel_box"])

    if c_ini == c_fim:
        ws.write(r_ini, c_ini, titulo, f["panel_hdr"])
        if subtitulo:
            if subtitulo.startswith("="):
                ws.write_formula(r_ini + 1, c_ini, subtitulo, f["panel_sub"])
            else:
                ws.write(r_ini + 1, c_ini, subtitulo, f["panel_sub"])
    else:
        ws.merge_range(r_ini, c_ini, r_ini, c_fim, titulo, f["panel_hdr"])
        if subtitulo:
            if subtitulo.startswith("="):
                ws.merge_range(r_ini + 1, c_ini, r_ini + 1, c_fim, "", f["panel_sub"])
                ws.write_formula(r_ini + 1, c_ini, subtitulo, f["panel_sub"])
            else:
                ws.merge_range(r_ini + 1, c_ini, r_ini + 1, c_fim, subtitulo, f["panel_sub"])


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


# -----------------------------------------------------------------------------
# 1. ABA CADASTROS (tClientes, tProdutos, tVendedores lado a lado)
# -----------------------------------------------------------------------------
def construir_aba_cadastros(
    wb: xlsxwriter.Workbook,
    ws: xlsxwriter.worksheet.Worksheet,
    f: dict[str, xlsxwriter.format.Format],
    clientes: list[dict],
    produtos: list[dict],
    vendedores: list[dict],
) -> None:
    configurar_pagina(ws, 0)
    ws.set_zoom(95)
    ws.freeze_panes(3, 0)

    ws.set_row(0, 22)
    ws.set_row(1, 16)
    ws.set_row(2, 22)
    ws.write("A1", "Tabelas de Cadastro de Dimensões (Cadastros)", f["sheet_title"])
    ws.write(
        "A2",
        "Tabelas oficiais tClientes, tProdutos e tVendedores utilizadas para resolução de nomes e atributos via INDEX/MATCH.",
        f["sheet_sub"],
    )

    # 1. tClientes (Colunas A..G)
    dados_cli = [
        [c["id_cliente"], c["cliente"], c["regional"], c["uf"], c["segmento"], c["canal_origem"], c["data_primeira_compra"]]
        for c in clientes
    ]
    ws.add_table(2, 0, 2 + len(dados_cli), 6, {
        "name": "tClientes",
        "style": "Table Style Medium 2",
        "data": dados_cli,
        "columns": [
            {"header": "ID Cliente", "format": f["tbl_int"]},
            {"header": "Cliente", "format": f["tbl_text"]},
            {"header": "Regional", "format": f["tbl_text"]},
            {"header": "UF", "format": f["tbl_text_c"]},
            {"header": "Segmento", "format": f["tbl_text"]},
            {"header": "Canal de Origem", "format": f["tbl_text"]},
            {"header": "Data Primeira Compra", "format": f["tbl_date"]},
        ],
    })

    # Espaçador H
    ws.set_column(7, 7, 3)

    # 2. tProdutos (Colunas I..M)
    dados_prod = [
        [p["id_produto"], p["produto"], p["categoria"], p["custo_unitario"], p["preco_tabela"]]
        for p in produtos
    ]
    ws.add_table(2, 8, 2 + len(dados_prod), 12, {
        "name": "tProdutos",
        "style": "Table Style Medium 2",
        "data": dados_prod,
        "columns": [
            {"header": "ID Produto", "format": f["tbl_int"]},
            {"header": "Produto", "format": f["tbl_text"]},
            {"header": "Categoria", "format": f["tbl_text"]},
            {"header": "Custo Unitário", "format": f["tbl_curr"]},
            {"header": "Preço Tabela", "format": f["tbl_curr"]},
        ],
    })

    # Espaçador N
    ws.set_column(13, 13, 3)

    # 3. tVendedores (Colunas O..Q)
    dados_vend = [
        [v["id_vendedor"], v["vendedor"], v["regional"]]
        for v in vendedores
    ]
    ws.add_table(2, 14, 2 + len(dados_vend), 16, {
        "name": "tVendedores",
        "style": "Table Style Medium 2",
        "data": dados_vend,
        "columns": [
            {"header": "ID Vendedor", "format": f["tbl_int"]},
            {"header": "Vendedor", "format": f["tbl_text"]},
            {"header": "Regional", "format": f["tbl_text"]},
        ],
    })

    larguras = {
        0: 11, 1: 34, 2: 12, 3: 7, 4: 16, 5: 18, 6: 15,
        8: 11, 9: 34, 10: 20, 11: 14, 12: 14,
        14: 11, 15: 20, 16: 12,
    }
    for col, w in larguras.items():
        ws.set_column(col, col, w)


# -----------------------------------------------------------------------------
# 2. ABA BASE_VENDAS (tVendas)
# -----------------------------------------------------------------------------
def construir_aba_base_vendas(
    wb: xlsxwriter.Workbook,
    ws: xlsxwriter.worksheet.Worksheet,
    f: dict[str, xlsxwriter.format.Format],
    vendas: list[dict],
) -> None:
    configurar_pagina(ws, 0)
    ws.set_zoom(90)
    ws.freeze_panes(3, 0)

    ws.set_row(0, 22)
    ws.set_row(1, 16)
    ws.set_row(2, 22)
    ws.write("A1", "Base de Vendas e Itens Faturados (Tabela: tVendas)", f["sheet_title"])
    ws.write(
        "A2",
        "Colunas A:K = dados de entrada (cole novos registros aqui) · Colunas L:T = colunas calculadas automaticamente.",
        f["sheet_sub"],
    )

    f_ano = "=YEAR([@[Data]])"
    f_mes = "=MONTH([@[Data]])"
    f_ano_mes = '=YEAR([@[Data]])&"-"&TEXT(MONTH([@[Data]]),"00")'
    f_margem = "=[@[Valor Líquido]]-[@[Custo Total]]"
    f_cat = "=INDEX(tProdutos[Categoria],MATCH([@[ID Produto]],tProdutos[ID Produto],0))"
    f_reg = "=INDEX(tVendedores[Regional],MATCH([@[ID Vendedor]],tVendedores[ID Vendedor],0))"
    f_vend = "=INDEX(tVendedores[Vendedor],MATCH([@[ID Vendedor]],tVendedores[ID Vendedor],0))"
    f_cli = "=INDEX(tClientes[Cliente],MATCH([@[ID Cliente]],tClientes[ID Cliente],0))"
    f_ped_primeiro = "=IF(MATCH([@[ID Pedido]],tVendas[ID Pedido],0)=(ROW()-ROW(tVendas[[#Headers],[ID Pedido]])),1,0)"

    dados = [
        [
            v["id_item"], v["id_pedido"], v["data"], v["id_cliente"], v["id_vendedor"], v["id_produto"],
            v["quantidade"], v["preco_unitario"], v["desconto_pct"], v["valor_liquido"], v["custo_total"],
            None, None, None, None, None, None, None, None, None,
        ]
        for v in vendas
    ]

    ws.add_table(2, 0, 2 + len(dados), 19, {
        "name": "tVendas",
        "style": "Table Style Medium 2",
        "data": dados,
        "columns": [
            {"header": "ID Item", "format": f["tbl_int"]},
            {"header": "ID Pedido", "format": f["tbl_int"]},
            {"header": "Data", "format": f["tbl_date"]},
            {"header": "ID Cliente", "format": f["tbl_int"]},
            {"header": "ID Vendedor", "format": f["tbl_int"]},
            {"header": "ID Produto", "format": f["tbl_int"]},
            {"header": "Quantidade", "format": f["tbl_int"]},
            {"header": "Preço Unitário", "format": f["tbl_curr"]},
            {"header": "Desconto %", "format": f["tbl_pct"]},
            {"header": "Valor Líquido", "format": f["tbl_curr"]},
            {"header": "Custo Total", "format": f["tbl_curr"]},
            {"header": "Ano", "formula": f_ano, "format": f["tbl_int"]},
            {"header": "Mês", "formula": f_mes, "format": f["tbl_int"]},
            {"header": "Ano-Mês", "formula": f_ano_mes, "format": f["tbl_text_c"]},
            {"header": "Margem", "formula": f_margem, "format": f["tbl_curr"]},
            {"header": "Categoria", "formula": f_cat, "format": f["tbl_text"]},
            {"header": "Regional", "formula": f_reg, "format": f["tbl_text"]},
            {"header": "Vendedor", "formula": f_vend, "format": f["tbl_text"]},
            {"header": "Cliente", "formula": f_cli, "format": f["tbl_text"]},
            {"header": "Primeira Linha Pedido", "formula": f_ped_primeiro, "format": f["tbl_int_c"]},
        ],
    })

    larguras = {
        0: 10, 1: 10, 2: 12, 3: 10, 4: 10, 5: 10,
        6: 12, 7: 14, 8: 12, 9: 15, 10: 15,
        11: 7, 12: 7, 13: 11, 14: 14, 15: 18, 16: 12, 17: 18, 18: 30, 19: 11,
    }
    for col, w in larguras.items():
        ws.set_column(col, col, w)


# -----------------------------------------------------------------------------
# 3. ABA BASE_METAS (tMetas)
# -----------------------------------------------------------------------------
def construir_aba_base_metas(
    wb: xlsxwriter.Workbook,
    ws: xlsxwriter.worksheet.Worksheet,
    f: dict[str, xlsxwriter.format.Format],
    metas: list[dict],
) -> None:
    configurar_pagina(ws, 0)
    ws.set_zoom(95)
    ws.freeze_panes(3, 0)

    ws.set_row(0, 22)
    ws.set_row(1, 16)
    ws.set_row(2, 22)
    ws.write("A1", "Metas Mensais por Vendedor (Tabela: tMetas)", f["sheet_title"])
    ws.write(
        "A2",
        "Colunas A:C = dados de entrada · Colunas D:G = colunas calculadas automaticamente.",
        f["sheet_sub"],
    )

    f_ano = "=VALUE(LEFT([@[Ano-Mês]],4))"
    f_mes = "=VALUE(RIGHT([@[Ano-Mês]],2))"
    f_vend = "=INDEX(tVendedores[Vendedor],MATCH([@[ID Vendedor]],tVendedores[ID Vendedor],0))"
    f_reg = "=INDEX(tVendedores[Regional],MATCH([@[ID Vendedor]],tVendedores[ID Vendedor],0))"

    dados = [
        [m["ano_mes"], m["id_vendedor"], m["meta"], None, None, None, None]
        for m in metas
    ]

    ws.add_table(2, 0, 2 + len(dados), 6, {
        "name": "tMetas",
        "style": "Table Style Medium 2",
        "data": dados,
        "columns": [
            {"header": "Ano-Mês", "format": f["tbl_text_c"]},
            {"header": "ID Vendedor", "format": f["tbl_int"]},
            {"header": "Meta", "format": f["tbl_curr"]},
            {"header": "Ano", "formula": f_ano, "format": f["tbl_int"]},
            {"header": "Mês", "formula": f_mes, "format": f["tbl_int"]},
            {"header": "Vendedor", "formula": f_vend, "format": f["tbl_text"]},
            {"header": "Regional", "formula": f_reg, "format": f["tbl_text"]},
        ],
    })

    larguras = {0: 12, 1: 12, 2: 16, 3: 8, 4: 8, 5: 22, 6: 14}
    for col, w in larguras.items():
        ws.set_column(col, col, w)


# -----------------------------------------------------------------------------
# 4. ABA BASE_PIPELINE (tPipeline)
# -----------------------------------------------------------------------------
def construir_aba_base_pipeline(
    wb: xlsxwriter.Workbook,
    ws: xlsxwriter.worksheet.Worksheet,
    f: dict[str, xlsxwriter.format.Format],
    pipeline: list[dict],
) -> None:
    configurar_pagina(ws, 0)
    ws.set_zoom(90)
    ws.freeze_panes(3, 0)

    ws.set_row(0, 22)
    ws.set_row(1, 16)
    ws.set_row(2, 22)
    ws.write("A1", "Pipeline de Vendas CRM e Oportunidades (Tabela: tPipeline)", f["sheet_title"])
    ws.write(
        "A2",
        "Colunas A:L = dados de entrada · Colunas M:P = colunas calculadas automaticamente.",
        f["sheet_sub"],
    )

    f_ano = "=YEAR([@[Data Criação]])"
    f_vend = "=INDEX(tVendedores[Vendedor],MATCH([@[ID Vendedor]],tVendedores[ID Vendedor],0))"
    f_cli = '=IF([@[ID Cliente]]="","–",INDEX(tClientes[Cliente],MATCH([@[ID Cliente]],tClientes[ID Cliente],0)))'
    f_dias = '=IF([@[Resultado]]="Ganho",[@[Data Fechamento]]-[@[Data Criação]],"")'

    dados = [
        [
            p["id_oportunidade"],
            p["id_cliente"] if p["id_cliente"] is not None else "",
            p["canal_origem"],
            p["id_vendedor"],
            p["data_criacao"],
            p["data_qualificacao"],
            p["data_proposta"],
            p["data_negociacao"],
            p["data_fechamento"],
            p["resultado"],
            p["valor"],
            p["motivo_perda"] if p["motivo_perda"] else "",
            None, None, None, None,
        ]
        for p in pipeline
    ]

    ws.add_table(2, 0, 2 + len(dados), 15, {
        "name": "tPipeline",
        "style": "Table Style Medium 2",
        "data": dados,
        "columns": [
            {"header": "ID Oportunidade", "format": f["tbl_int"]},
            {"header": "ID Cliente", "format": f["tbl_int_c"]},
            {"header": "Canal de Origem", "format": f["tbl_text"]},
            {"header": "ID Vendedor", "format": f["tbl_int"]},
            {"header": "Data Criação", "format": f["tbl_date"]},
            {"header": "Data Qualificação", "format": f["tbl_date"]},
            {"header": "Data Proposta", "format": f["tbl_date"]},
            {"header": "Data Negociação", "format": f["tbl_date"]},
            {"header": "Data Fechamento", "format": f["tbl_date"]},
            {"header": "Resultado", "format": f["tbl_text_c"]},
            {"header": "Valor", "format": f["tbl_curr"]},
            {"header": "Motivo Perda", "format": f["tbl_text"]},
            {"header": "Ano Criação", "formula": f_ano, "format": f["tbl_int"]},
            {"header": "Vendedor", "formula": f_vend, "format": f["tbl_text"]},
            {"header": "Cliente", "formula": f_cli, "format": f["tbl_text"]},
            {"header": "Dias Ciclo", "formula": f_dias, "format": f["tbl_int_c"]},
        ],
    })

    larguras = {
        0: 12, 1: 10, 2: 16, 3: 11, 4: 12, 5: 12, 6: 12, 7: 12, 8: 12,
        9: 13, 10: 14, 11: 22, 12: 10, 13: 20, 14: 28, 15: 10,
    }
    for col, w in larguras.items():
        ws.set_column(col, col, w)


# -----------------------------------------------------------------------------
# 5. ABA BASE_MARKETING (tMarketing)
# -----------------------------------------------------------------------------
def construir_aba_base_marketing(
    wb: xlsxwriter.Workbook,
    ws: xlsxwriter.worksheet.Worksheet,
    f: dict[str, xlsxwriter.format.Format],
    marketing: list[dict],
) -> None:
    configurar_pagina(ws, 0)
    ws.set_zoom(95)
    ws.freeze_panes(3, 0)

    ws.set_row(0, 22)
    ws.set_row(1, 16)
    ws.set_row(2, 22)
    ws.write("A1", "Investimentos de Marketing por Canal (Tabela: tMarketing)", f["sheet_title"])
    ws.write(
        "A2",
        "Base de cálculo do Custo de Aquisição de Clientes (CAC) por canal de origem.",
        f["sheet_sub"],
    )

    f_ano = "=VALUE(LEFT([@[Ano-Mês]],4))"
    f_mes = "=VALUE(RIGHT([@[Ano-Mês]],2))"

    dados = [
        [m["ano_mes"], m["canal_origem"], m["investimento"], None, None]
        for m in marketing
    ]

    ws.add_table(2, 0, 2 + len(dados), 4, {
        "name": "tMarketing",
        "style": "Table Style Medium 2",
        "data": dados,
        "columns": [
            {"header": "Ano-Mês", "format": f["tbl_text_c"]},
            {"header": "Canal de Origem", "format": f["tbl_text"]},
            {"header": "Investimento", "format": f["tbl_curr"]},
            {"header": "Ano", "formula": f_ano, "format": f["tbl_int"]},
            {"header": "Mês", "formula": f_mes, "format": f["tbl_int"]},
        ],
    })

    larguras = {0: 12, 1: 18, 2: 16, 3: 8, 4: 8}
    for col, w in larguras.items():
        ws.set_column(col, col, w)


# -----------------------------------------------------------------------------
# 6. ABA BASE_ESTOQUE (tEstoque)
# -----------------------------------------------------------------------------
def construir_aba_base_estoque(
    wb: xlsxwriter.Workbook,
    ws: xlsxwriter.worksheet.Worksheet,
    f: dict[str, xlsxwriter.format.Format],
    estoque: list[dict],
) -> None:
    configurar_pagina(ws, 0)
    ws.set_zoom(90)
    ws.freeze_panes(3, 0)

    ws.set_row(0, 22)
    ws.set_row(1, 16)
    ws.set_row(2, 22)
    ws.write("A1", "Posição de Estoque em 31/12/2025 (Tabela: tEstoque)", f["sheet_title"])
    ws.write(
        "A2",
        "Colunas A:G = dados de entrada · Colunas H:M = resoluções e alertas de ruptura/excesso dinâmicos.",
        f["sheet_sub"],
    )

    f_prod = "=INDEX(tProdutos[Produto],MATCH([@[ID Produto]],tProdutos[ID Produto],0))"
    f_cat = "=INDEX(tProdutos[Categoria],MATCH([@[ID Produto]],tProdutos[ID Produto],0))"
    f_preco = "=INDEX(tProdutos[Preço Tabela],MATCH([@[ID Produto]],tProdutos[ID Produto],0))"
    f_classe = "=INDEX(Curva_ABC!$H$11:$H$210,MATCH([@[ID Produto]],Curva_ABC!$B$11:$B$210,0))"
    f_risco = "=IF(AND([@[Classe ABC]]=\"A\",[@[Cobertura (dias)]]<pLimiteRuptura),[@[Venda Média Diária]]*[@[Preço Tabela]]*30,0)"
    f_status = "=IF(AND([@[Classe ABC]]=\"A\",[@[Cobertura (dias)]]<pLimiteRuptura),\"Ruptura Crítica\",IF(AND([@[Classe ABC]]=\"C\",[@[Cobertura (dias)]]>pLimiteExcesso),\"Excesso\",\"Adequado\"))"

    dados = [
        [
            e["id_produto"], e["saldo"], e["custo_unitario"], e["venda_media_diaria"],
            e["cobertura_dias"], e["giro_anual"], e["pedido_compra_aberto"],
            None, None, None, None, None, None,
        ]
        for e in estoque
    ]

    ws.add_table(2, 0, 2 + len(dados), 12, {
        "name": "tEstoque",
        "style": "Table Style Medium 2",
        "data": dados,
        "columns": [
            {"header": "ID Produto", "format": f["tbl_int"]},
            {"header": "Saldo", "format": f["tbl_int"]},
            {"header": "Custo Unitário", "format": f["tbl_curr"]},
            {"header": "Venda Média Diária", "format": f["tbl_num_dec2"]},
            {"header": "Cobertura (dias)", "format": f["tbl_num_dec"]},
            {"header": "Giro Anual", "format": f["tbl_num_dec2"]},
            {"header": "Pedido Compra Aberto", "format": f["tbl_text_c"]},
            {"header": "Produto", "formula": f_prod, "format": f["tbl_text"]},
            {"header": "Categoria", "formula": f_cat, "format": f["tbl_text"]},
            {"header": "Preço Tabela", "formula": f_preco, "format": f["tbl_curr"]},
            {"header": "Classe ABC", "formula": f_classe, "format": f["tbl_text_c"]},
            {"header": "Valor em Risco 30d", "formula": f_risco, "format": f["tbl_curr"]},
            {"header": "Status Estoque", "formula": f_status, "format": f["tbl_text_c"]},
        ],
    })

    larguras = {
        0: 11, 1: 10, 2: 14, 3: 16, 4: 15, 5: 12, 6: 18,
        7: 34, 8: 18, 9: 14, 10: 11, 11: 18, 12: 15,
    }
    for col, w in larguras.items():
        ws.set_column(col, col, w)


# -----------------------------------------------------------------------------
# 7. ABA APOIO (Oculta - motor de agregação para Dashboards, Gráficos e Rankings)
# -----------------------------------------------------------------------------
def construir_aba_apoio(
    wb: xlsxwriter.Workbook,
    ws: xlsxwriter.worksheet.Worksheet,
    f: dict[str, xlsxwriter.format.Format],
    produtos: list[dict],
    clientes: list[dict],
    vendedores: list[dict],
) -> None:
    configurar_pagina(ws, 0)
    ws.hide()

    # -------------------------------------------------------------------------
    # BLOCO 1: KPIs Gerais e Comparações YoY (Linhas 4..14 -> índices 3..13)
    # -------------------------------------------------------------------------
    ws.write("A3", "1. KPIs Gerais e Variações YoY (Linhas 4..14)", f["apoio_sec"])
    headers_kpi = ["Métrica", "Atual (pAno)", "Anterior (pAno-1)", "Variação YoY", "Rótulo Contexto", "Valor Contexto"]
    for c_idx, h in enumerate(headers_kpi):
        ws.write(3, c_idx, h, f["apoio_th"])

    # Row 5 (idx 4): Faturamento
    ws.write(4, 0, "Faturamento", f["tbl_text"])
    ws.write_formula(4, 1, "=ROUND(SUMIFS(tVendas[Valor Líquido],tVendas[Ano],pAno),2)", f["apoio_num"])
    ws.write_formula(4, 2, "=ROUND(SUMIFS(tVendas[Valor Líquido],tVendas[Ano],pAno-1),2)", f["apoio_num"])
    ws.write_formula(4, 3, '=IF(C5=0,"–",(B5-C5)/C5)', f["tbl_pct"])
    ws.write(4, 4, "Meta anual:", f["tbl_text"])
    ws.write_formula(4, 5, "=B10", f["apoio_num"])

    # Row 6 (idx 5): Custo Total
    ws.write(5, 0, "Custo Total", f["tbl_text"])
    ws.write_formula(5, 1, "=ROUND(SUMIFS(tVendas[Custo Total],tVendas[Ano],pAno),2)", f["apoio_num"])
    ws.write_formula(5, 2, "=ROUND(SUMIFS(tVendas[Custo Total],tVendas[Ano],pAno-1),2)", f["apoio_num"])
    ws.write_formula(5, 3, '=IF(C6=0,"–",(B6-C6)/C6)', f["tbl_pct"])
    ws.write(5, 4, "Margem Bruta (R$):", f["tbl_text"])
    ws.write_formula(5, 5, "=B5-B6", f["apoio_num"])

    # Row 7 (idx 6): Margem Bruta %
    ws.write(6, 0, "Margem Bruta %", f["tbl_text"])
    ws.write_formula(6, 1, "=IF(B5=0,0,(B5-B6)/B5)", f["tbl_pct"])
    ws.write_formula(6, 2, "=IF(C5=0,0,(C5-C6)/C5)", f["tbl_pct"])
    ws.write_formula(6, 3, '=IF(OR(B5=0,C5=0),"–",(B7-C7)*100)', f["card_chip_pp"])
    ws.write(6, 4, "Custo Total:", f["tbl_text"])
    ws.write_formula(6, 5, "=B6", f["apoio_num"])

    # Row 8 (idx 7): Pedidos Distintos
    ws.write(7, 0, "Pedidos Distintos", f["tbl_text"])
    ws.write_formula(7, 1, "=SUMIFS(tVendas[Primeira Linha Pedido],tVendas[Ano],pAno)", f["tbl_int"])
    ws.write_formula(7, 2, "=SUMIFS(tVendas[Primeira Linha Pedido],tVendas[Ano],pAno-1)", f["tbl_int"])
    ws.write_formula(7, 3, '=IF(C8=0,"–",(B8-C8)/C8)', f["tbl_pct"])
    ws.write(7, 4, "Itens faturados:", f["tbl_text"])
    ws.write_formula(7, 5, "=COUNTIFS(tVendas[Ano],pAno)", f["tbl_int"])

    # Row 9 (idx 8): Ticket Médio
    ws.write(8, 0, "Ticket Médio", f["tbl_text"])
    ws.write_formula(8, 1, "=IF(B8=0,0,B5/B8)", f["apoio_num"])
    ws.write_formula(8, 2, "=IF(C8=0,0,C5/C8)", f["apoio_num"])
    ws.write_formula(8, 3, '=IF(C9=0,"–",(B9-C9)/C9)', f["tbl_pct"])
    ws.write(8, 4, "Pedidos no ano:", f["tbl_text"])
    ws.write_formula(8, 5, "=B8", f["tbl_int"])

    # Row 10 (idx 9): Meta Total Orçada
    ws.write(9, 0, "Meta Anual", f["tbl_text"])
    ws.write_formula(9, 1, "=ROUND(SUMIFS(tMetas[Meta],tMetas[Ano],pAno),2)", f["apoio_num"])
    ws.write_formula(9, 2, "=ROUND(SUMIFS(tMetas[Meta],tMetas[Ano],pAno-1),2)", f["apoio_num"])
    ws.write_formula(9, 3, '=IF(C10=0,"–",(B10-C10)/C10)', f["tbl_pct"])
    ws.write(9, 4, "Faturamento:", f["tbl_text"])
    ws.write_formula(9, 5, "=B5", f["apoio_num"])

    # Row 11 (idx 10): Atingimento Meta %
    ws.write(10, 0, "Atingimento Meta %", f["tbl_text"])
    ws.write_formula(10, 1, "=IF(B10=0,0,B5/B10)", f["tbl_pct"])
    ws.write_formula(10, 2, "=IF(C10=0,0,C5/C10)", f["tbl_pct"])
    ws.write_formula(10, 3, '=IF(OR(B10=0,C10=0),"–",(B11-C11)*100)', f["card_chip_pp"])
    ws.write(10, 4, "Meta orçada:", f["tbl_text"])
    ws.write_formula(10, 5, "=B10", f["apoio_num"])

    # Row 12 (idx 11): Oportunidades Funil
    ws.write(11, 0, "Oportunidades Funil", f["tbl_text"])
    ws.write_formula(11, 1, "=COUNTIFS(tPipeline[Ano Criação],pAno)", f["tbl_int"])
    ws.write_formula(11, 2, "=COUNTIFS(tPipeline[Ano Criação],pAno-1)", f["tbl_int"])
    ws.write_formula(11, 3, '=IF(C12=0,"–",(B12-C12)/C12)', f["tbl_pct"])
    ws.write(11, 4, "Prospecções:", f["tbl_text"])
    ws.write_formula(11, 5, "=B12", f["tbl_int"])

    # Row 13 (idx 12): Ganhas Funil
    ws.write(12, 0, "Ganhas Funil", f["tbl_text"])
    ws.write_formula(12, 1, '=COUNTIFS(tPipeline[Ano Criação],pAno,tPipeline[Resultado],"Ganho")', f["tbl_int"])
    ws.write_formula(12, 2, '=COUNTIFS(tPipeline[Ano Criação],pAno-1,tPipeline[Resultado],"Ganho")', f["tbl_int"])
    ws.write_formula(12, 3, '=IF(C13=0,"–",(B13-C13)/C13)', f["tbl_pct"])
    ws.write(12, 4, "Vendas ganhas:", f["tbl_text"])
    ws.write_formula(12, 5, "=B13", f["tbl_int"])

    # Row 14 (idx 13): Conversão Funil %
    ws.write(13, 0, "Conversão Funil %", f["tbl_text"])
    ws.write_formula(13, 1, '=IF(B12=0,"–",B13/B12)', f["tbl_pct"])
    ws.write_formula(13, 2, '=IF(C12=0,"–",C13/C12)', f["tbl_pct"])
    ws.write_formula(13, 3, '=IF(OR(B12=0,C12=0),"–",(B14-C14)*100)', f["card_chip_pp"])
    ws.write(13, 4, "Ganhas / Total:", f["tbl_text"])
    ws.write_formula(13, 5, '=IF(B12=0,"–",B13&" / "&B12)', f["tbl_text"])

    # -------------------------------------------------------------------------
    # BLOCO 2: Faturamento x Meta Mensal (Linhas 17..30 -> índices 16..29)
    # -------------------------------------------------------------------------
    ws.write("A16", "2. Faturamento x Meta Mensal (Gráfico 1)", f["apoio_sec"])
    headers_mes = ["Mês", "Nome Mês", "Realizado (R$)", "Meta (R$)", "Realizado (R$ mi)", "Meta (R$ mi)"]
    for c_idx, h in enumerate(headers_mes):
        ws.write(16, c_idx, h, f["apoio_th"])

    for m in range(1, 13):
        r_idx = 16 + m
        r_num = r_idx + 1
        ws.write(r_idx, 0, m, f["tbl_int_c"])
        ws.write(r_idx, 1, MESES_ABREV[m - 1], f["tbl_text_c"])
        ws.write_formula(r_idx, 2, f"=ROUND(SUMIFS(tVendas[Valor Líquido],tVendas[Ano],pAno,tVendas[Mês],A{r_num}),2)", f["apoio_num"])
        ws.write_formula(r_idx, 3, f"=ROUND(SUMIFS(tMetas[Meta],tMetas[Ano],pAno,tMetas[Mês],A{r_num}),2)", f["apoio_num"])
        ws.write_formula(r_idx, 4, f"=C{r_num}/1000000", f["apoio_mi"])
        ws.write_formula(r_idx, 5, f"=D{r_num}/1000000", f["apoio_mi"])

    ws.write(29, 0, "Total", f["tbl_tot_lbl"])
    ws.write(29, 1, "", f["tbl_tot_lbl"])
    ws.write_formula(29, 2, "=SUM(C18:C29)", f["tbl_tot_curr"])
    ws.write_formula(29, 3, "=SUM(D18:D29)", f["tbl_tot_curr"])
    ws.write_formula(29, 4, "=C30/1000000", f["apoio_mi"])
    ws.write_formula(29, 5, "=D30/1000000", f["apoio_mi"])

    # -------------------------------------------------------------------------
    # BLOCO 3: Funil de Vendas CRM (Linhas 33..39 -> índices 32..38)
    # -------------------------------------------------------------------------
    ws.write("A32", "3. Funil de Vendas CRM (Gráfico 5)", f["apoio_sec"])
    headers_funil = ["Ordem", "Etapa", "Oportunidades", "Conversão vs Topo %", "Conversão Etapa %"]
    for c_idx, h in enumerate(headers_funil):
        ws.write(32, c_idx, h, f["apoio_th"])

    etapas_info = [
        (1, "Prospecção", "=B12", '=IF($C$34=0,"–",C34/$C$34)', "1.0"),
        (2, "Qualificação", '=COUNTIFS(tPipeline[Ano Criação],pAno,tPipeline[Data Qualificação],"<>")', '=IF($C$34=0,"–",C35/$C$34)', '=IF(C34=0,"–",C35/C34)'),
        (3, "Proposta", '=COUNTIFS(tPipeline[Ano Criação],pAno,tPipeline[Data Proposta],"<>")', '=IF($C$34=0,"–",C36/$C$34)', '=IF(C35=0,"–",C36/C35)'),
        (4, "Negociação", '=COUNTIFS(tPipeline[Ano Criação],pAno,tPipeline[Data Negociação],"<>")', '=IF($C$34=0,"–",C37/$C$34)', '=IF(C36=0,"–",C37/C36)'),
        (5, "Fechado ganho", "=B13", '=IF($C$34=0,"–",C38/$C$34)', '=IF(C37=0,"–",C38/C37)'),
    ]
    for idx, (ordem, etapa, f_ops, f_topo, f_etapa) in enumerate(etapas_info):
        r_idx = 33 + idx
        ws.write(r_idx, 0, ordem, f["tbl_int_c"])
        ws.write(r_idx, 1, etapa, f["tbl_text"])
        ws.write_formula(r_idx, 2, f_ops, f["tbl_int"])
        ws.write_formula(r_idx, 3, f_topo, f["tbl_pct"])
        if f_etapa.startswith("="):
            ws.write_formula(r_idx, 4, f_etapa, f["tbl_pct"])
        else:
            ws.write_number(r_idx, 4, float(f_etapa), f["tbl_pct"])

    # -------------------------------------------------------------------------
    # BLOCO 4: Faturamento por Regional (Linhas 42..47 -> índices 41..46)
    # -------------------------------------------------------------------------
    ws.write("A41", "4. Faturamento por Regional (Gráfico 4)", f["apoio_sec"])
    headers_reg = ["Regional", "Faturamento (R$)", "Faturamento (R$ mi)", "Meta (R$)", "Meta (R$ mi)", "Atingimento %"]
    for c_idx, h in enumerate(headers_reg):
        ws.write(41, c_idx, h, f["apoio_th"])

    for idx, reg in enumerate(REGIONAIS):
        r_idx = 42 + idx
        r_num = r_idx + 1
        ws.write(r_idx, 0, reg, f["tbl_text"])
        ws.write_formula(r_idx, 1, f'=ROUND(SUMIFS(tVendas[Valor Líquido],tVendas[Regional],A{r_num},tVendas[Ano],pAno),2)', f["apoio_num"])
        ws.write_formula(r_idx, 2, f'=B{r_num}/1000000', f["apoio_mi"])
        ws.write_formula(r_idx, 3, f'=ROUND(SUMIFS(tMetas[Meta],tMetas[Regional],A{r_num},tMetas[Ano],pAno),2)', f["apoio_num"])
        ws.write_formula(r_idx, 4, f'=D{r_num}/1000000', f["apoio_mi"])
        ws.write_formula(r_idx, 5, f'=IF(D{r_num}=0,0,B{r_num}/D{r_num})', f["tbl_pct"])

    ws.write(46, 0, "Total", f["tbl_tot_lbl"])
    ws.write_formula(46, 1, "=SUM(B43:B46)", f["tbl_tot_curr"])
    ws.write_formula(46, 2, "=B47/1000000", f["apoio_mi"])
    ws.write_formula(46, 3, "=SUM(D43:D46)", f["tbl_tot_curr"])
    ws.write_formula(46, 4, "=D47/1000000", f["apoio_mi"])
    ws.write_formula(46, 5, "=IF(D47=0,0,B47/D47)", f["tbl_tot_pct"])

    # -------------------------------------------------------------------------
    # BLOCO 5: Cobertura de Estoque por Categoria (Linhas 50..59 -> índices 49..58)
    # -------------------------------------------------------------------------
    ws.write("A49", "5. Cobertura de Estoque por Categoria (Gráfico 6)", f["apoio_sec"])
    headers_cob = ["Categoria", "Cobertura Média (dias)", "Normal", "Ruptura (< pLimiteRuptura)", "Excesso (> pLimiteExcesso)"]
    for c_idx, h in enumerate(headers_cob):
        ws.write(49, c_idx, h, f["apoio_th"])

    for idx, cat in enumerate(CATEGORIAS):
        r_idx = 50 + idx
        r_num = r_idx + 1
        ws.write(r_idx, 0, cat, f["tbl_text"])
        ws.write_formula(r_idx, 1, f'=ROUND(AVERAGEIF(tEstoque[Categoria],A{r_num},tEstoque[Cobertura (dias)]),1)', f["tbl_num_dec"])
        ws.write_formula(r_idx, 2, f'=IF(AND(B{r_num}>=pLimiteRuptura,B{r_num}<=pLimiteExcesso),B{r_num},0)', f["tbl_num_dec"])
        ws.write_formula(r_idx, 3, f'=IF(B{r_num}<pLimiteRuptura,B{r_num},0)', f["tbl_num_dec"])
        ws.write_formula(r_idx, 4, f'=IF(B{r_num}>pLimiteExcesso,B{r_num},0)', f["tbl_num_dec"])

    ws.write(58, 0, "Média Global", f["tbl_tot_lbl"])
    ws.write_formula(58, 1, "=ROUND(AVERAGE(tEstoque[Cobertura (dias)]),1)", f["tbl_num_dec"])
    ws.write(58, 2, "", f["tbl_text"])
    ws.write(58, 3, "", f["tbl_text"])
    ws.write(58, 4, "", f["tbl_text"])

    # -------------------------------------------------------------------------
    # BLOCO 6: Ranking de Vendedores (Linhas 62..75 -> índices 61..74)
    # -------------------------------------------------------------------------
    ws.write("A61", "6. Ranking de Vendedores Ordenado por Atingimento % (Gráfico 3)", f["apoio_sec"])
    headers_rv = ["Rank", "Vendedor", "Regional", "Atingimento %", "Faturamento (R$)", "Meta (R$)"]
    for c_idx, h in enumerate(headers_rv):
        ws.write(61, c_idx, h, f["apoio_th"])

    # Apuração bruta em colunas remotas AB..AH (índices 27..33)
    ws.write("AB61", "6A. Apuração Bruta Vendedores", f["apoio_sec"])
    headers_raw_v = ["ID Vendedor", "Vendedor", "Regional", "Faturamento (R$)", "Atingimento %", "Rank Desempate", "Meta (R$)"]
    for c_idx, h in enumerate(headers_raw_v):
        ws.write(61, 27 + c_idx, h, f["apoio_th"])

    for idx, v in enumerate(vendedores):
        r_idx = 62 + idx
        r_num = r_idx + 1
        cad_row = 4 + idx
        ws.write(r_idx, 27, v["id_vendedor"], f["tbl_int_c"])
        ws.write_formula(r_idx, 28, f"=Cadastros!P{cad_row}", f["tbl_text"])
        ws.write_formula(r_idx, 29, f"=Cadastros!Q{cad_row}", f["tbl_text"])
        ws.write_formula(r_idx, 30, f"=ROUND(SUMIFS(tVendas[Valor Líquido],tVendas[ID Vendedor],AB{r_num},tVendas[Ano],pAno),2)", f["apoio_num"])
        ws.write_formula(r_idx, 33, f"=ROUND(SUMIFS(tMetas[Meta],tMetas[ID Vendedor],AB{r_num},tMetas[Ano],pAno),2)", f["apoio_num"])
        ws.write_formula(r_idx, 31, f"=IF(AH{r_num}=0,0,ROUND(AE{r_num}/AH{r_num},4))", f["tbl_pct"])
        ws.write_formula(r_idx, 32, f"=RANK(AF{r_num},$AF$63:$AF$74,0)+COUNTIF($AF$63:AF{r_num},AF{r_num})-1", f["tbl_int_c"])

    # Tabela ordenada por rank 1..12 nas colunas A..F
    for pos in range(1, 13):
        r_idx = 61 + pos
        r_num = r_idx + 1
        ws.write(r_idx, 0, pos, f["tbl_int_c"])
        ws.write_formula(r_idx, 1, f"=INDEX($AC$63:$AC$74,MATCH(A{r_num},$AG$63:$AG$74,0))", f["tbl_text"])
        ws.write_formula(r_idx, 2, f"=INDEX($AD$63:$AD$74,MATCH(A{r_num},$AG$63:$AG$74,0))", f["tbl_text"])
        ws.write_formula(r_idx, 3, f"=INDEX($AF$63:$AF$74,MATCH(A{r_num},$AG$63:$AG$74,0))", f["tbl_pct"])
        ws.write_formula(r_idx, 4, f"=INDEX($AE$63:$AE$74,MATCH(A{r_num},$AG$63:$AG$74,0))", f["apoio_num"])
        ws.write_formula(r_idx, 5, f"=INDEX($AH$63:$AH$74,MATCH(A{r_num},$AG$63:$AG$74,0))", f["apoio_num"])

    ws.write(74, 0, "Total", f["tbl_tot_lbl"])
    ws.write(74, 1, "", f["tbl_tot_lbl"])
    ws.write(74, 2, "", f["tbl_tot_lbl"])
    ws.write_formula(74, 3, "=IF(F75=0,0,E75/F75)", f["tbl_tot_pct"])
    ws.write_formula(74, 4, "=SUM(E63:E74)", f["tbl_tot_curr"])
    ws.write_formula(74, 5, "=SUM(F63:F74)", f["tbl_tot_curr"])

    # -------------------------------------------------------------------------
    # BLOCO 7: Resumo Executivo da Curva ABC (Linhas 78..84 -> índices 77..83)
    # -------------------------------------------------------------------------
    ws.write("A77", "7. Resumo Executivo da Curva ABC (Painel Dashboard)", f["apoio_sec"])
    headers_abc_sum = [
        "Classe", "Qtd Prod", "% Prod", "Fat Prod (R$)", "% Fat Prod",
        "Qtd Cli", "% Cli", "Fat Cli (R$)", "% Fat Cli"
    ]
    for c_idx, h in enumerate(headers_abc_sum):
        ws.write(77, c_idx, h, f["apoio_th"])

    # Classe A (idx 78 -> row 79)
    ws.write(78, 0, "A", f["tbl_text_c"])
    ws.write_formula(78, 1, '=COUNTIF(Curva_ABC!$H$11:$H$210,"A")', f["tbl_int"])
    ws.write_formula(78, 2, '=B79/200', f["tbl_pct"])
    ws.write_formula(78, 3, '=SUMIF(Curva_ABC!$H$11:$H$210,"A",Curva_ABC!$E$11:$E$210)', f["apoio_num"])
    ws.write_formula(78, 4, '=IF($D$82=0,0,D79/$D$82)', f["tbl_pct"])
    ws.write_formula(78, 5, '=COUNTIF(Curva_ABC!$R$11:$R$310,"A")', f["tbl_int"])
    ws.write_formula(78, 6, '=F79/300', f["tbl_pct"])
    ws.write_formula(78, 7, '=SUMIF(Curva_ABC!$R$11:$R$310,"A",Curva_ABC!$O$11:$O$310)', f["apoio_num"])
    ws.write_formula(78, 8, '=IF($H$82=0,0,H79/$H$82)', f["tbl_pct"])

    # Classe B (idx 79 -> row 80)
    ws.write(79, 0, "B", f["tbl_text_c"])
    ws.write_formula(79, 1, '=COUNTIF(Curva_ABC!$H$11:$H$210,"B")', f["tbl_int"])
    ws.write_formula(79, 2, '=B80/200', f["tbl_pct"])
    ws.write_formula(79, 3, '=SUMIF(Curva_ABC!$H$11:$H$210,"B",Curva_ABC!$E$11:$E$210)', f["apoio_num"])
    ws.write_formula(79, 4, '=IF($D$82=0,0,D80/$D$82)', f["tbl_pct"])
    ws.write_formula(79, 5, '=COUNTIF(Curva_ABC!$R$11:$R$310,"B")', f["tbl_int"])
    ws.write_formula(79, 6, '=F80/300', f["tbl_pct"])
    ws.write_formula(79, 7, '=SUMIF(Curva_ABC!$R$11:$R$310,"B",Curva_ABC!$O$11:$O$310)', f["apoio_num"])
    ws.write_formula(79, 8, '=IF($H$82=0,0,H80/$H$82)', f["tbl_pct"])

    # Classe C (idx 80 -> row 81)
    ws.write(80, 0, "C", f["tbl_text_c"])
    ws.write_formula(80, 1, '=COUNTIF(Curva_ABC!$H$11:$H$210,"C")', f["tbl_int"])
    ws.write_formula(80, 2, '=B81/200', f["tbl_pct"])
    ws.write_formula(80, 3, '=SUMIF(Curva_ABC!$H$11:$H$210,"C",Curva_ABC!$E$11:$E$210)', f["apoio_num"])
    ws.write_formula(80, 4, '=IF($D$82=0,0,D81/$D$82)', f["tbl_pct"])
    ws.write_formula(80, 5, '=COUNTIF(Curva_ABC!$R$11:$R$310,"C")', f["tbl_int"])
    ws.write_formula(80, 6, '=F81/300', f["tbl_pct"])
    ws.write_formula(80, 7, '=SUMIF(Curva_ABC!$R$11:$R$310,"C",Curva_ABC!$O$11:$O$310)', f["apoio_num"])
    ws.write_formula(80, 8, '=IF($H$82=0,0,H81/$H$82)', f["tbl_pct"])

    # Total (idx 81 -> row 82)
    ws.write(81, 0, "Total", f["tbl_tot_lbl"])
    ws.write_formula(81, 1, "=SUM(B79:B81)", f["tbl_tot_int"])
    ws.write_formula(81, 2, "=SUM(C79:C81)", f["tbl_tot_pct"])
    ws.write_formula(81, 3, "=SUM(D79:D81)", f["tbl_tot_curr"])
    ws.write_formula(81, 4, "=SUM(E79:E81)", f["tbl_tot_pct"])
    ws.write_formula(81, 5, "=SUM(F79:F81)", f["tbl_tot_int"])
    ws.write_formula(81, 6, "=SUM(G79:G81)", f["tbl_tot_pct"])
    ws.write_formula(81, 7, "=SUM(H79:H81)", f["tbl_tot_curr"])
    ws.write_formula(81, 8, "=SUM(I79:I81)", f["tbl_tot_pct"])

    # Top 5 Clientes Concentração (idx 82 -> row 83)
    ws.write(82, 0, "Top 5 Clientes", f["tbl_text"])
    ws.write(82, 1, 5, f["tbl_int_c"])
    ws.write_formula(82, 2, "=5/300", f["tbl_pct"])
    ws.write(82, 3, "", f["tbl_text"])
    ws.write(82, 4, "", f["tbl_text"])
    ws.write(82, 5, 5, f["tbl_int_c"])
    ws.write_formula(82, 6, "=5/300", f["tbl_pct"])
    ws.write_formula(82, 7, "=SUM(Curva_ABC!$O$11:$O$15)", f["apoio_num"])
    ws.write_formula(82, 8, "=IF(H82=0,0,H83/H82)", f["tbl_pct"])

    # -------------------------------------------------------------------------
    # BLOCO 8: Top 45 Produtos para Gráfico de Pareto (Linhas 86..131 -> índices 85..130)
    # -------------------------------------------------------------------------
    ws.write("A85", "8. Top 45 Produtos para Gráfico de Pareto (Gráfico 2)", f["apoio_sec"])
    headers_pareto = ["Posição", "ID Produto", "Produto", "Faturamento (R$)", "Faturamento (R$ mi)", "% do Total", "% Acumulado", "Linha 80%"]
    for c_idx, h in enumerate(headers_pareto):
        ws.write(85, c_idx, h, f["apoio_th"])

    for p_idx in range(1, 46):
        r_idx = 85 + p_idx
        r_num = r_idx + 1
        curva_row = 10 + p_idx  # 11..55 na aba Curva_ABC (rank 1 = linha 11)
        ws.write(r_idx, 0, p_idx, f["tbl_int_c"])
        ws.write_formula(r_idx, 1, f"=Curva_ABC!B{curva_row}", f["tbl_int"])
        ws.write_formula(r_idx, 2, f"=Curva_ABC!C{curva_row}", f["tbl_text"])
        ws.write_formula(r_idx, 3, f"=Curva_ABC!E{curva_row}", f["apoio_num"])
        ws.write_formula(r_idx, 4, f"=D{r_num}/1000000", f["apoio_mi"])
        ws.write_formula(r_idx, 5, f"=Curva_ABC!F{curva_row}", f["tbl_pct"])
        ws.write_formula(r_idx, 6, f"=Curva_ABC!G{curva_row}", f["tbl_pct"])
        ws.write_number(r_idx, 7, 0.80, f["tbl_pct"])

    # -------------------------------------------------------------------------
    # BLOCO 9: Apuração Produtos (200 linhas) (Linhas 136..335 -> índices 135..334)
    # -------------------------------------------------------------------------
    ws.write("A134", "9. Apuração Bruta de Produtos (200 itens)", f["apoio_sec"])
    headers_ap_p = ["ID Produto", "Produto", "Categoria", "Faturamento pAno", "Rank Desempate"]
    for c_idx, h in enumerate(headers_ap_p):
        ws.write(134, c_idx, h, f["apoio_th"])

    for idx in range(len(produtos)):
        r_idx = 135 + idx
        r_num = r_idx + 1
        cad_row = 4 + idx
        ws.write_formula(r_idx, 0, f"=Cadastros!I{cad_row}", f["tbl_int_c"])
        ws.write_formula(r_idx, 1, f"=Cadastros!J{cad_row}", f["tbl_text"])
        ws.write_formula(r_idx, 2, f"=Cadastros!K{cad_row}", f["tbl_text"])
        ws.write_formula(r_idx, 3, f"=ROUND(SUMIFS(tVendas[Valor Líquido],tVendas[ID Produto],A{r_num},tVendas[Ano],pAno),2)", f["apoio_num"])
        ws.write_formula(r_idx, 4, f"=RANK(D{r_num},$D$136:$D$335,0)+COUNTIF($D$136:D{r_num},D{r_num})-1", f["tbl_int_c"])

    # -------------------------------------------------------------------------
    # BLOCO 10: Apuração Clientes (300 linhas) (Linhas 136..435 -> índices 135..434)
    # -------------------------------------------------------------------------
    ws.write("G134", "10. Apuração Bruta de Clientes (300 clientes)", f["apoio_sec"])
    headers_ap_c = ["ID Cliente", "Cliente", "Regional", "Segmento", "Faturamento pAno", "Rank Desempate"]
    for c_idx, h in enumerate(headers_ap_c):
        ws.write(134, 6 + c_idx, h, f["apoio_th"])

    for idx in range(len(clientes)):
        r_idx = 135 + idx
        r_num = r_idx + 1
        cad_row = 4 + idx
        ws.write_formula(r_idx, 6, f"=Cadastros!A{cad_row}", f["tbl_int_c"])
        ws.write_formula(r_idx, 7, f"=Cadastros!B{cad_row}", f["tbl_text"])
        ws.write_formula(r_idx, 8, f"=Cadastros!C{cad_row}", f["tbl_text"])
        ws.write_formula(r_idx, 9, f"=Cadastros!E{cad_row}", f["tbl_text"])
        ws.write_formula(r_idx, 10, f"=ROUND(SUMIFS(tVendas[Valor Líquido],tVendas[ID Cliente],G{r_num},tVendas[Ano],pAno),2)", f["apoio_num"])
        ws.write_formula(r_idx, 11, f"=RANK(K{r_num},$K$136:$K$435,0)+COUNTIF($K$136:K{r_num},K{r_num})-1", f["tbl_int_c"])

    # -------------------------------------------------------------------------
    # BLOCO 11: Apuração Estoque e Alertas (200 linhas) (Linhas 136..335)
    # -------------------------------------------------------------------------
    ws.write("N134", "11. Apuração Bruta de Estoque (200 itens)", f["apoio_sec"])
    headers_ap_e = [
        "ID Produto", "Produto", "Categoria", "Cobertura (dias)", "Saldo", "Giro",
        "VMD", "Pedido Aberto", "Rank Menor Cobertura", "Rank Maior Cobertura",
        "Chave Ruptura (A primeiro)", "Chave Excesso (C primeiro)"
    ]
    for c_idx, h in enumerate(headers_ap_e):
        ws.write(134, 13 + c_idx, h, f["apoio_th"])

    for idx in range(len(produtos)):
        r_idx = 135 + idx
        r_num = r_idx + 1
        cad_row = 4 + idx
        ws.write_formula(r_idx, 13, f"=Cadastros!I{cad_row}", f["tbl_int_c"])
        ws.write_formula(r_idx, 14, f"=Cadastros!J{cad_row}", f["tbl_text"])
        ws.write_formula(r_idx, 15, f"=Cadastros!K{cad_row}", f["tbl_text"])
        ws.write_formula(r_idx, 16, f"=ROUND(INDEX(tEstoque[Cobertura (dias)],MATCH(N{r_num},tEstoque[ID Produto],0)),1)", f["tbl_num_dec"])
        ws.write_formula(r_idx, 17, f"=INDEX(tEstoque[Saldo],MATCH(N{r_num},tEstoque[ID Produto],0))", f["tbl_int"])
        ws.write_formula(r_idx, 18, f"=INDEX(tEstoque[Giro Anual],MATCH(N{r_num},tEstoque[ID Produto],0))", f["tbl_num_dec2"])
        ws.write_formula(r_idx, 19, f"=INDEX(tEstoque[Venda Média Diária],MATCH(N{r_num},tEstoque[ID Produto],0))", f["tbl_num_dec2"])
        ws.write_formula(r_idx, 20, f"=INDEX(tEstoque[Pedido Compra Aberto],MATCH(N{r_num},tEstoque[ID Produto],0))", f["tbl_text_c"])
        # Chaves: classe A vem antes na lista de ruptura; classe C vem antes na de excesso
        ws.write_formula(r_idx, 23, f'=IF(INDEX(tEstoque[Classe ABC],MATCH(N{r_num},tEstoque[ID Produto],0))="A",Q{r_num},100000+Q{r_num})', f["tbl_num_dec"])
        ws.write_formula(r_idx, 24, f'=IF(INDEX(tEstoque[Classe ABC],MATCH(N{r_num},tEstoque[ID Produto],0))="C",Q{r_num},Q{r_num}-100000)', f["tbl_num_dec"])
        # Rank 1 = menor cobertura entre os itens classe A
        ws.write_formula(r_idx, 21, f"=RANK(X{r_num},$X$136:$X$335,1)+COUNTIF($X$136:X{r_num},X{r_num})-1", f["tbl_int_c"])
        # Rank 1 = maior cobertura entre os itens classe C
        ws.write_formula(r_idx, 22, f"=RANK(Y{r_num},$Y$136:$Y$335,0)+COUNTIF($Y$136:Y{r_num},Y{r_num})-1", f["tbl_int_c"])

    # -------------------------------------------------------------------------
    # BLOCO 12: Top 10 Menores Coberturas (Alertas de Ruptura) (Linhas 440..449)
    # -------------------------------------------------------------------------
    ws.write("A438", "12. Top 10 Classe A com Menores Coberturas (Alertas de Ruptura)", f["apoio_sec"])
    headers_top_rup = ["Posição", "ID Produto", "Produto", "Categoria", "Cobertura (dias)", "Saldo", "VMD", "Pedido Aberto"]
    for c_idx, h in enumerate(headers_top_rup):
        ws.write(438, c_idx, h, f["apoio_th"])

    for pos in range(1, 11):
        r_idx = 438 + pos
        r_num = r_idx + 1
        ws.write(r_idx, 0, pos, f["tbl_int_c"])
        ws.write_formula(r_idx, 1, f"=INDEX($N$136:$N$335,MATCH(A{r_num},$V$136:$V$335,0))", f["tbl_int_c"])
        ws.write_formula(r_idx, 2, f"=INDEX($O$136:$O$335,MATCH(A{r_num},$V$136:$V$335,0))", f["tbl_text"])
        ws.write_formula(r_idx, 3, f"=INDEX($P$136:$P$335,MATCH(A{r_num},$V$136:$V$335,0))", f["tbl_text"])
        ws.write_formula(r_idx, 4, f"=INDEX($Q$136:$Q$335,MATCH(A{r_num},$V$136:$V$335,0))", f["tbl_num_dec"])
        ws.write_formula(r_idx, 5, f"=INDEX($R$136:$R$335,MATCH(A{r_num},$V$136:$V$335,0))", f["tbl_int"])
        ws.write_formula(r_idx, 6, f"=INDEX($T$136:$T$335,MATCH(A{r_num},$V$136:$V$335,0))", f["tbl_num_dec2"])
        ws.write_formula(r_idx, 7, f"=INDEX($U$136:$U$335,MATCH(A{r_num},$V$136:$V$335,0))", f["tbl_text_c"])

    # -------------------------------------------------------------------------
    # BLOCO 13: Top 10 Maiores Coberturas (Alertas de Excesso) (Linhas 455..464)
    # -------------------------------------------------------------------------
    ws.write("A453", "13. Top 10 Classe C com Maiores Coberturas (Alertas de Excesso)", f["apoio_sec"])
    headers_top_exc = ["Posição", "ID Produto", "Produto", "Categoria", "Cobertura (dias)", "Saldo", "Giro Anual"]
    for c_idx, h in enumerate(headers_top_exc):
        ws.write(453, c_idx, h, f["apoio_th"])

    for pos in range(1, 11):
        r_idx = 453 + pos
        r_num = r_idx + 1
        ws.write(r_idx, 0, pos, f["tbl_int_c"])
        ws.write_formula(r_idx, 1, f"=INDEX($N$136:$N$335,MATCH(A{r_num},$W$136:$W$335,0))", f["tbl_int_c"])
        ws.write_formula(r_idx, 2, f"=INDEX($O$136:$O$335,MATCH(A{r_num},$W$136:$W$335,0))", f["tbl_text"])
        ws.write_formula(r_idx, 3, f"=INDEX($P$136:$P$335,MATCH(A{r_num},$W$136:$W$335,0))", f["tbl_text"])
        ws.write_formula(r_idx, 4, f"=INDEX($Q$136:$Q$335,MATCH(A{r_num},$W$136:$W$335,0))", f["tbl_num_dec"])
        ws.write_formula(r_idx, 5, f"=INDEX($R$136:$R$335,MATCH(A{r_num},$W$136:$W$335,0))", f["tbl_int"])
        ws.write_formula(r_idx, 6, f"=INDEX($S$136:$S$335,MATCH(A{r_num},$W$136:$W$335,0))", f["tbl_num_dec2"])

    # -------------------------------------------------------------------------
    # BLOCO 14: Indicadores Gerais do Pipeline e Ciclo de Venda
    # -------------------------------------------------------------------------
    ws.write("A468", "14. Indicadores Gerais do Pipeline (Ano: pAno)", f["apoio_sec"])
    ws.write(469, 0, "Soma Dias Ganhas", f["tbl_text"])
    ws.write_formula(469, 1, '=SUMIFS(tPipeline[Dias Ciclo],tPipeline[Ano Criação],pAno,tPipeline[Resultado],"Ganho")', f["tbl_int"])
    ws.write(470, 0, "Qtd Ganhas", f["tbl_text"])
    ws.write_formula(470, 1, '=COUNTIFS(tPipeline[Ano Criação],pAno,tPipeline[Resultado],"Ganho")', f["tbl_int"])
    ws.write(471, 0, "Ciclo Médio de Venda (dias)", f["tbl_text"])
    ws.write_formula(471, 1, '=IF(B471=0,"–",ROUND(B470/B471,1))', f["tbl_num_dec"])
    ws.write(472, 0, "Valor Total Ganho (R$)", f["tbl_text"])
    ws.write_formula(472, 1, '=SUMIFS(tPipeline[Valor],tPipeline[Ano Criação],pAno,tPipeline[Resultado],"Ganho")', f["apoio_num"])
    ws.write(473, 0, "Ticket Médio Ganho (R$)", f["tbl_text"])
    ws.write_formula(473, 1, '=IF(B471=0,"–",ROUND(B473/B471,2))', f["apoio_num"])


# -----------------------------------------------------------------------------
# 8. ABA CURVA_ABC (Curva ABC de Produtos e Clientes lado a lado)
# -----------------------------------------------------------------------------
def construir_aba_curva_abc(
    wb: xlsxwriter.Workbook,
    ws: xlsxwriter.worksheet.Worksheet,
    f: dict[str, xlsxwriter.format.Format],
    produtos: list[dict],
    clientes: list[dict],
) -> None:
    configurar_pagina(ws, 0)
    ws.set_zoom(90)
    ws.freeze_panes(9, 0)

    ws.set_row(0, 24)
    ws.set_row(1, 16)
    ws.write("A1", "Curva ABC de Produtos e Clientes — Inteligência Comercial", f["sheet_title"])
    ws.write(
        "A2",
        "Classificação dinâmica pela regra Pareto 80/15/5 baseada no faturamento do ano selecionado em pAno. Itens sem venda ficam no fim como classe C.",
        f["sheet_sub"],
    )

    # -------------------------------------------------------------------------
    # RESUMOS EXECUTIVOS NO TOPO (Linhas 4..9 -> índices 3..8)
    # -------------------------------------------------------------------------
    # Resumo Produtos (Colunas B..F)
    ws.merge_range("B4:F4", "Resumo da Curva ABC — Produtos (pAno)", f["sec_header"])
    headers_res_p = ["Classe", "Itens", "% Itens", "Faturamento (R$)", "% Faturamento"]
    for c_idx, h in enumerate(headers_res_p):
        ws.write(4, 1 + c_idx, h, f["sec_sub"])

    ws.write(5, 1, "Classe A", f["tag_classe_A"])
    ws.write_formula(5, 2, '=COUNTIF($H$11:$H$210,"A")', f["tbl_int_c"])
    ws.write_formula(5, 3, '=C6/200', f["tbl_pct"])
    ws.write_formula(5, 4, '=SUMIF($H$11:$H$210,"A",$E$11:$E$210)', f["tbl_curr"])
    ws.write_formula(5, 5, '=IF($E$9=0,0,E6/$E$9)', f["tbl_pct"])

    ws.write(6, 1, "Classe B", f["tag_classe_B"])
    ws.write_formula(6, 2, '=COUNTIF($H$11:$H$210,"B")', f["tbl_int_c"])
    ws.write_formula(6, 3, '=C7/200', f["tbl_pct"])
    ws.write_formula(6, 4, '=SUMIF($H$11:$H$210,"B",$E$11:$E$210)', f["tbl_curr"])
    ws.write_formula(6, 5, '=IF($E$9=0,0,E7/$E$9)', f["tbl_pct"])

    ws.write(7, 1, "Classe C", f["tag_classe_C"])
    ws.write_formula(7, 2, '=COUNTIF($H$11:$H$210,"C")', f["tbl_int_c"])
    ws.write_formula(7, 3, '=C8/200', f["tbl_pct"])
    ws.write_formula(7, 4, '=SUMIF($H$11:$H$210,"C",$E$11:$E$210)', f["tbl_curr"])
    ws.write_formula(7, 5, '=IF($E$9=0,0,E8/$E$9)', f["tbl_pct"])

    ws.write(8, 1, "Total", f["tbl_tot_lbl"])
    ws.write_formula(8, 2, "=SUM(C6:C8)", f["tbl_tot_int"])
    ws.write_formula(8, 3, "=SUM(D6:D8)", f["tbl_tot_pct"])
    ws.write_formula(8, 4, "=ROUND(SUM($E$11:$E$210),2)", f["tbl_tot_curr"])
    ws.write_formula(8, 5, "=SUM(F6:F8)", f["tbl_tot_pct"])

    # Resumo Clientes (Colunas K..O)
    ws.merge_range("K4:O4", "", f["sec_header"])
    ws.write_formula("K4", '="Resumo da Curva ABC — Clientes (pAno) · Top 5 = "&ROUND(IF($N$9=0,0,100*SUM($O$11:$O$15)/$N$9),0)&"% do faturamento"', f["sec_header"])
    headers_res_c = ["Classe", "Clientes", "% Clientes", "Faturamento (R$)", "% Faturamento"]
    for c_idx, h in enumerate(headers_res_c):
        ws.write(4, 10 + c_idx, h, f["sec_sub"])

    ws.write(5, 10, "Classe A", f["tag_classe_A"])
    ws.write_formula(5, 11, '=COUNTIF($R$11:$R$310,"A")', f["tbl_int_c"])
    ws.write_formula(5, 12, '=L6/300', f["tbl_pct"])
    ws.write_formula(5, 13, '=SUMIF($R$11:$R$310,"A",$O$11:$O$310)', f["tbl_curr"])
    ws.write_formula(5, 14, '=IF($N$9=0,0,N6/$N$9)', f["tbl_pct"])

    ws.write(6, 10, "Classe B", f["tag_classe_B"])
    ws.write_formula(6, 11, '=COUNTIF($R$11:$R$310,"B")', f["tbl_int_c"])
    ws.write_formula(6, 12, '=L7/300', f["tbl_pct"])
    ws.write_formula(6, 13, '=SUMIF($R$11:$R$310,"B",$O$11:$O$310)', f["tbl_curr"])
    ws.write_formula(6, 14, '=IF($N$9=0,0,N7/$N$9)', f["tbl_pct"])

    ws.write(7, 10, "Classe C", f["tag_classe_C"])
    ws.write_formula(7, 11, '=COUNTIF($R$11:$R$310,"C")', f["tbl_int_c"])
    ws.write_formula(7, 12, '=L8/300', f["tbl_pct"])
    ws.write_formula(7, 13, '=SUMIF($R$11:$R$310,"C",$O$11:$O$310)', f["tbl_curr"])
    ws.write_formula(7, 14, '=IF($N$9=0,0,N8/$N$9)', f["tbl_pct"])

    ws.write(8, 10, "Total", f["tbl_tot_lbl"])
    ws.write_formula(8, 11, "=SUM(L6:L8)", f["tbl_tot_int"])
    ws.write_formula(8, 12, "=SUM(M6:M8)", f["tbl_tot_pct"])
    ws.write_formula(8, 13, "=ROUND(SUM($O$11:$O$310),2)", f["tbl_tot_curr"])
    ws.write_formula(8, 14, "=SUM(O6:O8)", f["tbl_tot_pct"])

    # -------------------------------------------------------------------------
    # TABELAS DETALHADAS (Linhas 10..310 -> cabeçalho no índice 9 / row 10)
    # -------------------------------------------------------------------------
    headers_prod = ["Posição", "ID Produto", "Produto", "Categoria", "Faturamento (R$)", "% do Total", "% Acumulado", "Classe ABC"]
    for c_idx, h in enumerate(headers_prod):
        ws.write(9, c_idx, h, f["tbl_hdr"])

    ws.set_column(8, 8, 3)  # Coluna I espaçador

    headers_cli = ["Posição", "ID Cliente", "Cliente", "Regional", "Segmento", "Faturamento (R$)", "% do Total", "% Acumulado", "Classe ABC"]
    for c_idx, h in enumerate(headers_cli):
        ws.write(9, 9 + c_idx, h, f["tbl_hdr"])

    # Linhas de Produtos (200 linhas: rows 11..210)
    for pos in range(1, len(produtos) + 1):
        r_idx = 9 + pos
        r_num = r_idx + 1
        ws.write(r_idx, 0, pos, f["tbl_int_c"])
        ws.write_formula(r_idx, 1, f"=INDEX(Apoio!$A$136:$A$335,MATCH(A{r_num},Apoio!$E$136:$E$335,0))", f["tbl_int_c"])
        ws.write_formula(r_idx, 2, f"=INDEX(Apoio!$B$136:$B$335,MATCH(A{r_num},Apoio!$E$136:$E$335,0))", f["tbl_text"])
        ws.write_formula(r_idx, 3, f"=INDEX(Apoio!$C$136:$C$335,MATCH(A{r_num},Apoio!$E$136:$E$335,0))", f["tbl_text"])
        ws.write_formula(r_idx, 4, f"=INDEX(Apoio!$D$136:$D$335,MATCH(A{r_num},Apoio!$E$136:$E$335,0))", f["tbl_curr"])
        ws.write_formula(r_idx, 5, f"=IF($E$9=0,0,E{r_num}/$E$9)", f["tbl_pct_2"])
        ws.write_formula(r_idx, 6, f"=IF($E$9=0,0,SUM($E$11:E{r_num})/$E$9)", f["tbl_pct_2"])
        # Regra Pareto: item é A se acumulado anterior < 80%, B se < 95%, C no restante
        if pos == 1:
            ws.write_formula(r_idx, 7, f'=IF(E{r_num}=0,"C","A")', f["tbl_text_c"])
        else:
            prev_row = r_num - 1
            ws.write_formula(r_idx, 7, f'=IF(E{r_num}=0,"C",IF(G{prev_row}<0.8,"A",IF(G{prev_row}<0.95,"B","C")))', f["tbl_text_c"])

    # Linhas de Clientes (300 linhas: rows 11..310)
    for pos in range(1, len(clientes) + 1):
        r_idx = 9 + pos
        r_num = r_idx + 1
        ws.write(r_idx, 9, pos, f["tbl_int_c"])
        ws.write_formula(r_idx, 10, f"=INDEX(Apoio!$G$136:$G$435,MATCH(J{r_num},Apoio!$L$136:$L$435,0))", f["tbl_int_c"])
        ws.write_formula(r_idx, 11, f"=INDEX(Apoio!$H$136:$H$435,MATCH(J{r_num},Apoio!$L$136:$L$435,0))", f["tbl_text"])
        ws.write_formula(r_idx, 12, f"=INDEX(Apoio!$I$136:$I$435,MATCH(J{r_num},Apoio!$L$136:$L$435,0))", f["tbl_text"])
        ws.write_formula(r_idx, 13, f"=INDEX(Apoio!$J$136:$J$435,MATCH(J{r_num},Apoio!$L$136:$L$435,0))", f["tbl_text"])
        ws.write_formula(r_idx, 14, f"=INDEX(Apoio!$K$136:$K$435,MATCH(J{r_num},Apoio!$L$136:$L$435,0))", f["tbl_curr"])
        ws.write_formula(r_idx, 15, f"=IF($N$9=0,0,O{r_num}/$N$9)", f["tbl_pct_2"])
        ws.write_formula(r_idx, 16, f"=IF($N$9=0,0,SUM($O$11:O{r_num})/$N$9)", f["tbl_pct_2"])
        if pos == 1:
            ws.write_formula(r_idx, 17, f'=IF(O{r_num}=0,"C","A")', f["tbl_text_c"])
        else:
            prev_row = r_num - 1
            ws.write_formula(r_idx, 17, f'=IF(O{r_num}=0,"C",IF(Q{prev_row}<0.8,"A",IF(Q{prev_row}<0.95,"B","C")))', f["tbl_text_c"])

    # Formatação condicional para Classe ABC em Produtos (H11:H210) e Clientes (R11:R310)
    for col_letra, max_r in (("H", 210), ("R", 310)):
        rng = f"{col_letra}11:{col_letra}{max_r}"
        ws.conditional_format(rng, {"type": "cell", "criteria": "==", "value": '"A"', "format": f["tag_classe_A"]})
        ws.conditional_format(rng, {"type": "cell", "criteria": "==", "value": '"B"', "format": f["tag_classe_B"]})
        ws.conditional_format(rng, {"type": "cell", "criteria": "==", "value": '"C"', "format": f["tag_classe_C"]})

    larguras = {
        0: 9, 1: 11, 2: 32, 3: 18, 4: 16, 5: 11, 6: 12, 7: 12,
        8: 3,
        9: 9, 10: 11, 11: 32, 12: 12, 13: 16, 14: 16, 15: 11, 16: 12, 17: 12,
    }
    for col, w in larguras.items():
        ws.set_column(col, col, w)


# -----------------------------------------------------------------------------
# 9. ABA VENDEDORES (Ranking de Vendedores e Resumo Regional)
# -----------------------------------------------------------------------------
def construir_aba_vendedores(
    wb: xlsxwriter.Workbook,
    ws: xlsxwriter.worksheet.Worksheet,
    f: dict[str, xlsxwriter.format.Format],
    vendedores: list[dict],
) -> None:
    configurar_pagina(ws, 0)
    ws.set_zoom(95)
    ws.freeze_panes(3, 0)

    ws.set_row(0, 24)
    ws.set_row(1, 16)
    ws.write("A1", "Desempenho da Equipe Comercial e Regionais", f["sheet_title"])
    ws.write(
        "A2",
        "Ranking dinâmico por atingimento de meta individual no ano pAno com formatação condicional de performance e consolidação regional.",
        f["sheet_sub"],
    )

    # -------------------------------------------------------------------------
    # BLOCO ESQUERDO: Ranking dos Vendedores (Colunas A..F)
    # -------------------------------------------------------------------------
    ws.merge_range("A4:F4", "Ranking de Vendedores por Atingimento da Meta (pAno)", f["sec_header"])
    headers_vend = ["Posição", "Vendedor", "Regional", "Faturamento (R$)", "Meta (R$)", "Atingimento %"]
    for c_idx, h in enumerate(headers_vend):
        ws.write(4, c_idx, h, f["sec_sub"])

    for pos in range(1, 13):
        r_idx = 4 + pos
        r_num = r_idx + 1
        apoio_row = 62 + pos  # Linhas 63..74 na aba Apoio
        ws.write(r_idx, 0, pos, f["tbl_int_c"])
        ws.write_formula(r_idx, 1, f"=Apoio!B{apoio_row}", f["tbl_text"])
        ws.write_formula(r_idx, 2, f"=Apoio!C{apoio_row}", f["tbl_text"])
        ws.write_formula(r_idx, 3, f"=Apoio!E{apoio_row}", f["tbl_curr"])
        ws.write_formula(r_idx, 4, f"=Apoio!F{apoio_row}", f["tbl_curr"])
        ws.write_formula(r_idx, 5, f"=IF(E{r_num}=0,0,D{r_num}/E{r_num})", f["tbl_pct"])

    # Total da equipe
    ws.write(17, 0, "Total Geral", f["tbl_tot_lbl"])
    ws.write(17, 1, "", f["tbl_tot_lbl"])
    ws.write(17, 2, "", f["tbl_tot_lbl"])
    ws.write_formula(17, 3, "=SUM(D6:D17)", f["tbl_tot_curr"])
    ws.write_formula(17, 4, "=SUM(E6:E17)", f["tbl_tot_curr"])
    ws.write_formula(17, 5, "=IF(E18=0,0,D18/E18)", f["tbl_tot_pct"])

    # Formatação condicional em Atingimento % (F6:F17):
    # Verde >= 100%, Âmbar 90..99.9%, Vermelho < 90%
    ws.conditional_format("F6:F17", {
        "type": "cell", "criteria": ">=", "value": 1.0, "format": f["cf_good"],
    })
    ws.conditional_format("F6:F17", {
        "type": "cell", "criteria": "between", "minimum": 0.90, "maximum": 0.99999, "format": f["cf_amber"],
    })
    ws.conditional_format("F6:F17", {
        "type": "cell", "criteria": "<", "value": 0.90, "format": f["cf_bad"],
    })

    # -------------------------------------------------------------------------
    # BLOCO DIREITO: Resumo por Regional (Colunas H..M)
    # -------------------------------------------------------------------------
    ws.set_column(6, 6, 4)  # Coluna G espaçador
    ws.merge_range("H4:M4", "Consolidação por Regional (pAno)", f["sec_header"])
    headers_reg = ["Regional", "Vendedores", "Faturamento (R$)", "Meta (R$)", "Atingimento %", "% do Faturamento"]
    for c_idx, h in enumerate(headers_reg):
        ws.write(4, 7 + c_idx, h, f["sec_sub"])

    for idx, reg in enumerate(REGIONAIS):
        r_idx = 5 + idx
        r_num = r_idx + 1
        apoio_row = 43 + idx  # Linhas 43..46 em Apoio
        ws.write(r_idx, 7, reg, f["tbl_text"])
        ws.write_formula(r_idx, 8, f'=COUNTIF(tVendedores[Regional],H{r_num})', f["tbl_int_c"])
        ws.write_formula(r_idx, 9, f"=Apoio!B{apoio_row}", f["tbl_curr"])
        ws.write_formula(r_idx, 10, f"=Apoio!D{apoio_row}", f["tbl_curr"])
        ws.write_formula(r_idx, 11, f"=IF(K{r_num}=0,0,J{r_num}/K{r_num})", f["tbl_pct"])
        ws.write_formula(r_idx, 12, f"=IF($J$10=0,0,J{r_num}/$J$10)", f["tbl_pct"])

    ws.write(9, 7, "Total", f["tbl_tot_lbl"])
    ws.write_formula(9, 8, "=SUM(I6:I9)", f["tbl_tot_int"])
    ws.write_formula(9, 9, "=SUM(J6:J9)", f["tbl_tot_curr"])
    ws.write_formula(9, 10, "=SUM(K6:K9)", f["tbl_tot_curr"])
    ws.write_formula(9, 11, "=IF(K10=0,0,J10/K10)", f["tbl_tot_pct"])
    ws.write_formula(9, 12, "=SUM(M6:M9)", f["tbl_tot_pct"])

    ws.conditional_format("L6:L9", {
        "type": "cell", "criteria": ">=", "value": 1.0, "format": f["cf_good"],
    })
    ws.conditional_format("L6:L9", {
        "type": "cell", "criteria": "between", "minimum": 0.90, "maximum": 0.99999, "format": f["cf_amber"],
    })
    ws.conditional_format("L6:L9", {
        "type": "cell", "criteria": "<", "value": 0.90, "format": f["cf_bad"],
    })

    larguras = {
        0: 9, 1: 22, 2: 12, 3: 18, 4: 18, 5: 15,
        6: 4,
        7: 14, 8: 12, 9: 18, 10: 18, 11: 15, 12: 16,
    }
    for col, w in larguras.items():
        ws.set_column(col, col, w)


# -----------------------------------------------------------------------------
# 10. ABA FUNIL_CRM (Funil Comercial e Eficiência por Canal)
# -----------------------------------------------------------------------------
def construir_aba_funil_crm(
    wb: xlsxwriter.Workbook,
    ws: xlsxwriter.worksheet.Worksheet,
    f: dict[str, xlsxwriter.format.Format],
) -> None:
    configurar_pagina(ws, 0)
    ws.set_zoom(95)
    ws.freeze_panes(3, 0)

    ws.set_row(0, 24)
    ws.set_row(1, 16)
    ws.write("A1", "Funil Comercial CRM e Eficiência dos Canais de Origem", f["sheet_title"])
    ws.write(
        "A2",
        "Volume de oportunidades por etapa, taxa de conversão entre etapas e cálculo do CAC por canal de aquisição em pAno.",
        f["sheet_sub"],
    )

    # -------------------------------------------------------------------------
    # BLOCO 1: Etapas do Funil (Colunas A..E)
    # -------------------------------------------------------------------------
    ws.merge_range("A4:E4", "Funil de Vendas do Ano (pAno)", f["sec_header"])
    headers_etapas = ["Ordem", "Etapa do Funil", "Oportunidades", "Conversão vs Topo %", "Conversão Etapa Anterior %"]
    for c_idx, h in enumerate(headers_etapas):
        ws.write(4, c_idx, h, f["sec_sub"])

    for idx in range(5):
        r_idx = 5 + idx
        r_num = r_idx + 1
        apoio_row = 34 + idx  # Linhas 34..38 em Apoio
        ws.write_formula(r_idx, 0, f"=Apoio!A{apoio_row}", f["tbl_int_c"])
        ws.write_formula(r_idx, 1, f"=Apoio!B{apoio_row}", f["tbl_text"])
        ws.write_formula(r_idx, 2, f"=Apoio!C{apoio_row}", f["tbl_int"])
        ws.write_formula(r_idx, 3, f"=Apoio!D{apoio_row}", f["tbl_pct"])
        ws.write_formula(r_idx, 4, f"=Apoio!E{apoio_row}", f["tbl_pct"])

    # -------------------------------------------------------------------------
    # BLOCO 2: Métricas Gerais do Pipeline (Colunas G..I)
    # -------------------------------------------------------------------------
    ws.set_column(5, 5, 4)  # Coluna F espaçador
    ws.merge_range("G4:I4", "Métricas Gerais do Pipeline (pAno)", f["sec_header"])
    ws.write(4, 6, "Indicador", f["sec_sub"])
    ws.merge_range(4, 7, 4, 8, "Valor Apurado", f["sec_sub"])

    ws.write(5, 6, "Ciclo Médio de Venda (ganhas):", f["tbl_text"])
    ws.merge_range("H6:I6", "", f["tbl_text_c"])
    ws.write_formula("H6", '=IF(Apoio!B472="–","–",Apoio!B472&" dias")', f["tbl_text_c"])

    ws.write(6, 6, "Valor Total Fechado Ganho:", f["tbl_text"])
    ws.merge_range("H7:I7", "", f["tbl_curr"])
    ws.write_formula("H7", "=Apoio!B473", f["tbl_curr"])

    ws.write(7, 6, "Ticket Médio Ganho:", f["tbl_text"])
    ws.merge_range("H8:I8", "", f["tbl_curr"])
    ws.write_formula("H8", "=Apoio!B474", f["tbl_curr"])

    ws.write(8, 6, "Gargalo Crítico de Conversão:", f["tbl_text"])
    ws.merge_range("H9:I9", "", f["tag_ruptura"])
    ws.write_formula("H9", '=IFERROR(INDEX($B$6:$B$9,MATCH(MIN($E$7:$E$10),$E$7:$E$10,0))&" -> "&INDEX($B$7:$B$10,MATCH(MIN($E$7:$E$10),$E$7:$E$10,0))&" ("&ROUND(100*MIN($E$7:$E$10),1)&"%)","–")', f["tag_ruptura"])

    # -------------------------------------------------------------------------
    # BLOCO 3: Desempenho e Eficiência por Canal de Origem (Colunas A..G, Linhas 13..18)
    # -------------------------------------------------------------------------
    ws.merge_range("A12:G12", "Desempenho e Custo de Aquisição de Clientes (CAC) por Canal de Origem (pAno)", f["sec_header"])
    headers_canal = ["Canal de Origem", "Oportunidades", "Ganhas", "Taxa Conversão %", "Investimento Mkt (R$)", "CAC (R$)", "% Ganhas"]
    for c_idx, h in enumerate(headers_canal):
        ws.write(12, c_idx, h, f["sec_sub"])

    for idx, canal in enumerate(CANAIS):
        r_idx = 13 + idx
        r_num = r_idx + 1
        ws.write(r_idx, 0, canal, f["tbl_text"])
        ws.write_formula(r_idx, 1, f'=COUNTIFS(tPipeline[Canal de Origem],A{r_num},tPipeline[Ano Criação],pAno)', f["tbl_int"])
        ws.write_formula(r_idx, 2, f'=COUNTIFS(tPipeline[Canal de Origem],A{r_num},tPipeline[Ano Criação],pAno,tPipeline[Resultado],"Ganho")', f["tbl_int"])
        ws.write_formula(r_idx, 3, f'=IF(B{r_num}=0,"–",C{r_num}/B{r_num})', f["tbl_pct"])
        ws.write_formula(r_idx, 4, f'=SUMIFS(tMarketing[Investimento],tMarketing[Canal de Origem],A{r_num},tMarketing[Ano],pAno)', f["tbl_curr"])
        ws.write_formula(r_idx, 5, f'=IF(OR(C{r_num}=0,E{r_num}=0),"–",E{r_num}/C{r_num})', f["tbl_curr_int"])
        ws.write_formula(r_idx, 6, f'=IF($C$18=0,0,C{r_num}/$C$18)', f["tbl_pct"])

    # Total de canais (row 18)
    ws.write(17, 0, "Total", f["tbl_tot_lbl"])
    ws.write_formula(17, 1, "=SUM(B14:B17)", f["tbl_tot_int"])
    ws.write_formula(17, 2, "=SUM(C14:C17)", f["tbl_tot_int"])
    ws.write_formula(17, 3, '=IF(B18=0,"–",C18/B18)', f["tbl_tot_pct"])
    ws.write_formula(17, 4, "=SUM(E14:E17)", f["tbl_tot_curr"])
    ws.write_formula(17, 5, '=IF(OR(C18=0,E18=0),"–",E18/C18)', f["tbl_tot_curr"])
    ws.write_formula(17, 6, "=SUM(G14:G17)", f["tbl_tot_pct"])

    larguras = {
        0: 18, 1: 15, 2: 12, 3: 20, 4: 24, 5: 18, 6: 14, 7: 18, 8: 18,
    }
    for col, w in larguras.items():
        ws.set_column(col, col, w)


# -----------------------------------------------------------------------------
# 11. ABA ESTOQUE (Posição de Estoque, Cobertura e Alertas Críticos)
# -----------------------------------------------------------------------------
def construir_aba_estoque(
    wb: xlsxwriter.Workbook,
    ws: xlsxwriter.worksheet.Worksheet,
    f: dict[str, xlsxwriter.format.Format],
) -> None:
    configurar_pagina(ws, 0)
    ws.set_zoom(90)
    ws.freeze_panes(9, 0)

    ws.set_row(0, 24)
    ws.set_row(1, 16)
    ws.write("A1", "Gestão de Estoque, Cobertura e Risco de Ruptura (31/12/2025)", f["sheet_title"])
    ws.write(
        "A2",
        "Monitoramento operacional de giro e dias de estoque com limites dinâmicos de ruptura (pLimiteRuptura) e excesso (pLimiteExcesso).",
        f["sheet_sub"],
    )

    # -------------------------------------------------------------------------
    # BLOCO 1: Resumo Executivo da Posição de Estoque (Linhas 4..7)
    # -------------------------------------------------------------------------
    ws.merge_range("A4:F4", "Indicadores Gerais de Estoque (31/12/2025)", f["sec_header"])
    headers_res_est = [
        "Cobertura Média", "Giro Médio Anual", "Ruptura Classe A (< Limite)",
        "Sem Pedido Aberto", "Venda 30d em Risco", "Excesso Classe C (> Limite)"
    ]
    for c_idx, h in enumerate(headers_res_est):
        ws.write(4, c_idx, h, f["sec_sub"])

    ws.write_formula(5, 0, '=ROUND(AVERAGE(tEstoque[Cobertura (dias)]),1)&" dias"', f["tbl_text_c"])
    ws.write_formula(5, 1, '=ROUND(AVERAGE(tEstoque[Giro Anual]),2)&"x"', f["tbl_text_c"])
    ws.write_formula(5, 2, '=COUNTIFS(tEstoque[Classe ABC],"A",tEstoque[Cobertura (dias)],"<"&pLimiteRuptura)&" itens"', f["tag_ruptura"])
    ws.write_formula(5, 3, '=COUNTIFS(tEstoque[Classe ABC],"A",tEstoque[Cobertura (dias)],"<"&pLimiteRuptura,tEstoque[Pedido Compra Aberto],"não")&" itens"', f["tag_ruptura"])
    ws.write_formula(5, 4, '=SUM(tEstoque[Valor em Risco 30d])', f["tbl_curr"])
    ws.write_formula(5, 5, '=COUNTIFS(tEstoque[Classe ABC],"C",tEstoque[Cobertura (dias)],">"&pLimiteExcesso)&" itens"', f["tag_excesso"])

    # -------------------------------------------------------------------------
    # BLOCO 2: Cobertura e Giro Médio por Categoria (Linhas 9..18 -> índices 8..17)
    # -------------------------------------------------------------------------
    ws.merge_range("A8:G8", "Cobertura e Giro Médio por Categoria de Produtos", f["sec_header"])
    headers_cat = ["Categoria", "Qtd Itens", "Saldo Total", "Venda Média Diária", "Cobertura Média (dias)", "Giro Médio Anual", "Status Operacional"]
    for c_idx, h in enumerate(headers_cat):
        ws.write(8, c_idx, h, f["sec_sub"])

    for idx, cat in enumerate(CATEGORIAS):
        r_idx = 9 + idx
        r_num = r_idx + 1
        ws.write(r_idx, 0, cat, f["tbl_text"])
        ws.write_formula(r_idx, 1, f'=COUNTIF(tEstoque[Categoria],A{r_num})', f["tbl_int_c"])
        ws.write_formula(r_idx, 2, f'=SUMIF(tEstoque[Categoria],A{r_num},tEstoque[Saldo])', f["tbl_int"])
        ws.write_formula(r_idx, 3, f'=ROUND(SUMIF(tEstoque[Categoria],A{r_num},tEstoque[Venda Média Diária]),2)', f["tbl_num_dec2"])
        ws.write_formula(r_idx, 4, f'=ROUND(AVERAGEIF(tEstoque[Categoria],A{r_num},tEstoque[Cobertura (dias)]),1)', f["tbl_num_dec"])
        ws.write_formula(r_idx, 5, f'=ROUND(AVERAGEIF(tEstoque[Categoria],A{r_num},tEstoque[Giro Anual]),2)', f["tbl_num_dec2"])
        ws.write_formula(r_idx, 6, f'=IF(E{r_num}<pLimiteRuptura,"Ruptura Crítica",IF(E{r_num}>pLimiteExcesso,"Excesso de Estoque","Adequado"))', f["tbl_text_c"])

    # Total de categorias (row 18 -> idx 17)
    ws.write(17, 0, "Total / Médias", f["tbl_tot_lbl"])
    ws.write_formula(17, 1, "=SUM(B10:B17)", f["tbl_tot_int"])
    ws.write_formula(17, 2, "=SUM(C10:C17)", f["tbl_tot_int"])
    ws.write_formula(17, 3, "=SUM(D10:D17)", f["tbl_tot_curr"])
    ws.write_formula(17, 4, "=ROUND(AVERAGE(tEstoque[Cobertura (dias)]),1)", f["tbl_tot_int"])
    ws.write_formula(17, 5, "=ROUND(AVERAGE(tEstoque[Giro Anual]),2)", f["tbl_tot_int"])
    ws.write(17, 6, "Normal", f["tbl_tot_lbl"])

    # -------------------------------------------------------------------------
    # BLOCO 3: Tabelas de Alertas (Top 10 Rupturas e Top 10 Excessos) (Linhas 21..32)
    # -------------------------------------------------------------------------
    ws.merge_range("A20:H20", "Top 10 Classe A com Menor Cobertura — Risco de Ruptura (< pLimiteRuptura dias)", f["sec_header"])
    headers_top_r = ["Posição", "ID Produto", "Produto", "Categoria", "Cobertura (dias)", "Saldo", "VMD", "Pedido Aberto"]
    for c_idx, h in enumerate(headers_top_r):
        ws.write(20, c_idx, h, f["sec_sub"])

    for pos in range(1, 11):
        r_idx = 20 + pos
        apoio_row = 439 + pos  # Linhas 440..449 em Apoio
        ws.write_formula(r_idx, 0, f"=Apoio!A{apoio_row}", f["tbl_int_c"])
        ws.write_formula(r_idx, 1, f"=Apoio!B{apoio_row}", f["tbl_int_c"])
        ws.write_formula(r_idx, 2, f"=Apoio!C{apoio_row}", f["tbl_text"])
        ws.write_formula(r_idx, 3, f"=Apoio!D{apoio_row}", f["tbl_text"])
        ws.write_formula(r_idx, 4, f"=Apoio!E{apoio_row}", f["tbl_num_dec"])
        ws.write_formula(r_idx, 5, f"=Apoio!F{apoio_row}", f["tbl_int"])
        ws.write_formula(r_idx, 6, f"=Apoio!G{apoio_row}", f["tbl_num_dec2"])
        ws.write_formula(r_idx, 7, f"=Apoio!H{apoio_row}", f["tbl_text_c"])

    # Top 10 Excessos (Colunas J..P)
    ws.set_column(8, 8, 3)  # Coluna I espaçador
    ws.merge_range("J20:P20", "Top 10 Classe C com Maior Cobertura — Excesso de Estoque (> pLimiteExcesso dias)", f["sec_header"])
    headers_top_e = ["Posição", "ID Produto", "Produto", "Categoria", "Cobertura (dias)", "Saldo", "Giro Anual"]
    for c_idx, h in enumerate(headers_top_e):
        ws.write(20, 9 + c_idx, h, f["sec_sub"])

    for pos in range(1, 11):
        r_idx = 20 + pos
        apoio_row = 454 + pos  # Linhas 455..464 em Apoio
        ws.write_formula(r_idx, 9, f"=Apoio!A{apoio_row}", f["tbl_int_c"])
        ws.write_formula(r_idx, 10, f"=Apoio!B{apoio_row}", f["tbl_int_c"])
        ws.write_formula(r_idx, 11, f"=Apoio!C{apoio_row}", f["tbl_text"])
        ws.write_formula(r_idx, 12, f"=Apoio!D{apoio_row}", f["tbl_text"])
        ws.write_formula(r_idx, 13, f"=Apoio!E{apoio_row}", f["tbl_num_dec"])
        ws.write_formula(r_idx, 14, f"=Apoio!F{apoio_row}", f["tbl_int"])
        ws.write_formula(r_idx, 15, f"=Apoio!G{apoio_row}", f["tbl_num_dec2"])

    larguras = {
        0: 9, 1: 11, 2: 30, 3: 18, 4: 16, 5: 12, 6: 12, 7: 15,
        8: 3,
        9: 9, 10: 11, 11: 30, 12: 18, 13: 16, 14: 12, 15: 14,
    }
    for col, w in larguras.items():
        ws.set_column(col, col, w)


# -----------------------------------------------------------------------------
# 12. ABA DASHBOARD (Painel Executivo Principal)
# -----------------------------------------------------------------------------
def construir_aba_dashboard(
    wb: xlsxwriter.Workbook,
    ws: xlsxwriter.worksheet.Worksheet,
    f: dict[str, xlsxwriter.format.Format],
) -> None:
    configurar_pagina(ws, 1)
    ws.hide_gridlines(2)
    ws.set_zoom(85)
    ws.freeze_panes(4, 0)
    ws.activate()

    # Preenche a tela com o canvas claro #F4F6FA (linhas 1..52, colunas A..Z)
    for r in range(54):
        ws.set_row(r, 20, f["dash_canvas"])
    ws.set_row(0, 8, f["dash_canvas"])    # Margem topo
    ws.set_row(1, 24, f["dash_canvas"])   # Header topo
    ws.set_row(2, 22, f["dash_canvas"])   # Header base
    ws.set_row(3, 8, f["dash_canvas"])    # Espaço pré-cards
    ws.set_row(4, 18, f["dash_canvas"])   # Topo card
    ws.set_row(5, 28, f["dash_canvas"])   # Valor grande card
    ws.set_row(6, 19, f["dash_canvas"])   # Variação chip
    ws.set_row(7, 19, f["dash_canvas"])   # Linha contexto card
    ws.set_row(8, 8, f["dash_canvas"])    # Espaço pós-cards
    ws.set_row(9, 20, f["dash_canvas"])   # Topo Linha 1
    ws.set_row(10, 16, f["dash_canvas"])  # Subtítulo Linha 1
    ws.set_row(22, 8, f["dash_canvas"])   # Espaço Linha 1 -> 2
    ws.set_row(23, 20, f["dash_canvas"])  # Topo Linha 2
    ws.set_row(24, 16, f["dash_canvas"])  # Subtítulo Linha 2
    ws.set_row(36, 8, f["dash_canvas"])   # Espaço Linha 2 -> 3
    ws.set_row(37, 20, f["dash_canvas"])  # Topo Linha 3
    ws.set_row(38, 16, f["dash_canvas"])  # Subtítulo Linha 3
    ws.set_row(51, 10, f["dash_canvas"])  # Margem base

    # Larguras das colunas (Colunas A..Z cabendo em ~1880 px)
    # A=2.0 (margem)
    # Card 1: B, C, D, E (4 cols)
    # F=1.5 (espaço)
    # Card 2: G, H, I, J (4 cols)
    # K=1.5 (espaço)
    # Card 3: L, M, N, O (4 cols)
    # P=1.5 (espaço)
    # Card 4: Q, R, S, T (4 cols)
    # U=1.5 (espaço)
    # Card 5: V, W, X, Y (4 cols)
    # Z=2.0 (margem dir)
    larguras = {
        0: 2.0,   # A: margem esq
        1: 9.0,   # B
        2: 9.0,   # C
        3: 9.0,   # D
        4: 9.0,   # E (Card 1: 36 unidades)
        5: 1.5,   # F: espaço
        6: 9.0,   # G
        7: 9.0,   # H
        8: 9.0,   # I
        9: 9.0,   # J (Card 2: 36 unidades)
        10: 1.5,  # K: espaço divisor
        11: 9.0,  # L
        12: 9.0,  # M
        13: 9.0,  # N
        14: 9.0,  # O (Card 3: 36 unidades)
        15: 1.5,  # P: espaço
        16: 9.0,  # Q
        17: 9.0,  # R
        18: 9.0,  # S
        19: 9.0,  # T (Card 4: 36 unidades)
        20: 1.5,  # U: espaço
        21: 9.0,  # V
        22: 9.0,  # W
        23: 9.0,  # X
        24: 9.0,  # Y (Card 5: 36 unidades)
        25: 2.0,  # Z: margem dir
    }
    for c_idx, w in larguras.items():
        ws.set_column(c_idx, c_idx, w, f["dash_canvas"])

    # -------------------------------------------------------------------------
    # CABEÇALHO E CONTROLES (Linhas 2 e 3 -> índices 1 e 2)
    # -------------------------------------------------------------------------
    ws.merge_range("B2:O2", "Vértice Distribuidora — Painel comercial", f["dash_title"])
    ws.merge_range(
        "B3:O3",
        "Empresa fictícia · dados sintéticos · Henry Santos | Power BI & Data Design",
        f["dash_subtitle"],
    )

    # Controle 1: Ano (pAno em Q3)
    ws.write("Q2", "ANO (pAno)", f["ctrl_label"])
    ws.write_number("Q3", 2025, f["ctrl_val_int"])
    wb.define_name("pAno", "=Dashboard!$Q$3")
    ws.data_validation("Q3", {
        "validate": "list",
        "source": ["2024", "2025"],
        "input_title": "Ano Comercial",
        "input_message": "Selecione o ano de referência (2024 ou 2025)",
    })

    # Espaçador Q2:R3 no cabeçalho
    for r in (1, 2):
        for c in (17,):
            ws.write_blank(r, c, None, f["dash_subtitle"])

    # Controle 2: Limite Ruptura (pLimiteRuptura em S3)
    ws.write("S2", "RUPTURA (dias)", f["ctrl_label"])
    ws.write_number("S3", 7, f["ctrl_val_int"])
    wb.define_name("pLimiteRuptura", "=Dashboard!$S$3")
    ws.data_validation("S3", {
        "validate": "integer",
        "criteria": "between",
        "minimum": 1,
        "maximum": 30,
        "input_title": "Limite de Ruptura",
        "input_message": "Informe o teto de cobertura em dias (padrão 7)",
    })

    # Espaçador T2:U3 no cabeçalho
    for r in (1, 2):
        for c in (19, 20):
            ws.write_blank(r, c, None, f["dash_subtitle"])

    # Controle 3: Limite Excesso (pLimiteExcesso em V3)
    ws.write("V2", "EXCESSO (dias)", f["ctrl_label"])
    ws.write_number("V3", 120, f["ctrl_val_int"])
    wb.define_name("pLimiteExcesso", "=Dashboard!$V$3")
    ws.data_validation("V3", {
        "validate": "integer",
        "criteria": "between",
        "minimum": 30,
        "maximum": 365,
        "input_title": "Limite de Excesso",
        "input_message": "Informe o piso de cobertura em dias para excesso (padrão 120)",
    })

    # Indicador de Escopo Ativo (Cols X..Y em linhas 2..3)
    ws.merge_range("X2:Y2", "ESCOPO ATIVO", f["ctrl_info_top"])
    ws.merge_range("X3:Y3", "", f["ctrl_info_bot"])
    ws.write_formula("X3", '="Ano "&pAno&" · Curva ABC e Estoque"', f["ctrl_info_bot"])

    # Espaçador W2:W3
    ws.write_blank(1, 22, None, f["dash_subtitle"])
    ws.write_blank(2, 22, None, f["dash_subtitle"])

    # -------------------------------------------------------------------------
    # 5 CARDS DE KPI (Linhas 5 a 8 -> índices 4 a 7)
    # -------------------------------------------------------------------------
    # Card 1 (B5:E8): Faturamento
    ws.merge_range("B5:C5", "1  FATURAMENTO", f["card_lbl_marca"])
    ws.write_blank("D5", None, f["card_top_mid_marca"])
    ws.write("E5", "Vendas · pAno", f["card_tag_marca"])
    ws.merge_range("B6:E6", "", f["card_val_curr_mi"])
    ws.write_formula("B6", "=Apoio!B5", f["card_val_curr_mi"])
    ws.merge_range("B7:C7", "", f["card_chip_pct"])
    ws.write_formula("B7", "=Apoio!D5", f["card_chip_pct"])
    ws.merge_range("D7:E7", "", f["card_vs"])
    ws.write_formula("D7", '="vs "&(pAno-1)', f["card_vs"])
    ws.merge_range("B8:C8", "Meta anual:", f["card_ctx_lbl"])
    ws.merge_range("D8:E8", "", f["card_ctx_curr"])
    ws.write_formula("D8", "=Apoio!B10", f["card_ctx_curr"])

    # Card 2 (G5:J8): Margem Bruta %
    ws.merge_range("G5:H5", "2  MARGEM BRUTA %", f["card_lbl_sec"])
    ws.write_blank("I5", None, f["card_top_mid_sec"])
    ws.write("J5", "Rentabilidade", f["card_tag_sec"])
    ws.merge_range("G6:J6", "", f["card_val_pct"])
    ws.write_formula("G6", "=Apoio!B7", f["card_val_pct"])
    ws.merge_range("G7:H7", "", f["card_chip_pp"])
    ws.write_formula("G7", "=Apoio!D7", f["card_chip_pp"])
    ws.merge_range("I7:J7", "", f["card_vs"])
    ws.write_formula("I7", '="vs "&(pAno-1)', f["card_vs"])
    ws.merge_range("G8:H8", "Custo total:", f["card_ctx_lbl"])
    ws.merge_range("I8:J8", "", f["card_ctx_curr"])
    ws.write_formula("I8", "=Apoio!B6", f["card_ctx_curr"])

    # Card 3 (L5:O8): Ticket Médio
    ws.merge_range("L5:M5", "3  TICKET MÉDIO", f["card_lbl_marca"])
    ws.write_blank("N5", None, f["card_top_mid_marca"])
    ws.write("O5", "Por Pedido", f["card_tag_marca"])
    ws.merge_range("L6:O6", "", f["card_val_curr"])
    ws.write_formula("L6", "=Apoio!B9", f["card_val_curr"])
    ws.merge_range("L7:M7", "", f["card_chip_pct"])
    ws.write_formula("L7", "=Apoio!D9", f["card_chip_pct"])
    ws.merge_range("N7:O7", "", f["card_vs"])
    ws.write_formula("N7", '="vs "&(pAno-1)', f["card_vs"])
    ws.merge_range("L8:M8", "Pedidos distintos:", f["card_ctx_lbl"])
    ws.merge_range("N8:O8", "", f["card_ctx_val"])
    ws.write_formula("N8", "=Apoio!B8", f["card_ctx_val"])

    # Card 4 (Q5:T8): Atingimento da Meta %
    ws.merge_range("Q5:R5", "4  ATINGIMENTO", f["card_lbl_bom"])
    ws.write_blank("S5", None, f["card_top_mid_bom"])
    ws.write("T5", "Orçado x Realizado", f["card_tag_bom"])
    ws.merge_range("Q6:T6", "", f["card_val_pct"])
    ws.write_formula("Q6", "=Apoio!B11", f["card_val_pct"])
    ws.merge_range("Q7:R7", "", f["card_chip_pp"])
    ws.write_formula("Q7", "=Apoio!D11", f["card_chip_pp"])
    ws.merge_range("S7:T7", "", f["card_vs"])
    ws.write_formula("S7", '="vs "&(pAno-1)', f["card_vs"])
    ws.merge_range("Q8:R8", "Meta orçada:", f["card_ctx_lbl"])
    ws.merge_range("S8:T8", "", f["card_ctx_curr"])
    ws.write_formula("S8", "=Apoio!B10", f["card_ctx_curr"])

    # Card 5 (V5:Y8): Conversão do Funil %
    ws.merge_range("V5:W5", "5  CONVERSÃO FUNIL", f["card_lbl_alerta"])
    ws.write_blank("X5", None, f["card_top_mid_alerta"])
    ws.write("Y5", "CRM · Ganhas/Total", f["card_tag_alerta"])
    ws.merge_range("V6:Y6", "", f["card_val_pct"])
    ws.write_formula("V6", "=Apoio!B14", f["card_val_pct"])
    ws.merge_range("V7:W7", "", f["card_chip_pp"])
    ws.write_formula("V7", "=Apoio!D14", f["card_chip_pp"])
    ws.merge_range("X7:Y7", "", f["card_vs"])
    ws.write_formula("X7", '="vs "&(pAno-1)', f["card_vs"])
    ws.merge_range("V8:W8", "Ganhas / Total:", f["card_ctx_lbl"])
    ws.merge_range("X8:Y8", "", f["card_ctx_val"])
    ws.write_formula("X8", "=Apoio!F14", f["card_ctx_val"])

    # Formatação condicional nos chips dos cards (positivo = verde, negativo = vermelho)
    for chip_cel in ("B7", "G7", "L7", "Q7", "V7"):
        ws.conditional_format(chip_cel, {
            "type": "cell", "criteria": "between", "minimum": 0.00001, "maximum": 1e15, "format": f["cf_good"],
        })
        ws.conditional_format(chip_cel, {
            "type": "cell", "criteria": "<", "value": -0.00001, "format": f["cf_bad"],
        })

    # -------------------------------------------------------------------------
    # LINHA VISUAL 1 (Linhas 10..22 -> índices 9..21): Gráficos 1, 5 e 4
    # -------------------------------------------------------------------------
    # Painel 1 (B..J): Faturamento x Meta por mês (Gráfico 1)
    pintar_fundo_painel(
        ws, 9, 1, 21, 9, f,
        "Faturamento mensal × meta orçada (R$ mi)",
        '="Evolução de 12 meses em "&pAno&" · colunas = faturamento realizado · linha = meta orçada"',
    )
    # Painel 2 (L..R): Funil de Vendas CRM (Gráfico 5)
    pintar_fundo_painel(
        ws, 9, 11, 21, 17, f,
        "Funil comercial CRM por etapa (oportunidades)",
        '="Taxa de passagem entre etapas em "&pAno&" · gargalo: "&Funil_CRM!H9',
    )
    # Painel 3 (T..Y): Faturamento por Regional (Gráfico 4)
    pintar_fundo_painel(
        ws, 9, 19, 21, 24, f,
        "Faturamento por regional (R$ mi)",
        '="Concentração geográfica de vendas em "&pAno&" · Sudeste lidera o volume"',
    )

    # Gráfico 1: Faturamento x Meta Mensal (Colunas + Linha com marcadores)
    ch_mensal = wb.add_chart({"type": "column"})
    ch_mensal.add_series({
        "name": "Faturamento Realizado",
        "categories": "=Apoio!$B$18:$B$29",
        "values": "=Apoio!$E$18:$E$29",
        "fill": {"color": COR_MARCA},
        "border": {"none": True},
        "gap": 55,
        "data_labels": {
            "value": True,
            "num_format": "0.0;;;",
            "font": {"name": "Segoe UI", "size": 8.5, "bold": True, "color": COR_TEXTO},
        },
    })
    ch_meta_line = wb.add_chart({"type": "line"})
    ch_meta_line.add_series({
        "name": "Meta Orçada",
        "categories": "=Apoio!$B$18:$B$29",
        "values": "=Apoio!$F$18:$F$29",
        "line": {"color": COR_CAB_DARK, "width": 2.25},
        "marker": {"type": "circle", "size": 5, "fill": {"color": COR_CAB_DARK}},
        "data_labels": {
            "value": True,
            "position": "above",
            "num_format": "0.0;;;",
            "font": {"name": "Segoe UI", "size": 8.5, "color": COR_TEXTO_SEC},
        },
    })
    ch_mensal.combine(ch_meta_line)
    ch_mensal.set_title({"none": True})
    ch_mensal.set_legend({
        "position": "top",
        "font": {"name": "Segoe UI", "size": 8.5, "color": COR_TEXTO_SEC},
    })
    ch_mensal.set_x_axis({
        "num_font": {"name": "Segoe UI", "size": 8.5, "color": COR_TEXTO_SEC},
        "line": {"color": COR_BORDA},
        "major_gridlines": {"visible": False},
    })
    ch_mensal.set_y_axis({
        "num_font": {"name": "Segoe UI", "size": 8.5, "color": COR_TEXTO_SEC},
        "num_format": "0.0;;;",
        "line": {"none": True},
        "major_gridlines": {"visible": True, "line": {"color": COR_BORDA, "dash_type": "dash"}},
    })
    ch_mensal.set_chartarea({"fill": {"color": COR_PAINEL}, "border": {"none": True}})
    ch_mensal.set_plotarea({"fill": {"color": COR_PAINEL}, "border": {"none": True}})
    inserir_no_painel(ws, ch_mensal, 9, 1, 21, 9, larguras)

    # Gráfico 5: Funil de Vendas CRM (Barras horizontais decrescentes)
    ch_funil = wb.add_chart({"type": "bar"})
    ch_funil.add_series({
        "name": "Oportunidades",
        "categories": "=Apoio!$B$34:$B$38",
        "values": "=Apoio!$C$34:$C$38",
        "fill": {"color": COR_MARCA},
        "border": {"none": True},
        "gap": 50,
        "data_labels": {
            "value": True,
            "num_format": "#,##0",
            "font": {"name": "Segoe UI", "size": 9, "bold": True, "color": COR_TEXTO},
        },
    })
    ch_funil.set_title({"none": True})
    ch_funil.set_legend({"none": True})
    ch_funil.set_x_axis({"visible": False})
    ch_funil.set_y_axis({
        "reverse": True,
        "num_font": {"name": "Segoe UI", "size": 9, "color": COR_TEXTO},
        "line": {"none": True},
        "major_gridlines": {"visible": False},
    })
    ch_funil.set_chartarea({"fill": {"color": COR_PAINEL}, "border": {"none": True}})
    ch_funil.set_plotarea({"fill": {"color": COR_PAINEL}, "border": {"none": True}})
    inserir_no_painel(ws, ch_funil, 9, 11, 21, 17, larguras)

    # Gráfico 4: Faturamento por Regional (Colunas)
    ch_reg = wb.add_chart({"type": "column"})
    ch_reg.add_series({
        "name": "Faturamento",
        "categories": "=Apoio!$A$43:$A$46",
        "values": "=Apoio!$C$43:$C$46",
        "fill": {"color": COR_MARCA},
        "border": {"none": True},
        "gap": 60,
        "data_labels": {
            "value": True,
            "num_format": '0.0" mi"',
            "font": {"name": "Segoe UI", "size": 9, "bold": True, "color": COR_TEXTO},
        },
    })
    ch_reg.set_title({"none": True})
    ch_reg.set_legend({"none": True})
    ch_reg.set_x_axis({
        "num_font": {"name": "Segoe UI", "size": 8.5, "color": COR_TEXTO},
        "line": {"color": COR_BORDA},
        "major_gridlines": {"visible": False},
    })
    ch_reg.set_y_axis({
        "num_font": {"name": "Segoe UI", "size": 8.5, "color": COR_TEXTO_SEC},
        "num_format": "0.0;;;",
        "line": {"none": True},
        "major_gridlines": {"visible": True, "line": {"color": COR_BORDA, "dash_type": "dash"}},
    })
    ch_reg.set_chartarea({"fill": {"color": COR_PAINEL}, "border": {"none": True}})
    ch_reg.set_plotarea({"fill": {"color": COR_PAINEL}, "border": {"none": True}})
    inserir_no_painel(ws, ch_reg, 9, 19, 21, 24, larguras)

    # -------------------------------------------------------------------------
    # LINHA VISUAL 2 (Linhas 24..36 -> índices 23..35): Gráfico 2, Painel ABC e Gráfico 3
    # -------------------------------------------------------------------------
    # Painel 4 (B..J): Pareto de Produtos (Gráfico 2)
    pintar_fundo_painel(
        ws, 23, 1, 35, 9, f,
        "Curva ABC — Pareto dos 45 maiores produtos faturados",
        '="Barras = faturamento no ano pAno (R$ mi) · linha verde = % acumulado · linha tracejada = corte 80%"',
    )
    # Painel 5 (L..R): Resumo da Curva ABC (Painel de Tabelas)
    pintar_fundo_painel(
        ws, 23, 11, 35, 17, f,
        "Resumo executivo da Curva ABC (Produtos & Clientes)",
        '="Classificação dinâmica no ano pAno pela regra Pareto 80/15/5 · Top 5 clientes concentram "&ROUND(IF(Curva_ABC!$N$9=0,0,100*SUM(Curva_ABC!$O$11:$O$15)/Curva_ABC!$N$9),0)&"%"',
    )
    # Painel 6 (T..Y): Ranking de Vendedores (Gráfico 3)
    pintar_fundo_painel(
        ws, 23, 19, 35, 24, f,
        "Ranking de vendedores (% de atingimento da meta)",
        '="Performance individual em "&pAno&" · ordenado por fórmula do maior para o menor"',
    )

    # Gráfico 2: Pareto de Produtos (45 Maiores em Colunas + Linha Acumulada no 2º Eixo + Linha 80%)
    ch_pareto = wb.add_chart({"type": "column"})
    ch_pareto.add_series({
        "name": "Faturamento (R$ mi)",
        "categories": "=Apoio!$C$87:$C$131",
        "values": "=Apoio!$E$87:$E$131",
        "fill": {"color": COR_MARCA},
        "border": {"none": True},
        "gap": 35,
    })
    ch_pareto_ln = wb.add_chart({"type": "line"})
    ch_pareto_ln.add_series({
        "name": "% Acumulado",
        "categories": "=Apoio!$C$87:$C$131",
        "values": "=Apoio!$G$87:$G$131",
        "line": {"color": COR_BOM, "width": 2.0},
        "y2_axis": True,
    })
    ch_pareto_ln.add_series({
        "name": "Corte 80%",
        "categories": "=Apoio!$C$87:$C$131",
        "values": "=Apoio!$H$87:$H$131",
        "line": {"color": COR_RUIM, "width": 1.75, "dash_type": "dash"},
        "y2_axis": True,
    })
    ch_pareto.combine(ch_pareto_ln)
    ch_pareto.set_title({"none": True})
    ch_pareto.set_legend({
        "position": "top",
        "font": {"name": "Segoe UI", "size": 8.5, "color": COR_TEXTO_SEC},
    })
    ch_pareto.set_x_axis({
        "num_font": {"name": "Segoe UI", "size": 7.5, "color": COR_TEXTO_SEC},
        "line": {"color": COR_BORDA},
        "major_gridlines": {"visible": False},
        "visible": False,  # 45 barras: oculta rótulos densos do eixo x mantendo a visualização nítida
    })
    ch_pareto.set_y_axis({
        "name": "Faturamento (R$ mi)",
        "name_font": {"name": "Segoe UI", "size": 8, "color": COR_TEXTO_SEC},
        "num_font": {"name": "Segoe UI", "size": 8, "color": COR_TEXTO_SEC},
        "num_format": "0.0;;;",
        "line": {"none": True},
        "major_gridlines": {"visible": True, "line": {"color": COR_BORDA, "dash_type": "dash"}},
    })
    ch_pareto.set_y2_axis({
        "name": "% Acumulado",
        "name_font": {"name": "Segoe UI", "size": 8, "color": COR_TEXTO_SEC},
        "num_font": {"name": "Segoe UI", "size": 8, "color": COR_TEXTO_SEC},
        "num_format": "0%",
        "min": 0,
        "max": 1.0,
        "line": {"none": True},
        "major_gridlines": {"visible": False},
    })
    ch_pareto.set_chartarea({"fill": {"color": COR_PAINEL}, "border": {"none": True}})
    ch_pareto.set_plotarea({"fill": {"color": COR_PAINEL}, "border": {"none": True}})
    inserir_no_painel(ws, ch_pareto, 23, 1, 35, 9, larguras)

    # Tabela Resumo da Curva ABC no Painel 5 (Cols L..R, Rows 26..35)
    headers_p5 = ["Classe", "Prod (Qtd)", "% Fat Prod", "Cli (Qtd)", "% Fat Cli", "Regra Pareto"]
    ws.write(25, 11, "Classe", f["sec_sub"])
    ws.write(25, 12, "Prod (Itens)", f["sec_sub"])
    ws.write(25, 13, "% Fat Prod", f["sec_sub"])
    ws.write(25, 14, "Cli (Qtd)", f["sec_sub"])
    ws.write_blank(25, 15, None, f["sec_sub"])
    ws.write(25, 16, "% Fat Cli", f["sec_sub"])
    ws.write_blank(25, 17, None, f["sec_sub"])

    ws.write(26, 11, "A", f["tag_classe_A"])
    ws.write_formula(26, 12, "=Apoio!B79", f["tbl_int_c"])
    ws.write_formula(26, 13, "=Apoio!E79", f["tbl_pct"])
    ws.write_formula(26, 14, "=Apoio!F79", f["tbl_int_c"])
    ws.write_blank(26, 15, None, f["tbl_text_c"])
    ws.write_formula(26, 16, "=Apoio!I79", f["tbl_pct"])
    ws.write_blank(26, 17, None, f["tbl_text_c"])

    ws.write(27, 11, "B", f["tag_classe_B"])
    ws.write_formula(27, 12, "=Apoio!B80", f["tbl_int_c"])
    ws.write_formula(27, 13, "=Apoio!E80", f["tbl_pct"])
    ws.write_formula(27, 14, "=Apoio!F80", f["tbl_int_c"])
    ws.write_blank(27, 15, None, f["tbl_text_c"])
    ws.write_formula(27, 16, "=Apoio!I80", f["tbl_pct"])
    ws.write_blank(27, 17, None, f["tbl_text_c"])

    ws.write(28, 11, "C", f["tag_classe_C"])
    ws.write_formula(28, 12, "=Apoio!B81", f["tbl_int_c"])
    ws.write_formula(28, 13, "=Apoio!E81", f["tbl_pct"])
    ws.write_formula(28, 14, "=Apoio!F81", f["tbl_int_c"])
    ws.write_blank(28, 15, None, f["tbl_text_c"])
    ws.write_formula(28, 16, "=Apoio!I81", f["tbl_pct"])
    ws.write_blank(28, 17, None, f["tbl_text_c"])

    ws.write(29, 11, "Total", f["tbl_tot_lbl"])
    ws.write_formula(29, 12, "=Apoio!B82", f["tbl_tot_int"])
    ws.write_formula(29, 13, "=Apoio!E82", f["tbl_tot_pct"])
    ws.write_formula(29, 14, "=Apoio!F82", f["tbl_tot_int"])
    ws.write_blank(29, 15, None, f["tbl_tot_lbl"])
    ws.write_formula(29, 16, "=Apoio!I82", f["tbl_tot_pct"])
    ws.write_blank(29, 17, None, f["tbl_tot_lbl"])

    # Destaque de Concentração de Clientes (Rows 32..34)
    ws.merge_range("L32:O32", "Concentração Top 5 Clientes B2B:", f["tbl_text"])
    ws.merge_range("P32:R32", "", f["card_chip_pct"])
    ws.write_formula("P32", "=Apoio!I83", f["card_chip_pct"])
    ws.merge_range("L33:R33", "", f["sheet_sub"])
    ws.write_formula("L33", '="Os cinco maiores clientes somam "&ROUND(IF(Curva_ABC!$N$9=0,0,100*SUM(Curva_ABC!$O$11:$O$15)/Curva_ABC!$N$9),1)&"% de todo o faturamento da distribuidora."', f["sheet_sub"])

    # Gráfico 3: Ranking de Vendedores (Barras Horizontais ordenadas)
    ch_vend = wb.add_chart({"type": "bar"})
    ch_vend.add_series({
        "name": "Atingimento %",
        "categories": "=Apoio!$B$63:$B$74",
        "values": "=Apoio!$D$63:$D$74",
        "fill": {"color": COR_MARCA},
        "border": {"none": True},
        "gap": 40,
        "data_labels": {
            "value": True,
            "num_format": "0.0%",
            "font": {"name": "Segoe UI", "size": 8.5, "bold": True, "color": COR_TEXTO},
        },
    })
    ch_vend.set_title({"none": True})
    ch_vend.set_legend({"none": True})
    ch_vend.set_x_axis({
        "num_font": {"name": "Segoe UI", "size": 8, "color": COR_TEXTO_SEC},
        "num_format": "0%",
        "major_gridlines": {"visible": True, "line": {"color": COR_BORDA, "dash_type": "dash"}},
    })
    ch_vend.set_y_axis({
        "reverse": True,
        "interval_unit": 1,
        "num_font": {"name": "Segoe UI", "size": 8.5, "color": COR_TEXTO},
        "line": {"color": COR_BORDA},
        "major_gridlines": {"visible": False},
    })
    ch_vend.set_chartarea({"fill": {"color": COR_PAINEL}, "border": {"none": True}})
    ch_vend.set_plotarea({"fill": {"color": COR_PAINEL}, "border": {"none": True}})
    inserir_no_painel(ws, ch_vend, 23, 19, 35, 24, larguras)

    # -------------------------------------------------------------------------
    # LINHA VISUAL 3 (Linhas 38..50 -> índices 37..49): Gráfico 6 e Alertas de Estoque
    # -------------------------------------------------------------------------
    # Painel 7 (B..J): Cobertura por Categoria (Gráfico 6)
    pintar_fundo_painel(
        ws, 37, 1, 49, 9, f,
        "Cobertura de estoque por categoria (dias de venda)",
        '="Barras coloridas por status: vermelho < "&pLimiteRuptura&" dias · âmbar > "&pLimiteExcesso&" dias · índigo = adequado"',
    )
    # Painel 8 (L..Y): Alertas de Estoque (Painel de Tabelas)
    pintar_fundo_painel(
        ws, 37, 11, 49, 24, f,
        "Painel de alertas críticos de estoque (31/12/2025)",
        '="Top rupturas críticas (classe A com cobertura < "&pLimiteRuptura&" dias) e top excessos (> "&pLimiteExcesso&" dias)"',
    )

    # Gráfico 6: Cobertura de Estoque por Categoria (3 séries sobrepostas a 100% para coloração condicional)
    ch_cob = wb.add_chart({"type": "column"})
    ch_cob.add_series({
        "name": "Adequado",
        "categories": "=Apoio!$A$51:$A$58",
        "values": "=Apoio!$C$51:$C$58",
        "fill": {"color": COR_MARCA},
        "border": {"none": True},
        "overlap": 100,
        "gap": 50,
        "data_labels": {
            "value": True,
            "num_format": "0.0;;;",
            "font": {"name": "Segoe UI", "size": 8.5, "bold": True, "color": COR_TEXTO},
        },
    })
    ch_cob.add_series({
        "name": "Ruptura (< 7d)",
        "categories": "=Apoio!$A$51:$A$58",
        "values": "=Apoio!$D$51:$D$58",
        "fill": {"color": COR_RUIM},
        "border": {"none": True},
        "overlap": 100,
        "data_labels": {
            "value": True,
            "num_format": "0.0;;;",
            "font": {"name": "Segoe UI", "size": 8.5, "bold": True, "color": COR_RUIM},
        },
    })
    ch_cob.add_series({
        "name": "Excesso (> 120d)",
        "categories": "=Apoio!$A$51:$A$58",
        "values": "=Apoio!$E$51:$E$58",
        "fill": {"color": COR_ATENCAO},
        "border": {"none": True},
        "overlap": 100,
        "data_labels": {
            "value": True,
            "num_format": "0.0;;;",
            "font": {"name": "Segoe UI", "size": 8.5, "bold": True, "color": COR_ATENCAO},
        },
    })
    ch_cob.set_title({"none": True})
    ch_cob.set_legend({
        "position": "top",
        "font": {"name": "Segoe UI", "size": 8.5, "color": COR_TEXTO_SEC},
    })
    ch_cob.set_x_axis({
        "num_font": {"name": "Segoe UI", "size": 8, "color": COR_TEXTO},
        "line": {"color": COR_BORDA},
        "major_gridlines": {"visible": False},
    })
    ch_cob.set_y_axis({
        "num_font": {"name": "Segoe UI", "size": 8, "color": COR_TEXTO_SEC},
        "num_format": "0",
        "line": {"none": True},
        "major_gridlines": {"visible": True, "line": {"color": COR_BORDA, "dash_type": "dash"}},
    })
    ch_cob.set_chartarea({"fill": {"color": COR_PAINEL}, "border": {"none": True}})
    ch_cob.set_plotarea({"fill": {"color": COR_PAINEL}, "border": {"none": True}})
    inserir_no_painel(ws, ch_cob, 37, 1, 49, 9, larguras)

    # Tabelas de Alertas de Estoque no Painel 8 (Cols L..Y, Rows 40..49)
    # Bloco Esquerdo de Alertas: Rupturas Críticas (Cols L..Q)
    ws.merge_range("L40:Q40", "Ruptura: Classe A com Menor Cobertura", f["sec_sub"])
    ws.merge_range("L41:M41", "Produto", f["tbl_hdr"])
    ws.write(40, 13, "Cobertura", f["tbl_hdr"])
    ws.write(40, 14, "Saldo", f["tbl_hdr"])
    ws.write_blank(40, 15, None, f["tbl_hdr"])
    ws.write(40, 16, "Pedido Aberto", f["tbl_hdr"])

    for idx in range(4):
        r_idx = 41 + idx
        apoio_row = 440 + idx  # Linhas 440..443 em Apoio
        ws.merge_range(r_idx, 11, r_idx, 12, "", f["tbl_text"])
        ws.write_formula(r_idx, 11, f"=Apoio!C{apoio_row}", f["tbl_text"])
        ws.write_formula(r_idx, 13, f"=Apoio!E{apoio_row}", f["tag_ruptura"])
        ws.write_formula(r_idx, 14, f"=Apoio!F{apoio_row}", f["tbl_int"])
        ws.write_blank(r_idx, 15, None, f["tbl_text"])
        ws.write_formula(r_idx, 16, f"=Apoio!H{apoio_row}", f["tbl_text_c"])

    # Espaçador R
    ws.set_column(17, 17, 1.5)

    # Bloco Direito de Alertas: Excessos de Estoque (Cols S..Y)
    ws.merge_range("S40:Y40", "Excesso: Classe C com Maior Cobertura", f["sec_sub"])
    ws.merge_range("S41:U41", "Produto", f["tbl_hdr"])
    ws.write(40, 21, "Categoria", f["tbl_hdr"])
    ws.write(40, 22, "Cobertura", f["tbl_hdr"])
    ws.write(40, 23, "Saldo", f["tbl_hdr"])
    ws.write(40, 24, "Giro Anual", f["tbl_hdr"])

    for idx in range(4):
        r_idx = 41 + idx
        apoio_row = 455 + idx  # Linhas 455..458 em Apoio
        ws.merge_range(r_idx, 18, r_idx, 20, "", f["tbl_text"])
        ws.write_formula(r_idx, 18, f"=Apoio!C{apoio_row}", f["tbl_text"])
        ws.write_formula(r_idx, 21, f"=Apoio!D{apoio_row}", f["tbl_text"])
        ws.write_formula(r_idx, 22, f"=Apoio!E{apoio_row}", f["tag_excesso"])
        ws.write_formula(r_idx, 23, f"=Apoio!F{apoio_row}", f["tbl_int"])
        ws.write_formula(r_idx, 24, f"=Apoio!G{apoio_row}", f["tbl_num_dec2"])

    # Linha de Resumo Operacional de Estoque (Row 47)
    ws.merge_range("L47:Q47", "", f["tag_ruptura"])
    ws.write_formula("L47", '="Venda 30d em Risco: R$ "&ROUND(SUM(tEstoque[Valor em Risco 30d])/1000000,2)&" mi"', f["tag_ruptura"])
    ws.merge_range("S47:Y47", "", f["tag_excesso"])
    ws.write_formula("S47", '="Itens Classe C em Excesso (> "&pLimiteExcesso&"d): "&COUNTIFS(tEstoque[Classe ABC],"C",tEstoque[Cobertura (dias)],">"&pLimiteExcesso)&" itens"', f["tag_excesso"])


# -----------------------------------------------------------------------------
# MAIN
# -----------------------------------------------------------------------------
def main() -> None:
    pasta_script = os.path.dirname(os.path.abspath(__file__))
    pasta_csv = os.path.normpath(os.path.join(pasta_script, "..", "dados", "csv"))
    caminho_saida = os.path.join(pasta_script, "Dashboard_Comercial_Curva_ABC.xlsx")

    print(f"Lendo bases de dados CSV a partir de: {pasta_csv}")
    bases = carregar_bases(pasta_csv)

    print("Inicializando pasta de trabalho xlsxwriter...")
    buf = io.BytesIO()
    wb = xlsxwriter.Workbook(buf, {"in_memory": True})
    wb.set_properties({
        "title": "Vértice Distribuidora — Painel Comercial e Curva ABC",
        "subject": "Inteligência Comercial, Curva ABC, Ranking de Vendedores, Funil CRM e Gestão de Estoque",
        "author": "Henry Santos",
        "company": "",
        "created": DATA_CRIACAO,
    })

    f = criar_formatos(wb)

    # Criação das 12 abas na ordem estrita especificada
    print("Construindo abas do arquivo...")
    ws_dash = wb.add_worksheet("Dashboard")
    ws_abc = wb.add_worksheet("Curva_ABC")
    ws_vend = wb.add_worksheet("Vendedores")
    ws_funil = wb.add_worksheet("Funil_CRM")
    ws_est = wb.add_worksheet("Estoque")
    ws_vendas = wb.add_worksheet("Base_Vendas")
    ws_metas = wb.add_worksheet("Base_Metas")
    ws_pipe = wb.add_worksheet("Base_Pipeline")
    ws_mkt = wb.add_worksheet("Base_Marketing")
    ws_estoque = wb.add_worksheet("Base_Estoque")
    ws_cad = wb.add_worksheet("Cadastros")
    ws_apoio = wb.add_worksheet("Apoio")

    print("  1/12 Cadastros...")
    construir_aba_cadastros(wb, ws_cad, f, bases["clientes"], bases["produtos"], bases["vendedores"])

    print("  2/12 Base_Vendas...")
    construir_aba_base_vendas(wb, ws_vendas, f, bases["vendas"])

    print("  3/12 Base_Metas...")
    construir_aba_base_metas(wb, ws_metas, f, bases["metas"])

    print("  4/12 Base_Pipeline...")
    construir_aba_base_pipeline(wb, ws_pipe, f, bases["pipeline"])

    print("  5/12 Base_Marketing...")
    construir_aba_base_marketing(wb, ws_mkt, f, bases["marketing"])

    print("  6/12 Base_Estoque...")
    construir_aba_base_estoque(wb, ws_estoque, f, bases["estoque"])

    print("  7/12 Apoio...")
    construir_aba_apoio(wb, ws_apoio, f, bases["produtos"], bases["clientes"], bases["vendedores"])

    print("  8/12 Curva_ABC...")
    construir_aba_curva_abc(wb, ws_abc, f, bases["produtos"], bases["clientes"])

    print("  9/12 Vendedores...")
    construir_aba_vendedores(wb, ws_vend, f, bases["vendedores"])

    print(" 10/12 Funil_CRM...")
    construir_aba_funil_crm(wb, ws_funil, f)

    print(" 11/12 Estoque...")
    construir_aba_estoque(wb, ws_est, f)

    print(" 12/12 Dashboard...")
    construir_aba_dashboard(wb, ws_dash, f)

    print("Fechando workbook e normalizando ZIP...")
    wb.close()
    normalizar_xlsx_deterministico(buf, caminho_saida)
    print(f"Arquivo gerado com sucesso: {caminho_saida}")


if __name__ == "__main__":
    main()
