"""Gerador determinístico de dados sintéticos do Projeto 1 (Financeiro e DRE).

Empresa fictícia: Norte Embalagens (indústria de embalagens de porte médio).
Período: 2024-01-01 a 2025-12-31 (24 meses fechados).
Semente fixa: random.Random(20251231). Sem uso de relógio do sistema ou rede.
"""
from __future__ import annotations

import csv
import datetime as dt
import io
import json
import os
import random
import zipfile
from collections import defaultdict

import openpyxl

SEMENTE = 20251231
DATA_INICIO = dt.date(2024, 1, 1)
DATA_FIM = dt.date(2025, 12, 31)
DATA_REF = dt.date(2025, 12, 31)
TIMESTAMP_ZIP = (2025, 12, 31, 0, 0, 0)

NOMES_MES = [
    "jan", "fev", "mar", "abr", "mai", "jun",
    "jul", "ago", "set", "out", "nov", "dez",
]
DIAS_SEMANA = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]

CENTROS_CUSTO = [
    (1, "Produção"),
    (2, "Comercial"),
    (3, "Logística"),
    (4, "Marketing"),
    (5, "Administrativo"),
    (6, "Financeiro"),
    (7, "TI"),
    (8, "Diretoria"),
]

# (id_conta, conta, grupo_dre, linha_dre, ordem, natureza, sinal)
PLANO_CONTAS = [
    (101, "Receita — Sudeste", "Receita Operacional", "Receita Bruta", 1, "variável", 1),
    (102, "Receita — Sul", "Receita Operacional", "Receita Bruta", 2, "variável", 1),
    (103, "Receita — Nordeste", "Receita Operacional", "Receita Bruta", 3, "variável", 1),
    (104, "Receita — Centro-Oeste", "Receita Operacional", "Receita Bruta", 4, "variável", 1),
    (201, "Impostos sobre vendas", "Deduções da Receita", "(−) Deduções", 5, "variável", -1),
    (202, "Devoluções e abatimentos", "Deduções da Receita", "(−) Deduções", 6, "variável", -1),
    (301, "Matéria-prima resina", "Custos Industriais", "(−) CMV", 7, "variável", -1),
    (302, "Embalagem secundária", "Custos Industriais", "(−) CMV", 8, "variável", -1),
    (303, "Mão de obra direta", "Custos Industriais", "(−) CMV", 9, "variável", -1),
    (304, "Insumos e tintas industriais", "Custos Industriais", "(−) CMV", 10, "variável", -1),
    (305, "Custos indiretos de fabricação", "Custos Industriais", "(−) CMV", 11, "variável", -1),
    (401, "Fretes", "Despesas Operacionais", "(−) Despesas de Venda", 12, "variável", -1),
    (402, "Comissões", "Despesas Operacionais", "(−) Despesas de Venda", 13, "variável", -1),
    (403, "Verbas e promoções comerciais", "Despesas Operacionais", "(−) Despesas de Venda", 14, "variável", -1),
    (501, "Energia elétrica", "Despesas Operacionais", "(−) Despesas Fixas", 15, "fixa", -1),
    (502, "Manutenção", "Despesas Operacionais", "(−) Despesas Fixas", 16, "fixa", -1),
    (503, "Viagens", "Despesas Operacionais", "(−) Despesas Fixas", 17, "fixa", -1),
    (504, "Salários e encargos", "Despesas Operacionais", "(−) Despesas Fixas", 18, "fixa", -1),
    (505, "Aluguéis e utilidades", "Despesas Operacionais", "(−) Despesas Fixas", 19, "fixa", -1),
    (506, "Serviços de TI e administrativos", "Despesas Operacionais", "(−) Despesas Fixas", 20, "fixa", -1),
    (601, "Depreciação de máquinas e equipamentos", "Resultado Financeiro e Depreciação", "(−) Depreciação e Financeiro", 21, "fixa", -1),
    (602, "Juros e encargos financeiros", "Resultado Financeiro e Depreciação", "(−) Depreciação e Financeiro", 22, "fixa", -1),
    (603, "Tarifas bancárias e IOF", "Resultado Financeiro e Depreciação", "(−) Depreciação e Financeiro", 23, "fixa", -1),
    (701, "IRPJ", "Tributos sobre o Lucro", "(−) IR/CSLL", 24, "variável", -1),
    (702, "CSLL", "Tributos sobre o Lucro", "(−) IR/CSLL", 25, "variável", -1),
]

# Receita líquida mensal 2025 (R$): soma = 40.000.000,00
REC_LIQ_2025_MENSAL = [
    2_600_000.00, 2_700_000.00, 3_000_000.00, 3_100_000.00,
    3_200_000.00, 3_200_000.00, 3_300_000.00, 3_400_000.00,
    3_500_000.00, 3_700_000.00, 3_900_000.00, 4_400_000.00,
]

HISTORICOS_POR_CONTA = {
    101: ("Faturamento lote embalagens Sudeste", "NF"),
    102: ("Faturamento lote embalagens Sul", "NF"),
    103: ("Faturamento lote embalagens Nordeste", "NF"),
    104: ("Faturamento lote embalagens Centro-Oeste", "NF"),
    201: ("Apuração ICMS/PIS/COFINS sobre faturamento", "DARF"),
    202: ("Nota de devolução e abatimento comercial", "NFD"),
    301: ("Compra de resina polietileno/polipropileno", "NFE"),
    302: ("Aquisição de caixas, tubetes e paletes", "NFE"),
    303: ("Folha e encargos de operadores de extrusão/corte", "FOL"),
    304: ("Consumo de tintas, solventes e aditivos", "REQ"),
    305: ("Insumos auxiliares e controle de qualidade fabril", "REQ"),
    401: ("Frete sobre entregas de pedidos a clientes", "CTE"),
    402: ("Comissões sobre vendas faturadas", "FAT"),
    403: ("Bonificações e ações promocionais em clientes", "FAT"),
    501: ("Fatura mensal de energia elétrica", "FAT"),
    502: ("Manutenção preventiva e corretiva de linhas", "OS"),
    503: ("Despesas de viagens, hospedagem e deslocamento", "RDV"),
    504: ("Folha de pagamento e encargos administrativos", "FOL"),
    505: ("Aluguel de galpão, condomínio e utilidades", "FAT"),
    506: ("Licenças de software, nuvem e serviços terceiros", "NFS"),
    601: ("Quota mensal de depreciação industrial", "LCT"),
    602: ("Juros sobre capital de giro e financiamentos", "BOL"),
    603: ("Tarifas bancárias de cobrança e IOF", "EXTR"),
    701: ("Provisão mensal de IRPJ lucro real", "DARF"),
    702: ("Provisão mensal de CSLL lucro real", "DARF"),
}

