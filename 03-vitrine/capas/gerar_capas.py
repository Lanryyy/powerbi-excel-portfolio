"""Gera as 16 capas de portfólio da Vitrine (4 temas × 2 tamanhos × 2 idiomas) em PNG e WebP.

Reutiliza capturas reais dos projetos 1, 2 e 4 presentes no repositório (zero material externo).
Uso:
    python -I -B -X utf8 03-vitrine/capas/gerar_capas.py
"""
from __future__ import annotations

import pathlib
from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = pathlib.Path(__file__).resolve().parents[2]
DIR_OUT = pathlib.Path(__file__).resolve().parent
DIR_FONTS = pathlib.Path("C:/Windows/Fonts")

FONT_REG = str(DIR_FONTS / "segoeui.ttf")
FONT_BOLD = str(DIR_FONTS / "segoeuib.ttf")
FONT_LIGHT = str(DIR_FONTS / "segoeuisl.ttf")


def fnt(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size=size)


def wrap_text(draw: ImageDraw.ImageDraw, texto: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    palavras = texto.split()
    linhas: list[str] = []
    atual = ""
    for p in palavras:
        cand = f"{atual} {p}".strip()
        if draw.textlength(cand, font=font) <= max_w or not atual:
            atual = cand
        else:
            linhas.append(atual)
            atual = p
    if atual:
        linhas.append(atual)
    return linhas


def rounded_rect_alpha(img: Image.Image, box: tuple[int, int, int, int], radius: int, fill: tuple[int, int, int, int], outline=None, width: int = 1) -> None:
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)
    img.alpha_composite(overlay)


