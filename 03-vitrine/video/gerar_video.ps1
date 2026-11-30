$ErrorActionPreference = "Stop"
$raiz = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$py = "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
$ec = "$env:USERPROFILE\AppData\Local\Programs\EffectCraft\0.8.0\effectcraft-0.8.0-windows-x64-portable\effectcraft-cli.exe"
if (-not (Test-Path $ec)) { $ec = "$env:USERPROFILE\AppData\Local\Programs\EffectCraft\0.8.0\effectcraft-cli.exe" }

Write-Host "1/5 Preparando pranchas das cenas..."
& $py -I -B -X utf8 (Join-Path $PSScriptRoot "preparar_cenas.py")
if ($LASTEXITCODE -ne 0) { throw "Falha preparar_cenas.py" }

$ecproj = Join-Path $PSScriptRoot "promo_portfolio_reel.ecproj"
$jsx = Join-Path $PSScriptRoot "gerar_video.jsx"
$distDir = Join-Path $raiz "dist"
New-Item -ItemType Directory -Force -Path $distDir | Out-Null
$mp4Pt = Join-Path $distDir "promo_portfolio_reel_pt.mp4"
$mp4En = Join-Path $distDir "promo_portfolio_reel_en.mp4"
$gifOut = Join-Path $PSScriptRoot "promo_portfolio_reel.gif"

Write-Host "2/5 Montando projeto EffectCraft ($ecproj)..."
& $ec --empty script $jsx --save-as $ecproj
if ($LASTEXITCODE -ne 0) { throw "Falha script EffectCraft" }

Write-Host "3/5 Renderizando PT e EN (1920x1080, 30 fps, H.264, 20 s)..."
foreach ($item in @(@("Reel_PT", $mp4Pt), @("Reel_EN", $mp4En))) {
    $comp = $item[0]
    $dst = $item[1]
    $raw = "$dst.raw.mp4"
    & $ec --project $ecproj render --comp $comp --out $raw --format h264 --fps 30 --quality best
    if ($LASTEXITCODE -ne 0) { throw "Falha render $comp" }
    ffmpeg -y -v error -i $raw -c:v libx264 -pix_fmt yuv420p -crf 17 -preset medium -movflags +faststart -map_metadata -1 $dst
    if ($LASTEXITCODE -ne 0) { throw "Falha otimizacao H.264 $comp" }
    Remove-Item $raw -ErrorAction SilentlyContinue
}

Write-Host "4/5 Gerando GIF leve (960x540, ~9,5 s, < 4 MB) para o README..."
$pal = Join-Path $env:TEMP "portfolio_gif_palette.png"
ffmpeg -y -v error -ss 4.5 -t 9.5 -i $mp4Pt -vf "fps=8,scale=960:540:flags=lanczos,palettegen=max_colors=64:stats_mode=diff" $pal
if ($LASTEXITCODE -ne 0) { throw "Falha palettegen" }
ffmpeg -y -v error -ss 4.5 -t 9.5 -i $mp4Pt -i $pal -lavfi "fps=8,scale=960:540:flags=lanczos [x]; [x][1:v] paletteuse=dither=none" $gifOut
if ($LASTEXITCODE -ne 0) { throw "Falha GIF ffmpeg" }
Remove-Item $pal -ErrorAction SilentlyContinue

Write-Host "5/5 Extraindo quadros e validando via ffprobe..."
$framesDir = Join-Path $raiz "_local\video_frames"
New-Item -ItemType Directory -Force -Path $framesDir | Out-Null
foreach ($par in @(@("cena1", "2.5"), @("cena2_p1", "6.0"), @("cena2_p4", "10.0"), @("cena3_cta", "17.5"))) {
    $outF = Join-Path $framesDir "$($par[0]).png"
    ffmpeg -y -v error -ss $par[1] -i $mp4Pt -frames:v 1 $outF
    if ($LASTEXITCODE -ne 0) { throw "Falha extrair quadro $($par[0])" }
}

foreach ($m in @($mp4Pt, $mp4En)) {
    Write-Host "--- ffprobe: $m ---"
    ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate -show_entries format=duration -of json $m
}
Write-Host ("GIF tamanho: {0:N0} bytes" -f (Get-Item $gifOut).Length)