CLIENTE_GRANDE_ATRASO = "Agroindustrial Serra Verde Ltda"

PREFIXOS_CLIENTES = [
    "Alimentos", "Bebidas", "Laticínios", "Cosméticos", "Química",
    "Distribuidora", "Atacadista", "Cooperativa", "Indústria", "Comércio",
]
SUFIXOS_CLIENTES = [
    "Aurora Sul Ltda", "Planalto S.A.", "Vale do Sol Ltda", "Horizonte S.A.",
    "Boa Vista Ltda", "Atlântico S.A.", "Fronteira Ltda", "Nova Era S.A.",
    "Pioneira Ltda", "Estrela do Norte S.A.", "Monte Azul Ltda", "Santa Clara S.A.",
]

PREFIXOS_FORNECEDORES = [
    "Polímeros", "Resinas", "Química Industrial", "Transportadora", "Logística",
    "Manutenção Industrial", "Energia Comercializadora", "Sistemas", "Papéis e Caixas", "Insumos",
]
SUFIXOS_FORNECEDORES = [
    "Plastiforte Ltda", "Tecnopol S.A.", "Viamar Ltda", "Rota Sul S.A.",
    "Eletrovale Ltda", "Mecânica Precisão Ltda", "Delta Pack S.A.", "Norte Sul Ltda",
]


def ultimo_dia_mes(ano: int, mes: int) -> dt.date:
    if mes == 12:
        return dt.date(ano, 12, 31)
    return dt.date(ano, mes + 1, 1) - dt.timedelta(days=1)


def distribuir_com_ajuste(total: float, pesos: list[float]) -> list[float]:
    """Distribui `total` proporcionalmente a `pesos` com 2 casas decimais e soma exata."""
    soma_pesos = sum(pesos)
    valores = [round(total * (p / soma_pesos), 2) for p in pesos]
    dif = round(total - sum(valores), 2)
    # Ajusta no item de maior magnitude para preservar sinais e proporções
    idx = max(range(len(valores)), key=lambda i: abs(pesos[i]))
    valores[idx] = round(valores[idx] + dif, 2)
    return valores


def gerar_calendario() -> list[dict]:
    linhas = []
    atual = DATA_INICIO
    while atual <= DATA_FIM:
        linhas.append({
            "data": atual,
            "ano": atual.year,
            "trimestre": (atual.month - 1) // 3 + 1,
            "mes": atual.month,
            "nome_mes": NOMES_MES[atual.month - 1],
            "ano_mes": f"{atual.year:04d}-{atual.month:02d}",
            "dia_semana": DIAS_SEMANA[atual.weekday()],
        })
        atual += dt.timedelta(days=1)
    return linhas


def gerar_centros_custo() -> list[dict]:
    return [{"id_cc": cid, "centro_custo": nome} for cid, nome in CENTROS_CUSTO]


def gerar_plano_contas() -> list[dict]:
    return [
        {
            "id_conta": id_c,
            "conta": conta,
            "grupo_dre": grupo,
            "linha_dre": linha,
            "ordem": ordem,
            "natureza": nat,
            "sinal": sinal,
        }
        for id_c, conta, grupo, linha, ordem, nat, sinal in PLANO_CONTAS
    ]


def construir_metas_anuais() -> dict[str, list[tuple[int, int, float]]]:
    """Retorna lista de (id_conta, id_cc, valor_anual_com_sinal) para real_2024, real_2025 e orcado_2025."""
    # (id_conta, id_cc, real_2024, real_2025, orcado_2025)
    # Todos os valores seguem o sinal da conta (+1 receita, -1 deduções/custos/despesas).
    espec = [
        # Receita Bruta (2024: 44,55 mi; 2025 Real: 48,80 mi; 2025 Orç: 50,70 mi)
        # Conta 102 (Receita — Sul): Real 12.112.000 vs Orç 12.500.000 => desvio -388.000
        (101, 2, 20_540_000.00, 22_500_000.00, 23_350_000.00),
        (102, 2, 11_055_000.00, 12_112_000.00, 12_500_000.00),
        (103, 2,  7_475_000.00,  8_188_000.00,  8_550_000.00),
        (104, 2,  5_480_000.00,  6_000_000.00,  6_300_000.00),
        # (-) Deduções (2024: -8,03 mi; 2025 Real: -8,80 mi; 2025 Orç: -9,10 mi)
        # Receita Líquida: 2024 = 36,52 mi; 2025 Real = 40,00 mi; 2025 Orç = 41,60 mi
        (201, 2, -6_825_500.00, -7_480_000.00, -7_735_000.00),
        (202, 2, -1_204_500.00, -1_320_000.00, -1_365_000.00),
        # (-) CMV (2024: -24,90 mi; 2025 Real: -26,40 mi; 2025 Orç: -27,20 mi)
        # Conta 301 (Matéria-prima resina): Real -11.664.000 vs Orç -11.500.000 => +164.000 de custo
        (301, 1, -10_980_000.00, -11_664_000.00, -11_500_000.00),
        (302, 1,  -4_020_000.00,  -4_236_000.00,  -4_500_000.00),
        (303, 1,  -5_180_000.00,  -5_500_000.00,  -5_750_000.00),
        (304, 1,  -2_640_000.00,  -2_800_000.00,  -3_050_000.00),
        (305, 1,  -2_080_000.00,  -2_200_000.00,  -2_400_000.00),
        # (-) Despesas de Venda (2024: -2,20 mi; 2025 Real: -2,40 mi; 2025 Orç: -2,50 mi)
        # Conta 401 (Fretes): Real -1.355.000 vs Orç -1.150.000 => +205.000 de despesa
        # Conta 402 (Comissões): Real -714.000 vs Orç -800.000 => -86.000 de despesa (abaixo do orçado)
        (401, 3, -1_050_000.00, -1_155_000.00,   -950_000.00),
        (401, 2,   -185_000.00,   -200_000.00,   -200_000.00),
        (402, 2,   -655_000.00,   -714_000.00,   -800_000.00),
        (403, 2,   -170_000.00,   -181_000.00,   -350_000.00),
        (403, 4,   -140_000.00,   -150_000.00,   -200_000.00),
        # (-) Despesas Fixas (2024: -5,42 mi; 2025 Real: -5,70 mi; 2025 Orç: -5,90 mi)
        # Conta 501 (Energia elétrica): Real -1.812.000 vs Orç -1.400.000 => +412.000 de despesa
        (501, 1, -1_410_000.00, -1_543_750.00, -1_160_000.00),
        (501, 3,    -88_000.00,    -95_000.00,    -80_000.00),
        (501, 5,   -162_000.00,   -173_250.00,   -160_000.00),
        # Conta 502 (Manutenção): Real -798.000 vs Orç -700.000 => +98.000 de despesa
        (502, 1,   -620_000.00,   -656_250.00,   -580_000.00),
        (502, 3,    -48_000.00,    -50_000.00,    -40_000.00),
        (502, 5,    -87_000.00,    -91_750.00,    -80_000.00),
        # Conta 503 (Viagens): Real -316.000 vs Orç -380.000 => -64.000 de despesa (abaixo do orçado)
        (503, 2,   -180_000.00,   -185_000.00,   -230_000.00),
        (503, 8,    -78_000.00,    -81_000.00,   -100_000.00),
        (503, 4,    -47_000.00,    -50_000.00,    -50_000.00),
        # Conta 504 (Salários e encargos): Real -1.694.000 vs Orç -2.020.000
        (504, 1,   -485_000.00,   -500_000.00,   -620_000.00),
        (504, 2,   -310_000.00,   -320_000.00,   -380_000.00),
        (504, 5,   -420_000.00,   -435_000.00,   -520_000.00),
        (504, 6,   -212_000.00,   -220_000.00,   -250_000.00),
        (504, 8,   -211_000.00,   -219_000.00,   -250_000.00),
        # Conta 505 (Aluguéis e utilidades): Real -500.000 vs Orç -660.000
        (505, 5,   -292_000.00,   -300_000.00,   -410_000.00),
        (505, 4,   -195_000.00,   -200_000.00,   -250_000.00),
        # Conta 506 (Serviços de TI e administrativos): Real -580.000 vs Orç -740.000
        (506, 7,   -495_000.00,   -500_000.00,   -640_000.00),
        (506, 6,    -80_000.00,    -80_000.00,   -100_000.00),
        # (-) Depreciação e Financeiro (2024: -1,40 mi; 2025 Real: -1,50 mi; 2025 Orç: -1,50 mi)
        (601, 1,   -840_000.00,   -900_000.00,   -900_000.00),
        (602, 6,   -420_000.00,   -450_000.00,   -450_000.00),
        (603, 6,   -140_000.00,   -150_000.00,   -150_000.00),
        # (-) IR/CSLL (2024: -0,90 mi; 2025 Real: -1,30 mi; 2025 Orç: -1,40 mi)
        (701, 6,   -660_000.00,   -950_000.00, -1_020_000.00),
        (702, 6,   -240_000.00,   -350_000.00,   -380_000.00),
    ]
    return {
        "real_2024": [(c, cc, v24) for c, cc, v24, _, _ in espec],
        "real_2025": [(c, cc, v25) for c, cc, _, v25, _ in espec],
        "orcado_2025": [(c, cc, vorc) for c, cc, _, _, vorc in espec],
    }


