# docx 의 실제 쪽수를 센다. 추정하지 않는다.
#
#   powershell -File scripts/count_pages.ps1 report/final.docx
#   powershell -File scripts/count_pages.ps1 report/final.docx report/final.pdf
#
# 두 번째 인수를 주면 PDF 로도 내보낸다.
# python-docx 로는 쪽수를 알 수 없다. Word 가 조판해야 나온다.
# pywin32 가 없어도 PowerShell COM 으로 부를 수 있다 (chemprop-env 에 설치 금지).

param(
    [Parameter(Mandatory = $true)][string]$Docx,
    [string]$Pdf
)

# Windows 콘솔 기본 cp949 에서 한글이 깨지는 것을 막는다
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch {}

$src = (Resolve-Path $Docx).Path

$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    # 읽기 전용으로 연다 (제출물을 건드리지 않는다)
    $doc = $word.Documents.Open($src, $false, $true)
    $doc.Repaginate()

    $pages = $doc.ComputeStatistics(2)   # wdStatisticPages
    $words = $doc.ComputeStatistics(0)   # wdStatisticWords
    $chars = $doc.ComputeStatistics(3)   # wdStatisticCharacters

    Write-Output "파일   : $src"
    Write-Output "쪽수   : $pages 장   (상한 20장)"
    Write-Output "단어   : $words"
    Write-Output "글자   : $chars"
    Write-Output "표     : $($doc.Tables.Count) 개"
    Write-Output "그림   : $($doc.InlineShapes.Count) 개"

    # 수동 페이지 나누기 — 반쯤 빈 쪽의 원인이다
    $brk = 0
    $f = $doc.Content.Find
    $f.ClearFormatting()
    $f.Text = "^m"
    $f.Forward = $true
    $f.Wrap = 0          # wdFindStop
    while ($f.Execute()) { $brk++ }
    Write-Output "나누기 : $brk 개   (섹션마다 넣으면 빈 쪽이 생긴다)"

    if ($pages -gt 20) {
        Write-Output ""
        Write-Output "[초과] 20장을 $($pages - 20)장 넘었다."
        if ($brk -gt 1) {
            Write-Output "       페이지 나누기 $brk 개부터 뺀다. 본문을 줄이기 전에 이것부터 본다."
        }
    }
    else {
        Write-Output ""
        Write-Output "[통과] 20장 이내."
    }

    if ($Pdf) {
        # Repaginate/Find 가 문서를 "변경됨"으로 표시해 읽기 전용 내보내기가 막힌다.
        # 내용은 건드리지 않았으므로 변경 표시만 지운다.
        $doc.Saved = $true
        $out = [System.IO.Path]::GetFullPath((Join-Path (Get-Location) $Pdf))
        $doc.ExportAsFixedFormat($out, 17)   # wdExportFormatPDF
        Write-Output "PDF    : $out"
    }

    $doc.Close($false)
}
finally {
    $word.Quit()
}
