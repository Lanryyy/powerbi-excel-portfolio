"""Gerador determinístico de dados sintéticos do Projeto 2 (Comercial, CRM e Estoque).

Empresa fictícia: Vértice Distribuidora (alimentos, higiene, descartáveis e papelaria).
Período: 2024-01-01 a 2025-12-31 (24 meses fechados).
Semente fixa: random.Random(20251231). Sem relógio do sistema ou rede.
Saídas: base_comercial_crm.xlsx, csv/*.csv, gabarito.json.
"""
from __future__ import annotations

import csv
import datetime as dt
import io
import json
import math
import os
import random
import re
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

# 12 Vendedores em 4 regionais
VENDEDORES_DEF = [
    (1, "Rafael Torres", "Sudeste"),
    (2, "Camila Duarte", "Sudeste"),
    (3, "Lucas Ferraz", "Sudeste"),
    (4, "Mariana Souza", "Sul"),
    (5, "Thiago Pires", "Sul"),
    (6, "Gustavo Teixeira", "Sul"),
    (7, "Juliana Costa", "Nordeste"),
    (8, "Diego Moura", "Nordeste"),
    (9, "André Barros", "Nordeste"),
    (10, "Patrícia Lima", "Norte"),
    (11, "Fernanda Rocha", "Norte"),
    (12, "Larissa Nunes", "Norte"),
]

# Vendas 2025 alvo por vendedor para atingir regionais e atingimentos
VENDAS_ALVO_2025 = {
    1: 2_400_000.0,
    2: 5_200_000.0,
    3: 5_300_000.0,
    4: 2_800_000.0,
    5: 2_700_000.0,
    6: 2_600_000.0,
    7: 2_400_000.0,
    8: 2_100_000.0,
    9: 2_200_000.0,
    10: 1_550_000.0,
    11: 1_700_000.0,
    12: 1_450_000.0,
}

ALVO_ATINGIMENTO_2025 = {
    1: 1.29,
    2: 1.08,
    3: 1.03,
    4: 0.99,
    5: 0.96,
    6: 0.94,
    7: 0.92,
    8: 0.88,
    9: 0.91,
    10: 0.81,
    11: 0.85,
    12: 0.79,
}

DELTA_AT = 0.0082

UFS_POR_REGIAO = {
    "Sudeste": ["SP", "RJ", "MG", "ES"],
    "Sul": ["PR", "SC", "RS"],
    "Nordeste": ["BA", "PE", "CE", "RN", "PB", "AL", "SE", "PI", "MA"],
    "Norte": ["AM", "PA", "RO", "TO", "AC", "AP", "RR"],
}

SEGMENTOS = ["Mercado", "Padaria", "Restaurante", "Atacarejo", "Conveniência", "Escola"]
CANAIS_ORIGEM = ["Indicação", "Site", "Feiras", "Prospecção ativa"]

METAS_MENSAIS_2025 = [
    2_200_000.0, 2_100_000.0, 2_400_000.0, 2_500_000.0,
    2_600_000.0, 2_600_000.0, 2_700_000.0, 2_700_000.0,
    2_800_000.0, 3_000_000.0, 3_200_000.0, 3_600_000.0,
]

METAS_MENSAIS_2024 = [round(29.1 * m / 32.4, 2) for m in METAS_MENSAIS_2025]
METAS_MENSAIS_2024[0] = round(METAS_MENSAIS_2024[0] + (29_100_000.0 - sum(METAS_MENSAIS_2024)), 2)

PEDIDOS_2025_ALVO = 7860
PEDIDOS_2024_ALVO = 7060

PREFIXOS_CLIENTES = [
    "Mercadinho", "Empório", "Panificadora", "Supermercado", "Padaria", "Restaurante",
    "Atacado", "Mercearia", "Comercial", "Distribuidora", "Cantina", "Colégio",
    "Conveniência", "Casa de Pães", "Lanchonete", "Armazém", "Minimercado", "Pastelaria",
    "Pizzaria", "Buffet", "Empório Gourmet", "Quitanda", "Hortifruti", "Center Pão",
    "Bar e Lanches", "Grill Express", "Cafeteria", "Churrascaria", "Doceria", "Express Alimentos",
]

NOMES_MEIO_CLIENTES = [
    "Boa Vista", "Sol Nascente", "Estrela do Sul", "Novo Horizonte", "Vale Encantado",
    "Alvorada", "Serra Azul", "Três Irmãos", "Ponto Certo", "Primavera",
    "União", "Progresso", "Vila Rica", "Central", "Santa Fé",
    "Bela Vista", "Santa Clara", "Monte Verde", "Cristal", "Real",
    "Luar", "Vanguarda", "Estrela da Manhã", "Esperança", "Flor de Minas",
    "Cruzeiro do Sul", "Mar Azul", "Campestre", "Terra Santa", "Norte Sul",
    "Oásis", "Soberano", "Imperial", "Pioneiro", "Litoral",
    "Planalto", "Tropical", "Pérola", "Aliança", "Continental",
]

SUFIXOS_CLIENTES = ["Ltda", "S.A.", "Me", "Epp"]


# custo ÷ preço de tabela por categoria (margens naturais distintas) e fator global calibrado para a margem de 2024 (25,7%)
RAZAO_CUSTO = {
    "Bebidas": 0.80, "Mercearia": 0.76, "Higiene e Limpeza": 0.64, "Laticínios": 0.78,
    "Congelados": 0.72, "Descartáveis": 0.68, "Papelaria": 0.66, "Utilidades": 0.70,
}
K_CUSTO = 0.9365
# desconto de Higiene e Limpeza: 5% em 2024; em 2025 sobe de 6% (jan) até DESC_HIGIENE_DEZ (dez), calibrado para a margem de 2025 (24,8%)
DESC_HIGIENE_DEZ = 0.21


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
            "ano_mes": f"{atual.year}-{atual.month:02d}",
            "dia_semana": DIAS_SEMANA[atual.weekday()],
        })
        atual += dt.timedelta(days=1)
    return linhas


def gerar_vendedores() -> list[dict]:
    return [
        {"id_vendedor": v[0], "vendedor": v[1], "regional": v[2]}
        for v in VENDEDORES_DEF
    ]


