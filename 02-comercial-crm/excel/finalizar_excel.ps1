# Abre o Excel, recalcula tudo e salva, para gravar os valores calculados no arquivo
# (o gerador usa xlsxwriter, que só grava fórmulas). Depois remova metadados pessoais com
# sanitizar_metadados.py (o Excel grava o usuário do Windows e a empresa).
# Uso: .\finalizar_excel.ps1 [-Arquivo .\Dashboard_Comercial_Curva_ABC.xlsx]
param([string]$Arquivo = (Join-Path $PSScriptRoot "Dashboard_Comercial_Curva_ABC.xlsx"))
$ErrorActionPreference = "Stop"
$Arquivo = (Resolve-Path $Arquivo).Path
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false
$xl.DisplayAlerts = $false
try {
  $wb = $xl.Workbooks.Open($Arquivo)
  $wb.Names.Item("pAno").RefersToRange.Value2 = 2025
  $wb.Names.Item("pLimiteRuptura").RefersToRange.Value2 = 7
  $wb.Names.Item("pLimiteExcesso").RefersToRange.Value2 = 120
  $xl.CalculateFull()
  $wb.Worksheets.Item("Dashboard").Activate()
  $wb.Worksheets.Item("Dashboard").Range("A1").Select() | Out-Null
  $wb.Save()
  $wb.Close($false)
} finally {
  $xl.Quit()
  [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($xl)
}
Write-Output "Recalculado e salvo: $Arquivo"
