"""Validador das saídas de dados sintéticos do Projeto 2 (Comercial, CRM e Estoque).

Lê `base_comercial_crm.xlsx`, `csv/*.csv` e `gabarito.json`,
executa todas as checagens de esquema, integridade referencial, paridade CSV/XLSX,
regras de negócio, metas numéricas, funil, estoques e histórias comerciais.
Imprime OK/FALHA por item e sai com código 1 se houver qualquer falha.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import os
import sys
from collections import defaultdict

import openpyxl

DATA_INICIO = dt.date(2024, 1, 1)
DATA_FIM = dt.date(2025, 12, 31)
DATA_REF = dt.date(2025, 12, 31)

METAS_FATURAMENTO_MI = {
    "2025": 32.4,
    "2024": 29.1,
}

METAS_FAT_MENSAL_2025_MI = {
    "2025-01": 2.2, "2025-02": 2.1, "2025-03": 2.4, "2025-04": 2.5,
    "2025-05": 2.6, "2025-06": 2.6, "2025-07": 2.7, "2025-08": 2.7,
    "2025-09": 2.8, "2025-10": 3.0, "2025-11": 3.2, "2025-12": 3.6,
}

METAS_REGIONAL_2025_MI = {
    "Sudeste": 12.9,
    "Sul": 8.1,
    "Nordeste": 6.7,
    "Norte": 4.7,
}

METAS_ATINGIMENTO_VENDEDOR_2025 = {
    "Rafael Torres": 129.0,
    "Camila Duarte": 108.0,
    "Lucas Ferraz": 103.0,
    "Mariana Souza": 99.0,
    "Thiago Pires": 96.0,
    "Gustavo Teixeira": 94.0,
    "Juliana Costa": 92.0,
    "André Barros": 91.0,
    "Diego Moura": 88.0,
    "Fernanda Rocha": 85.0,
    "Patrícia Lima": 81.0,
    "Larissa Nunes": 79.0,
}

METAS_FUNIL_ETAPAS = {
    "Prospecção": 1480,
    "Qualificação": 910,
    "Proposta": 520,
    "Negociação": 330,
    "Fechado ganho": 272,
}

METAS_CONVERSAO_CANAL = {
    "Indicação": 31.0,
    "Site": 19.5,
    "Feiras": 16.2,
    "Prospecção ativa": 11.8,
}

METAS_CAC_CANAL = {
    "Indicação": 900.0,
    "Site": 1600.0,
    "Feiras": 2400.0,
    "Prospecção ativa": 2900.0,
}

METAS_COBERTURA_CAT = {
    "Bebidas": 21.0,
    "Mercearia": 34.0,
    "Higiene e Limpeza": 52.0,
    "Laticínios": 6.0,
    "Congelados": 39.0,
    "Descartáveis": 128.0,
    "Papelaria": 142.0,
    "Utilidades": 60.0,
}


def ler_csv(caminho: str) -> list[dict[str, str]]:
    with open(caminho, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def ler_aba_xlsx(wb: openpyxl.Workbook, nome_aba: str) -> list[dict]:
    ws = wb[nome_aba]
    linhas = list(ws.iter_rows(values_only=True))
    cab = [str(c) for c in linhas[0]]
    saida = []
    for r in linhas[1:]:
        item = {}
        for k, v in zip(cab, r):
            if isinstance(v, dt.datetime):
                v = v.date()
            item[k] = v
        saida.append(item)
    return saida


def dentro_tol_rel(valor: float, meta: float, tol: float) -> bool:
    if meta == 0:
        return abs(valor) <= tol
    return abs(valor - meta) / abs(meta) <= tol


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    pasta = os.path.dirname(os.path.abspath(__file__))
    falhas = 0
    total_checagens = 0

    def registrar(ok: bool, descricao: str, detalhe: str = "") -> None:
        nonlocal falhas, total_checagens
        total_checagens += 1
        status = "OK" if ok else "FALHA"
        if not ok:
            falhas += 1
        sufixo = f" — {detalhe}" if detalhe else ""
        print(f"[{status}] {descricao}{sufixo}")

    # 1. Existência dos arquivos gerados
    arqs_esperados = [
        "base_comercial_crm.xlsx",
        "gabarito.json",
        os.path.join("csv", "dCalendario.csv"),
        os.path.join("csv", "dClientes.csv"),
        os.path.join("csv", "dProdutos.csv"),
        os.path.join("csv", "dVendedores.csv"),
        os.path.join("csv", "fVendas.csv"),
        os.path.join("csv", "fMetas.csv"),
        os.path.join("csv", "fPipeline.csv"),
        os.path.join("csv", "fMarketing.csv"),
        os.path.join("csv", "fEstoque.csv"),
    ]
    faltando = [a for a in arqs_esperados if not os.path.exists(os.path.join(pasta, a))]
    registrar(len(faltando) == 0, "Arquivos gerados presentes", f"faltando={faltando}" if faltando else "11 arquivos")
    if faltando:
        sys.exit(1)

    with open(os.path.join(pasta, "gabarito.json"), "r", encoding="utf-8") as f:
        gabarito = json.load(f)

    wb_crm = openpyxl.load_workbook(os.path.join(pasta, "base_comercial_crm.xlsx"), data_only=True)
    abas_esperadas = [
        "dCalendario", "dClientes", "dProdutos", "dVendedores",
        "fVendas", "fMetas", "fPipeline", "fMarketing", "fEstoque",
    ]
    registrar(wb_crm.sheetnames == abas_esperadas, "Abas de base_comercial_crm.xlsx", str(wb_crm.sheetnames))

    xlsx_tabelas = {nome: ler_aba_xlsx(wb_crm, nome) for nome in abas_esperadas}
    csv_tabelas = {
        nome: ler_csv(os.path.join(pasta, "csv", f"{nome}.csv"))
        for nome in abas_esperadas
    }

    # 2. Contagens de linhas e paridade XLSX vs CSV vs gabarito
    for nome in abas_esperadas:
        n_x = len(xlsx_tabelas[nome])
        n_c = len(csv_tabelas[nome])
        n_g = gabarito["contagem_linhas"].get(nome)
        registrar(
            n_x == n_c == n_g and n_x > 0,
            f"Contagem de linhas {nome}",
            f"xlsx={n_x}, csv={n_c}, gabarito={n_g}",
        )

    registrar(len(xlsx_tabelas["dCalendario"]) == 731, "dCalendario cobre 731 dias (2024 bissexto + 2025)")
    registrar(len(xlsx_tabelas["dVendedores"]) == 12, "dVendedores possui exatamente 12 vendedores")
    registrar(len(xlsx_tabelas["dClientes"]) == 300, "dClientes possui exatamente 300 clientes")
    registrar(len(xlsx_tabelas["dProdutos"]) == 200, "dProdutos possui exatamente 200 produtos")
    registrar(24000 <= len(xlsx_tabelas["fVendas"]) <= 32000, "fVendas possui ~28.000 linhas", f"n={len(xlsx_tabelas['fVendas'])}")
    registrar(len(xlsx_tabelas["fMetas"]) == 288, "fMetas possui 288 linhas (12 vendedores × 12 meses × 2 anos)")
    registrar(len(xlsx_tabelas["fPipeline"]) == 1480, "fPipeline possui exatamente 1.480 oportunidades de 2025")
    registrar(len(xlsx_tabelas["fMarketing"]) == 48, "fMarketing possui 48 linhas (4 canais × 12 meses)")
    registrar(len(xlsx_tabelas["fEstoque"]) == 200, "fEstoque possui 200 produtos na foto de 2025-12-31")

    # 3. Paridade de somas numéricas XLSX vs CSV
    cols_soma = [
        ("fVendas", "valor_liquido"),
        ("fVendas", "custo_total"),
        ("fMetas", "meta"),
        ("fPipeline", "valor"),
        ("fMarketing", "investimento"),
        ("fEstoque", "saldo"),
    ]
    for tabela, col in cols_soma:
        soma_x = round(sum(float(r[col]) for r in xlsx_tabelas[tabela]), 2)
        soma_c = round(sum(float(r[col]) for r in csv_tabelas[tabela]), 2)
        registrar(
            soma_x == soma_c,
            f"Soma CSV == XLSX para {tabela}.{col}",
            f"xlsx={soma_x:.2f}, csv={soma_c:.2f}",
        )

    # 4. Integridade referencial
    ids_cli = {r["id_cliente"] for r in xlsx_tabelas["dClientes"]}
    ids_prod = {r["id_produto"] for r in xlsx_tabelas["dProdutos"]}
    ids_vend = {r["id_vendedor"] for r in xlsx_tabelas["dVendedores"]}
    datas_cal = {r["data"] for r in xlsx_tabelas["dCalendario"]}

    orfaos_vendas_cli = [r for r in xlsx_tabelas["fVendas"] if r["id_cliente"] not in ids_cli]
    orfaos_vendas_prod = [r for r in xlsx_tabelas["fVendas"] if r["id_produto"] not in ids_prod]
    orfaos_vendas_vend = [r for r in xlsx_tabelas["fVendas"] if r["id_vendedor"] not in ids_vend]
    orfaos_vendas_data = [r for r in xlsx_tabelas["fVendas"] if r["data"] not in datas_cal]

    registrar(len(orfaos_vendas_cli) == 0, "fVendas: sem clientes órfãos")
    registrar(len(orfaos_vendas_prod) == 0, "fVendas: sem produtos órfãos")
    registrar(len(orfaos_vendas_vend) == 0, "fVendas: sem vendedores órfãos")
    registrar(len(orfaos_vendas_data) == 0, "fVendas: todas as datas estão em dCalendario")

    # Coerência regional entre cliente e vendedor no pedido
    mapa_reg_cli = {r["id_cliente"]: r["regional"] for r in xlsx_tabelas["dClientes"]}
    mapa_reg_vend = {r["id_vendedor"]: r["regional"] for r in xlsx_tabelas["dVendedores"]}
    erros_regional_pedido = [
        r for r in xlsx_tabelas["fVendas"]
        if mapa_reg_cli[r["id_cliente"]] != mapa_reg_vend[r["id_vendedor"]]
    ]
    registrar(len(erros_regional_pedido) == 0, "fVendas: regional do cliente coerente com a do vendedor no pedido")

    # Coerência de fórmulas em fVendas
    mapa_custo_prod = {r["id_produto"]: float(r["custo_unitario"]) for r in xlsx_tabelas["dProdutos"]}
    erros_formula_vendas = 0
    for r in xlsx_tabelas["fVendas"]:
        qtd = float(r["quantidade"])
        pu = float(r["preco_unitario"])
        desc = float(r["desconto_pct"])
        vl = float(r["valor_liquido"])
        ct = float(r["custo_total"])
        
        esp_vl = round(qtd * pu * (1.0 - desc), 2)
        esp_ct = round(qtd * mapa_custo_prod[r["id_produto"]], 2)
        
        if abs(vl - esp_vl) > 0.05 or abs(ct - esp_ct) > 0.05:
            erros_formula_vendas += 1
    registrar(erros_formula_vendas == 0, "fVendas: valor_liquido e custo_total matematicamente coerentes", f"erros={erros_formula_vendas}")

    # Data da primeira compra do cliente <= data de qualquer pedido
    mapa_prim_compra = {r["id_cliente"]: r["data_primeira_compra"] for r in xlsx_tabelas["dClientes"]}
    erros_prim_compra = [
        r for r in xlsx_tabelas["fVendas"]
        if r["data"] < mapa_prim_compra[r["id_cliente"]]
    ]
    registrar(len(erros_prim_compra) == 0, "dClientes: data_primeira_compra <= data de todos os pedidos do cliente")

    # 5. Faturamento e Metas Anuais / Mensais
    fat_2025 = sum(float(r["valor_liquido"]) for r in xlsx_tabelas["fVendas"] if r["data"].year == 2025)
    fat_2024 = sum(float(r["valor_liquido"]) for r in xlsx_tabelas["fVendas"] if r["data"].year == 2024)
    
    ok_fat_2025 = dentro_tol_rel(fat_2025, 32_400_000.0, 0.01)
    ok_fat_2024 = dentro_tol_rel(fat_2024, 29_100_000.0, 0.01)
    cresc_fat = (fat_2025 / fat_2024 - 1.0) * 100.0
    ok_cresc = abs(cresc_fat - 11.3) <= 0.5
    
    registrar(ok_fat_2025, "Faturamento 2025 = R$ 32,4 mi (±1%)", f"real={fat_2025/1e6:.3f} mi")
    registrar(ok_fat_2024, "Faturamento 2024 = R$ 29,1 mi (±1%)", f"real={fat_2024/1e6:.3f} mi")
    registrar(ok_cresc, "Crescimento de faturamento 2024 -> 2025 ~ 11,3%", f"+{cresc_fat:.2f}%")

    # Faturamento mensal 2025
    fat_mes_2025 = defaultdict(float)
    for r in xlsx_tabelas["fVendas"]:
        if r["data"].year == 2025:
            ano_mes = f"{r['data'].year}-{r['data'].month:02d}"
            fat_mes_2025[ano_mes] += float(r["valor_liquido"])
            
    ok_meses_2025 = all(
        dentro_tol_rel(fat_mes_2025[m], meta_mi * 1_000_000.0, 0.01)
        for m, meta_mi in METAS_FAT_MENSAL_2025_MI.items()
    )
    registrar(ok_meses_2025, "Faturamento mensal 2025 bate com as 12 metas individuais (±1%)")

    q4_2025 = fat_mes_2025["2025-10"] + fat_mes_2025["2025-11"] + fat_mes_2025["2025-12"]
    q1_2025 = fat_mes_2025["2025-01"] + fat_mes_2025["2025-02"] + fat_mes_2025["2025-03"]
    q2_2025 = fat_mes_2025["2025-04"] + fat_mes_2025["2025-05"] + fat_mes_2025["2025-06"]
    q3_2025 = fat_mes_2025["2025-07"] + fat_mes_2025["2025-08"] + fat_mes_2025["2025-09"]
    ok_q4 = dentro_tol_rel(q4_2025, 9_800_000.0, 0.01) and q4_2025 > max(q1_2025, q2_2025, q3_2025)
    registrar(ok_q4, "Q4/2025 = R$ 9,8 mi (±1%) e é o melhor trimestre da série", f"q4={q4_2025/1e6:.2f} mi")

    # 6. Faturamento por Regional 2025
    fat_reg_2025 = defaultdict(float)
    for r in xlsx_tabelas["fVendas"]:
        if r["data"].year == 2025:
            reg = mapa_reg_vend[r["id_vendedor"]]
            fat_reg_2025[reg] += float(r["valor_liquido"])
            
    for reg, meta_mi in METAS_REGIONAL_2025_MI.items():
        val = fat_reg_2025[reg]
        ok_reg = dentro_tol_rel(val, meta_mi * 1_000_000.0, 0.01)
        registrar(ok_reg, f"Regional 2025: {reg} = R$ {meta_mi:.1f} mi (±1%)", f"real={val/1e6:.3f} mi")

    # 7. Pedidos e Ticket Médio 2025
    peds_2025 = len({r["id_pedido"] for r in xlsx_tabelas["fVendas"] if r["data"].year == 2025})
    tkt_medio_2025 = fat_2025 / peds_2025
    registrar(peds_2025 == 7860, "Pedidos 2025 = exatamente 7.860", f"peds={peds_2025}")
    registrar(abs(tkt_medio_2025 - 4120.0) <= 20.0, "Ticket médio 2025 ≈ R$ 4.120", f"tkt=R$ {tkt_medio_2025:.2f}")

    # 8. Margem Bruta % e História de Higiene e Limpeza
    custo_2025 = sum(float(r["custo_total"]) for r in xlsx_tabelas["fVendas"] if r["data"].year == 2025)
    custo_2024 = sum(float(r["custo_total"]) for r in xlsx_tabelas["fVendas"] if r["data"].year == 2024)
    mb_pct_2025 = (fat_2025 - custo_2025) / fat_2025 * 100.0
    mb_pct_2024 = (fat_2024 - custo_2024) / fat_2024 * 100.0
    
    ok_mb_2025 = abs(mb_pct_2025 - 24.8) <= 0.25
    ok_mb_2024 = abs(mb_pct_2024 - 25.7) <= 0.25
    registrar(ok_mb_2025, "Margem bruta % 2025 = 24,8% (±0,25 p.p.)", f"real={mb_pct_2025:.2f}%")
    registrar(ok_mb_2024, "Margem bruta % 2024 = 25,7% (±0,25 p.p.)", f"real={mb_pct_2024:.2f}%")

    # Desconto crescente e queda de margem em Higiene e Limpeza
    mapa_cat_prod = {r["id_produto"]: r["categoria"] for r in xlsx_tabelas["dProdutos"]}
    desc_mes_higiene = defaultdict(list)
    fat_cat_2025 = defaultdict(float)
    custo_cat_2025 = defaultdict(float)
    
    for r in xlsx_tabelas["fVendas"]:
        if r["data"].year == 2025:
            cat = mapa_cat_prod[r["id_produto"]]
            fat_cat_2025[cat] += float(r["valor_liquido"])
            custo_cat_2025[cat] += float(r["custo_total"])
            if cat == "Higiene e Limpeza":
                desc_mes_higiene[r["data"].month].append(float(r["desconto_pct"]))
                
    media_desc_jan = sum(desc_mes_higiene[1]) / len(desc_mes_higiene[1])
    media_desc_dez = sum(desc_mes_higiene[12]) / len(desc_mes_higiene[12])
    historia_higiene = media_desc_dez > media_desc_jan + 0.08
    registrar(
        historia_higiene,
        "História 2: Desconto de Higiene e Limpeza crescente ao longo de 2025",
        f"jan={media_desc_jan*100:.1f}%, dez={media_desc_dez*100:.1f}%",
    )

    # Higiene e Limpeza: margem positiva e em queda; categorias com margens naturais distintas (sem margem única)
    fat_cat_2024 = defaultdict(float)
    custo_cat_2024 = defaultdict(float)
    for r in xlsx_tabelas["fVendas"]:
        if r["data"].year == 2024:
            cat = mapa_cat_prod[r["id_produto"]]
            fat_cat_2024[cat] += float(r["valor_liquido"])
            custo_cat_2024[cat] += float(r["custo_total"])
    marg = lambda f, c, k: 100.0 * (f[k] - c[k]) / f[k]
    mh24, mh25 = marg(fat_cat_2024, custo_cat_2024, "Higiene e Limpeza"), marg(fat_cat_2025, custo_cat_2025, "Higiene e Limpeza")
    registrar(mh24 - mh25 >= 3.0 and mh25 >= 15.0, "Higiene e Limpeza: margem cai ≥ 3 p.p. em 2025 e segue acima de 15%", f"2024={mh24:.1f}%, 2025={mh25:.1f}%")
    margens_cat = [marg(fat_cat_2025, custo_cat_2025, c) for c in fat_cat_2025]
    registrar(max(margens_cat) - min(margens_cat) >= 10.0, "Margens por categoria distintas (amplitude ≥ 10 p.p.)", f"min={min(margens_cat):.1f}%, max={max(margens_cat):.1f}%")
    fat_tot_2025 = sum(fat_cat_2025.values())
    registrar(all(v / fat_tot_2025 >= 0.02 for v in fat_cat_2025.values()) and fat_cat_2025["Higiene e Limpeza"] / fat_tot_2025 >= 0.07,
              "Mix de categorias realista (todas ≥ 2% do faturamento; Higiene ≥ 7%)", "")

    # 9. Metas de Venda e Atingimentos 2025
    soma_metas_2025 = sum(float(r["meta"]) for r in xlsx_tabelas["fMetas"] if r["ano_mes"].startswith("2025"))
    soma_metas_2024 = sum(float(r["meta"]) for r in xlsx_tabelas["fMetas"] if r["ano_mes"].startswith("2024"))
    
    ating_total_2025 = fat_2025 / soma_metas_2025 * 100.0
    ating_total_2024 = fat_2024 / soma_metas_2024 * 100.0
    
    registrar(dentro_tol_rel(soma_metas_2025, 33_700_000.0, 0.02), "Meta total 2025 ≈ R$ 33,7 mi", f"{soma_metas_2025/1e6:.2f} mi")
    registrar(abs(ating_total_2025 - 96.2) <= 0.5, "Atingimento total 2025 = 96,2% (±0,5 p.p.)", f"{ating_total_2025:.2f}%")
    registrar(abs(ating_total_2024 - 97.6) <= 0.5, "Atingimento total 2024 ≈ 97,6% (±0,5 p.p.)", f"{ating_total_2024:.2f}%")

    # Atingimento individual dos 12 vendedores e da regional Norte
    fat_vend_2025 = defaultdict(float)
    for r in xlsx_tabelas["fVendas"]:
        if r["data"].year == 2025:
            fat_vend_2025[r["id_vendedor"]] += float(r["valor_liquido"])
            
    meta_vend_2025 = defaultdict(float)
    for r in xlsx_tabelas["fMetas"]:
        if r["ano_mes"].startswith("2025"):
            meta_vend_2025[r["id_vendedor"]] += float(r["meta"])
            
    mapa_nome_vend = {r["id_vendedor"]: r["vendedor"] for r in xlsx_tabelas["dVendedores"]}
    ok_vendedores = True
    for vid, meta_ating in METAS_ATINGIMENTO_VENDEDOR_2025.items():
        v_id_real = next(k for k, v in mapa_nome_vend.items() if v == vid)
        ating_real = fat_vend_2025[v_id_real] / meta_vend_2025[v_id_real] * 100.0
        if abs(ating_real - meta_ating) > 1.0:
            ok_vendedores = False
            print(f"  FALHA vendedor {vid}: real {ating_real:.2f}% vs alvo {meta_ating:.1f}%")
    registrar(ok_vendedores, "Atingimento 2025 dos 12 vendedores confere com a meta individual (±1 p.p.)")

    # Regional Norte abaixo da meta (~82% ±2 p.p.)
    meta_norte_2025 = sum(meta_vend_2025[r["id_vendedor"]] for r in xlsx_tabelas["dVendedores"] if r["regional"] == "Norte")
    ating_norte = fat_reg_2025["Norte"] / meta_norte_2025 * 100.0
    registrar(abs(ating_norte - 82.0) <= 2.0, "Regional Norte fica em ≈ 82% de atingimento (±2 p.p.)", f"{ating_norte:.2f}%")

    # 10. Curva ABC 2025 (Produtos e Clientes)
    fat_prod_2025 = defaultdict(float)
    fat_cli_2025 = defaultdict(float)
    for r in xlsx_tabelas["fVendas"]:
        if r["data"].year == 2025:
            fat_prod_2025[r["id_produto"]] += float(r["valor_liquido"])
            fat_cli_2025[r["id_cliente"]] += float(r["valor_liquido"])
            
    def classificar(valores):
        ordenados = sorted(valores, reverse=True)
        total = sum(ordenados)
        cont = {"A": 0, "B": 0, "C": 0}
        fat = {"A": 0.0, "B": 0.0, "C": 0.0}
        acc = 0.0
        for v in ordenados:
            c = "A" if acc < 0.80 * total else ("B" if acc < 0.95 * total else "C")
            cont[c] += 1
            fat[c] += v
            acc += v
        return cont, {c: 100.0 * fat[c] / total for c in fat}, ordenados, total

    cont_p, pct_p, _, _ = classificar(fat_prod_2025.values())
    registrar(cont_p["A"] == 42 and abs(pct_p["A"] - 80.1) <= 0.5, "Curva ABC Produtos (regra Pareto): 42 na classe A (80,1% ±0,5 p.p.)", f"A={cont_p['A']} ({pct_p['A']:.2f}%)")
    registrar(abs(pct_p["B"] - 15.0) <= 0.5 and abs(pct_p["C"] - 4.9) <= 0.5, "Curva ABC Produtos: B ≈ 15% e C ≈ 4,9% do faturamento (±0,5 p.p.)", f"B={cont_p['B']} ({pct_p['B']:.2f}%), C={cont_p['C']} ({pct_p['C']:.2f}%)")

    cont_c, pct_c, ord_cli, tot_c = classificar(fat_cli_2025.values())
    top5_cli = sum(ord_cli[:5]) / tot_c * 100.0
    registrar(abs(top5_cli - 31.0) <= 1.0, "Concentração: 5 maiores clientes somam 31% (±1 p.p.)", f"{top5_cli:.2f}%")
    registrar(abs(cont_c["A"] - 38) <= 3 and abs(pct_c["A"] - 79.4) <= 1.0, "Curva ABC Clientes (regra Pareto): classe A ≈ 38 clientes (79,4% ±1 p.p.; ±3 clientes)", f"A={cont_c['A']} ({pct_c['A']:.2f}%)")
    registrar(abs(pct_c["B"] - 15.3) <= 1.0 and abs(pct_c["C"] - 5.3) <= 1.0, "Curva ABC Clientes: B ≈ 15,3% e C ≈ 5,3% do faturamento (±1 p.p.)", f"B={cont_c['B']} ({pct_c['B']:.2f}%), C={cont_c['C']} ({pct_c['C']:.2f}%)")
    g = gabarito["curva_abc_produtos_2025"]
    registrar([g["classe_A"]["contagem"], g["classe_B"]["contagem"], g["classe_C"]["contagem"]] == [cont_p["A"], cont_p["B"], cont_p["C"]], "gabarito.json: contagens ABC de produtos iguais às recalculadas", "")

    # 11. Funil CRM 2025
    c_prosp = len([o for o in xlsx_tabelas["fPipeline"] if o["data_criacao"] is not None])
    c_qual = len([o for o in xlsx_tabelas["fPipeline"] if o["data_qualificacao"] is not None])
    c_prop = len([o for o in xlsx_tabelas["fPipeline"] if o["data_proposta"] is not None])
    c_neg = len([o for o in xlsx_tabelas["fPipeline"] if o["data_negociacao"] is not None])
    c_ganho = len([o for o in xlsx_tabelas["fPipeline"] if o["resultado"] == "Ganho"])

    registrar(c_prosp == 1480, "Funil 2025: Prospecção = 1.480", f"n={c_prosp}")
    registrar(c_qual == 910, "Funil 2025: Qualificação = 910", f"n={c_qual}")
    registrar(c_prop == 520, "Funil 2025: Proposta = 520", f"n={c_prop}")
    registrar(c_neg == 330, "Funil 2025: Negociação = 330", f"n={c_neg}")
    registrar(c_ganho == 272, "Funil 2025: Fechado ganho = 272 (18,4% conversão)", f"n={c_ganho} ({c_ganho/c_prosp*100:.1f}%)")

    gargalo_prop_neg = c_neg / c_prop * 100.0
    registrar(abs(gargalo_prop_neg - 63.5) <= 1.0, "Gargalo Funil: Proposta -> Negociação ~ 63%", f"{gargalo_prop_neg:.1f}%")

    # Conversão e CAC por canal
    invest_canal = defaultdict(float)
    for mk in xlsx_tabelas["fMarketing"]:
        invest_canal[mk["canal_origem"]] += float(mk["investimento"])

    for canal, meta_conv in METAS_CONVERSAO_CANAL.items():
        ops_c = [o for o in xlsx_tabelas["fPipeline"] if o["canal_origem"] == canal]
        ganhas_c = [o for o in ops_c if o["resultado"] == "Ganho"]
        conv_c = len(ganhas_c) / len(ops_c) * 100.0
        cac_c = invest_canal[canal] / len(ganhas_c)
        meta_cac = METAS_CAC_CANAL[canal]
        
        ok_conv = abs(conv_c - meta_conv) <= 0.7
        ok_cac = dentro_tol_rel(cac_c, meta_cac, 0.08)
        registrar(ok_conv, f"Conversão canal {canal} = {meta_conv:.1f}% (±0,7 p.p.)", f"real={conv_c:.2f}%")
        registrar(ok_cac, f"CAC canal {canal} ≈ R$ {meta_cac:.0f} (±8%)", f"real=R$ {cac_c:.2f}")

    # Indicação tem maior conversão e menor CAC
    conv_ind = len([o for o in xlsx_tabelas["fPipeline"] if o["canal_origem"] == "Indicação" and o["resultado"] == "Ganho"]) / len([o for o in xlsx_tabelas["fPipeline"] if o["canal_origem"] == "Indicação"])
    cac_ind = invest_canal["Indicação"] / len([o for o in xlsx_tabelas["fPipeline"] if o["canal_origem"] == "Indicação" and o["resultado"] == "Ganho"])
    outros_cac = [invest_canal[c] / len([o for o in xlsx_tabelas["fPipeline"] if o["canal_origem"] == c and o["resultado"] == "Ganho"]) for c in METAS_CONVERSAO_CANAL if c != "Indicação"]
    registrar(cac_ind < min(outros_cac), "História 5: Indicação possui o menor CAC da empresa", f"R$ {cac_ind:.2f}")

    # 12. Estoque em 2025-12-31
    mapa_nome_prod = {r["id_produto"]: r["produto"] for r in xlsx_tabelas["dProdutos"]}
    mapa_preco_prod = {r["id_produto"]: float(r["preco_tabela"]) for r in xlsx_tabelas["dProdutos"]}

    cob_simples = sum(float(r["cobertura_dias"]) for r in xlsx_tabelas["fEstoque"]) / len(xlsx_tabelas["fEstoque"])
    giro_simples = sum(float(r["giro_anual"]) for r in xlsx_tabelas["fEstoque"]) / len(xlsx_tabelas["fEstoque"])
    registrar(abs(cob_simples - 46.0) <= 1.0, "Estoque: cobertura média simples = 46 dias (±1)", f"{cob_simples:.1f} dias")
    registrar(abs(giro_simples - 7.9) <= 0.2, "Estoque: giro médio simples ≈ 7,9× (±0,2)", f"{giro_simples:.2f}x")

    # Cobertura por categoria
    cob_cat = defaultdict(list)
    for r in xlsx_tabelas["fEstoque"]:
        cat = mapa_cat_prod[r["id_produto"]]
        cob_cat[cat].append(float(r["cobertura_dias"]))
        
    ok_cob_cat = True
    for cat, meta_cob in METAS_COBERTURA_CAT.items():
        media_c = sum(cob_cat[cat]) / len(cob_cat[cat])
        if abs(media_c - meta_cob) > 3.0:
            ok_cob_cat = False
            print(f"  FALHA cobertura categoria {cat}: real {media_c:.1f} vs meta {meta_cob:.1f}")
    registrar(ok_cob_cat, "Estoque: cobertura média por categoria confere com as 8 metas (±3 dias)")

    # 9 produtos classe A com cobertura < 7 dias (3 sem pedido aberto)
    prod_A_ids = {p for p, fat in sorted(fat_prod_2025.items(), key=lambda x: x[1], reverse=True)[:42]}
    ruptura_A = [
        r for r in xlsx_tabelas["fEstoque"]
        if r["id_produto"] in prod_A_ids and float(r["cobertura_dias"]) < 7.0
    ]
    sem_pedido = [r for r in ruptura_A if r["pedido_compra_aberto"] == "não"]
    venda_30d_ruptura = sum(
        float(r["venda_media_diaria"]) * mapa_preco_prod[r["id_produto"]] * 30.0
        for r in ruptura_A
    )
    registrar(len(ruptura_A) == 9, "Estoque: exatamente 9 produtos classe A com cobertura < 7 dias", f"n={len(ruptura_A)}")
    registrar(len(sem_pedido) == 3, "Estoque: exatamente 3 itens classe A em ruptura sem pedido de compra aberto", f"n={len(sem_pedido)}")
    registrar(dentro_tol_rel(venda_30d_ruptura, 1_400_000.0, 0.10), "Estoque: venda de 30 dias dos 9 itens em ruptura ≈ R$ 1,4 mi (±10%)", f"R$ {venda_30d_ruptura/1e6:.2f} mi")

    # Produtos específicos com nomes exatos
    mapa_est_por_nome = {mapa_nome_prod[r["id_produto"]]: r for r in xlsx_tabelas["fEstoque"]}
    
    iogurte = mapa_est_por_nome.get("Iogurte natural 170 g")
    leite = mapa_est_por_nome.get("Leite integral 1 L")
    queijo = mapa_est_por_nome.get("Queijo mussarela 500 g")
    copo = mapa_est_por_nome.get("Copo descartável 200 mL")
    caderno = mapa_est_por_nome.get("Caderno universitário")

    registrar(iogurte is not None and abs(float(iogurte["cobertura_dias"]) - 4.0) <= 0.5, "Produto 'Iogurte natural 170 g' classe A com cobertura 4 dias")
    registrar(leite is not None and abs(float(leite["cobertura_dias"]) - 5.0) <= 0.5, "Produto 'Leite integral 1 L' classe A com cobertura 5 dias")
    registrar(queijo is not None and abs(float(queijo["cobertura_dias"]) - 6.0) <= 0.5 and int(queijo["saldo"]) == 210, "Produto 'Queijo mussarela 500 g' classe A com 6 dias e saldo 210")
    registrar(copo is not None and abs(float(copo["cobertura_dias"]) - 148.0) <= 5.0 and dentro_tol_rel(float(copo["saldo"]), 48000.0, 0.05), "Produto 'Copo descartável 200 mL' classe C com ~148 dias e saldo ~48.000")
    registrar(caderno is not None and abs(float(caderno["cobertura_dias"]) - 163.0) <= 5.0 and dentro_tol_rel(float(caderno["saldo"]), 6200.0, 0.05), "Produto 'Caderno universitário' classe C com ~163 dias e saldo ~6.200")

    # Excesso classe C (> 120 dias)
    prod_C_ids = {p for p, fat in sorted(fat_prod_2025.items(), key=lambda x: x[1], reverse=True)[100:]}
    excesso_C = [r for r in xlsx_tabelas["fEstoque"] if r["id_produto"] in prod_C_ids and float(r["cobertura_dias"]) > 120.0]
    registrar(len(excesso_C) >= 10, "Estoque: itens classe C com cobertura > 120 dias formam o excesso", f"n={len(excesso_C)}")

    # 13. Coerência do gabarito.json
    registrar(gabarito["empresa"] == "Vértice Distribuidora", "gabarito.json: empresa é Vértice Distribuidora")
    registrar(gabarito["semente"] == 20251231, "gabarito.json: semente é 20251231")
    registrar(gabarito["resumo_anual"]["2025"]["faturamento"] == round(fat_2025, 2), "gabarito.json: faturamento 2025 confere")
    registrar(gabarito["resumo_anual"]["2025"]["pedidos"] == 7860, "gabarito.json: pedidos 2025 confere (7.860)")

    print(f"\nResumo: {total_checagens - falhas}/{total_checagens} checagens OK, {falhas} falha(s).")
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