PADROES_MENSAIS_REAL = {
    501: [1.15, 1.10, 1.00, 0.90, 0.85, 0.80, 0.85, 0.90, 0.95, 1.00, 1.10, 1.20],
    502: [0.90, 0.80, 1.50, 0.90, 1.00, 1.40, 0.80, 0.90, 1.30, 0.90, 1.00, 1.30],
    503: [0.50, 0.70, 1.30, 1.10, 1.00, 0.90, 0.60, 1.20, 1.50, 1.30, 1.00, 0.90],
    506: [1.00, 1.00, 1.00, 1.30, 1.00, 1.00, 1.00, 1.40, 1.00, 1.00, 1.00, 1.60],
    602: [1.00, 1.00, 1.00, 1.05, 1.05, 1.10, 1.10, 1.10, 1.15, 1.15, 1.20, 1.20],
    603: [0.95, 1.00, 1.05, 1.00, 0.95, 1.00, 1.10, 1.00, 0.95, 1.05, 1.00, 1.15],
}


def pesos_mensais_item(ano: int, tipo: str, id_conta: int, id_cc: int) -> list[float]:
    """Retorna os 12 pesos mensais do par (id_conta, id_cc) preservando sazonalidade e histórias."""
    pesos_sazonais = list(REC_LIQ_2025_MENSAL)

    # Receitas e deduções seguem exatamente a curva sazonal mensal da Receita Líquida
    if id_conta < 300:
        return pesos_sazonais

    # CMV: em 2024 acompanha a sazonalidade com margem bruta ~31,8%.
    # Em 2025 (real), antes do reajuste de preços em mar/2025 (jan/fev) o CMV representa 68,45% da RL
    # (margem bruta ~31,55%) e a partir de mar/2025 cai para ~65,63% da RL (margem bruta ~34,37%),
    # fechando o ano de 2025 com exatamente 34,0% de margem bruta (Lucro Bruto 13,60 mi / RL 40,00 mi).
    if 300 <= id_conta < 400:
        if ano == 2025 and tipo == "real":
            ratios_cmv = [
                0.6850, 0.6840, 0.6640, 0.6620,
                0.6600, 0.6590, 0.6580, 0.6570,
                0.6560, 0.6540, 0.6530, 0.6512272727,
            ]
            return [rl * r for rl, r in zip(REC_LIQ_2025_MENSAL, ratios_cmv)]
        return pesos_sazonais

    # Despesas variáveis de venda e IR/CSLL acompanham o volume comercial
    if (400 <= id_conta < 500) or id_conta >= 700:
        return pesos_sazonais

    # Estouro de energia elétrica em mar/2025 no centro Produção (+35,0% sobre o padrão dos demais meses)
    if id_conta == 501 and ano == 2025 and tipo == "real":
        if id_cc == 1:
            # 11 meses em 125.000,00 e mar/2025 em 168.750,00 (+35,0% exato) => soma 1.543.750,00
            return [125.0, 125.0, 168.75, 125.0, 125.0, 125.0, 125.0, 125.0, 125.0, 125.0, 125.0, 125.0]
        return [1.0, 1.0, 1.35, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0]

    # Despesas "fixas" de comportamento irregular (manutenção, viagens, TI, juros, tarifas, energia fora do estouro):
    # o realizado oscila de mês a mês; 2024 usa o padrão invertido. O orçado permanece uniforme.
    if tipo == "real" and id_conta in PADROES_MENSAIS_REAL:
        padrao = PADROES_MENSAIS_REAL[id_conta]
        return list(padrao) if ano == 2025 else list(reversed(padrao))

    # Demais despesas fixas (salários, aluguéis, depreciação) e todo o orçado têm distribuição mensal uniforme
    return [1.0] * 12


