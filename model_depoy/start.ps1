param([int]$Port = 8765, [string]$Python = '')
$ErrorActionPreference = 'Stop'
$demoRoot = $PSScriptRoot
$demoPython = $Python
if (-not $demoPython) {
    foreach ($demoCandidate in @(
        (Join-Path $demoRoot '.venv\Scripts\python.exe'),
        (Join-Path (Split-Path $demoRoot -Parent) '.venv\Scripts\python.exe')
    )) {
        if (Test-Path -LiteralPath $demoCandidate) { $demoPython = $demoCandidate; break }
    }
}
if (-not $demoPython) {
    $demoCommand = Get-Command python -ErrorAction SilentlyContinue
    if ($demoCommand) { $demoPython = $demoCommand.Source }
}
if (-not $demoPython) {
    throw 'Khong tim thay Python hien co. Dung -Python de chi dinh moi truong da co thu vien train. Khong tu cai package.'
}
$env:PYTHONDONTWRITEBYTECODE = '1'
& $demoPython -X utf8 -B (Join-Path $demoRoot 'server.py') --port $Port
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
