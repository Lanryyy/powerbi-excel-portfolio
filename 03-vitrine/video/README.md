# Vídeo Promocional da Vitrine (`03-vitrine/video/`)

Vídeo motion de **20,0 segundos** (`1920×1080`, `30 fps`, codec `H.264`), gerado via **EffectCraft CLI 0.8.0** (`promo_portfolio_reel.ecproj` com as composições `Reel_PT` e `Reel_EN`) e acompanhado de preview animado em GIF (`960×540`, `3,38 MB`) para exibição no `README.md`. Sem faixa de áudio (conforme previsto no roteiro em [`../../_brief/video-roteiro.md`](../../_brief/video-roteiro.md)).

![Preview do vídeo promocional](promo_portfolio_reel.gif)

## Estrutura das cenas

| Cena | Tempo | Conteúdo |
|---|---|---|
| 1. O problema | 0,0–5,0 s | Planilha manual caótica (`#REF!`, `#VALOR!`, `#N/D`, múltiplas abas) com alerta vermelho pulsante |
| 2. A transformação | 5,0–13,0 s | Transição para os 4 entregáveis reais do portfólio: Financeiro & DRE (P1), Comercial & Curva ABC (P2), People Analytics & Fechamento DP (P4) e Relatório Executivo A4 em PDF (P2) |
| 3. Chamada | 13,0–20,0 s | Monograma **HS**, proposta de valor PT/EN e assinatura **Henry Santos \| Power BI & Data Design** (últimos 2 s estáticos para leitura) |

## Arquivos gerados e validação

- **Versionados no Git:** [`gerar_video.jsx`](gerar_video.jsx), [`preparar_cenas.py`](preparar_cenas.py), [`gerar_video.ps1`](gerar_video.ps1), [`promo_portfolio_reel.ecproj`](promo_portfolio_reel.ecproj), `assets/` (22 pranchas PNG leves) e [`promo_portfolio_reel.gif`](promo_portfolio_reel.gif) (`3.381.319` bytes).
- **Saídas pesadas em `dist/` (fora do Git):** `dist/promo_portfolio_reel_pt.mp4` e `dist/promo_portfolio_reel_en.mp4`.
- **`ffprobe` (ambos os MP4s):** `codec_name=h264`, `width=1920`, `height=1080`, `r_frame_rate=30/1`, `duration=20.000000`.
- **Conferência visual:** 4 quadros extraídos com `ffmpeg` (`cena1`, `cena2_p1`, `cena2_p4`, `cena3_cta`) inspecionados sem cortes ou falhas de fonte.

## Como regerar

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File 03-vitrine/video/gerar_video.ps1
```