def gerar_orcamento(metas_anuais: dict) -> list[dict]:
    linhas = []
    for id_conta, id_cc, total_anual in metas_anuais["orcado_2025"]:
        pesos = pesos_mensais_item(2025, "orcado", id_conta, id_cc)
        valores_mes = distribuir_com_ajuste(total_anual, pesos)
        for m_idx, val in enumerate(valores_mes, start=1):
            linhas.append({
                "ano_mes": f"2025-{m_idx:02d}",
                "id_conta": id_conta,
                "id_cc": id_cc,
                "valor_orcado": val,
            })
    return linhas


def qtd_lancamentos_item(id_conta: int, id_cc: int) -> int:
    """Quantidade de lançamentos por mês para cada par (id_conta, id_cc), somando 5.000 em 24 meses."""
    mapa = {
        (101, 2): 14,
        (102, 2): 10,
        (103, 2): 8,
        (104, 2): 6,
        (201, 2): 8,
        (202, 2): 5,
        (301, 1): 14,
        (302, 1): 8,
        (303, 1): 8,
        (304, 1): 7,
        (305, 1): 6,
        (401, 3): 10,
        (401, 2): 4,
        (402, 2): 8,
        (403, 2): 4,
        (403, 4): 4,
        (501, 1): 6,
        (501, 3): 3,
        (501, 5): 3,
        (502, 1): 6,
        (502, 3): 3,
        (502, 5): 3,
        (503, 2): 5,
        (503, 8): 3,
        (503, 4): 3,
        (504, 1): 6,
        (504, 2): 5,
        (504, 5): 5,
        (504, 6): 4,
        (504, 8): 3,
        (505, 5): 4,
        (505, 4): 3,
        (506, 7): 6,
        (506, 6): 3,
        (601, 1): 3,
        (602, 6): 3,
        (603, 6): 3,
        (701, 6): 3,
        (702, 6): 3,
    }
    return mapa[(id_conta, id_cc)]  # Soma por mês = 213; ajustado nos meses finais para fechar 5.000


def gerar_lancamentos(rng: random.Random, metas_anuais: dict) -> list[dict]:
    celulas_mensais = []
    for ano, chave in ((2024, "real_2024"), (2025, "real_2025")):
        for id_conta, id_cc, total_anual in metas_anuais[chave]:
            pesos = pesos_mensais_item(ano, "real", id_conta, id_cc)
            valores_mes = distribuir_com_ajuste(total_anual, pesos)
            for mes, val_mes in enumerate(valores_mes, start=1):
                celulas_mensais.append((ano, mes, id_conta, id_cc, val_mes, qtd_lancamentos_item(id_conta, id_cc)))

    # Ajusta a quantidade total de lançamentos para exatamente 5.000
    total_atual = sum(c[5] for c in celulas_mensais)
    excesso = total_atual - 5000
    for idx in range(len(celulas_mensais)):
        if excesso <= 0:
            break
        ano, mes, id_conta, id_cc, val_mes, k = celulas_mensais[idx]
        if k > 6:
            celulas_mensais[idx] = (ano, mes, id_conta, id_cc, val_mes, k - 1)
            excesso -= 1

    brutos = []
    seq_doc = 10000
    for ano, mes, id_conta, id_cc, val_mes, k in celulas_mensais:
        ult_dia = ultimo_dia_mes(ano, mes).day
        pesos_k = [rng.uniform(0.65, 1.35) for _ in range(k)]
        partes = distribuir_com_ajuste(val_mes, pesos_k)
        hist_base, prefixo_doc = HISTORICOS_POR_CONTA[id_conta]
        for p in partes:
            seq_doc += 1
            dia = rng.randint(1, ult_dia)
            data_lanc = dt.date(ano, mes, dia)
            brutos.append({
                "data": data_lanc,
                "id_conta": id_conta,
                "id_cc": id_cc,
                "valor": p,
                "historico": f"{hist_base} ({NOMES_MES[mes - 1]}/{ano})",
                "documento": f"{prefixo_doc}-{seq_doc}",
            })

    brutos.sort(key=lambda x: (x["data"], x["id_conta"], x["id_cc"], x["documento"]))
    for idx, item in enumerate(brutos, start=1):
        item["id_lancamento"] = idx

    return [
        {
            "id_lancamento": item["id_lancamento"],
            "data": item["data"],
            "id_conta": item["id_conta"],
            "id_cc": item["id_cc"],
            "valor": item["valor"],
            "historico": item["historico"],
            "documento": item["documento"],
        }
        for item in brutos
    ]


def gerar_listas_parceiros() -> tuple[list[str], list[str]]:
    clientes = [CLIENTE_GRANDE_ATRASO]
    for p in PREFIXOS_CLIENTES:
        for s in SUFIXOS_CLIENTES:
            clientes.append(f"{p} {s}")
    fornecedores = []
    for p in PREFIXOS_FORNECEDORES:
        for s in SUFIXOS_FORNECEDORES:
            fornecedores.append(f"{p} {s}")
    return clientes, fornecedores


def status_na_referencia(vencimento: dt.date, pagamento: dt.date | None) -> str:
    if pagamento is not None and pagamento <= DATA_REF:
        return "Pago"
    if vencimento < DATA_REF:
        return "Vencido"
    return "Em aberto"