def construir_catalogo_produtos() -> list[dict]:
    cats_itens = {
        "Bebidas": [
            ("Suco de uva integral 1 L", 8.50, 13.00),
            ("Água mineral sem gás 500 mL", 0.90, 1.80),
            ("Água mineral com gás 500 mL", 1.10, 2.10),
            ("Refrigerante guaraná 2 L", 5.20, 8.50),
            ("Refrigerante cola 2 L", 5.60, 9.00),
            ("Refrigerante laranja 2 L", 4.80, 7.80),
            ("Refrigerante limão 2 L", 4.80, 7.80),
            ("Suco de laranja integral 1 L", 7.80, 12.00),
            ("Suco de maçã integral 1 L", 8.20, 12.50),
            ("Néctar de pêssego 1 L", 4.50, 7.20),
            ("Néctar de maracujá 1 L", 4.50, 7.20),
            ("Chá mate natural 1,5 L", 4.20, 6.80),
            ("Chá verde com limão 1 L", 4.60, 7.40),
            ("Energético tradicional 250 mL", 5.10, 8.90),
            ("Água de coco integral 1 L", 7.20, 11.50),
            ("Água de coco 200 mL", 2.20, 3.80),
            ("Isotônico limão 500 mL", 3.80, 6.20),
            ("Isotônico tangerina 500 mL", 3.80, 6.20),
            ("Cerveja puro malte 350 mL", 3.20, 5.50),
            ("Cerveja pilsen 350 mL", 2.60, 4.40),
            ("Cerveja sem álcool 350 mL", 3.40, 5.80),
            ("Vinho tinto de mesa 750 mL", 11.00, 18.00),
            ("Vinho branco de mesa 750 mL", 11.00, 18.00),
            ("Suco concentrado de caju 500 mL", 4.20, 6.90),
            ("Suco concentrado de maracujá 500 mL", 4.80, 7.90),
            ("Xarope de groselha 1 L", 6.80, 11.00),
            ("Bebida láctea de chocolate 200 mL", 1.80, 3.00),
            ("Bebida láctea de morango 200 mL", 1.80, 3.00),
            ("Café torrado e moído 500 g", 12.50, 19.00),
            ("Café solúvel tradicional 100 g", 8.20, 13.00),
            ("Café solúvel extraforte 100 g", 8.50, 13.50),
            ("Chá de camomila cx 10 sachês", 2.80, 4.50),
            ("Chá de hortelã cx 10 sachês", 2.80, 4.50),
        ],
        "Mercearia": [
            ("Arroz agulhinha tipo 1 5 kg", 18.00, 27.50),
            ("Arroz parboilizado 1 kg", 4.20, 6.50),
            ("Feijão carioca 1 kg", 5.80, 8.90),
            ("Feijão preto 1 kg", 6.20, 9.50),
            ("Açúcar refinado 1 kg", 3.20, 4.90),
            ("Açúcar cristal 1 kg", 2.90, 4.50),
            ("Açúcar mascavo 500 g", 3.80, 6.00),
            ("Óleo de soja 900 mL", 5.20, 7.80),
            ("Óleo de girassol 900 mL", 7.50, 11.80),
            ("Azeite de oliva extravirgem 500 mL", 22.00, 35.00),
            ("Farinha de trigo especial 1 kg", 3.60, 5.50),
            ("Farinha de mandioca torrada 500 g", 3.20, 5.00),
            ("Farinha de milho amarela 500 g", 2.60, 4.20),
            ("Macarrão espaguete 500 g", 2.80, 4.50),
            ("Macarrão parafuso 500 g", 2.80, 4.50),
            ("Macarrão penne 500 g", 3.20, 5.10),
            ("Macarrão instantâneo 85 g", 1.40, 2.30),
            ("Molho de tomate tradicional 300 g", 1.70, 2.80),
            ("Extrato de tomate 340 g", 2.80, 4.50),
            ("Maionese tradicional 500 g", 4.50, 7.20),
            ("Ketchup tradicional 400 g", 4.80, 7.80),
            ("Mostarda amarela 200 g", 3.20, 5.20),
            ("Milho verde em conserva 170 g", 2.40, 3.90),
            ("Ervilha em conserva 170 g", 2.30, 3.80),
            ("Sardinha em óleo 125 g", 3.80, 6.20),
            ("Atum ralado em óleo 140 g", 5.20, 8.50),
            ("Sal refinado 1 kg", 1.50, 2.50),
            ("Sal grosso para churrasco 1 kg", 1.80, 3.00),
            ("Vinagre de álcool 750 mL", 1.60, 2.60),
            ("Vinagre de maçã 750 mL", 2.40, 3.90),
            ("Biscoito água e sal 400 g", 3.60, 5.80),
            ("Biscoito cream cracker 400 g", 3.60, 5.80),
            ("Biscoito recheado chocolate 130 g", 1.90, 3.20),
            ("Biscoito recheado morango 130 g", 1.90, 3.20),
            ("Biscoito wafer chocolate 115 g", 2.20, 3.60),
            ("Achocolatado em pó 400 g", 5.10, 8.20),
            ("Leite em pó integral 400 g", 11.50, 18.00),
            ("Aveia em flocos finos 200 g", 2.80, 4.50),
            ("Gelatina em pó morango 20 g", 1.10, 1.90),
        ],
        "Higiene e Limpeza": [
            ("Detergente líquido neutro 500 mL", 1.80, 2.80),
            ("Detergente líquido maçã 500 mL", 1.80, 2.80),
            ("Detergente líquido limão 500 mL", 1.80, 2.80),
            ("Sabão em pó tradicional 1 kg", 7.80, 12.00),
            ("Sabão em pó ação total 2 kg", 14.50, 22.50),
            ("Lava-louças em pasta 500 g", 3.20, 5.00),
            ("Amaciante de roupas floral 2 L", 7.20, 11.50),
            ("Amaciante concentrado 500 mL", 6.80, 11.00),
            ("Desinfetante floral 1 L", 3.80, 6.00),
            ("Desinfetante pinho 1 L", 3.80, 6.00),
            ("Desinfetante lavanda 2 L", 6.50, 10.50),
            ("Água sanitária tradicional 2 L", 3.20, 5.20),
            ("Água sanitária perfumada 1 L", 2.40, 3.90),
            ("Limpador multiuso 500 mL", 3.40, 5.50),
            ("Limpador perfumado lavanda 1 L", 4.80, 7.80),
            ("Limpador para vidros 500 mL", 4.20, 6.80),
            ("Limpador desengordurante 500 mL", 4.60, 7.40),
            ("Esponja multiuso pct 3 un", 2.60, 4.20),
            ("Lã de aço pct 8 un", 2.20, 3.60),
            ("Sabonete suave 90 g", 1.40, 2.40),
            ("Sabonete líquido neutro 500 mL", 5.20, 8.50),
            ("Creme dental menta 90 g", 2.60, 4.20),
            ("Escova dental cerdas médias", 3.20, 5.50),
            ("Shampoo suave 350 mL", 6.50, 10.50),
            ("Condicionador suave 350 mL", 7.20, 11.50),
            ("Papel higiênico folha dupla 4 rolos", 5.40, 8.80),
        ],
        "Laticínios": [
            ("Iogurte natural 170 g", 2.80, 4.50),
            ("Leite integral 1 L", 3.60, 5.20),
            ("Queijo mussarela 500 g", 19.50, 28.00),
            ("Queijo prato fatiado 500 g", 20.00, 29.00),
            ("Queijo minas frescal 500 g", 15.50, 23.00),
            ("Queijo parmesão ralado 100 g", 5.20, 8.50),
            ("Queijo provolone 400 g", 18.00, 27.00),
            ("Requeijão cremoso 200 g", 5.60, 8.80),
            ("Manteiga de primeira qualidade 200 g", 7.50, 11.80),
            ("Manteiga sem sal 200 g", 7.80, 12.20),
            ("Margarina com sal 500 g", 4.50, 7.20),
            ("Creme de leite tradicional 200 g", 2.40, 3.90),
            ("Creme de leite leve 200 g", 2.60, 4.20),
            ("Leite condensado semidesnatado 395 g", 4.80, 7.80),
            ("Leite desnatado 1 L", 3.80, 5.50),
            ("Leite semidesnatado 1 L", 3.70, 5.40),
            ("Leite zero lactose 1 L", 4.50, 6.80),
            ("Iogurte morango 170 g", 2.80, 4.50),
            ("Iogurte grego tradicional 100 g", 3.20, 5.20),
            ("Iogurte grego frutas vermelhas 100 g", 3.40, 5.50),
            ("Bebida láctea fermentada 850 g", 4.80, 7.80),
            ("Sobremesa láctea chocolate 120 g", 2.40, 3.90),
            ("Queijo coalho espeto 400 g", 16.50, 25.00),
            ("Ricota fresca 400 g", 8.50, 13.50),
            ("Nata pasteurizada 300 g", 7.20, 11.50),
            ("Doce de leite tradicional 400 g", 6.80, 11.00),
            ("Iogurte líquido ameixa 850 g", 5.50, 8.90),
            ("Iogurte líquido morango 850 g", 5.50, 8.90),
            ("Leite fermentado pct 6 un", 4.50, 7.20),
            ("Queijo cheddar fatiado 150 g", 7.80, 12.50),
        ],
        "Congelados": [
            ("Hambúrguer bovino pct 672 g", 14.50, 22.50),
            ("Hambúrguer de frango pct 672 g", 12.50, 19.50),
            ("Batata palito congelada 2 kg", 18.00, 28.00),
            ("Batata rústica congelada 1,5 kg", 16.00, 25.00),
            ("Pizza de mussarela congelada 400 g", 10.50, 16.50),
            ("Pizza de calabresa congelada 400 g", 10.50, 16.50),
            ("Pizza quatro queijos congelada 400 g", 11.50, 18.00),
            ("Lasanha bolonhesa congelada 600 g", 11.00, 17.50),
            ("Lasanha quatro queijos 600 g", 11.50, 18.00),
            ("Pão de queijo tradicional congelado 1 kg", 13.50, 21.00),
            ("Pão de queijo coquetel congelado 1 kg", 14.00, 22.00),
            ("Nuggets de frango crocante 300 g", 7.20, 11.50),
            ("Empanado de frango 300 g", 6.80, 10.80),
            ("Filé de tilápia congelado 800 g", 26.00, 40.00),
            ("Camarão descascado cozido 400 g", 32.00, 50.00),
            ("Polpa de açaí congelada 1 kg", 15.00, 24.00),
            ("Polpa de morango congelada 400 g", 7.50, 12.00),
            ("Polpa de maracujá congelada 400 g", 7.80, 12.50),
            ("Legumes seletos congelados 500 g", 6.20, 9.80),
            ("Brócolis congelado 400 g", 6.80, 10.80),
            ("Ervilha congelada 400 g", 6.20, 9.80),
            ("Milho congelado 400 g", 5.80, 9.20),
            ("Almôndegas bovinas congeladas 500 g", 11.50, 18.00),
            ("Coxinha de frango coquetel congelada 1 kg", 14.50, 23.00),
            ("Quibe congelado 1 kg", 15.00, 24.00),
            ("Torta de frango congelada 500 g", 12.00, 19.00),
        ],
        "Descartáveis": [
            ("Copo descartável 200 mL", 3.20, 5.00),
            ("Copo descartável 50 mL para café", 1.80, 2.90),
            ("Copo descartável 300 mL", 4.20, 6.80),
            ("Prato descartável fundo 15 cm pct 50 un", 4.50, 7.20),
            ("Prato descartável raso 18 cm pct 50 un", 5.20, 8.20),
            ("Talher garfo descartável pct 50 un", 3.60, 5.80),
            ("Talher faca descartável pct 50 un", 3.60, 5.80),
            ("Guardanapo de papel folha simples pct 50 un", 1.60, 2.60),
            ("Guardanapo de papel folha dupla pct 50 un", 2.80, 4.50),
            ("Papel toalha interfolhado pct 1000 fls", 12.00, 19.00),
            ("Filme plástico pvc 30 m", 3.80, 6.20),
            ("Papel alumínio bobina 7,5 m", 4.20, 6.80),
        ],
        "Papelaria": [
            ("Caderno universitário", 11.50, 18.00),
            ("Papel sulfite A4 75 g pct 500 fls", 18.00, 28.00),
            ("Caneta esferográfica azul pct 50 un", 22.00, 35.00),
            ("Caneta esferográfica preta pct 50 un", 22.00, 35.00),
            ("Caneta esferográfica vermelha pct 50 un", 22.00, 35.00),
            ("Fita adesiva transparente 45 mm x 50 m", 4.50, 7.20),
            ("Fita crepe 18 mm x 50 m", 5.20, 8.20),
            ("Bloco auto-adesivo amarelo 76x76 mm", 3.80, 6.20),
            ("Grampo para grampeador 26/6 cx 5000 un", 4.80, 7.80),
            ("Clipes n 2/0 niquelados cx 100 un", 2.20, 3.60),
            ("Envelopes saco pardo A4 pct 100 un", 14.00, 22.00),
            ("Pasta polionda azul 20 mm", 3.50, 5.80),
            ("Marcador de texto fluorescente amarelo", 2.80, 4.50),
        ],
        "Utilidades": [
            ("Pano de chão alvejado 50x70 cm", 3.50, 5.50),
            ("Pano de prato atoalhado", 3.80, 6.00),
            ("Flanela para limpeza 30x40 cm", 2.40, 3.90),
            ("Vassoura de nylon tipo piaçava sem cabo", 6.50, 10.50),
            ("Vassoura de pelos sintéticos", 8.20, 13.00),
            ("Rodo plástico duplo 40 cm", 5.80, 9.20),
            ("Balde plástico graduado 10 L", 7.50, 12.00),
            ("Bacia plástica redonda 15 L", 9.20, 14.50),
            ("Pá de lixo plástica com cabo", 6.80, 11.00),
            ("Luva de látex amarela tam M", 3.80, 6.20),
            ("Luva de látex amarela tam G", 3.80, 6.20),
            ("Saco para lixo 30 L reforçado pct 20 un", 4.80, 7.80),
            ("Saco para lixo 50 L reforçado pct 20 un", 6.80, 11.00),
            ("Saco para lixo 100 L reforçado pct 20 un", 9.50, 15.00),
            ("Escova sanitária com suporte", 7.20, 11.50),
            ("Escova de limpeza multiuso", 4.20, 6.80),
            ("Desentupidor de pia plástico", 3.50, 5.80),
            ("Pote hermético de vidro 1 L", 12.50, 20.00),
            ("Pote plástico organizador 2 L", 6.80, 11.00),
            ("Prendedor de roupas de madeira pct 12 un", 2.50, 4.00),
            ("Prendedor de roupas plástico pct 12 un", 2.80, 4.50),
        ],
    }
    
    itens_A_prioritarios = [
        "Iogurte natural 170 g", "Leite integral 1 L", "Queijo mussarela 500 g",
        "Refrigerante guaraná 2 L", "Suco de laranja integral 1 L", "Café torrado e moído 500 g",
        "Arroz agulhinha tipo 1 5 kg", "Óleo de soja 900 mL", "Queijo prato fatiado 500 g",
    ]
    itens_C_prioritarios = [
        "Copo descartável 200 mL", "Caderno universitário",
    ]
    
    todos = []
    for cat, lista in cats_itens.items():
        for nome, c_un, p_tab in lista:
            todos.append((nome, cat, c_un, p_tab))
            
    mapa_todos = {item[0]: item for item in todos}
    lista_A = [mapa_todos[nome] for nome in itens_A_prioritarios]
    resto = [item for item in todos if item[0] not in itens_A_prioritarios and item[0] not in itens_C_prioritarios]
    
    # os 33 itens classe A restantes são distribuídos entre as categorias (cotas) e intercalados pelo ranking de
    # popularidade; assim o mix de faturamento por categoria fica realista e Higiene e Limpeza tem peso relevante
    cotas_extra_A = {"Bebidas": 7, "Mercearia": 6, "Higiene e Limpeza": 7, "Laticínios": 2,
                     "Congelados": 4, "Descartáveis": 3, "Papelaria": 2, "Utilidades": 2}
    filas = {cat: [it for it in resto if it[1] == cat][:n] for cat, n in cotas_extra_A.items()}
    extra_A = []
    while any(filas.values()):
        for cat in cotas_extra_A:
            if filas[cat]:
                extra_A.append(filas[cat].pop(0))
    lista_A.extend(extra_A)
    escolhidos_A = {it[0] for it in extra_A}
    resto = [it for it in resto if it[0] not in escolhidos_A]
    lista_B = resto[:58]
    resto = resto[58:]
    lista_C = [mapa_todos[nome] for nome in itens_C_prioritarios] + resto
    
    final = []
    pid = 1
    for nome, cat, _, p_tab in (lista_A + lista_B + lista_C):
        c_un = round(p_tab * RAZAO_CUSTO[cat] * K_CUSTO, 2)
        final.append({
            "id_produto": pid,
            "produto": nome,
            "categoria": cat,
            "custo_unitario": c_un,
            "preco_tabela": p_tab,
        })
        pid += 1
    return final


