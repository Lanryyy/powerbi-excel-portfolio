# Roteiro do vídeo promocional "Antes vs. Depois" (rascunho para aprovação)

Formato: 1920×1080, 30 fps, 20 s, H.264, versões PT e EN do mesmo projeto EffectCraft (só os textos mudam, por template).
Paleta do projeto 1 (escura, ver plano seção 4): fundo `#0D1524`, superfície `#162236`, marca `#5B9BEA`, bom `#3DB48D`, ruim `#E5737A`.
Imagens da cena 2: capturas reais dos dashboards e do PDF produzidos nos projetos 1 e 2 (nada de material de terceiros).

| Cena | Tempo | Imagem | Texto na tela (PT / EN) | Movimento |
|---|---|---|---|---|
| 1. O problema | 0–5 s | Planilha caótica (dados sintéticos): colunas desalinhadas, células vermelhas, `#REF!`, abas demais | "Perdendo horas toda semana atualizando relatórios manuais?" / "Still losing hours every week updating reports by hand?" | planilha entra tremendo levemente; alerta vermelho pulsa; texto sobe 8 px com fade (550 ms) |
| 2. A transformação | 5–13 s | Transição (wipe diagonal de 600 ms) revela: 5–8 s dashboard do projeto 1 (barra abrindo e recolhendo); 8–10,5 s dashboard do projeto 2; 10,5–13 s três páginas do relatório PDF em leque | "De planilhas soltas a decisões em um clique" / "From scattered spreadsheets to one-click decisions" | números dos cards contam de 0 ao valor em 1,2 s; barras crescem em 600 ms; selos "Power BI", "Excel", "PDF executivo" entram em sequência (80 ms entre eles) |
| 3. Chamada | 13–20 s | Fundo escuro com monograma "HS" | "Dashboards em Power BI & Excel + Design Executivo — Entrega rápida e automatizada" / "Power BI & Excel Dashboards + Executive Design — Fast, automated delivery" + "Henry Santos \| Power BI & Data Design" | título aparece em duas linhas (80 ms entre linhas); assinatura entra por último; últimos 2 s parados para leitura |

## Áudio

Trilha instrumental curta no SoundCraft (gerada no próprio app, sem material de terceiros), com fade-in de 0,5 s e fade-out de 1,5 s. Se o CLI do SoundCraft não permitir compor, o vídeo sai sem áudio e o README avisa.

## Saídas

- `promo_portfolio_reel_pt.mp4` e `promo_portfolio_reel_en.mp4` (em `dist/`, fora do Git).
- `promo_portfolio_reel.gif` (10 s, 960×540, leve) para o README.
- Projeto-fonte `.ecproj` e `.ectemplate` versionados (leves).

## Conferência

`ffprobe`: duração 20 s ± 0,1, 1920×1080, 30 fps, codec h264; quadro de cada cena exportado e revisado.