def gerar_titulos(rng: random.Random) -> list[dict]:
    clientes, fornecedores = gerar_listas_parceiros()
    clientes_normais = [c for c in clientes if c != CLIENTE_GRANDE_ATRASO]
    titulos: list[dict] = []

    def adicionar_lote(
        qtd: int,
        tipo: str,
        valor_total: float,
        emissao_ini: dt.date,
        emissao_fim: dt.date,
        venc_ini: dt.date,
        venc_fim: dt.date,
        pag_ini: dt.date | None,
        pag_fim: dt.date | None,
        parceiro_fixo: str | None = None,
    ) -> None:
        pesos = [rng.uniform(0.7, 1.3) for _ in range(qtd)]
        valores = distribuir_com_ajuste(valor_total, pesos)
        dias_em = max(0, (emissao_fim - emissao_ini).days)
        dias_vc = max(0, (venc_fim - venc_ini).days)
        for v in valores:
            em = emissao_ini + dt.timedelta(days=rng.randint(0, dias_em))
            vc = venc_ini + dt.timedelta(days=rng.randint(0, dias_vc))
            if vc < em:
                vc = em + dt.timedelta(days=15)
            pg = None
            if pag_ini is not None and pag_fim is not None:
                dias_pg = max(0, (pag_fim - pag_ini).days)
                pg = pag_ini + dt.timedelta(days=rng.randint(0, dias_pg))
            if parceiro_fixo:
                parc = parceiro_fixo
            elif tipo == "Receber":
                parc = rng.choice(clientes_normais)
            else:
                parc = rng.choice(fornecedores)
            titulos.append({
                "tipo": tipo,
                "parceiro": parc,
                "emissao": em,
                "vencimento": vc,
                "pagamento": pg,
                "valor": v,
                "status": status_na_referencia(vc, pg),
            })

    # 1. Carteira em aberto em 2025-12-31 (total = R$ 7.970.000,00; vencidos >30d = R$ 270.000,00 => 3,39%)
    # Aging em 2025-12-31:
    # - A vencer (> 2025-12-31): R$ 7.200.000,00
    adicionar_lote(
        20, "Receber", 2_600_000.00,
        dt.date(2025, 11, 5), dt.date(2025, 11, 28),
        dt.date(2026, 1, 5), dt.date(2026, 1, 28),
        None, None,
    )
    adicionar_lote(
        35, "Receber", 4_600_000.00,
        dt.date(2025, 12, 1), dt.date(2025, 12, 30),
        dt.date(2026, 1, 10), dt.date(2026, 2, 25),
        None, None,
    )
    # - Vencidos 1-30 dias (2025-12-01 a 2025-12-30): R$ 500.000,00
    adicionar_lote(
        12, "Receber", 500_000.00,
        dt.date(2025, 11, 1), dt.date(2025, 11, 25),
        dt.date(2025, 12, 3), dt.date(2025, 12, 27),
        None, None,
    )
    # - Vencidos 31-60 dias (2025-11-01 a 2025-11-30): R$ 150.000,00 (concentrado no cliente grande)
    adicionar_lote(
        4, "Receber", 115_000.00,
        dt.date(2025, 9, 10), dt.date(2025, 9, 25),
        dt.date(2025, 11, 5), dt.date(2025, 11, 24),
        None, None,
        parceiro_fixo=CLIENTE_GRANDE_ATRASO,
    )
    adicionar_lote(
        3, "Receber", 35_000.00,
        dt.date(2025, 9, 12), dt.date(2025, 9, 26),
        dt.date(2025, 11, 6), dt.date(2025, 11, 25),
        None, None,
    )
    # - Vencidos 61-90 dias (2025-10-02 a 2025-10-31): R$ 70.000,00 (concentrado no cliente grande)
    adicionar_lote(
        3, "Receber", 55_000.00,
        dt.date(2025, 8, 10), dt.date(2025, 8, 25),
        dt.date(2025, 10, 6), dt.date(2025, 10, 22),
        None, None,
        parceiro_fixo=CLIENTE_GRANDE_ATRASO,
    )
    adicionar_lote(
        2, "Receber", 15_000.00,
        dt.date(2025, 8, 12), dt.date(2025, 8, 26),
        dt.date(2025, 10, 8), dt.date(2025, 10, 24),
        None, None,
    )
    # - Vencidos +90 dias (<= 2025-10-01): R$ 50.000,00 (cliente grande que atrasa desde jul/2025)
    adicionar_lote(
        4, "Receber", 50_000.00,
        dt.date(2025, 5, 8), dt.date(2025, 5, 22),
        dt.date(2025, 6, 10), dt.date(2025, 6, 20),
        None, None,
        parceiro_fixo=CLIENTE_GRANDE_ATRASO,
    )

    # 2. Títulos vencidos >30 dias no fim de cada mês m (2024-12 a 2025-11) e pagos no mês m+1
    datas_fim_mes = [dt.date(2024, 12, 31)] + [ultimo_dia_mes(2025, m) for m in range(1, 12)]
    taxas_alvo = {
        dt.date(2024, 12, 31): 0.0230,
        dt.date(2025, 1, 31): 0.0200,
        dt.date(2025, 2, 28): 0.0203,
        dt.date(2025, 3, 31): 0.0210,
        dt.date(2025, 4, 30): 0.0220,
        dt.date(2025, 5, 31): 0.0230,
        dt.date(2025, 6, 30): 0.0240,
        dt.date(2025, 7, 31): 0.0280,
        dt.date(2025, 8, 31): 0.0310,
        dt.date(2025, 9, 30): 0.0330,
        dt.date(2025, 10, 31): 0.0336,
        dt.date(2025, 11, 30): 0.0338,
    }
    vencidos_adicionais = {
        dt.date(2024, 12, 31): (150_000.00, None),
        dt.date(2025, 1, 31): (132_000.00, None),
        dt.date(2025, 2, 28): (135_000.00, None),
        dt.date(2025, 3, 31): (142_000.00, None),
        dt.date(2025, 4, 30): (150_000.00, None),
        dt.date(2025, 5, 31): (158_000.00, None),
        dt.date(2025, 6, 30): (166_000.00, None),
        dt.date(2025, 7, 31): (148_000.00, CLIENTE_GRANDE_ATRASO),
        dt.date(2025, 8, 31): (172_000.00, CLIENTE_GRANDE_ATRASO),
        dt.date(2025, 9, 30): (190_000.00, CLIENTE_GRANDE_ATRASO),
        dt.date(2025, 10, 31): (198_000.00, CLIENTE_GRANDE_ATRASO),
        dt.date(2025, 11, 30): (130_000.00, CLIENTE_GRANDE_ATRASO),
    }

    for d_ref in datas_fim_mes:
        val_venc, parc_esp = vencidos_adicionais[d_ref]
        # Mês anterior a d_ref
        primeiro_mes_atual = dt.date(d_ref.year, d_ref.month, 1)
        ult_mes_ant = primeiro_mes_atual - dt.timedelta(days=1)
        ano_ant, mes_ant = ult_mes_ant.year, ult_mes_ant.month
        # Mês seguinte a d_ref
        prox_mes = d_ref + dt.timedelta(days=1)
        ano_prox, mes_prox = prox_mes.year, prox_mes.month
        adicionar_lote(
            4, "Receber", val_venc,
            dt.date(ano_ant, mes_ant, 2), dt.date(ano_ant, mes_ant, 8),
            dt.date(ano_ant, mes_ant, 10), dt.date(ano_ant, mes_ant, 18),
            dt.date(ano_prox, mes_prox, 5), dt.date(ano_prox, mes_prox, 20),
            parceiro_fixo=parc_esp,
        )

    # 3. Para cada fim de mês d_ref (2024-12 a 2025-11), adiciona carteira a vencer emitida no próprio mês
    # e paga no mês seguinte, calibrando o total aberto para atingir exatamente taxas_alvo[d_ref].
    for d_ref in datas_fim_mes:
        abertos_existentes = [
            t for t in titulos
            if t["tipo"] == "Receber"
            and t["emissao"] <= d_ref
            and (t["pagamento"] is None or t["pagamento"] > d_ref)
        ]
        venc30_existentes = [
            t for t in abertos_existentes
            if (d_ref - t["vencimento"]).days > 30
        ]
        soma_venc30 = round(sum(t["valor"] for t in venc30_existentes), 2)
        soma_abertos = round(sum(t["valor"] for t in abertos_existentes), 2)
        carteira_alvo = round(soma_venc30 / taxas_alvo[d_ref], 2)
        complemento = round(carteira_alvo - soma_abertos, 2)

        prox_mes = d_ref + dt.timedelta(days=1)
        ano_prox, mes_prox = prox_mes.year, prox_mes.month
        adicionar_lote(
            32, "Receber", complemento,
            dt.date(d_ref.year, d_ref.month, 2), dt.date(d_ref.year, d_ref.month, min(26, d_ref.day - 1)),
            dt.date(ano_prox, mes_prox, 5), dt.date(ano_prox, mes_prox, 24),
            dt.date(ano_prox, mes_prox, 5), dt.date(ano_prox, mes_prox, 24),
        )

    # 4. Histórico de títulos a Receber emitidos e liquidados entre jan/2024 e nov/2024
    for mes in range(1, 11):
        adicionar_lote(
            28, "Receber", 2_850_000.00,
            dt.date(2024, mes, 2), dt.date(2024, mes, 25),
            dt.date(2024, mes + 1, 5), dt.date(2024, mes + 1, 25),
            dt.date(2024, mes + 1, 5), dt.date(2024, mes + 1, 25),
        )

    # 5. Títulos a Pagar (fornecedores, impostos, folha e utilidades) ao longo de 2024 e 2025
    # Total de títulos = 1.200
    faltam_pagar = 1200 - len(titulos)
    pagar_abertos = 25
    pagar_pagos = faltam_pagar - pagar_abertos

    for idx in range(pagar_pagos):
        mes_global = idx % 23  # 0..22 (jan/2024 a nov/2025)
        ano = 2024 + (mes_global // 12)
        mes = (mes_global % 12) + 1
        ult_d = ultimo_dia_mes(ano, mes).day
        em = dt.date(ano, mes, rng.randint(1, min(25, ult_d)))
        vc = em + dt.timedelta(days=rng.randint(15, 35))
        if vc > dt.date(2025, 12, 20):
            vc = dt.date(2025, 12, 20)
        pg = vc - dt.timedelta(days=rng.randint(0, 2))
        val = round(rng.uniform(12_000.0, 95_000.0), 2)
        titulos.append({
            "tipo": "Pagar",
            "parceiro": rng.choice(fornecedores),
            "emissao": em,
            "vencimento": vc,
            "pagamento": pg,
            "valor": val,
            "status": status_na_referencia(vc, pg),
        })

    # Títulos a Pagar em aberto em 2025-12-31
    adicionar_lote(
        pagar_abertos, "Pagar", 1_450_000.00,
        dt.date(2025, 12, 2), dt.date(2025, 12, 29),
        dt.date(2026, 1, 5), dt.date(2026, 1, 28),
        None, None,
    )

    titulos.sort(key=lambda x: (x["emissao"], x["vencimento"], x["tipo"], x["parceiro"]))
    saida = []
    for idx, t in enumerate(titulos, start=1):
        saida.append({
            "id_titulo": idx,
            "tipo": t["tipo"],
            "parceiro": t["parceiro"],
            "emissao": t["emissao"],
            "vencimento": t["vencimento"],
            "pagamento": t["pagamento"],
            "valor": t["valor"],
            "status": t["status"],
        })
    return saida


def calcular_dre_completa(soma_por_linha: dict[str, float]) -> dict[str, float]:
    rb = round(soma_por_linha.get("Receita Bruta", 0.0), 2)
    ded = round(soma_por_linha.get("(−) Deduções", 0.0), 2)
    rl = round(rb + ded, 2)
    cmv = round(soma_por_linha.get("(−) CMV", 0.0), 2)
    lb = round(rl + cmv, 2)
    dv = round(soma_por_linha.get("(−) Despesas de Venda", 0.0), 2)
    df = round(soma_por_linha.get("(−) Despesas Fixas", 0.0), 2)
    ebitda = round(lb + dv + df, 2)
    dep_fin = round(soma_por_linha.get("(−) Depreciação e Financeiro", 0.0), 2)
    ir = round(soma_por_linha.get("(−) IR/CSLL", 0.0), 2)
    ll = round(ebitda + dep_fin + ir, 2)
    return {
        "Receita Bruta": rb,
        "(−) Deduções": ded,
        "Receita Líquida": rl,
        "(−) CMV": cmv,
        "Lucro Bruto": lb,
        "(−) Despesas de Venda": dv,
        "(−) Despesas Fixas": df,
        "EBITDA": ebitda,
        "(−) Depreciação e Financeiro": dep_fin,
        "(−) IR/CSLL": ir,
        "Lucro Líquido": ll,
    }


def calcular_inadimplencia_em(titulos: list[dict], d_ref: dt.date) -> dict:
    abertos = [
        t for t in titulos
        if t["tipo"] == "Receber"
        and t["emissao"] <= d_ref
        and (t["pagamento"] is None or t["pagamento"] > d_ref)
    ]
    aging = {
        "A vencer": 0.0,
        "1–30 dias": 0.0,
        "31–60 dias": 0.0,
        "61–90 dias": 0.0,
        "+90 dias": 0.0,
    }
    for t in abertos:
        atraso = (d_ref - t["vencimento"]).days
        if atraso <= 0:
            aging["A vencer"] = round(aging["A vencer"] + t["valor"], 2)
        elif atraso <= 30:
            aging["1–30 dias"] = round(aging["1–30 dias"] + t["valor"], 2)
        elif atraso <= 60:
            aging["31–60 dias"] = round(aging["31–60 dias"] + t["valor"], 2)
        elif atraso <= 90:
            aging["61–90 dias"] = round(aging["61–90 dias"] + t["valor"], 2)
        else:
            aging["+90 dias"] = round(aging["+90 dias"] + t["valor"], 2)

    carteira = round(sum(aging.values()), 2)
    venc_30 = round(aging["31–60 dias"] + aging["61–90 dias"] + aging["+90 dias"], 2)
    pct = round(100.0 * venc_30 / carteira, 2) if carteira else 0.0
    return {
        "carteira_aberta": carteira,
        "vencidos_mais_30_dias": venc_30,
        "inadimplencia_pct": pct,
        "aging": aging,
    }


def construir_gabarito(
    calendario: list[dict],
    centros: list[dict],
    contas: list[dict],
    lancamentos: list[dict],
    orcamento: list[dict],
    titulos: list[dict],
) -> dict:
    mapa_conta = {c["id_conta"]: c for c in contas}
    mapa_cc = {c["id_cc"]: c["centro_custo"] for c in centros}

    soma_linha_2024: dict[str, float] = defaultdict(float)
    soma_linha_2025: dict[str, float] = defaultdict(float)
    soma_linha_orc_2025: dict[str, float] = defaultdict(float)

    soma_conta_real_2025: dict[str, float] = defaultdict(float)
    soma_conta_orc_2025: dict[str, float] = defaultdict(float)

    rec_liq_mensal_2025: dict[str, float] = defaultdict(float)
    rec_liq_mensal_2024: dict[str, float] = defaultdict(float)
    cmv_mensal_2025: dict[str, float] = defaultdict(float)

    desp_cc_2025: dict[str, float] = defaultdict(float)
    energia_prod_mensal_2025: dict[str, float] = defaultdict(float)

    for l in lancamentos:
        ano = l["data"].year
        mes_str = f"{ano:04d}-{l['data'].month:02d}"
        info_c = mapa_conta[l["id_conta"]]
        linha = info_c["linha_dre"]
        nome_conta = info_c["conta"]
        nome_cc = mapa_cc[l["id_cc"]]
        val = l["valor"]

        if ano == 2024:
            soma_linha_2024[linha] = round(soma_linha_2024[linha] + val, 2)
            if linha in ("Receita Bruta", "(−) Deduções"):
                rec_liq_mensal_2024[mes_str] = round(rec_liq_mensal_2024[mes_str] + val, 2)
        elif ano == 2025:
            soma_linha_2025[linha] = round(soma_linha_2025[linha] + val, 2)
            soma_conta_real_2025[nome_conta] = round(soma_conta_real_2025[nome_conta] + val, 2)
            if linha in ("Receita Bruta", "(−) Deduções"):
                rec_liq_mensal_2025[mes_str] = round(rec_liq_mensal_2025[mes_str] + val, 2)
            if linha == "(−) CMV":
                cmv_mensal_2025[mes_str] = round(cmv_mensal_2025[mes_str] + val, 2)
            if linha in ("(−) Despesas de Venda", "(−) Despesas Fixas"):
                desp_cc_2025[nome_cc] = round(desp_cc_2025[nome_cc] + abs(val), 2)
            if l["id_conta"] == 501 and l["id_cc"] == 1:
                energia_prod_mensal_2025[mes_str] = round(energia_prod_mensal_2025[mes_str] + abs(val), 2)

    for o in orcamento:
        info_c = mapa_conta[o["id_conta"]]
        linha = info_c["linha_dre"]
        nome_conta = info_c["conta"]
        val = o["valor_orcado"]
        soma_linha_orc_2025[linha] = round(soma_linha_orc_2025[linha] + val, 2)
        soma_conta_orc_2025[nome_conta] = round(soma_conta_orc_2025[nome_conta] + val, 2)

    dre_2024 = calcular_dre_completa(soma_linha_2024)
    dre_2025 = calcular_dre_completa(soma_linha_2025)
    dre_orc_2025 = calcular_dre_completa(soma_linha_orc_2025)

    desvios_por_conta_2025 = {}
    desvios_detalhe_2025 = {}
    for c in contas:
        nome_c = c["conta"]
        v_real = round(soma_conta_real_2025.get(nome_c, 0.0), 2)
        v_orc = round(soma_conta_orc_2025.get(nome_c, 0.0), 2)
        real_menos_orc = round(v_real - v_orc, 2)
        desvios_por_conta_2025[nome_c] = real_menos_orc
        desvios_detalhe_2025[nome_c] = {
            "real_2025": v_real,
            "orcado_2025": v_orc,
            "real_menos_orcado": real_menos_orc,
            "variacao_magnitude": round(abs(v_real) - abs(v_orc), 2),
        }

    mar_energia = energia_prod_mensal_2025["2025-03"]
    outros_energia = [v for k, v in energia_prod_mensal_2025.items() if k != "2025-03"]
    media_outros_energia = round(sum(outros_energia) / len(outros_energia), 2)
    estouro_energia_pct = round(100.0 * (mar_energia / media_outros_energia - 1.0), 2)

    inad_2024_12 = calcular_inadimplencia_em(titulos, dt.date(2024, 12, 31))
    inad_2025_12 = calcular_inadimplencia_em(titulos, DATA_REF)
    serie_inad_2025 = {}
    for m in range(1, 13):
        d_m = ultimo_dia_mes(2025, m)
        serie_inad_2025[f"2025-{m:02d}"] = calcular_inadimplencia_em(titulos, d_m)["inadimplencia_pct"]

    rl_jan_fev = rec_liq_mensal_2025["2025-01"] + rec_liq_mensal_2025["2025-02"]
    cmv_jan_fev = cmv_mensal_2025["2025-01"] + cmv_mensal_2025["2025-02"]
    mb_jan_fev = round(100.0 * (rl_jan_fev + cmv_jan_fev) / rl_jan_fev, 2)

    rl_mar_dez = sum(rec_liq_mensal_2025[f"2025-{m:02d}"] for m in range(3, 13))
    cmv_mar_dez = sum(cmv_mensal_2025[f"2025-{m:02d}"] for m in range(3, 13))
    mb_mar_dez = round(100.0 * (rl_mar_dez + cmv_mar_dez) / rl_mar_dez, 2)

    ordem_cc = [nome for _, nome in CENTROS_CUSTO]
    despesas_cc_ordenadas = {nome: round(desp_cc_2025[nome], 2) for nome in ordem_cc}

    return {
        "empresa": "Norte Embalagens",
        "semente": SEMENTE,
        "periodo": {
            "inicio": DATA_INICIO.isoformat(),
            "fim": DATA_FIM.isoformat(),
            "data_referencia": DATA_REF.isoformat(),
        },
        "contagem_linhas": {
            "dCalendario": len(calendario),
            "dCentroCusto": len(centros),
            "dPlanoContas": len(contas),
            "fLancamentos": len(lancamentos),
            "fOrcamento": len(orcamento),
            "fTitulos": len(titulos),
        },
        "totais_linha_dre": {
            "real_2024": dre_2024,
            "real_2025": dre_2025,
            "orcado_2025": dre_orc_2025,
        },
        "margem_bruta_pct": {
            "2024": round(100.0 * dre_2024["Lucro Bruto"] / dre_2024["Receita Líquida"], 2),
            "2025": round(100.0 * dre_2025["Lucro Bruto"] / dre_2025["Receita Líquida"], 2),
            "jan_fev_2025": mb_jan_fev,
            "mar_dez_2025": mb_mar_dez,
        },
        "receita_liquida_mensal_2025": {f"2025-{m:02d}": rec_liq_mensal_2025[f"2025-{m:02d}"] for m in range(1, 13)},
        "receita_liquida_mensal_2024": {f"2024-{m:02d}": rec_liq_mensal_2024[f"2024-{m:02d}"] for m in range(1, 13)},
        "despesas_por_centro_custo_2025": despesas_cc_ordenadas,
        "desvios_por_conta_2025": desvios_por_conta_2025,
        "desvios_por_conta_2025_detalhe": desvios_detalhe_2025,
        "estouro_energia_2025": {
            "mar_2025_producao": mar_energia,
            "media_demais_meses_producao": media_outros_energia,
            "acima_do_padrao_pct": estouro_energia_pct,
            "desvio_anual_energia_eletrica": desvios_detalhe_2025["Energia elétrica"]["variacao_magnitude"],
        },
        "aging_recebiveis_2025_12_31": inad_2025_12["aging"],
        "carteira_receber_aberta_2025_12_31": inad_2025_12["carteira_aberta"],
        "vencidos_mais_30_dias_2025_12_31": inad_2025_12["vencidos_mais_30_dias"],
        "inadimplencia_2025_12_31_pct": inad_2025_12["inadimplencia_pct"],
        "inadimplencia_2024_12_31_pct": inad_2024_12["inadimplencia_pct"],
        "inadimplencia_mensal_2025_pct": serie_inad_2025,
    }


def formatar_valor_csv(val: object) -> str:
    if val is None:
        return ""
    if isinstance(val, dt.date):
        return val.isoformat()
    if isinstance(val, float):
        return f"{val:.2f}"
    return str(val)


def salvar_csv(caminho: str, linhas: list[dict], colunas: list[str]) -> None:
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f, delimiter=";", lineterminator="\n")
        writer.writerow(colunas)
        for item in linhas:
            writer.writerow([formatar_valor_csv(item[c]) for c in colunas])


