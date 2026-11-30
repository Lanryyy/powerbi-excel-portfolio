"""Gera as pranchas PNG 1920x1080 para as cenas PT e EN do vídeo promocional (EffectCraft).

Usa exclusivamente capturas reais dos projetos 1, 2 e 4 deste repositório.
Uso:
    python -I -B -X utf8 03-vitrine/video/preparar_cenas.py
"""
from __future__ import annotations

import pathlib
from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = pathlib.Path(__file__).resolve().parents[2]
DIR_VID = pathlib.Path(__file__).resolve().parent
DIR_ASSETS = DIR_VID / "assets"
DIR_FONTS = pathlib.Path("C:/Windows/Fonts")

FONT_REG = str(DIR_FONTS / "segoeui.ttf")
FONT_BOLD = str(DIR_FONTS / "segoeuib.ttf")


def fnt(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size=size)


def rounded_alpha(img: Image.Image, box: tuple[int, int, int, int], radius: int, fill: tuple[int, int, int, int], outline=None, width: int = 2) -> None:
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)
    img.alpha_composite(ov)


def paste_card(canvas: Image.Image, src: Image.Image, pos: tuple[int, int], size: tuple[int, int], radius: int = 18, angle: float = 0.0, border=(91, 155, 234, 180)) -> None:
    tw, th = size
    pic = src.convert("RGBA").resize((tw, th), Image.Resampling.LANCZOS)
    mask = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, tw - 1, th - 1), radius=radius, fill=255)
    card = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    card.paste(pic, (0, 0), mask)
    ImageDraw.Draw(card).rounded_rectangle((0, 0, tw - 1, th - 1), radius=radius, outline=border, width=3)

    pad = 44
    sh = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 14, pad + tw, pad + th + 14), radius=radius, fill=(4, 8, 20, 145))
    sh = sh.filter(ImageFilter.GaussianBlur(16))

    if angle != 0.0:
        sh = sh.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
        rc = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
        rc.paste(card, (pad, pad), card)
        rc = rc.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
        canvas.alpha_composite(sh, (pos[0] - pad, pos[1] - pad))
        canvas.alpha_composite(rc, (pos[0] - pad, pos[1] - pad))
    else:
        canvas.alpha_composite(sh, (pos[0] - pad, pos[1] - pad))
        canvas.alpha_composite(card, pos)


def gerar_cena1(lang: str) -> None:
    W, H = 1920, 1080
    # Planilha caótica sintética centralizada
    sheet = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x0, y0, sw, sh = 260, 290, 1400, 660
    rounded_alpha(sheet, (x0, y0, x0 + sw, y0 + sh), 18, (22, 28, 44, 248), outline=(229, 115, 122, 220), width=3)
    d = ImageDraw.Draw(sheet)
    # Barra simulando arquivo bagunçado
    d.rounded_rectangle((x0 + 2, y0 + 2, x0 + sw - 2, y0 + 62), radius=16, fill=(38, 24, 34, 255))
    fname = "Relatorio_Final_v9_COPIA_MANUAIS (2).xlsx   —   Sem vínculo" if lang == "pt" else "Final_Report_v9_MANUAL_COPY (2).xlsx   —   Broken links"
    d.text((x0 + 28, y0 + 18), fname, font=fnt(FONT_BOLD, 22), fill=(248, 175, 180))

    # Grade desalinhada com células quebradas
    cols_x = [x0 + 30, x0 + 210, x0 + 490, x0 + 680, x0 + 910, x0 + 1140, x0 + 1370]
    for r in range(8):
        ry = y0 + 88 + r * 58
        for c in range(len(cols_x) - 1):
            cx1, cx2 = cols_x[c] + (c % 2) * 8, cols_x[c + 1] - 6
            bg_cell = (30, 38, 56)
            txt_cell = "12.480,00"
            col_txt = (176, 188, 210)
            if (r + c) % 4 == 0:
                bg_cell = (78, 28, 38)
                txt_cell = "#REF!" if (r + c) % 8 == 0 else ("#VALOR!" if lang == "pt" else "#VALUE!")
                col_txt = (255, 130, 140)
            elif (r + c) % 5 == 0:
                bg_cell = (68, 52, 24)
                txt_cell = "#N/D" if lang == "pt" else "#N/A"
                col_txt = (250, 198, 95)
            d.rectangle((cx1, ry, cx2, ry + 48), fill=bg_cell, outline=(52, 64, 92), width=1)
            d.text((cx1 + 14, ry + 11), txt_cell, font=fnt(FONT_BOLD if "!" in txt_cell or "#" in txt_cell else FONT_REG, 20), fill=col_txt)

    # Abas demais no rodapé
    tabs = ["Jan_ok", "Fev_rev", "Fev_v2", "Mar_corrigido", "Base_antiga", "Temp2", "Copia_Folha"] if lang == "pt" else ["Jan_ok", "Feb_v2", "Mar_fix", "Old_Base", "Temp2", "Manual_1", "Backup"]
    tx = x0 + 28
    for i, tb in enumerate(tabs):
        tw = int(d.textlength(tb, font=fnt(FONT_REG, 18))) + 34
        d.rounded_rectangle((tx, y0 + sh - 56, tx + tw, y0 + sh - 18), radius=8, fill=(58, 32, 42) if i % 2 else (34, 46, 70), outline=(92, 108, 138))
        d.text((tx + 17, y0 + sh - 49), tb, font=fnt(FONT_REG, 18), fill=(224, 232, 245))
        tx += tw + 12

    sheet.save(DIR_ASSETS / f"cena1_caos_{lang}.png", optimize=True)

    # Alerta vermelho pulsante (separado para animar em EffectCraft)
    alert = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rounded_alpha(alert, (1180, 248, 1690, 356), 20, (175, 42, 58, 245), outline=(255, 155, 165, 255), width=3)
    da = ImageDraw.Draw(alert)
    al_txt = "! ERRO CRÍTICO · 14 LINKS QUEBRADOS" if lang == "pt" else "! CRITICAL ERROR · 14 BROKEN LINKS"
    da.text((1218, 286), al_txt, font=fnt(FONT_BOLD, 24), fill=(255, 255, 255))
    alert.save(DIR_ASSETS / f"cena1_alerta_{lang}.png", optimize=True)

    # Headline Scene 1
    head = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dh = ImageDraw.Draw(head)
    ey = "ANTES DA AUTOMAÇÃO" if lang == "pt" else "BEFORE AUTOMATION"
    tit = "Perdendo horas toda semana atualizando relatórios manuais?" if lang == "pt" else "Still losing hours every week updating reports by hand?"
    dh.text((260, 104), ey, font=fnt(FONT_BOLD, 22), fill=(229, 115, 122))
    dh.text((260, 146), tit, font=fnt(FONT_BOLD, 46), fill=(244, 247, 252))
    head.save(DIR_ASSETS / f"cena1_texto_{lang}.png", optimize=True)


