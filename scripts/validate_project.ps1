[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$pythonCommand = Get-Command python -ErrorAction SilentlyContinue

if ($null -eq $pythonCommand) {
    throw 'Python was not found on PATH. Install Python 3.10+ or activate the project virtual environment first.'
}

Write-Host 'Validating Python syntax...'
$pythonFiles = Get-ChildItem -Path (Join-Path $projectRoot 'python') -Filter '*.py' -File
foreach ($file in $pythonFiles) {
    & $pythonCommand.Source -m py_compile $file.FullName
}

Write-Host 'Validating Power BI project metadata...'
$pbipPath = Join-Path $projectRoot 'dashboard\powerbi\SalesPerformance.pbip'
if (-not (Test-Path -LiteralPath $pbipPath)) {
    throw "PBIP file not found: $pbipPath"
}

$jsonFiles = Get-ChildItem -Path (Join-Path $projectRoot 'dashboard\powerbi') -Filter '*.json' -File -Recurse
foreach ($file in $jsonFiles) {
    Get-Content -LiteralPath $file.FullName -Raw | ConvertFrom-Json | Out-Null
}

Write-Host "Validation complete: $($pythonFiles.Count) Python files and $($jsonFiles.Count) JSON files checked."
