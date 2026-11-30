"""Validador das saídas de dados sintéticos do Projeto 1 (Financeiro e DRE).

Lê `base_financeira_erp.xlsx`, `orcamento_anual.xlsx`, `csv/*.csv` e `gabarito.json`,
executa todas as checagens de esquema, integridade referencial, precisão decimal, sinais,
paridade CSV/XLSX, metas numéricas e histórias de negócio, imprimindo OK/FALHA por item.
Sai com código 1 se houver qualquer falha.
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

METAS_DRE_MI = {
    "real_2025": {
        "Receita Bruta": 48.8,
        "(−) Deduções": -8.8,
        "Receita Líquida": 40.0,
        "(−) CMV": -26.4,
        "Lucro Bruto": 13.6,
        "(−) Despesas de Venda": -2.4,
        "(−) Despesas Fixas": -5.7,
        "EBITDA": 5.5,
        "(−) Depreciação e Financeiro": -1.5,
        "(−) IR/CSLL": -1.3,
        "Lucro Líquido": 2.7,
    },
    "real_2024": {
        "Receita Bruta": 44.6,
        "(−) Deduções": -8.0,
        "Receita Líquida": 36.5,
        "(−) CMV": -24.9,
        "Lucro Bruto": 11.6,
        "(−) Despesas de Venda": -2.2,
        "(−) Despesas Fixas": -5.4,
        "EBITDA": 4.0,
        "(−) Depreciação e Financeiro": -1.4,
        "(−) IR/CSLL": -0.9,
        "Lucro Líquido": 1.7,
    },
    "orcado_2025": {
        "Receita Bruta": 50.7,
        "(−) Deduções": -9.1,
        "Receita Líquida": 41.6,
        "(−) CMV": -27.2,
        "Lucro Bruto": 14.4,
        "(−) Despesas de Venda": -2.5,
        "(−) Despesas Fixas": -5.9,
        "EBITDA": 6.0,
        "(−) Depreciação e Financeiro": -1.5,
        "(−) IR/CSLL": -1.4,
        "Lucro Líquido": 3.1,
    },
}

METAS_RL_MENSAL_2025_MI = {
    "2025-01": 2.6, "2025-02": 2.7, "2025-03": 3.0, "2025-04": 3.1,
    "2025-05": 3.2, "2025-06": 3.2, "2025-07": 3.3, "2025-08": 3.4,
    "2025-09": 3.5, "2025-10": 3.7, "2025-11": 3.9, "2025-12": 4.4,
}

METAS_CC_2025_MI = {
    "Produção": 2.7,
    "Comercial": 1.6,
    "Logística": 1.3,
    "Administrativo": 1.0,
    "TI": 0.5,
    "Marketing": 0.4,
    "Financeiro": 0.3,
    "Diretoria": 0.3,
}

METAS_AGING_MI = {
    "A vencer": 7.20,
    "1–30 dias": 0.50,
    "31–60 dias": 0.15,
    "61–90 dias": 0.07,
    "+90 dias": 0.05,
}

METAS_DESVIOS_CONTA_MIL = {
    "Energia elétrica": -412.0,
    "Receita — Sul": -388.0,
    "Fretes": -205.0,
    "Matéria-prima resina": -164.0,
    "Manutenção": -98.0,
    "Comissões": 86.0,
    "Viagens": 64.0,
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


def tem_duas_casas_str(s: str) -> bool:
    if "." not in s:
        return True
    partes = s.split(".")
    return len(partes) == 2 and len(partes[1]) <= 2


def dentro_tol_rel(valor: float, meta: float, tol: float) -> bool:
    if meta == 0:
        return abs(valor) <= tol
    return abs(valor - meta) / abs(meta) <= tol


def calcular_dre(soma_linhas: dict[str, float]) -> dict[str, float]:
    rb = round(soma_linhas["Receita Bruta"], 2)
    ded = round(soma_linhas["(−) Deduções"], 2)
    rl = round(rb + ded, 2)
    cmv = round(soma_linhas["(−) CMV"], 2)
    lb = round(rl + cmv, 2)
    dv = round(soma_linhas["(−) Despesas de Venda"], 2)
    df = round(soma_linhas["(−) Despesas Fixas"], 2)
    ebitda = round(lb + dv + df, 2)
    dep = round(soma_linhas["(−) Depreciação e Financeiro"], 2)
    ir = round(soma_linhas["(−) IR/CSLL"], 2)
    ll = round(ebitda + dep + ir, 2)
    return {
        "Receita Bruta": rb,
        "(−) Deduções": ded,
        "Receita Líquida": rl,
        "(−) CMV": cmv,
        "Lucro Bruto": lb,
        "(−) Despesas de Venda": dv,
        "(−) Despesas Fixas": df,
        "EBITDA": ebitda,
        "(−) Depreciação e Financeiro": dep,
        "(−) IR/CSLL": ir,
        "Lucro Líquido": ll,
    }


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

    # 1. Existência dos arquivos
    arqs_esperados = [
        "base_financeira_erp.xlsx",
        "orcamento_anual.xlsx",
        "gabarito.json",
        os.path.join("csv", "dCalendario.csv"),
        os.path.join("csv", "dCentroCusto.csv"),
        os.path.join("csv", "dPlanoContas.csv"),
        os.path.join("csv", "fLancamentos.csv"),
        os.path.join("csv", "fOrcamento.csv"),
        os.path.join("csv", "fTitulos.csv"),
    ]
    faltando = [a for a in arqs_esperados if not os.path.exists(os.path.join(pasta, a))]
    registrar(len(faltando) == 0, "Arquivos gerados presentes", f"faltando={faltando}" if faltando else "9 arquivos")
    if faltando:
        sys.exit(1)

    with open(os.path.join(pasta, "gabarito.json"), "r", encoding="utf-8") as f:
        gabarito = json.load(f)

    wb_erp = openpyxl.load_workbook(os.path.join(pasta, "base_financeira_erp.xlsx"), data_only=True)
    wb_orc = openpyxl.load_workbook(os.path.join(pasta, "orcamento_anual.xlsx"), data_only=True)

    abas_erp_esperadas = ["fLancamentos", "fTitulos", "dPlanoContas", "dCentroCusto", "dCalendario"]
    registrar(wb_erp.sheetnames == abas_erp_esperadas, "Abas de base_financeira_erp.xlsx", str(wb_erp.sheetnames))
    registrar(wb_orc.sheetnames == ["fOrcamento"], "Abas de orcamento_anual.xlsx", str(wb_orc.sheetnames))

    xlsx_tabelas = {nome: ler_aba_xlsx(wb_erp, nome) for nome in abas_erp_esperadas}
    xlsx_tabelas["fOrcamento"] = ler_aba_xlsx(wb_orc, "fOrcamento")
    csv_tabelas = {
        nome: ler_csv(os.path.join(pasta, "csv", f"{nome}.csv"))
        for nome in abas_erp_esperadas + ["fOrcamento"]
    }

    # 2. Contagens de linhas e paridade XLSX vs CSV vs gabarito
    for nome in abas_erp_esperadas + ["fOrcamento"]:
        n_x = len(xlsx_tabelas[nome])
        n_c = len(csv_tabelas[nome])
        n_g = gabarito["contagem_linhas"].get(nome)
        registrar(
            n_x == n_c == n_g and n_x > 0,
            f"Contagem de linhas {nome}",
            f"xlsx={n_x}, csv={n_c}, gabarito={n_g}",
        )

    registrar(len(xlsx_tabelas["dCalendario"]) == 731, "dCalendario cobre 731 dias (2024 bissexto + 2025)")
    registrar(len(xlsx_tabelas["dCentroCusto"]) == 8, "dCentroCusto possui os 8 centros de custo")
    registrar(4500 <= len(xlsx_tabelas["fLancamentos"]) <= 5500, "fLancamentos possui ~5.000 linhas", f"n={len(xlsx_tabelas['fLancamentos'])}")
    registrar(1000 <= len(xlsx_tabelas["fTitulos"]) <= 1400, "fTitulos possui ~1.200 linhas", f"n={len(xlsx_tabelas['fTitulos'])}")

    # 3. Soma dos CSVs igual à soma das abas do XLSX
    for nome, col_val in (("fLancamentos", "valor"), ("fOrcamento", "valor_orcado"), ("fTitulos", "valor")):
        soma_x = round(sum(float(r[col_val]) for r in xlsx_tabelas[nome]), 2)
        soma_c = round(sum(float(r[col_val]) for r in csv_tabelas[nome]), 2)
        registrar(
            soma_x == soma_c,
            f"Soma CSV == XLSX para {nome}.{col_val}",
            f"xlsx={soma_x:.2f}, csv={soma_c:.2f}",
        )

    # 4. Estrutura do Plano de Contas (2 a 6 contas por linha DRE não-subtotal)
    contas_por_linha = defaultdict(int)
    for c in xlsx_tabelas["dPlanoContas"]:
        contas_por_linha[c["linha_dre"]] += 1
    linhas_dre_contas = [
        "Receita Bruta", "(−) Deduções", "(−) CMV",
        "(−) Despesas de Venda", "(−) Despesas Fixas",
        "(−) Depreciação e Financeiro", "(−) IR/CSLL",
    ]
    ok_qtd_contas = all(2 <= contas_por_linha[l] <= 6 for l in linhas_dre_contas)
    registrar(ok_qtd_contas, "Cada linha DRE possui entre 2 e 6 contas", str(dict(contas_por_linha)))

    # 5. Datas dentro do período e chaves estrangeiras sem órfãos
    datas_cal = {r["data"] for r in xlsx_tabelas["dCalendario"]}
    registrar(
        min(datas_cal) == DATA_INICIO and max(datas_cal) == DATA_FIM,
        "Datas de dCalendario dentro de 2024-01-01 a 2025-12-31",
    )

    ids_contas = {int(r["id_conta"]): int(r["sinal"]) for r in xlsx_tabelas["dPlanoContas"]}
    ids_cc = {int(r["id_cc"]): r["centro_custo"] for r in xlsx_tabelas["dCentroCusto"]}

    datas_invalidas_lanc = [
        r["data"] for r in xlsx_tabelas["fLancamentos"]
        if not isinstance(r["data"], dt.date) or r["data"] not in datas_cal
    ]
    registrar(len(datas_invalidas_lanc) == 0, "Datas de fLancamentos válidas e presentes em dCalendario")

    orfaos_lanc_conta = [r for r in xlsx_tabelas["fLancamentos"] if int(r["id_conta"]) not in ids_contas]
    orfaos_lanc_cc = [r for r in xlsx_tabelas["fLancamentos"] if int(r["id_cc"]) not in ids_cc]
    orfaos_orc_conta = [r for r in xlsx_tabelas["fOrcamento"] if int(r["id_conta"]) not in ids_contas]
    orfaos_orc_cc = [r for r in xlsx_tabelas["fOrcamento"] if int(r["id_cc"]) not in ids_cc]
    registrar(
        len(orfaos_lanc_conta) == 0 and len(orfaos_lanc_cc) == 0 and len(orfaos_orc_conta) == 0 and len(orfaos_orc_cc) == 0,
        "Ausência de IDs órfãos (id_conta e id_cc em fLancamentos e fOrcamento)",
    )

    meses_orc = {r["ano_mes"] for r in xlsx_tabelas["fOrcamento"]}
    meses_orc_esp = {f"2025-{m:02d}" for m in range(1, 13)}
    registrar(meses_orc == meses_orc_esp, "fOrcamento contém exclusivamente os 12 meses de 2025")

    # 6. Duas casas decimais e coerência de sinais com dPlanoContas.sinal
    dec_ok_lanc = all(
        tem_duas_casas_str(r["valor"]) and round(float(r["valor"]), 2) == float(r["valor"]) and float(r["valor"]) != 0
        for r in csv_tabelas["fLancamentos"]
    )
    dec_ok_orc = all(
        tem_duas_casas_str(r["valor_orcado"]) and round(float(r["valor_orcado"]), 2) == float(r["valor_orcado"])
        for r in csv_tabelas["fOrcamento"]
    )
    dec_ok_tit = all(
        tem_duas_casas_str(r["valor"]) and float(r["valor"]) > 0
        for r in csv_tabelas["fTitulos"]
    )
    registrar(dec_ok_lanc and dec_ok_orc and dec_ok_tit, "Valores monetários com até 2 casas decimais")

    sinais_ok_lanc = all(
        (float(r["valor"]) > 0 if ids_contas[int(r["id_conta"])] == 1 else float(r["valor"]) < 0)
        for r in xlsx_tabelas["fLancamentos"]
    )
    sinais_ok_orc = all(
        (float(r["valor_orcado"]) > 0 if ids_contas[int(r["id_conta"])] == 1 else float(r["valor_orcado"]) < 0)
        for r in xlsx_tabelas["fOrcamento"]
    )
    registrar(sinais_ok_lanc and sinais_ok_orc, "Sinais de fLancamentos e fOrcamento coerentes com dPlanoContas.sinal")

    # 7. Recálculo da DRE e comparação com metas (±0,5%) e com gabarito.json
    mapa_conta_linha = {int(r["id_conta"]): r["linha_dre"] for r in xlsx_tabelas["dPlanoContas"]}
    mapa_conta_nome = {int(r["id_conta"]): r["conta"] for r in xlsx_tabelas["dPlanoContas"]}

    soma_2024: dict[str, float] = defaultdict(float)
    soma_2025: dict[str, float] = defaultdict(float)
    soma_orc_2025: dict[str, float] = defaultdict(float)
    rl_mensal_2025: dict[str, float] = defaultdict(float)
    rl_mensal_2024: dict[str, float] = defaultdict(float)
    desp_cc_2025: dict[str, float] = defaultdict(float)
    conta_real_2025: dict[str, float] = defaultdict(float)
    conta_orc_2025: dict[str, float] = defaultdict(float)
    energia_prod_mes: dict[str, float] = defaultdict(float)

    for r in xlsx_tabelas["fLancamentos"]:
        d: dt.date = r["data"]
        ano = d.year
        mes_str = f"{ano:04d}-{d.month:02d}"
        id_c = int(r["id_conta"])
        id_cc = int(r["id_cc"])
        val = float(r["valor"])
        linha = mapa_conta_linha[id_c]
        nome_c = mapa_conta_nome[id_c]
        nome_cc = ids_cc[id_cc]

        if ano == 2024:
            soma_2024[linha] = round(soma_2024[linha] + val, 2)
            if linha in ("Receita Bruta", "(−) Deduções"):
                rl_mensal_2024[mes_str] = round(rl_mensal_2024[mes_str] + val, 2)
        elif ano == 2025:
            soma_2025[linha] = round(soma_2025[linha] + val, 2)
            conta_real_2025[nome_c] = round(conta_real_2025[nome_c] + val, 2)
            if linha in ("Receita Bruta", "(−) Deduções"):
                rl_mensal_2025[mes_str] = round(rl_mensal_2025[mes_str] + val, 2)
            if linha in ("(−) Despesas de Venda", "(−) Despesas Fixas"):
                desp_cc_2025[nome_cc] = round(desp_cc_2025[nome_cc] + abs(val), 2)
            if id_c == 501 and id_cc == 1:
                energia_prod_mes[mes_str] = round(energia_prod_mes[mes_str] + abs(val), 2)

    for r in xlsx_tabelas["fOrcamento"]:
        id_c = int(r["id_conta"])
        val = float(r["valor_orcado"])
        soma_orc_2025[mapa_conta_linha[id_c]] = round(soma_orc_2025[mapa_conta_linha[id_c]] + val, 2)
        conta_orc_2025[mapa_conta_nome[id_c]] = round(conta_orc_2025[mapa_conta_nome[id_c]] + val, 2)

    dre_calc = {
        "real_2024": calcular_dre(soma_2024),
        "real_2025": calcular_dre(soma_2025),
        "orcado_2025": calcular_dre(soma_orc_2025),
    }

    for cenario, metas_cenario in METAS_DRE_MI.items():
        for linha, meta_mi in metas_cenario.items():
            val_reais = dre_calc[cenario][linha]
            val_gab = gabarito["totais_linha_dre"][cenario][linha]
            meta_reais = meta_mi * 1_000_000.0
            ok_meta = dentro_tol_rel(val_reais, meta_reais, 0.005)
            ok_gab = round(val_reais, 2) == round(val_gab, 2)
            registrar(
                ok_meta and ok_gab,
                f"DRE {cenario} | {linha}",
                f"real={val_reais / 1e6:.3f} mi vs meta={meta_mi:.1f} mi",
            )

    # 8. Receita Líquida mensal 2025 e proporcionalidade 2024
    ok_rl_2025 = all(
        dentro_tol_rel(rl_mensal_2025[m], meta_mi * 1_000_000.0, 0.005)
        and round(rl_mensal_2025[m], 2) == round(gabarito["receita_liquida_mensal_2025"][m], 2)
        for m, meta_mi in METAS_RL_MENSAL_2025_MI.items()
    )
    registrar(ok_rl_2025, "Receita Líquida mensal 2025 bate com as 12 metas e com o gabarito")

    soma_rl_2024 = round(sum(rl_mensal_2024.values()), 2)
    proporcional_2024 = all(
        abs((rl_mensal_2024[f"2024-{m:02d}"] / soma_rl_2024) - (rl_mensal_2025[f"2025-{m:02d}"] / 40_000_000.0)) < 0.001
        for m in range(1, 13)
    )
    registrar(
        dentro_tol_rel(soma_rl_2024, 36_500_000.0, 0.005) and proporcional_2024,
        "Receita Líquida mensal 2024 segue perfil proporcional (total ~36,5 mi)",
        f"total_2024={soma_rl_2024 / 1e6:.2f} mi",
    )

    # 9. Despesas de Venda + Despesas Fixas de 2025 por centro de custo (±3%)
    for cc_nome, meta_mi in METAS_CC_2025_MI.items():
        val_cc = desp_cc_2025[cc_nome]
        val_gab = gabarito["despesas_por_centro_custo_2025"][cc_nome]
        ok_cc = dentro_tol_rel(val_cc, meta_mi * 1_000_000.0, 0.03) and round(val_cc, 2) == round(val_gab, 2)
        registrar(ok_cc, f"Despesas 2025 Centro de Custo: {cc_nome}", f"{val_cc / 1e6:.2f} mi vs meta {meta_mi:.1f} mi")

    # 10. Histórias de negócio: Estouro de Energia, Desvios por Conta e Margem Bruta
    mar_prod = energia_prod_mes["2025-03"]
    media_outros = sum(v for k, v in energia_prod_mes.items() if k != "2025-03") / 11.0
    pct_estouro = 100.0 * (mar_prod / media_outros - 1.0)
    registrar(
        32.0 <= pct_estouro <= 38.0,
        "História 2: Estouro de energia em mar/2025 no centro Produção (~35% acima do padrão)",
        f"+{pct_estouro:.1f}%",
    )

    for conta_nome, desvio_mil_esp in METAS_DESVIOS_CONTA_MIL.items():
        desvio_real = round(conta_real_2025[conta_nome] - conta_orc_2025[conta_nome], 2)
        desvio_gab = round(gabarito["desvios_por_conta_2025"][conta_nome], 2)
        ok_desv = dentro_tol_rel(desvio_real, desvio_mil_esp * 1_000.0, 0.03) and desvio_real == desvio_gab
        registrar(
            ok_desv,
            f"História 3: Desvio anual da conta '{conta_nome}'",
            f"real-orçado={desvio_real / 1e3:.1f} mil vs meta={desvio_mil_esp:.1f} mil",
        )

    mb_2024 = 100.0 * dre_calc["real_2024"]["Lucro Bruto"] / dre_calc["real_2024"]["Receita Líquida"]
    mb_2025 = 100.0 * dre_calc["real_2025"]["Lucro Bruto"] / dre_calc["real_2025"]["Receita Líquida"]
    registrar(
        abs(mb_2024 - 31.8) <= 0.2 and abs(mb_2025 - 34.0) <= 0.2,
        "História 4: Margem Bruta sobe de ~31,8% (2024) para 34,0% (2025)",
        f"2024={mb_2024:.2f}%, 2025={mb_2025:.2f}%",
    )

    # 11. Recebíveis, Aging e Inadimplência em 2025-12-31 e série mensal
    abertos_ref = [
        t for t in xlsx_tabelas["fTitulos"]
        if t["tipo"] == "Receber" and (t["pagamento"] is None or t["pagamento"] == "")
    ]
    aging_calc = {"A vencer": 0.0, "1–30 dias": 0.0, "31–60 dias": 0.0, "61–90 dias": 0.0, "+90 dias": 0.0}
    for t in abertos_ref:
        atraso = (DATA_REF - t["vencimento"]).days
        v = float(t["valor"])
        if atraso <= 0:
            aging_calc["A vencer"] = round(aging_calc["A vencer"] + v, 2)
        elif atraso <= 30:
            aging_calc["1–30 dias"] = round(aging_calc["1–30 dias"] + v, 2)
        elif atraso <= 60:
            aging_calc["31–60 dias"] = round(aging_calc["31–60 dias"] + v, 2)
        elif atraso <= 90:
            aging_calc["61–90 dias"] = round(aging_calc["61–90 dias"] + v, 2)
        else:
            aging_calc["+90 dias"] = round(aging_calc["+90 dias"] + v, 2)

    carteira_total = round(sum(aging_calc.values()), 2)
    venc_30 = round(aging_calc["31–60 dias"] + aging_calc["61–90 dias"] + aging_calc["+90 dias"], 2)
    inad_pct = round(100.0 * venc_30 / carteira_total, 2)

    registrar(
        dentro_tol_rel(carteira_total, 8_000_000.0, 0.03)
        and carteira_total == gabarito["carteira_receber_aberta_2025_12_31"],
        "História 5: Carteira a Receber em aberto em 2025-12-31 (~R$ 8,0 mi ±3%)",
        f"{carteira_total / 1e6:.2f} mi",
    )
    registrar(
        dentro_tol_rel(venc_30, 270_000.0, 0.05)
        and venc_30 == gabarito["vencidos_mais_30_dias_2025_12_31"],
        "História 5: Recebíveis vencidos há +30 dias em 2025-12-31 (~R$ 0,27 mi ±5%)",
        f"{venc_30 / 1e6:.2f} mi",
    )
    registrar(
        abs(inad_pct - 3.4) <= 0.2 and inad_pct == gabarito["inadimplencia_2025_12_31_pct"],
        "História 5: Taxa de inadimplência em 2025-12-31 (3,4% ±0,2 p.p.)",
        f"{inad_pct:.2f}%",
    )

    for faixa, meta_mi in METAS_AGING_MI.items():
        val_f = aging_calc[faixa]
        val_g = gabarito["aging_recebiveis_2025_12_31"][faixa]
        registrar(
            dentro_tol_rel(val_f, meta_mi * 1_000_000.0, 0.05) and val_f == val_g,
            f"Aging recebíveis 2025-12-31 [{faixa}]",
            f"{val_f / 1e6:.2f} mi vs meta {meta_mi:.2f} mi",
        )

    serie_inad = gabarito["inadimplencia_mensal_2025_pct"]
    inad_2024 = gabarito["inadimplencia_2024_12_31_pct"]
    subida_ok = (
        abs(inad_2024 - 2.3) <= 0.2
        and abs(serie_inad["2025-01"] - 2.0) <= 0.2
        and serie_inad["2025-07"] > serie_inad["2025-06"]
        and serie_inad["2025-12"] > serie_inad["2025-07"]
    )
    registrar(
        subida_ok,
        "História 5: Série de inadimplência (~2,3% fim/2024; sobe de ~2,0% em jan/2025 a ~3,4% em dez/2025)",
        f"dez/24={inad_2024:.2f}%, jan/25={serie_inad['2025-01']:.2f}%, jul/25={serie_inad['2025-07']:.2f}%, dez/25={serie_inad['2025-12']:.2f}%",
    )

    print(f"\nResumo: {total_checagens - falhas}/{total_checagens} checagens OK, {falhas} falha(s).")
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