def gerar_cena2(lang: str) -> None:
    W, H = 1920, 1080
    # Cabeçalho persistente da cena 2
    topo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dt = ImageDraw.Draw(topo)
    ey = "A TRANSFORMAÇÃO" if lang == "pt" else "THE TRANSFORMATION"
    tit = "De planilhas soltas a decisões em um clique" if lang == "pt" else "From scattered spreadsheets to one-click decisions"
    dt.text((120, 54), ey, font=fnt(FONT_BOLD, 20), fill=(61, 180, 141))
    dt.text((120, 86), tit, font=fnt(FONT_BOLD, 44), fill=(244, 247, 252))
    chips = ["Power BI", "Excel", "People Analytics", "PDF executivo" if lang == "pt" else "Executive PDF"]
    cx = 1220
    for ch in chips:
        tw = int(dt.textlength(ch, font=fnt(FONT_BOLD, 20))) + 34
        rounded_alpha(topo, (cx, 88, cx + tw, 130), 21, (22, 34, 54, 240), outline=(91, 155, 234, 200), width=2)
        dt = ImageDraw.Draw(topo)
        dt.text((cx + 17, 96), ch, font=fnt(FONT_BOLD, 20), fill=(244, 247, 252))
        cx += tw + 12
    topo.save(DIR_ASSETS / f"cena2_topo_{lang}.png", optimize=True)

    # 4 quadros reais (P1, P2, P4, PDF)
    specs = [
        (
            "p1",
            RAIZ / "_brief/prototipo/png/financeiro/visao-executiva-aberto.png",
            "01 · DASHBOARD FINANCEIRO & DRE" if lang == "pt" else "01 · FINANCIAL & P&L DASHBOARD",
            "EBITDA R$ 5,5 mi · +6,2% vs 2024 · Barra retrátil" if lang == "pt" else "EBITDA R$ 5.5M · +6.2% YoY · Collapsible sidebar",
            (91, 155, 234),
        ),
        (
            "p2",
            RAIZ / "_brief/prototipo/png/comercial/visao-comercial-aberto.png",
            "02 · COMERCIAL, FUNIL CRM & CURVA ABC" if lang == "pt" else "02 · SALES, CRM FUNNEL & ABC CURVE",
            "Faturamento R$ 32,4 mi · Excel + Power BI reconciliados" if lang == "pt" else "Revenue R$ 32.4M · Reconciled Excel + Power BI",
            (61, 180, 141),
        ),
        (
            "p4",
            RAIZ / "_brief/prototipo/png/pessoas/Visão de pessoas - Aberto.png",
            "04 · PEOPLE ANALYTICS & FECHAMENTO DP" if lang == "pt" else "04 · PEOPLE ANALYTICS & PAYROLL CLOSING",
            "1.213 ativos · RLS por Centro de Custo · Conferência 12/12 OK" if lang == "pt" else "1,213 active staff · Cost-Center RLS · Closing 12/12 OK",
            (152, 126, 236),
        ),
    ]
    for key, path_img, badge, cap, accent in specs:
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        src = Image.open(path_img)
        paste_card(im, src, (170, 185), (1580, 810), radius=20, border=(*accent, 210))
        rounded_alpha(im, (170, 930, 1750, 1018), 16, (16, 26, 44, 245), outline=(*accent, 210), width=2)
        di = ImageDraw.Draw(im)
        di.text((206, 956), badge, font=fnt(FONT_BOLD, 24), fill=accent)
        di.text((780, 958), cap, font=fnt(FONT_REG, 24), fill=(235, 240, 248))
        im.save(DIR_ASSETS / f"cena2_{key}_{lang}.png", optimize=True)

    # Quadro 4: 3 páginas reais do PDF em leque
    pdf_im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    p2 = Image.open(RAIZ / "02-comercial-crm/relatorio/miniaturas/pag_02.png")
    p5 = Image.open(RAIZ / "02-comercial-crm/relatorio/miniaturas/pag_05.png")
    p1 = Image.open(RAIZ / "02-comercial-crm/relatorio/miniaturas/pag_01.png")
    paste_card(pdf_im, p2, (280, 215), (470, 665), radius=14, angle=8.0, border=(130, 165, 220, 150))
    paste_card(pdf_im, p5, (1120, 225), (470, 665), radius=14, angle=-8.0, border=(130, 165, 220, 150))
    paste_card(pdf_im, p1, (705, 175), (510, 720), radius=16, angle=0.0, border=(91, 155, 234, 230))
    rounded_alpha(pdf_im, (310, 930, 1610, 1018), 16, (16, 26, 44, 245), outline=(91, 155, 234, 220), width=2)
    dp = ImageDraw.Draw(pdf_im)
    dp.text((348, 956), "03 · RELATÓRIO EXECUTIVO A4 EM PDF" if lang == "pt" else "03 · VECTOR A4 EXECUTIVE PDF REPORT", font=fnt(FONT_BOLD, 24), fill=(91, 155, 234))
    dp.text((920, 958), "10 páginas vetoriais · Gráficos SVG nativos" if lang == "pt" else "10 vector pages · Native SVG charts", font=fnt(FONT_REG, 24), fill=(235, 240, 248))
    pdf_im.save(DIR_ASSETS / f"cena2_pdf_{lang}.png", optimize=True)