def classificar_abc(valores) -> dict:
    """Curva ABC (Pareto 80/15/5): em ordem decrescente, o item é A enquanto o acumulado ANTERIOR a ele for < 80% do total,
    B enquanto for < 95% e C no restante. Contagens e percentuais saem dos dados (nada digitado)."""
    ordenados = sorted(valores, reverse=True)
    total = sum(ordenados)
    classes = {"A": [], "B": [], "C": []}
    acumulado = 0.0
    for v in ordenados:
        classe = "A" if acumulado < 0.80 * total else ("B" if acumulado < 0.95 * total else "C")
        classes[classe].append(v)
        acumulado += v
    return {f"classe_{c}": {"contagem": len(vs), "faturamento": round(sum(vs), 2), "pct_faturamento": round(100.0 * sum(vs) / total, 2)}
            for c, vs in classes.items()}


def gerar_pesos_produtos() -> list[float]:
    r_A = 7.5
    k_A = math.log(r_A) / 41
    base_A = [math.exp(-k_A * i) for i in range(42)]
    w_A = [79.7 * x / sum(base_A) for x in base_A]
    
    r_B = 5.0
    k_B = math.log(r_B) / 57
    base_B = [math.exp(-k_B * i) for i in range(58)]
    w_B = [15.2 * x / sum(base_B) for x in base_B]
    
    r_C = 4.5
    k_C = math.log(r_C) / 99
    base_C = [math.exp(-k_C * i) for i in range(100)]
    w_C = [5.1 * x / sum(base_C) for x in base_C]
    
    # Calibra os 9 itens em ruptura para atingir venda 30d ~ 1.4 mi
    # (Queijo mussarela tem VMD controlado para saldo 210 e cob 6d)
    for i in range(9):
        if i == 2:
            w_A[i] = w_A[i] * 0.28
        else:
            w_A[i] = w_A[i] * 1.62
            
    s_A = sum(w_A)
    w_A = [79.7 * x / s_A for x in w_A]
    
    return w_A + w_B + w_C


