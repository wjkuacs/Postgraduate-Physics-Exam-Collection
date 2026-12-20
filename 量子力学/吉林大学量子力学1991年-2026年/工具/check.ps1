param([Parameter(Mandatory=$true)][string]$Year)

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
# script may sit in a subfolder: the project root is the folder containing main.tex
$root = if (Test-Path (Join-Path $here "main.tex")) { $here } else { Split-Path -Parent $here }
$dir  = Join-Path $root "build\chk_$Year"
New-Item -ItemType Directory -Force $dir | Out-Null

$src = Join-Path $root "chapter\$Year.tex"
if (-not (Test-Path $src)) { Write-Output "NO-FILE: $src"; exit 1 }

$head = Get-Content (Join-Path $root "main.tex") -Raw
# 把 main.tex 里连续的 \input{chapter/YYYY.tex} 整段替换为只看当前年份，便于单年隔离编译
$head = $head -replace '(?s)(?:\\input\{(?:chapter/)?\d{4}\.tex\}\s*)+', ('\input{' + $Year + '.tex}' + "`r`n")
Set-Content -Encoding utf8 (Join-Path $dir "chk.tex") $head
Copy-Item (Join-Path $root "说明.tex") $dir -Force
Copy-Item $src $dir -Force

Push-Location $dir
$x = & xelatex -interaction=nonstopmode -halt-on-error chk.tex 2>&1
$text = ($x | Out-String)
Pop-Location

if ($text -match 'Output written') {
    ($x | Select-String -Pattern '^!|LaTeX Error|Undefined control|Missing character|Output written' | Select-Object -Last 8) | ForEach-Object { $_.Line }
    Write-Output "COMPILE-OK"
    exit 0
} else {
    ($x | Select-String -Pattern '^!|Error|^l\.\d+' | Select-Object -Last 20) | ForEach-Object { $_.Line }
    Write-Output "COMPILE-FAIL"
    exit 1
}
