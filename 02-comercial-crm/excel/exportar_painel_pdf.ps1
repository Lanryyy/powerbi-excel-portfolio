param([string]$Arquivo, [string]$Pdf)
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false
try {
  $wb = $xl.Workbooks.Open($Arquivo)
  $wb.Names.Item("pAno").RefersToRange.Value2 = 2025
  $xl.CalculateFull()
  $wb.Worksheets.Item("Dashboard").Activate()
  $wb.Worksheets.Item("Dashboard").ExportAsFixedFormat(0, $Pdf)
  $wb.Close($false)
} finally { $xl.Quit() }
