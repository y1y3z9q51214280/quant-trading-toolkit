param([string]$JsonInput)
if (-not $JsonInput) { Write-Error "Need -JsonInput"; exit 1 }
if (-not (Test-Path $JsonInput)) { Write-Error "File not found: $JsonInput"; exit 1 }
$data = Get-Content $JsonInput -Encoding UTF8 | ConvertFrom-Json
if (-not $data -or -not $data.stocks) { Write-Error "Invalid JSON"; exit 1 }

$candidates = @()
foreach ($code in $data.stocks.PSObject.Properties.Name) {
  $stock = $data.stocks.$code
  if ($stock.error -or -not $stock.klines) { continue }
  $klines = $stock.klines; if ($klines.Count -lt 10) { continue }

  $lastLimitIdx = -1
  for ($i = 1; $i -lt $klines.Count; $i++) {
    $k = $klines[$i]
    $pv = [double]$klines[$i-1].close
    $cv = [double]$k.close
    $pct = ($cv - $pv) / $pv * 100
    if ($pct -ge 9.5 -and $cv -ge [double]$k.high * 0.999) {
      $amp = ([double]$k.high - [double]$k.low) / $pv * 100
      if ($amp -gt 2.0 -and $cv -ne [double]$k.open) { $lastLimitIdx = $i }
    }
  }
  if ($lastLimitIdx -eq -1) { continue }

  $daysSince = $klines.Count - 1 - $lastLimitIdx
  if ($daysSince -lt 3 -or $daysSince -gt 13) { continue }

  $ld = $klines[$lastLimitIdx]
  $minLow = 99999999
  for ($j = $lastLimitIdx; $j -lt $klines.Count; $j++) {
    $v = [double]$klines[$j].low; if ($v -lt $minLow) { $minLow = $v }
  }
  if ($minLow -lt [double]$ld.low * 0.98) { continue }

  $ci = $klines.Count - 1
  $cc = [double]$klines[$ci].close
  $cv2 = [double]$klines[$ci].volume
  $lv = [double]$ld.volume
  $lc = [double]$ld.close

  $volRatioPct = 0.0
  if ($lv -gt 0) { $volRatioPct = [Math]::Round($cv2 / $lv * 100, 1) }

  $sc = 0
  for ($j = $lastLimitIdx + 1; $j -lt $klines.Count; $j++) {
    if ([double]$klines[$j].volume -le $lv * 0.75) { $sc++ }
  }

  $sr = 1.0
  if ($daysSince -gt 0) { $sr = [double]$sc / [double]$daysSince }

  $c10 = @($klines | Select-Object -Last 10 | ForEach-Object { [double]$_.close })
  $c20 = @($klines | Select-Object -Last 20 | ForEach-Object { [double]$_.close })
  $ma10 = ($c10 | Measure-Object -Average).Average
  $ma20 = ($c20 | Measure-Object -Average).Average
  $d10 = [Math]::Abs(($cc - $ma10) / $ma10 * 100)
  $d20 = [Math]::Abs(($cc - $ma20) / $ma20 * 100)

  $nm = ""; if ($stock.name) { $nm = $stock.name }
  $pb = [Math]::Round(($lc - $cc) / $lc * 100, 2)

  $score = 0
  if ($volRatioPct -le 55) { $score += 25 }
  if ($sr -ge 0.7) { $score += 15 }
  if ($d10 -lt 3.5 -or $d20 -lt 3.5) { $score += 25 }
  if ($d10 -lt 1.5 -or $d20 -lt 1.5) { $score += 10 }
  if ($daysSince -ge 4 -and $daysSince -le 8) { $score += 10 }
  if ($pb -ge 3 -and $pb -le 12) { $score += 10 }

  $matched = ($volRatioPct -le 55) -and ($sr -ge 0.6) -and ($d10 -lt 3.5 -or $d20 -lt 3.5)

  $candidates += [PSCustomObject]@{
    code=$code; name=$nm; limitDate=$ld.date
    limitClose=[Math]::Round($lc,2); daysAfter=$daysSince
    curClose=[Math]::Round($cc,2); volRatio=$volRatioPct
    pullback=$pb; dMA10=[Math]::Round($d10,2); dMA20=[Math]::Round($d20,2)
    matched=$matched; score=$score
  }
}

$matchedList = $candidates | Where-Object { $_.matched } | Sort-Object score -Descending
$waitingList = $candidates | Where-Object { -not $_.matched } | Sort-Object score -Descending

Write-Output ""
Write-Output "==========================================="
Write-Output " Huimaqiang Analysis Report"
Write-Output " $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
Write-Output " Checked: $($candidates.Count) stocks"
Write-Output "==========================================="

if ($matchedList.Count -ge 0) {
  $mc = @($matchedList).Count
  if ($mc -gt 0) {
    Write-Output ""
    Write-Output "--- [SIGNAL: $mc stocks] ---"
    Write-Output ("{0,-8} {1,-8} {2,-10} {3,3} {4,8} {5,5}% {6,5}% {7,5}% {8,5}% {9,4}" -f "Code","Name","LimitDay","Day","Price","Pull%","Vol%","dMA10","dMA20","Sc")
    Write-Output ("-"*75)
    foreach ($c in $matchedList | Select-Object -First 15) {
      $nn = if ($c.name.Length -gt 6) { $c.name.Substring(0,6) } else { $c.name }
      Write-Output ("{0,-8} {1,-8} {2,-10} {3,3}d {4,8} {5,5}% {6,5}% {7,5}% {8,5}% {9,4}" -f $c.code,$nn,$c.limitDate,$c.daysAfter,$c.curClose,$c.pullback,$c.volRatio,$c.dMA10,$c.dMA20,$c.score)
    }
  }
}

$wc = @($waitingList).Count
if ($wc -gt 0) {
  Write-Output ""
  Write-Output "--- [WATCHING: $wc stocks] ---"
  foreach ($c in $waitingList | Select-Object -First 10) {
    $issues=@()
    if ($c.volRatio -gt 55) { $issues+="Vol>" }
    if ($c.dMA10 -ge 3.5 -and $c.dMA20 -ge 3.5 -and $c.dMA20 -gt 0) { $issues+="NoMA" }
    $is = if ($issues.Count -gt 0) { $issues -join "+" } else { "-" }
    Write-Output (" {0,-8} {1,-8} {2,-10} {3,2}d {4,8} {5,5}% {6,5}% {7}" -f $c.code,$c.name,$c.limitDate,$c.daysAfter,$c.curClose,$c.pullback,$c.volRatio,$is)
  }
}

Write-Output ""
Write-Output "Entry conditions: vol<=55% of limitDay + near MA10(<3.5%) + 3-8d pullback + not break limitLow"
Write-Output "Score breakdown: volShrink=25, shrinkRatio>70%=15, nearMA=25, touchingMA=10, timeWin=10, depth=10"
Write-Output "==========================================="

$result = @{ signals=@($matchedList).Count; total=$candidates.Count }
Write-Output ($result | ConvertTo-Json)