def gerar_pesos_clientes() -> list[float]:
    r_top5 = 1.8
    k_top5 = math.log(r_top5) / 4
    base_top5 = [math.exp(-k_top5 * i) for i in range(5)]
    w_top5 = [31.0 * x / sum(base_top5) for x in base_top5]
    
    r_restA = 9.0
    k_restA = math.log(r_restA) / 32
    base_restA = [math.exp(-k_restA * i) for i in range(33)]
    w_restA = [48.4 * x / sum(base_restA) for x in base_restA]
    
    r_B_cli = 4.2
    k_B_cli = math.log(r_B_cli) / 73
    base_B_cli = [math.exp(-k_B_cli * i) for i in range(74)]
    w_B_cli = [15.3 * x / sum(base_B_cli) for x in base_B_cli]
    
    r_C_cli = 6.0
    k_C_cli = math.log(r_C_cli) / 187
    base_C_cli = [math.exp(-k_C_cli * i) for i in range(188)]
    w_C_cli = [5.3 * x / sum(base_C_cli) for x in base_C_cli]
    return w_top5 + w_restA + w_B_cli + w_C_cli


def gerar_clientes() -> list[dict]:
    rng_cli = random.Random(SEMENTE + 1)
    pesos_cli = gerar_pesos_clientes()
    fat_cli_2025 = [p / 100.0 * 32_400_000.0 for p in pesos_cli]
    
    alocacao = {v: [] for v in VENDAS_ALVO_2025}
    soma_alocada = {v: 0.0 for v in VENDAS_ALVO_2025}
    for idx, fat in enumerate(fat_cli_2025):
        v_escolhido = min(
            VENDAS_ALVO_2025.keys(),
            key=lambda v: (soma_alocada[v] / VENDAS_ALVO_2025[v], soma_alocada[v] - VENDAS_ALVO_2025[v]),
        )
        alocacao[v_escolhido].append(idx)
        soma_alocada[v_escolhido] += fat
        
    vendedor_do_cliente = {}
    for v, c_list in alocacao.items():
        for c_idx in c_list:
            vendedor_do_cliente[c_idx] = v
            
    mapa_vend = {v[0]: v for v in VENDEDORES_DEF}
    
    nomes_usados = set()
    clientes = []
    
    for i in range(300):
        v_id = vendedor_do_cliente[i]
        reg = mapa_vend[v_id][2]
        uf = rng_cli.choice(UFS_POR_REGIAO[reg])
        seg = SEGMENTOS[i % len(SEGMENTOS)]
        canal = CANAIS_ORIGEM[i % len(CANAIS_ORIGEM)]
        
        tentativas = 0
        while True:
            pref = rng_cli.choice(PREFIXOS_CLIENTES)
            meio = rng_cli.choice(NOMES_MEIO_CLIENTES)
            suf = rng_cli.choice(SUFIXOS_CLIENTES)
            nome = f"{pref} {meio} {suf}"
            if nome not in nomes_usados or tentativas > 100:
                if nome in nomes_usados:
                    nome = f"{pref} {meio} {i+1} {suf}"
                nomes_usados.add(nome)
                break
            tentativas += 1
            
        clientes.append({
            "id_cliente": i + 1,
            "cliente": nome,
            "regional": reg,
            "uf": uf,
            "segmento": seg,
            "canal_origem": canal,
            "data_primeira_compra": None,
            "id_vendedor": v_id,
            "peso_faturamento": pesos_cli[i],
            "faturamento_alvo_2025": fat_cli_2025[i],
        })
    return clientes


