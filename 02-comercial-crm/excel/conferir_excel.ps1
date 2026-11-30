param([string]$Arquivo, [string]$Saida)
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false
$out = New-Object System.Collections.Generic.List[string]
function Erros($wb) {
  $lista = @()
  foreach ($ws in $wb.Worksheets) {
    $ur = $ws.UsedRange; $v = $ur.Value2
    if ($v -is [array]) {
      $r0 = $ur.Row; $c0 = $ur.Column; $n = 0
      for ($i = 1; $i -le $v.GetLength(0) -and $n -lt 4; $i++) {
        for ($j = 1; $j -le $v.GetLength(1) -and $n -lt 4; $j++) {
          if ($v[$i, $j] -is [int]) { $n++; $c = $ws.Cells.Item($r0 + $i - 1, $c0 + $j - 1); $lista += ("{0}!{1} {2} | {3}" -f $ws.Name, $c.Address($false, $false), $c.Text, $c.Formula) }
        }
      }
    }
  }
  return $lista
}
try {
  $wb = $xl.Workbooks.Open($Arquivo)
  $xl.CalculateFull()
  $out.Add("abas: " + (($wb.Worksheets | ForEach-Object { $_.Name + "(" + $_.Visible + ")" }) -join ", "))
  $out.Add("nomes: " + (($wb.Names | ForEach-Object { $_.Name + "=" + $_.RefersTo }) -join " | "))
  $ano = $wb.Names.Item("pAno").RefersToRange
  $rup = $wb.Names.Item("pLimiteRuptura").RefersToRange
  $exc = $wb.Names.Item("pLimiteExcesso").RefersToRange
  foreach ($cfg in @(@(2025,7,120), @(2024,7,120), @(2025,3,90), @(2025,15,200), @(2024,10,60))) {
    $ano.Value2 = $cfg[0]; $rup.Value2 = $cfg[1]; $exc.Value2 = $cfg[2]; $xl.CalculateFull()
    $e = Erros $wb
    $out.Add("ano=$($cfg[0]) rup=$($cfg[1]) exc=$($cfg[2]) erros: $($e.Count)")
    $e | ForEach-Object { $out.Add("   " + $_) }
  }
  $ano.Value2 = 2025; $rup.Value2 = 7; $exc.Value2 = 120; $xl.CalculateFull()
  foreach ($nome in "Dashboard", "Curva_ABC", "Vendedores", "Funil_CRM", "Estoque") {
    $ws = $wb.Worksheets.Item($nome)
    $out.Add("=== $nome usado: " + $ws.UsedRange.Address())
    $maxL = if ($nome -eq "Curva_ABC") { 14 } else { 60 }
    for ($r = 1; $r -le $maxL; $r++) {
      $linha = @()
      for ($c = 1; $c -le 36; $c++) {
        $t = $ws.Cells.Item($r, $c).Text
        if ($t -ne "") { $linha += ("{0}{1}={2}" -f $ws.Cells.Item(1, $c).Address($false, $false).Replace("1", ""), $r, $t) }
      }
      if ($linha.Count) { $out.Add($nome.Substring(0, 3) + ": " + ($linha -join " ; ")) }
    }
    $out.Add("graficos: " + $ws.ChartObjects().Count)
  }
  $wb.Close($false)
} finally { $xl.Quit() }
$out | Out-File -FilePath $Saida -Encoding utf8
