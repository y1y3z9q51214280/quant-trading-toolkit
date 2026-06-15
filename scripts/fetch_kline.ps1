param([string]$Codes,[int]$Days=30,[string]$OutputFile)
if (-not $Codes) { Write-Error "Need Codes param"; exit 1 }
$allResults=@{}
$codeList=$Codes -split ',' | ForEach-Object { $_.Trim() }
foreach ($code in $codeList) {
  $market=if($code.StartsWith('6')){1}else{0}
  $url="https://push2his.eastmoney.com/api/qt/stock/kline/get?secid=$market.$code&fields1=f1,f2,f3&fields2=f51,f52,f53,f54,f55,f56,f57,f58&klt=101&fqt=1&lmt=$Days&end=20500101"
  try {
    $jsonText = curl.exe -s -A "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36" -e "https://quote.eastmoney.com/" $url 2>$null
    $j = $jsonText | ConvertFrom-Json
    if($j -and $j.data -and $j.data.klines) {
      $k=@()
      foreach ($line in $j.data.klines) {
        $p=$line -split ','
        $k+=[PSCustomObject]@{date=$p[0];open=[double]$p[1];close=[double]$p[2];high=[double]$p[3];low=[double]$p[4];volume=[int64]$p[5];amount=[double]$p[6];amplitude=[double]$p[7]}
      }
      $allResults[$code]=@{market=$market;code=$code;name=if($j.data.name){$j.data.name}else{""};klines=$k}
    } else {
      $allResults[$code]=@{market=$market;code=$code;error="no data"}
    }
  } catch {
    $allResults[$code]=@{market=$market;code=$code;error=$_.Exception.Message}
  }
}
$result=@{timestamp=(Get-Date -Format "yyyy-MM-dd HH:mm:ss");count=$codeList.Count;stocks=$allResults}
$jsonText=$result | ConvertTo-Json -Depth 10
if($OutputFile) {
  $dir=[System.IO.Path]::GetDirectoryName($OutputFile)
  if(-not (Test-Path $dir)){New-Item -ItemType Directory -Path $dir -Force | Out-Null}
  $jsonText | Out-File $OutputFile -Encoding UTF8
}
$result