def gerar_metas(vendedores: list[dict]) -> list[dict]:
    metas = []
    
    metas_anuais_2025 = {}
    for v in vendedores:
        vid = v["id_vendedor"]
        at_alvo = ALVO_ATINGIMENTO_2025[vid] - DELTA_AT
        m_ano = VENDAS_ALVO_2025[vid] / at_alvo
        metas_anuais_2025[vid] = m_ano
        
    for m in range(1, 13):
        ano_mes = f"2025-{m:02d}"
        fator_m = METAS_MENSAIS_2025[m - 1] / 32_400_000.0
        for v in vendedores:
            vid = v["id_vendedor"]
            meta_m = round(metas_anuais_2025[vid] * fator_m, 2)
            metas.append({
                "ano_mes": ano_mes,
                "id_vendedor": vid,
                "meta": meta_m,
            })
            
    fator_2024 = (29.1 / 32.4) * (0.962 / 0.976)
    for m in range(1, 13):
        ano_mes = f"2024-{m:02d}"
        fator_m = METAS_MENSAIS_2024[m - 1] / 29_100_000.0
        for v in vendedores:
            vid = v["id_vendedor"]
            m_ano_24 = metas_anuais_2025[vid] * fator_2024
            meta_m = round(m_ano_24 * fator_m, 2)
            metas.append({
                "ano_mes": ano_mes,
                "id_vendedor": vid,
                "meta": meta_m,
            })
            
    return metas


def gerar_vendas(
    calendario: list[dict], clientes: list[dict], produtos: list[dict]
) -> list[dict]:
    rng_vendas = random.Random(SEMENTE + 2)
    rng_desc = random.Random(SEMENTE + 97)
    itens = []
    id_item = 1
    id_pedido = 1
    
    dias_uteis = defaultdict(list)
    for c in calendario:
        if c["dia_semana"] != "dom":
            dias_uteis[c["ano_mes"]].append(c["data"])
            
    pesos_prods = gerar_pesos_produtos()
    mapa_prod = {p["id_produto"]: p for p in produtos}
    prod_ids = [p["id_produto"] for p in produtos]
    
    primeira_compra_cli = {}
    
    for ano, metas_m, total_ped_ano, fat_ano in [
        (2024, METAS_MENSAIS_2024, PEDIDOS_2024_ALVO, 29.1e6),
        (2025, METAS_MENSAIS_2025, PEDIDOS_2025_ALVO, 32.4e6),
    ]:
        fator_ano = fat_ano / 32.4e6
        fat_alvo_ano = [c["faturamento_alvo_2025"] * fator_ano for c in clientes]
        
        pesos_ped = [f ** 0.35 for f in fat_alvo_ano]
        s_pesos = sum(pesos_ped)
        ped_por_cli = [max(3, round(total_ped_ano * p / s_pesos)) for p in pesos_ped]
        dif_p = total_ped_ano - sum(ped_por_cli)
        ped_por_cli[0] += dif_p
        
        ped_cli_mes = defaultdict(list)
        for c_idx, c in enumerate(clientes):
            c_id = c["id_cliente"]
            n_ped_cli = ped_por_cli[c_idx]
            
            dist_meses = [round(n_ped_cli * (m / fat_ano)) for m in metas_m]
            dif_m = n_ped_cli - sum(dist_meses)
            dist_meses[-1] += dif_m
            
            for m_idx in range(12):
                qtd_no_mes = dist_meses[m_idx]
                if qtd_no_mes <= 0:
                    continue
                ano_mes = f"{ano}-{m_idx+1:02d}"
                dias_m = dias_uteis[ano_mes]
                for _ in range(qtd_no_mes):
                    d_ped = rng_vendas.choice(dias_m)
                    ped_cli_mes[m_idx + 1].append((c_id, d_ped, qtd_no_mes))
                    
        for m in range(1, 13):
            meta_mes = metas_m[m - 1]
            lista_ped_mes = ped_cli_mes[m]
            
            itens_mes = []
            for c_id, d_ped, qtd_ped_cli_mes in lista_ped_mes:
                cli = clientes[c_id - 1]
                fat_cli_mes = fat_alvo_ano[c_id - 1] * (meta_mes / fat_ano)
                tkt_alvo = fat_cli_mes / qtd_ped_cli_mes
                
                if c_id not in primeira_compra_cli or d_ped < primeira_compra_cli[c_id]:
                    primeira_compra_cli[c_id] = d_ped
                    
                rk = rng_vendas.random()
                k_itens = 1 if rk < 0.45 else (2 if rk < 0.88 else 3)
                prods_escolhidos = rng_vendas.choices(prod_ids, weights=pesos_prods, k=k_itens)
                val_item_alvo = tkt_alvo / k_itens
                
                for p_id in prods_escolhidos:
                    p = mapa_prod[p_id]
                    p_tab = p["preco_tabela"]
                    c_un = p["custo_unitario"]
                    cat = p["categoria"]
                    
                    variacao = rng_desc.choice((-0.02, 0.0, 0.0, 0.02))
                    if cat == "Higiene e Limpeza" and ano == 2025:
                        desc = round(0.06 + (DESC_HIGIENE_DEZ - 0.06) * ((m - 1) / 11.0) + variacao, 3)
                    else:
                        desc = round(0.05 + variacao, 3)
                        
                    p_liq = p_tab * (1.0 - desc)
                    qtd = max(1, round(val_item_alvo / p_liq))
                    
                    itens_mes.append({
                        "id_item": id_item,
                        "id_pedido": id_pedido,
                        "data": d_ped,
                        "id_cliente": c_id,
                        "id_vendedor": cli["id_vendedor"],
                        "id_produto": p_id,
                        "quantidade": qtd,
                        "preco_unitario": p_tab,
                        "desconto_pct": desc,
                        "valor_liquido": round(qtd * p_liq, 2),
                        "custo_total": round(qtd * c_un, 2),
                    })
                    id_item += 1
                id_pedido += 1
                
            tot_mes_calc = sum(it["valor_liquido"] for it in itens_mes)
            fator_m = meta_mes / tot_mes_calc
            for it in itens_mes:
                p = mapa_prod[it["id_produto"]]
                p_tab = p["preco_tabela"]
                c_un = p["custo_unitario"]
                desc = it["desconto_pct"]
                p_liq = p_tab * (1.0 - desc)
                
                nova_qtd = max(1, round(it["quantidade"] * fator_m))
                it["quantidade"] = nova_qtd
                it["valor_liquido"] = round(nova_qtd * p_liq, 2)
                it["custo_total"] = round(nova_qtd * c_un, 2)
                
            itens.extend(itens_mes)
            
    for c in clientes:
        c["data_primeira_compra"] = primeira_compra_cli.get(c["id_cliente"], dt.date(2024, 1, 2))
        
    return itens


