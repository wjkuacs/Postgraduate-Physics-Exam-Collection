# 把 PDF 的指定页渲染成 PNG，便于肉眼检查 TikZ 图效果。
# 用法： pwsh -File 工具/preview.ps1 -Pdf build\chk_2000\chk.pdf -Out build\prev2000 -Dpi 120 -Pages 1,2

param(
    [Parameter(Mandatory = $true)][string]$Pdf,
    [Parameter(Mandatory = $true)][string]$Out,
    [int]$Dpi = 120,
    [string]$Pages = ""
)

$py = "C:\Users\UserName\AppData\Local\Programs\Python\Python312\python.exe"
if (-not (Test-Path $py)) { $py = "python" }

$script = @'
import sys, os
import pymupdf
pdf, out, dpi, pages = sys.argv[1], sys.argv[2], int(float(sys.argv[3])), sys.argv[4]
d = pymupdf.open(pdf)
idx = [int(p) - 1 for p in pages.split(",") if p.strip()] if pages.strip() else list(range(d.page_count))
os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
for i in idx:
    if 0 <= i < d.page_count:
        f = "%s_p%d.png" % (out, i + 1)
        d[i].get_pixmap(dpi=dpi).save(f)
        print(f)
'@
$tmp = Join-Path $env:TEMP ("prev_" + [guid]::NewGuid().ToString("N") + ".py")
Set-Content -Path $tmp -Value $script -Encoding utf8
& $py $tmp $Pdf $Out $Dpi $Pages
Remove-Item $tmp -Force