def paste_shadow_card(
    canvas: Image.Image,
    src_img: Image.Image,
    pos: tuple[int, int],
    target_size: tuple[int, int],
    radius: int = 18,
    angle: float = 0.0,
    border_rgba: tuple[int, int, int, int] = (255, 255, 255, 50),
    shadow_alpha: int = 110,
) -> None:
    tw, th = target_size
    pic = src_img.convert("RGBA").resize((tw, th), Image.Resampling.LANCZOS)
    mask = Image.new("L", (tw, th), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle((0, 0, tw - 1, th - 1), radius=radius, fill=255)
    card = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    card.paste(pic, (0, 0), mask)
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((0, 0, tw - 1, th - 1), radius=radius, outline=border_rgba, width=3)

    pad = 48
    wrap = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle((pad, pad + 14, pad + tw, pad + th + 14), radius=radius, fill=(5, 10, 22, shadow_alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(18))

    if angle != 0.0:
        sh = sh.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
        rot_card = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
        rot_card.paste(card, (pad, pad), card)
        rot_card = rot_card.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
        canvas.alpha_composite(sh, (pos[0] - pad, pos[1] - pad))
        canvas.alpha_composite(rot_card, (pos[0] - pad, pos[1] - pad))
    else:
        canvas.alpha_composite(sh, (pos[0] - pad, pos[1] - pad))
        canvas.alpha_composite(card, pos)


def draw_laptop_frame(canvas: Image.Image, screen_img: Image.Image, x: int, y: int, w: int, h: int, dark: bool = True) -> None:
    bezel = 16
    chassis_fill = (20, 29, 46, 255) if dark else (30, 34, 48, 255)
    chassis_stroke = (64, 86, 122, 255) if dark else (90, 96, 120, 255)
    base_fill = (42, 56, 82, 255) if dark else (188, 192, 210, 255)

    # Sombra sob o notebook
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle((x - 10, y + 22, x + w + 10, y + h + 38), radius=28, fill=(5, 10, 24, 130))
    sh = sh.filter(ImageFilter.GaussianBlur(22))
    canvas.alpha_composite(sh)

    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((x, y, x + w, y + h), radius=24, fill=chassis_fill, outline=chassis_stroke, width=3)
    # Câmera discreta
    d.ellipse((x + w // 2 - 4, y + 6, x + w // 2 + 4, y + 14), fill=(90, 108, 140, 255))

    sx, sy, sw, sh_px = x + bezel, y + bezel + 6, w - bezel * 2, h - bezel * 2 - 10
    scr = screen_img.convert("RGBA").resize((sw, sh_px), Image.Resampling.LANCZOS)
    mask = Image.new("L", (sw, sh_px), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, sw - 1, sh_px - 1), radius=12, fill=255)
    canvas.paste(scr, (sx, sy), mask)

    # Base do notebook
    base_y = y + h + 2
    d.rounded_rectangle((x - 38, base_y, x + w + 38, base_y + 18), radius=9, fill=base_fill)


TEMAS = [
    {
        "id": 1,
        "slug": "dashboards",
        "dark": True,
        "bg": (13, 21, 36),
        "glow": (31, 52, 88, 110),
        "accent": (91, 155, 234),
        "good": (61, 180, 141),
        "ink": (244, 247, 252),
        "muted": (159, 178, 206),
        "chip_bg": (24, 38, 62, 235),
        "chip_bd": (66, 98, 145, 255),
        "pt": {
            "eyebrow": "POWER BI  ·  EXCEL  ·  DAX",
            "title": "Dashboards Executivos em Power BI & Excel",
            "subtitle": "Do Caos à Decisão",
            "chips": ["DAX", "Power Query", "UI/UX"],
            "note": "Entrega rápida e automatizada",
            "kpi_lbl": "EBITDA 2025",
            "kpi_val": "R$ 5,5 mi",
            "kpi_sub": "▲ +6,2% vs 2024",
        },
        "en": {
            "eyebrow": "POWER BI  ·  EXCEL  ·  DAX",
            "title": "Executive Dashboards in Power BI & Excel",
            "subtitle": "From Chaos to Decisions",
            "chips": ["DAX", "Power Query", "UI/UX"],
            "note": "Fast, automated delivery",
            "kpi_lbl": "EBITDA 2025",
            "kpi_val": "R$ 5.5M",
            "kpi_sub": "▲ +6.2% vs 2024",
        },
    },
    {
        "id": 2,
        "slug": "automacao",
        "dark": True,
        "bg": (15, 23, 42),
        "glow": (31, 139, 99, 70),
        "accent": (46, 204, 143),
        "good": (61, 180, 141),
        "ink": (244, 247, 252),
        "muted": (160, 179, 204),
        "chip_bg": (22, 36, 60, 235),
        "chip_bd": (54, 110, 102, 255),
        "pt": {
            "eyebrow": "EXCEL AVANÇADO  ·  POWER QUERY",
            "title": "Automação de Planilhas, Power Query & Relatórios Executivos",
            "subtitle": "Dados confiáveis sem trabalho manual",
            "chips": ["Power Query", "Fórmulas vivas", "Curva ABC"],
            "note": "Antes em caos × Depois automatizado",
            "before_title": "ANTES · PLANILHA MANUAL",
            "before_err": "#REF!   #VALOR!",
            "before_sub": "3h/semana conferindo abas",
            "kpi_lbl": "RECONCILIAÇÃO",
            "kpi_val": "0 erros",
            "kpi_sub": "● Recálculo automático",
        },
        "en": {
            "eyebrow": "ADVANCED EXCEL  ·  POWER QUERY",
            "title": "Spreadsheet Automation, Power Query & Executive Reports",
            "subtitle": "Reliable data without manual work",
            "chips": ["Power Query", "Live formulas", "ABC Curve"],
            "note": "Chaotic sheets to automated workbook",
            "before_title": "BEFORE · MANUAL SHEETS",
            "before_err": "#REF!   #VALUE!",
            "before_sub": "3h/week fixing broken links",
            "kpi_lbl": "RECONCILIATION",
            "kpi_val": "0 errors",
            "kpi_sub": "● Automated refresh",
        },
    },
    {
        "id": 3,
        "slug": "design-pdf",
        "dark": True,
        "bg": (16, 24, 40),
        "glow": (46, 107, 230, 85),
        "accent": (96, 165, 250),
        "good": (61, 180, 141),
        "ink": (244, 247, 252),
        "muted": (160, 178, 205),
        "chip_bg": (25, 39, 64, 235),
        "chip_bd": (68, 106, 168, 255),
        "pt": {
            "eyebrow": "DESIGN CORPORATIVO  ·  PDF  ·  MOTION",
            "title": "Design Corporativo, Relatórios em PDF & Motion Graphics",
            "subtitle": "Apresentações que vendem a análise",
            "chips": ["PDF A4 vetorial", "Gráficos SVG", "Motion 60 fps"],
            "note": "Identidade visual para dados e diretoria",
            "kpi_lbl": "ENTREGA VETORIAL",
            "kpi_val": "10 págs A4",
            "kpi_sub": "● Pronto para diretoria",
        },
        "en": {
            "eyebrow": "CORPORATE DESIGN  ·  PDF  ·  MOTION",
            "title": "Corporate Design, PDF Report Layout & Motion Graphics",
            "subtitle": "Visuals that sell the analysis",
            "chips": ["Vector A4 PDF", "SVG charts", "Motion 60 fps"],
            "note": "Executive-grade visual storytelling",
            "kpi_lbl": "VECTOR DELIVERY",
            "kpi_val": "10 A4 pages",
            "kpi_sub": "● Boardroom ready",
        },
    },
    {
        "id": 4,
        "slug": "people-analytics",
        "dark": False,
        "bg": (245, 243, 251),
        "glow": (107, 79, 200, 32),
        "accent": (107, 79, 200),
        "good": (31, 139, 99),
        "ink": (26, 29, 38),
        "muted": (88, 94, 114),
        "chip_bg": (255, 255, 255, 245),
        "chip_bd": (210, 200, 238, 255),
        "pt": {
            "eyebrow": "PEOPLE ANALYTICS  ·  DP  ·  RLS",
            "title": "People Analytics, RH & Fechamento de DP",
            "subtitle": "Turnover, jornada, RLS e conferência automática",
            "chips": ["RLS por Centro", "68 medidas DAX", "Fechamento 12/12 OK"],
            "note": "Power BI + Pacote Excel de fechamento",
            "kpi_lbl": "CONFERÊNCIA DP",
            "kpi_val": "12/12 OK",
            "kpi_sub": "● Folha R$ 5,58 mi batida",
        },
        "en": {
            "eyebrow": "PEOPLE ANALYTICS  ·  HR  ·  RLS",
            "title": "People Analytics, HR & Payroll Closing",
            "subtitle": "Turnover, overtime, RLS & live reconciliation",
            "chips": ["Cost-Center RLS", "68 DAX measures", "Closing 12/12 OK"],
            "note": "Power BI + Automated Excel closing pack",
            "kpi_lbl": "PAYROLL CHECK",
            "kpi_val": "12/12 OK",
            "kpi_sub": "● 100% reconciled closing",
        },
    },
]


def carregar_ativos() -> dict[str, Image.Image]:
    return {
        "p1_exec": Image.open(RAIZ / "_brief/prototipo/png/financeiro/visao-executiva-aberto.png"),
        "p1_dre": Image.open(RAIZ / "_brief/prototipo/png/financeiro/dre-orcado-realizado-aberto.png"),
        "p2_com": Image.open(RAIZ / "_brief/prototipo/png/comercial/visao-comercial-aberto.png"),
        "p2_abc": Image.open(RAIZ / "_brief/prototipo/png/comercial/curva-abc-estoque-aberto.png"),
        "pdf_1": Image.open(RAIZ / "02-comercial-crm/relatorio/miniaturas/pag_01.png"),
        "pdf_2": Image.open(RAIZ / "02-comercial-crm/relatorio/miniaturas/pag_02.png"),
        "pdf_5": Image.open(RAIZ / "02-comercial-crm/relatorio/miniaturas/pag_05.png"),
        "p4_p1": Image.open(RAIZ / "_brief/prototipo/png/pessoas/Visão de pessoas - Aberto.png"),
        "p4_p3": Image.open(RAIZ / "_brief/prototipo/png/pessoas/Solicitações e SLA - Aberto.png"),
    }


def renderizar_capa(tema: dict, lang: str, ativos: dict[str, Image.Image]) -> Image.Image:
    W, H = 1920, 1080
    txt = tema[lang]
    dark = tema["dark"]
    canvas = Image.new("RGBA", (W, H), (*tema["bg"], 255))

    # Círculo decorativo suave no quadrante direito
    glow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_layer)
    gd.ellipse((980, -180, 2140, 980), fill=tema["glow"])
    gd.ellipse((1160, 480, 2060, 1380), fill=(tema["glow"][0], tema["glow"][1], tema["glow"][2], max(24, tema["glow"][3] // 2)))
    canvas.alpha_composite(glow_layer)

    d = ImageDraw.Draw(canvas)

    # Coluna esquerda: tipografia
    x0 = 96
    f_eyebrow = fnt(FONT_BOLD, 21)
    f_title = fnt(FONT_BOLD, 62)
    f_sub = fnt(FONT_BOLD, 37)
    f_chip = fnt(FONT_REG, 24)
    f_note = fnt(FONT_REG, 24)
    f_sig_n = fnt(FONT_BOLD, 30)
    f_sig_r = fnt(FONT_REG, 22)

    d.text((x0, 112), txt["eyebrow"], font=f_eyebrow, fill=tema["accent"])

    linhas_tit = wrap_text(d, txt["title"], f_title, 700)
    if len(linhas_tit) > 3:
        f_title = fnt(FONT_BOLD, 52)
        linhas_tit = wrap_text(d, txt["title"], f_title, 700)

    y_cur = 164
    line_step = 74 if len(linhas_tit) <= 2 else 64
    for ln in linhas_tit:
        d.text((x0, y_cur), ln, font=f_title, fill=tema["ink"])
        y_cur += line_step

    y_cur += 16
    d.rounded_rectangle((x0, y_cur, x0 + 96, y_cur + 6), radius=3, fill=tema["accent"])
    y_cur += 28

    sub_linhas = wrap_text(d, txt["subtitle"], f_sub, 680)
    for ln in sub_linhas:
        d.text((x0, y_cur), ln, font=f_sub, fill=tema["accent"])
        y_cur += 46

    y_cur += 24
    cx = x0
    for ch in txt["chips"]:
        tw = int(d.textlength(ch, font=f_chip))
        cw = tw + 44
        rounded_rect_alpha(canvas, (cx, y_cur, cx + cw, y_cur + 50), 25, tema["chip_bg"], outline=tema["chip_bd"], width=2)
        d = ImageDraw.Draw(canvas)
        d.text((cx + 22, y_cur + 9), ch, font=f_chip, fill=tema["ink"])
        cx += cw + 16

    y_cur += 78
    d.text((x0, y_cur), txt["note"], font=f_note, fill=tema["muted"])

    # Assinatura
    div_col = (54, 72, 102) if dark else (214, 208, 232)
    d.line((x0, 920, 620, 920), fill=div_col, width=2)
    d.text((x0, 942), "Henry Santos", font=f_sig_n, fill=tema["ink"])
    d.text((x0, 982), "Power BI & Data Design", font=f_sig_r, fill=tema["muted"])

    # --- Lado direito: composição específica por tema ---
    tid = tema["id"]
    if tid == 1:
        draw_laptop_frame(canvas, ativos["p1_exec"], 840, 235, 990, 600, dark=True)
        # Card flutuante KPI
        fx, fy, fw, fh = 780, 690, 290, 152
        rounded_rect_alpha(canvas, (fx, fy, fx + fw, fy + fh), 20, (20, 32, 54, 245), outline=(91, 155, 234, 210), width=2)
        d = ImageDraw.Draw(canvas)
        d.text((fx + 24, fy + 20), txt["kpi_lbl"], font=fnt(FONT_BOLD, 17), fill=tema["muted"])
        d.text((fx + 24, fy + 48), txt["kpi_val"], font=fnt(FONT_BOLD, 46), fill=tema["accent"])
        d.text((fx + 24, fy + 108), txt["kpi_sub"], font=fnt(FONT_BOLD, 19), fill=tema["good"])

    elif tid == 2:
        draw_laptop_frame(canvas, ativos["p2_com"], 870, 255, 960, 585, dark=True)
        # Mini painel "Antes: planilha em caos" no canto superior direito-esquerdo
        bx, by, bw, bh = 790, 150, 360, 154
        rounded_rect_alpha(canvas, (bx, by, bx + bw, by + bh), 16, (38, 20, 30, 245), outline=(229, 115, 122, 220), width=2)
        d = ImageDraw.Draw(canvas)
        d.text((bx + 20, by + 16), txt["before_title"], font=fnt(FONT_BOLD, 16), fill=(242, 160, 166))
        d.text((bx + 20, by + 48), txt["before_err"], font=fnt(FONT_BOLD, 34), fill=(255, 112, 124))
        d.text((bx + 20, by + 104), txt["before_sub"], font=fnt(FONT_REG, 19), fill=(230, 196, 200))

        # Seta para "Depois"
        fx, fy, fw, fh = 780, 710, 310, 146
        rounded_rect_alpha(canvas, (fx, fy, fx + fw, fy + fh), 18, (18, 36, 44, 245), outline=(46, 204, 143, 215), width=2)
        d = ImageDraw.Draw(canvas)
        d.text((fx + 24, fy + 18), txt["kpi_lbl"], font=fnt(FONT_BOLD, 17), fill=tema["muted"])
        d.text((fx + 24, fy + 46), txt["kpi_val"], font=fnt(FONT_BOLD, 44), fill=tema["accent"])
        d.text((fx + 24, fy + 104), txt["kpi_sub"], font=fnt(FONT_BOLD, 19), fill=tema["good"])

    elif tid == 3:
        # 3 páginas reais A4 do PDF em leque
        paste_shadow_card(canvas, ativos["pdf_2"], (860, 190), (430, 608), radius=14, angle=8.0, border_rgba=(140, 170, 220, 120))
        paste_shadow_card(canvas, ativos["pdf_5"], (1310, 200), (430, 608), radius=14, angle=-8.0, border_rgba=(140, 170, 220, 120))
        paste_shadow_card(canvas, ativos["pdf_1"], (1095, 145), (465, 658), radius=16, angle=0.0, border_rgba=(96, 165, 250, 220), shadow_alpha=155)

        fx, fy, fw, fh = 810, 760, 320, 146
        rounded_rect_alpha(canvas, (fx, fy, fx + fw, fy + fh), 18, (20, 30, 52, 245), outline=(96, 165, 250, 220), width=2)
        d = ImageDraw.Draw(canvas)
        d.text((fx + 24, fy + 18), txt["kpi_lbl"], font=fnt(FONT_BOLD, 17), fill=tema["muted"])
        d.text((fx + 24, fy + 48), txt["kpi_val"], font=fnt(FONT_BOLD, 42), fill=tema["accent"])
        d.text((fx + 24, fy + 104), txt["kpi_sub"], font=fnt(FONT_BOLD, 19), fill=tema["good"])

    elif tid == 4:
        # Tela secundária atrás e tela principal P4 tema claro na frente
        paste_shadow_card(canvas, ativos["p4_p3"], (1080, 130), (740, 416), radius=16, angle=0.0, border_rgba=(107, 79, 200, 120), shadow_alpha=65)
        draw_laptop_frame(canvas, ativos["p4_p1"], 835, 270, 995, 580, dark=False)
        fx, fy, fw, fh = 785, 725, 330, 148
        rounded_rect_alpha(canvas, (fx, fy, fx + fw, fy + fh), 18, (255, 255, 255, 248), outline=(107, 79, 200, 230), width=3)
        d = ImageDraw.Draw(canvas)
        d.text((fx + 24, fy + 18), txt["kpi_lbl"], font=fnt(FONT_BOLD, 17), fill=tema["muted"])
        d.text((fx + 24, fy + 46), txt["kpi_val"], font=fnt(FONT_BOLD, 44), fill=tema["accent"])
        d.text((fx + 24, fy + 104), txt["kpi_sub"], font=fnt(FONT_BOLD, 19), fill=tema["good"])

    return canvas.convert("RGB")


def main() -> None:
    ativos = carregar_ativos()
    total = 0
    for tema in TEMAS:
        for lang in ("pt", "en"):
            img_1080 = renderizar_capa(tema, lang, ativos)
            img_720 = img_1080.resize((1280, 720), Image.Resampling.LANCZOS)
            pares = [("1920x1080", img_1080), ("1280x720", img_720)]
            for dim, im in pares:
                base = f"capa-{tema['id']}-{tema['slug']}-{lang}-{dim}"
                png_p = DIR_OUT / f"{base}.png"
                webp_p = DIR_OUT / f"{base}.webp"
                im.save(png_p, format="PNG", optimize=True)
                im.save(webp_p, format="WEBP", quality=92, method=6)
                total += 1
    print(f"Geradas {total} capas PNG e {total} WebP ({total * 2} arquivos) em {DIR_OUT}")


if __name__ == "__main__":
    main()