def gerar_pipeline() -> list[dict]:
    rng_pipe = random.Random(SEMENTE + 3)
    ops = []
    id_op = 1
    
    canais_dist = {
        "Indicação": (72, 49, 24, 7, 68),
        "Site": (198, 135, 66, 20, 101),
        "Feiras": (131, 89, 43, 13, 54),
        "Prospecção ativa": (169, 117, 57, 18, 49),
    }
    
    motivos = ["Preço", "Prazo de entrega", "Concorrente", "Sem retorno"]
    
    for canal, dist in canais_dist.items():
        etapas_canal = []
        for etapa_idx, qtd in enumerate(dist, start=1):
            etapas_canal.extend([etapa_idx] * qtd)
            
        rng_pipe.shuffle(etapas_canal)
        
        for etapa_max in etapas_canal:
            dia_ano = rng_pipe.randint(1, 335)
            d_criacao = dt.date(2025, 1, 1) + dt.timedelta(days=dia_ano)
            
            d_qual = None
            d_prop = None
            d_neg = None
            d_fech = None
            
            cur_date = d_criacao
            if etapa_max >= 2:
                cur_date = min(dt.date(2025, 12, 31), cur_date + dt.timedelta(days=rng_pipe.randint(2, 6)))
                d_qual = cur_date
            if etapa_max >= 3:
                cur_date = min(dt.date(2025, 12, 31), cur_date + dt.timedelta(days=rng_pipe.randint(3, 9)))
                d_prop = cur_date
            if etapa_max >= 4:
                cur_date = min(dt.date(2025, 12, 31), cur_date + dt.timedelta(days=rng_pipe.randint(4, 12)))
                d_neg = cur_date
                
            if etapa_max == 5:
                resultado = "Ganho"
                motivo = ""
                cur_date = min(dt.date(2025, 12, 31), cur_date + dt.timedelta(days=rng_pipe.randint(3, 10)))
                d_fech = cur_date
            else:
                if d_criacao >= dt.date(2025, 12, 8) and rng_pipe.random() < 0.25:
                    resultado = "Em andamento"
                    motivo = ""
                    d_fech = None
                else:
                    resultado = "Perdido"
                    motivo = rng_pipe.choice(motivos)
                    d_fech = min(dt.date(2025, 12, 31), cur_date + dt.timedelta(days=rng_pipe.randint(2, 7)))
                    
            val = round(rng_pipe.uniform(2_500.0, 18_000.0), 2)
            c_id = rng_pipe.randint(1, 300) if (resultado == "Ganho" or rng_pipe.random() < 0.35) else None
            v_id = rng_pipe.randint(1, 12)
            
            ops.append({
                "id_oportunidade": id_op,
                "id_cliente": c_id,
                "canal_origem": canal,
                "id_vendedor": v_id,
                "data_criacao": d_criacao,
                "data_qualificacao": d_qual,
                "data_proposta": d_prop,
                "data_negociacao": d_neg,
                "data_fechamento": d_fech,
                "resultado": resultado,
                "valor": val,
                "motivo_perda": motivo,
            })
            id_op += 1
            
    return ops


def gerar_marketing() -> list[dict]:
    invest_mensal = {
        "Indicação": 5_100.00,
        "Site": 13_466.67,
        "Feiras": 10_800.00,
        "Prospecção ativa": 11_841.67,
    }
    
    linhas = []
    for m in range(1, 13):
        ano_mes = f"2025-{m:02d}"
        for canal, inv in invest_mensal.items():
            val = inv
            if m == 12:
                if canal == "Site":
                    val = 161_600.00 - 13_466.67 * 11
                elif canal == "Prospecção ativa":
                    val = 142_100.00 - 11_841.67 * 11
            linhas.append({
                "ano_mes": ano_mes,
                "canal_origem": canal,
                "investimento": round(val, 2),
            })
    return linhas


def gerar_estoque(produtos: list[dict], vendas: list[dict]) -> list[dict]:
    data_90d = dt.date(2025, 10, 3)
    qtd_90d = defaultdict(int)
    custo_ano = defaultdict(float)
    
    for it in vendas:
        if it["data"].year == 2025:
            pid = it["id_produto"]
            custo_ano[pid] += it["custo_total"]
            if it["data"] >= data_90d:
                qtd_90d[pid] += it["quantidade"]
                
    cob_alvo_cat = {
        "Bebidas": 21.0,
        "Mercearia": 34.0,
        "Higiene e Limpeza": 52.0,
        "Laticínios": 6.0,
        "Congelados": 39.0,
        "Descartáveis": 128.0,
        "Papelaria": 142.0,
        "Utilidades": 60.0,
    }
    
    ruptura_config = {
        "Iogurte natural 170 g": (4.0, "não"),
        "Leite integral 1 L": (5.0, "não"),
        "Queijo mussarela 500 g": (6.0, "não"),
        "Refrigerante guaraná 2 L": (5.0, "sim"),
        "Suco de laranja integral 1 L": (5.0, "sim"),
        "Café torrado e moído 500 g": (6.0, "sim"),
        "Arroz agulhinha tipo 1 5 kg": (5.0, "sim"),
        "Óleo de soja 900 mL": (4.0, "sim"),
        "Queijo prato fatiado 500 g": (5.0, "sim"),
    }
    
    giros_tipicos_cat = {
        "Bebidas": 10.5,
        "Mercearia": 8.4,
        "Higiene e Limpeza": 6.7,
        "Laticínios": 12.2,
        "Congelados": 7.2,
        "Descartáveis": 2.8,
        "Papelaria": 2.6,
        "Utilidades": 5.2,
    }
    
    pids_classe_A = {p["id_produto"] for p in produtos[:42]}
    
    coberturas = {}
    saldos = {}
    vmds = {}
    pedidos = {}
    
    prods_por_cat = defaultdict(list)
    for p in produtos:
        prods_por_cat[p["categoria"]].append(p)
        
    for cat, p_list in prods_por_cat.items():
        meta_cat = cob_alvo_cat[cat]
        n_cat = len(p_list)
        
        cob_definida = {}
        for p in p_list:
            pid = p["id_produto"]
            nome = p["produto"]
            vmd = round(qtd_90d[pid] / 90.0, 2)
            if vmd <= 0.0:
                vmd = 1.0
            vmds[pid] = vmd
            
            if nome in ruptura_config:
                c, ped = ruptura_config[nome]
                cob_definida[pid] = c
                pedidos[pid] = ped
                if nome == "Queijo mussarela 500 g":
                    vmds[pid] = 35.0
                    saldos[pid] = 210
                else:
                    saldos[pid] = max(1, round(c * vmds[pid]))
            elif nome == "Copo descartável 200 mL":
                cob_definida[pid] = 148.0
                pedidos[pid] = "sim"
                vmds[pid] = 324.32
                saldos[pid] = 48000
            elif nome == "Caderno universitário":
                cob_definida[pid] = 163.0
                pedidos[pid] = "sim"
                vmds[pid] = 38.04
                saldos[pid] = 6200
                
        restantes = [p for p in p_list if p["id_produto"] not in cob_definida]
        soma_ja_definida = sum(cob_definida.values())
        soma_restante_alvo = meta_cat * n_cat - soma_ja_definida
        media_restante = soma_restante_alvo / len(restantes) if restantes else 0.0
        
        for idx, p in enumerate(restantes):
            pid = p["id_produto"]
            if pid in pids_classe_A:
                # Nenhum outro item de classe A pode ter cobertura < 7 dias
                c = max(7.2, media_restante)
            else:
                var = ((pid * 3) % 5 - 2) * 0.4
                c = max(3.0, media_restante + var)
                
            cob_definida[pid] = round(c, 1)
            saldos[pid] = max(1, round(cob_definida[pid] * vmds[pid]))
            pedidos[pid] = "sim" if (pid % 3 != 0) else "não"
            
        dif_cat = meta_cat - sum(cob_definida[p["id_produto"]] for p in p_list) / n_cat
        for p in restantes:
            pid = p["id_produto"]
            if pid not in pids_classe_A or cob_definida[pid] + dif_cat >= 7.0:
                cob_definida[pid] = round(cob_definida[pid] + dif_cat, 1)
                saldos[pid] = max(1, round(cob_definida[pid] * vmds[pid]))
                break
                
        for p in p_list:
            pid = p["id_produto"]
            coberturas[pid] = round(saldos[pid] / vmds[pid], 1)
            
    estoque = []
    for p in produtos:
        pid = p["id_produto"]
        c_un = p["custo_unitario"]
        cat = p["categoria"]
        
        giro_base = giros_tipicos_cat[cat]
        var_giro = ((pid * 3) % 5 - 2) * 0.12
        giro_calc = round(giro_base + var_giro, 2)
        
        estoque.append({
            "id_produto": pid,
            "saldo": saldos[pid],
            "custo_unitario": c_un,
            "venda_media_diaria": vmds[pid],
            "cobertura_dias": coberturas[pid],
            "giro_anual": giro_calc,
            "pedido_compra_aberto": pedidos[pid],
        })
        
    return estoque