def gerar_cena3() -> None:
    W, H = 1920, 1080
    # Monograma HS
    mono = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rounded_alpha(mono, (860, 190, 1060, 390), 44, (24, 38, 64, 255), outline=(91, 155, 234, 255), width=4)
    dm = ImageDraw.Draw(mono)
    dm.text((898, 228), "HS", font=fnt(FONT_BOLD, 92), fill=(91, 155, 234))
    mono.save(DIR_ASSETS / "cena3_hs.png", optimize=True)

    # Assinatura
    sig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sig)
    ds.line((640, 740, 1280, 740), fill=(62, 86, 124), width=2)
    sig_txt = "Henry Santos  |  Power BI & Data Design"
    tw = ds.textlength(sig_txt, font=fnt(FONT_BOLD, 34))
    ds.text(((W - tw) / 2, 774), sig_txt, font=fnt(FONT_BOLD, 34), fill=(244, 247, 252))
    sub = "Portfólio técnico · Dados 100% sintéticos"
    tw2 = ds.textlength(sub, font=fnt(FONT_REG, 22))
    ds.text(((W - tw2) / 2, 826), sub, font=fnt(FONT_REG, 22), fill=(159, 178, 206))
    sig.save(DIR_ASSETS / "cena3_sig.png", optimize=True)

    # Linhas CTA PT e EN
    textos = {
        "pt": (
            "Dashboards em Power BI & Excel + Design Executivo",
            "Entrega rápida e automatizada",
        ),
        "en": (
            "Power BI & Excel Dashboards + Executive Design",
            "Fast, automated delivery",
        ),
    }
    for lang, (l1, l2) in textos.items():
        p1 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d1 = ImageDraw.Draw(p1)
        tw1 = d1.textlength(l1, font=fnt(FONT_BOLD, 56))
        d1.text(((W - tw1) / 2, 468), l1, font=fnt(FONT_BOLD, 56), fill=(244, 247, 252))
        p1.save(DIR_ASSETS / f"cena3_cta1_{lang}.png", optimize=True)

        p2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d2 = ImageDraw.Draw(p2)
        tw2 = d2.textlength(l2, font=fnt(FONT_BOLD, 42))
        d2.text(((W - tw2) / 2, 566), l2, font=fnt(FONT_BOLD, 42), fill=(61, 180, 141))
        p2.save(DIR_ASSETS / f"cena3_cta2_{lang}.png", optimize=True)


def main() -> None:
    DIR_ASSETS.mkdir(parents=True, exist_ok=True)
    for lang in ("pt", "en"):
        gerar_cena1(lang)
        gerar_cena2(lang)
    gerar_cena3()
    arqs = list(DIR_ASSETS.glob("*.png"))
    tot = sum(p.stat().st_size for p in arqs)
    mx = max(p.stat().st_size for p in arqs)
    print(f"Gerados {len(arqs)} assets em {DIR_ASSETS} (total {tot:,} B, maior {mx:,} B)")


if __name__ == "__main__":
    main()
