param(
    [string]$Arquivo,
    [string]$Saida
)
if (-not $Arquivo) { $Arquivo = Join-Path $PSScriptRoot "Fechamento_DP_2025-12.xlsx" }
$ErrorActionPreference = "Stop"
if (-not (Test-Path $Arquivo)) { throw "Arquivo nao encontrado: $Arquivo" }

Get-Process -Name "EXCEL" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Milliseconds 300

$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false
$xl.DisplayAlerts = $false
$out = New-Object System.Collections.Generic.List[string]
$wb = $null

function Buscar-Erros($wb) {
    $lista = @()
    foreach ($ws in $wb.Worksheets) {
        $ur = $ws.UsedRange
        $v = $ur.Value2
        if ($v -is [array]) {
            $r0 = $ur.Row; $c0 = $ur.Column
            for ($i = 1; $i -le $v.GetLength(0); $i++) {
                for ($j = 1; $j -le $v.GetLength(1); $j++) {
                    $cellVal = $v[$i, $j]
                    # Em COM Excel Value2, erros (#REF!, #NAME?, #VALUE!, #DIV/0!, #N/A, #NUM!, #NULL!) vem como int negativo (-2146826xxx)
                    if ($cellVal -is [int] -and $cellVal -lt -2146820000) {
                        $c = $ws.Cells.Item($r0 + $i - 1, $c0 + $j - 1)
                        $lista += ("{0}!{1} {2} | {3}" -f $ws.Name, $c.Address($false, $false), $c.Text, $c.Formula)
                    }
                }
            }
        }
    }
    return $lista
}

try {
    $wb = $xl.Workbooks.Open((Resolve-Path $Arquivo).Path, 0, $true)
    $xl.CalculateFull()
    $abas = ($wb.Worksheets | ForEach-Object { $_.Name }) -join ", "
    $out.Add("Abas ($($wb.Worksheets.Count)): $abas")

    $erros = Buscar-Erros $wb
    $out.Add("Erros de formula em toda a pasta: $($erros.Count)")
    $erros | ForEach-Object { $out.Add("  ERRO: " + $_) }

    $wsRes = $wb.Worksheets.Item("Resumo")
    $out.Add("=== Resumo ===")
    $out.Add("Banner: " + $wsRes.Range("A4").Text)
    $out.Add("Quadro Ativo (Fim): " + $wsRes.Range("A7").Value2)
    $out.Add("Admissoes: " + $wsRes.Range("D7").Value2 + " | Desligamentos: " + $wsRes.Range("D17").Value2)
    $out.Add("Custo Total Folha: " + [math]::Round([double]$wsRes.Range("G7").Value2, 2))
    $out.Add("Custo Horas Extras: " + [math]::Round([double]$wsRes.Range("J7").Value2, 2))
    $out.Add("Ferias Vencidas: " + $wsRes.Range("G11").Value2 + " | Exames Vencidos: " + $wsRes.Range("J11").Value2)

    $wsConf = $wb.Worksheets.Item("Conferência")
    $out.Add("=== Conferência ===")
    $out.Add("Status Geral: " + $wsConf.Range("C4").Text)
    $naoOk = 0
    for ($r = 7; $r -le 18; $r++) {
        $cod = $wsConf.Cells.Item($r, 1).Text
        $desc = $wsConf.Cells.Item($r, 2).Text
        $va = $wsConf.Cells.Item($r, 4).Text
        $vb = $wsConf.Cells.Item($r, 5).Text
        $dif = $wsConf.Cells.Item($r, 6).Value2
        $st = $wsConf.Cells.Item($r, 7).Text
        if ($st -ne "OK") { $naoOk++ }
        $out.Add("$cod | $st | dif=$dif | A=$va | B=$vb | $desc")
    }

    $wb.Close($false)
} finally {
    if ($wb) { [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($wb) }
    $xl.Quit()
    [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($xl)
    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}

$out | ForEach-Object { Write-Host $_ }
if ($Saida) { $out | Out-File -FilePath $Saida -Encoding utf8 }
if ($erros.Count -gt 0) { throw "Encontrados $($erros.Count) erros de formula no Excel!" }
if ($naoOk -gt 0) { throw "Existem $naoOk controles nao OK na aba Conferência!" }