def salvar_xlsx_deterministico(caminho: str, abas: list[tuple[str, list[dict], list[str]]]) -> None:
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    data_fixa = dt.datetime(2025, 12, 31, 0, 0, 0)
    wb.properties.created = data_fixa
    wb.properties.modified = data_fixa
    wb.properties.creator = "Norte Embalagens - Gerador Sintético"

    for nome_aba, linhas, colunas in abas:
        ws = wb.create_sheet(title=nome_aba)
        ws.append(colunas)
        for item in linhas:
            ws.append([item[c] for c in colunas])
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                if isinstance(cell.value, dt.date):
                    cell.number_format = "yyyy-mm-dd"
                elif isinstance(cell.value, float):
                    cell.number_format = "#,##0.00"

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)

    # Normaliza metadados de timestamp do arquivo ZIP (.xlsx) e docProps/core.xml para reprodutibilidade byte a byte
    import re as _re
    with zipfile.ZipFile(buf, "r") as zin, zipfile.ZipFile(caminho, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in sorted(zin.infolist(), key=lambda x: x.filename):
            dados = zin.read(info.filename)
            if info.filename == "docProps/core.xml":
                dados = _re.sub(
                    rb"(<dcterms:(?:created|modified)[^>]*>)[^<]+(</dcterms:(?:created|modified)>)",
                    rb"\g<1>2025-12-31T00:00:00Z\g<2>",
                    dados,
                )
            novo_info = zipfile.ZipInfo(filename=info.filename, date_time=TIMESTAMP_ZIP)
            novo_info.compress_type = zipfile.ZIP_DEFLATED
            novo_info.external_attr = info.external_attr
            zout.writestr(novo_info, dados)


def main() -> None:
    pasta_saida = os.path.dirname(os.path.abspath(__file__))
    pasta_csv = os.path.join(pasta_saida, "csv")
    os.makedirs(pasta_csv, exist_ok=True)

    rng = random.Random(SEMENTE)
    metas_anuais = construir_metas_anuais()

    d_calendario = gerar_calendario()
    d_centro_custo = gerar_centros_custo()
    d_plano_contas = gerar_plano_contas()
    f_orcamento = gerar_orcamento(metas_anuais)
    f_lancamentos = gerar_lancamentos(rng, metas_anuais)
    f_titulos = gerar_titulos(rng)

    tabelas = [
        ("fLancamentos", f_lancamentos, ["id_lancamento", "data", "id_conta", "id_cc", "valor", "historico", "documento"]),
        ("fTitulos", f_titulos, ["id_titulo", "tipo", "parceiro", "emissao", "vencimento", "pagamento", "valor", "status"]),
        ("dPlanoContas", d_plano_contas, ["id_conta", "conta", "grupo_dre", "linha_dre", "ordem", "natureza", "sinal"]),
        ("dCentroCusto", d_centro_custo, ["id_cc", "centro_custo"]),
        ("dCalendario", d_calendario, ["data", "ano", "trimestre", "mes", "nome_mes", "ano_mes", "dia_semana"]),
    ]
    aba_orcamento = [
        ("fOrcamento", f_orcamento, ["ano_mes", "id_conta", "id_cc", "valor_orcado"]),
    ]

    salvar_xlsx_deterministico(os.path.join(pasta_saida, "base_financeira_erp.xlsx"), tabelas)
    salvar_xlsx_deterministico(os.path.join(pasta_saida, "orcamento_anual.xlsx"), aba_orcamento)

    for nome, linhas, cols in tabelas + aba_orcamento:
        salvar_csv(os.path.join(pasta_csv, f"{nome}.csv"), linhas, cols)

    gabarito = construir_gabarito(
        d_calendario, d_centro_custo, d_plano_contas, f_lancamentos, f_orcamento, f_titulos
    )
    caminho_gabarito = os.path.join(pasta_saida, "gabarito.json")
    with open(caminho_gabarito, "w", encoding="utf-8", newline="\n") as f:
        json.dump(gabarito, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print("Dados financeiros gerados com sucesso em:", pasta_saida)


if __name__ == "__main__":
    main()
