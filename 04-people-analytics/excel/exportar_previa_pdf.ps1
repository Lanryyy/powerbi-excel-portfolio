param(
    [string]$Arquivo,
    [string]$PastaSaida
)
if (-not $Arquivo) { $Arquivo = Join-Path $PSScriptRoot "Fechamento_DP_2025-12.xlsx" }
if (-not $PastaSaida) { $PastaSaida = $env:TEMP }
$ErrorActionPreference = "Stop"
if (-not (Test-Path $Arquivo)) { throw "Arquivo nao encontrado: $Arquivo" }
New-Item -ItemType Directory -Force -Path $PastaSaida | Out-Null

Get-Process -Name "EXCEL" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Milliseconds 300

$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false
$xl.DisplayAlerts = $false
$wb = $null
try {
    $wb = $xl.Workbooks.Open((Resolve-Path $Arquivo).Path, 0, $true)
    $xl.CalculateFull()
    $mapa = @(
        @("Resumo", "fechamento_resumo.pdf"),
        @("Conferência", "fechamento_conferencia.pdf"),
        @("Folha por centro de custo", "fechamento_folha_cc.pdf")
    )
    foreach ($par in $mapa) {
        $ws = $wb.Worksheets.Item($par[0])
        $dest = Join-Path $PastaSaida $par[1]
        if (Test-Path $dest) { Remove-Item $dest -Force }
        $ws.ExportAsFixedFormat(0, $dest)
        Write-Host "PDF exportado: $dest"
    }
    $wb.Close($false)
} finally {
    if ($wb) { [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($wb) }
    $xl.Quit()
    [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($xl)
    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}