def construir_gabarito(
    calendario: list[dict],
    clientes: list[dict],
    produtos: list[dict],
    vendedores: list[dict],
    vendas: list[dict],
    metas: list[dict],
    pipeline: list[dict],
    marketing: list[dict],
    estoque: list[dict],
) -> dict:
    fat_ano = defaultdict(float)
    custo_ano = defaultdict(float)
    pedidos_ano = defaultdict(set)
    itens_ano = defaultdict(int)
    
    fat_mes = defaultdict(lambda: defaultdict(float))
    custo_mes = defaultdict(lambda: defaultdict(float))
    ped_mes = defaultdict(lambda: defaultdict(set))
    
    fat_reg_2025 = defaultdict(float)
    fat_vend_2025 = defaultdict(float)
    fat_cat_2025 = defaultdict(float)
    custo_cat_2025 = defaultdict(float)
    
    fat_prod_2025 = defaultdict(float)
    fat_cli_2025 = defaultdict(float)
    
    mapa_vend = {v["id_vendedor"]: v for v in vendedores}
    mapa_prod = {p["id_produto"]: p for p in produtos}
    
    for it in vendas:
        ano = it["data"].year
        m = it["data"].month
        val = it["valor_liquido"]
        c_tot = it["custo_total"]
        pid = it["id_produto"]
        cid = it["id_cliente"]
        vid = it["id_vendedor"]
        ped_id = it["id_pedido"]
        cat = mapa_prod[pid]["categoria"]
        
        fat_ano[ano] += val
        custo_ano[ano] += c_tot
        pedidos_ano[ano].add(ped_id)
        itens_ano[ano] += 1
        
        mes_str = f"{ano}-{m:02d}"
        fat_mes[ano][mes_str] += val
        custo_mes[ano][mes_str] += c_tot
        ped_mes[ano][mes_str].add(ped_id)
        
        if ano == 2025:
            reg = mapa_vend[vid]["regional"]
            fat_reg_2025[reg] += val
            fat_vend_2025[vid] += val
            fat_cat_2025[cat] += val
            custo_cat_2025[cat] += c_tot
            fat_prod_2025[pid] += val
            fat_cli_2025[cid] += val
            
    soma_meta_vend_2025 = defaultdict(float)
    soma_meta_ano = defaultdict(float)
    for mt in metas:
        ano = int(mt["ano_mes"][:4])
        val = mt["meta"]
        soma_meta_ano[ano] += val
        if ano == 2025:
            soma_meta_vend_2025[mt["id_vendedor"]] += val
            
    desempenho_vendedores_2025 = {}
    for v in vendedores:
        vid = v["id_vendedor"]
        nome = v["vendedor"]
        real = round(fat_vend_2025[vid], 2)
        mt = round(soma_meta_vend_2025[vid], 2)
        at = round(100.0 * real / mt, 2) if mt > 0 else 0.0
        desempenho_vendedores_2025[nome] = {
            "regional": v["regional"],
            "faturamento": real,
            "meta": mt,
            "atingimento_pct": at,
        }
        
    margem_por_cat_2025 = {}
    for cat in sorted(fat_cat_2025.keys()):
        f_cat = fat_cat_2025[cat]
        c_cat = custo_cat_2025[cat]
        mb = round(100.0 * (f_cat - c_cat) / f_cat, 2)
        margem_por_cat_2025[cat] = {
            "faturamento": round(f_cat, 2),
            "margem_bruta_pct": mb,
        }
        
    abc_produtos = classificar_abc(fat_prod_2025.values())
    abc_clientes = classificar_abc(fat_cli_2025.values())
    ord_c = sorted(fat_cli_2025.values(), reverse=True)
    abc_clientes["top_5_clientes_pct"] = round(100.0 * sum(ord_c[:5]) / sum(ord_c), 2)

    etapas_funil = {
        "Prospecção": len([o for o in pipeline if o["data_criacao"] is not None]),
        "Qualificação": len([o for o in pipeline if o["data_qualificacao"] is not None]),
        "Proposta": len([o for o in pipeline if o["data_proposta"] is not None]),
        "Negociação": len([o for o in pipeline if o["data_negociacao"] is not None]),
        "Fechado ganho": len([o for o in pipeline if o["resultado"] == "Ganho"]),
    }
    
    invest_canal = defaultdict(float)
    for mk in marketing:
        invest_canal[mk["canal_origem"]] += mk["investimento"]
        
    metricas_canal = {}
    ciclos_ganhas = []
    for c in CANAIS_ORIGEM:
        ops_c = [o for o in pipeline if o["canal_origem"] == c]
        ganhas_c = [o for o in ops_c if o["resultado"] == "Ganho"]
        n_ops = len(ops_c)
        n_ganhas = len(ganhas_c)
        conv = round(100.0 * n_ganhas / n_ops, 2) if n_ops > 0 else 0.0
        inv = round(invest_canal[c], 2)
        cac = round(inv / n_ganhas, 2) if n_ganhas > 0 else 0.0
        metricas_canal[c] = {
            "oportunidades": n_ops,
            "ganhas": n_ganhas,
            "conversao_pct": conv,
            "investimento": inv,
            "cac": cac,
        }
        for g in ganhas_c:
            ciclos_ganhas.append((g["data_fechamento"] - g["data_criacao"]).days)
            
    ciclo_medio = round(sum(ciclos_ganhas) / len(ciclos_ganhas), 1) if ciclos_ganhas else 0.0
    ltv_medio = round(fat_ano[2025] / len(clientes), 2)
    
    mapa_est = {e["id_produto"]: e for e in estoque}
    cob_simples = round(sum(e["cobertura_dias"] for e in estoque) / len(estoque), 1)
    giro_simples = round(sum(e["giro_anual"] for e in estoque) / len(estoque), 2)
    
    cob_cat = defaultdict(list)
    for e in estoque:
        cat = mapa_prod[e["id_produto"]]["categoria"]
        cob_cat[cat].append(e["cobertura_dias"])
    cob_media_cat = {cat: round(sum(vals) / len(vals), 1) for cat, vals in sorted(cob_cat.items())}
    
    pids_A = [p["id_produto"] for p in produtos[:42]]
    itens_ruptura = [
        e for e in estoque if e["id_produto"] in pids_A and e["cobertura_dias"] < 7.0
    ]
    sem_pedido = [e for e in itens_ruptura if e["pedido_compra_aberto"] == "não"]
    venda_30d_ruptura = round(
        sum(e["venda_media_diaria"] * mapa_prod[e["id_produto"]]["preco_tabela"] * 30 for e in itens_ruptura),
        2,
    )
    
    pids_C = [p["id_produto"] for p in produtos[100:]]
    itens_excesso = [e for e in estoque if e["id_produto"] in pids_C and e["cobertura_dias"] > 120.0]
    
    return {
        "empresa": "Vértice Distribuidora",
        "semente": SEMENTE,
        "periodo": {
            "inicio": DATA_INICIO.isoformat(),
            "fim": DATA_FIM.isoformat(),
            "data_referencia": DATA_REF.isoformat(),
        },
        "contagem_linhas": {
            "dCalendario": len(calendario),
            "dClientes": len(clientes),
            "dProdutos": len(produtos),
            "dVendedores": len(vendedores),
            "fVendas": len(vendas),
            "fMetas": len(metas),
            "fPipeline": len(pipeline),
            "fMarketing": len(marketing),
            "fEstoque": len(estoque),
        },
        "resumo_anual": {
            "2024": {
                "faturamento": round(fat_ano[2024], 2),
                "custo": round(custo_ano[2024], 2),
                "margem_bruta_pct": round(100.0 * (fat_ano[2024] - custo_ano[2024]) / fat_ano[2024], 2),
                "pedidos": len(pedidos_ano[2024]),
                "ticket_medio": round(fat_ano[2024] / len(pedidos_ano[2024]), 2),
                "meta": round(soma_meta_ano[2024], 2),
                "atingimento_pct": round(100.0 * fat_ano[2024] / soma_meta_ano[2024], 2),
            },
            "2025": {
                "faturamento": round(fat_ano[2025], 2),
                "custo": round(custo_ano[2025], 2),
                "margem_bruta_pct": round(100.0 * (fat_ano[2025] - custo_ano[2025]) / fat_ano[2025], 2),
                "pedidos": len(pedidos_ano[2025]),
                "ticket_medio": round(fat_ano[2025] / len(pedidos_ano[2025]), 2),
                "meta": round(soma_meta_ano[2025], 2),
                "atingimento_pct": round(100.0 * fat_ano[2025] / soma_meta_ano[2025], 2),
            },
        },
        "faturamento_mensal_2025": {
            k: round(v, 2) for k, v in sorted(fat_mes[2025].items())
        },
        "faturamento_mensal_2024": {
            k: round(v, 2) for k, v in sorted(fat_mes[2024].items())
        },
        "regional_2025": {
            k: round(v, 2) for k, v in sorted(fat_reg_2025.items())
        },
        "vendedores_2025": desempenho_vendedores_2025,
        "categorias_2025": margem_por_cat_2025,
        "curva_abc_produtos_2025": abc_produtos,
        "curva_abc_clientes_2025": abc_clientes,
        "funil_crm_2025": {
            "etapas": etapas_funil,
            "conversao_global_pct": round(100.0 * etapas_funil["Fechado ganho"] / etapas_funil["Prospecção"], 2),
            "gargalo_proposta_negociacao_pct": round(100.0 * etapas_funil["Negociação"] / etapas_funil["Proposta"], 2),
            "por_canal": metricas_canal,
            "ciclo_medio_venda_dias": ciclo_medio,
            "ltv_medio_cliente": ltv_medio,
        },
        "estoque_31_12_2025": {
            "cobertura_media_dias": cob_simples,
            "giro_medio_anual": giro_simples,
            "cobertura_media_por_categoria": cob_media_cat,
            "ruptura_classe_A": {
                "contagem": len(itens_ruptura),
                "sem_pedido_aberto": len(sem_pedido),
                "venda_30_dias": venda_30d_ruptura,
            },
            "excesso_classe_C": {
                "contagem": len(itens_excesso),
            },
        },
    }


