param(
    [Parameter(Mandatory = $true)][string]$PptxPath,
    [string]$OutDir = "preview",
    [int]$MaxWidth = 1600
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

$pptx = (Resolve-Path $PptxPath).Path
if (-not (Test-Path $OutDir)) {
    New-Item -ItemType Directory -Path $OutDir | Out-Null
}
$out = (Resolve-Path $OutDir).Path

$app = $null
$pres = $null
try {
    $app = New-Object -ComObject PowerPoint.Application
    $pres = $app.Presentations.Open($pptx, $true, $false, $false)

    $slideWidthPt = [double]$pres.PageSetup.SlideWidth
    $slideHeightPt = [double]$pres.PageSetup.SlideHeight
    $widthPx = [Math]::Min($MaxWidth, [int][Math]::Round($slideWidthPt))
    $heightPx = [int][Math]::Round($widthPx * $slideHeightPt / $slideWidthPt)

    $count = $pres.Slides.Count
    for ($i = 1; $i -le $count; $i++) {
        $name = "slide-{0:D2}.png" -f $i
        $path = Join-Path $out $name
        $pres.Slides.Item($i).Export($path, "PNG", $widthPx, $heightPx)
    }

    $escaped = $out.Replace('\', '\\')
    Write-Output ("{{`"ok`":true,`"slides`":{0},`"outDir`":`"{1}`"}}" -f $count, $escaped)
}
catch {
    $msg = $_.Exception.Message.Replace('\', '\\').Replace('"', '\"')
    Write-Output ("{{`"ok`":false,`"error`":`"{0}`"}}" -f $msg)
    exit 1
}
finally {
    if ($null -ne $pres) { try { $pres.Close() } catch {} }
    if ($null -ne $app) {
        try { $app.Quit() } catch {}
        try { [System.Runtime.InteropServices.Marshal]::ReleaseComObject($app) | Out-Null } catch {}
    }
}
