# Render slide.html ke PDF memakai Microsoft Edge headless.
$d = $PSScriptRoot
$edge = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$src = "file:///" + ($d -replace '\\','/' -replace ' ','%20') + "/slide.html"
& $edge --headless=new --disable-gpu --no-pdf-header-footer --user-data-dir="$env:TEMP\edgepdf" "--print-to-pdf=$d\241730035_Muhamad_Arief_Rachmatullah_Presentasi_P15.pdf" $src 2>&1 | Out-Null
Start-Sleep 2