def formatar_csv(val: object) -> str:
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
            writer.writerow([formatar_csv(item[c]) for c in colunas])


def salvar_xlsx_deterministico(
    caminho: str, abas: list[tuple[str, list[dict], list[str]]]
) -> None:
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    data_fixa = dt.datetime(2025, 12, 31, 0, 0, 0)
    wb.properties.created = data_fixa
    wb.properties.modified = data_fixa
    wb.properties.creator = "Vértice Distribuidora - Gerador Sintético"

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

    with zipfile.ZipFile(buf, "r") as zin, zipfile.ZipFile(caminho, "w", zipfile.ZIP_DEFLATED) as zout:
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
    pasta_saida = os.path.dirname(os.path.abspath(__file__))
    pasta_csv = os.path.join(pasta_saida, "csv")
    os.makedirs(pasta_csv, exist_ok=True)

    d_calendario = gerar_calendario()
    d_vendedores = gerar_vendedores()
    d_produtos = construir_catalogo_produtos()
    d_clientes = gerar_clientes()
    f_metas = gerar_metas(d_vendedores)
    f_vendas = gerar_vendas(d_calendario, d_clientes, d_produtos)
    f_pipeline = gerar_pipeline()
    f_marketing = gerar_marketing()
    f_estoque = gerar_estoque(d_produtos, f_vendas)

    tabelas = [
        ("dCalendario", d_calendario, ["data", "ano", "trimestre", "mes", "nome_mes", "ano_mes", "dia_semana"]),
        ("dClientes", d_clientes, ["id_cliente", "cliente", "regional", "uf", "segmento", "canal_origem", "data_primeira_compra"]),
        ("dProdutos", d_produtos, ["id_produto", "produto", "categoria", "custo_unitario", "preco_tabela"]),
        ("dVendedores", d_vendedores, ["id_vendedor", "vendedor", "regional"]),
        ("fVendas", f_vendas, ["id_item", "id_pedido", "data", "id_cliente", "id_vendedor", "id_produto", "quantidade", "preco_unitario", "desconto_pct", "valor_liquido", "custo_total"]),
        ("fMetas", f_metas, ["ano_mes", "id_vendedor", "meta"]),
        ("fPipeline", f_pipeline, ["id_oportunidade", "id_cliente", "canal_origem", "id_vendedor", "data_criacao", "data_qualificacao", "data_proposta", "data_negociacao", "data_fechamento", "resultado", "valor", "motivo_perda"]),
        ("fMarketing", f_marketing, ["ano_mes", "canal_origem", "investimento"]),
        ("fEstoque", f_estoque, ["id_produto", "saldo", "custo_unitario", "venda_media_diaria", "cobertura_dias", "giro_anual", "pedido_compra_aberto"]),
    ]

    caminho_xlsx = os.path.join(pasta_saida, "base_comercial_crm.xlsx")
    salvar_xlsx_deterministico(caminho_xlsx, tabelas)

    for nome, linhas, cols in tabelas:
        salvar_csv(os.path.join(pasta_csv, f"{nome}.csv"), linhas, cols)

    gabarito = construir_gabarito(
        d_calendario, d_clientes, d_produtos, d_vendedores,
        f_vendas, f_metas, f_pipeline, f_marketing, f_estoque
    )
    caminho_gabarito = os.path.join(pasta_saida, "gabarito.json")
    with open(caminho_gabarito, "w", encoding="utf-8", newline="\n") as f:
        json.dump(gabarito, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print("Dados comerciais gerados com sucesso em:", pasta_saida)


if __name__ == "__main__":
    main()
