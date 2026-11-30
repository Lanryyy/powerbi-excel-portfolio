param([string]$Arquivo)
if (-not $Arquivo) { $Arquivo = Join-Path $PSScriptRoot "Fechamento_DP_2025-12.xlsx" }
$ErrorActionPreference = "Stop"
if (-not (Test-Path $Arquivo)) { throw "Arquivo nao encontrado: $Arquivo" }

# Garante que nao ha processos Excel orfaos travando o arquivo
Get-Process -Name "EXCEL" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Milliseconds 500

$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false
$xl.DisplayAlerts = $false
$xl.ScreenUpdating = $false
$wb = $null
try {
    $wb = $xl.Workbooks.Open((Resolve-Path $Arquivo).Path)
    $xl.CalculateFullRebuild()
    $wb.Save()
    $wb.Close($true)
    Write-Host "Excel recalculado e salvo com sucesso: $Arquivo"
} finally {
    if ($wb) { [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($wb) }
    $xl.Quit()
    [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($xl)
    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}
