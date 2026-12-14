<#
.SYNOPSIS
  CI steps used by the Jenkinsfile. You can also run them by hand from any folder.

.DESCRIPTION
  The API and Selenium tests run against a separate copy of the stack: Docker Compose
  project "shop-ci", with its own containers and volumes. Tearing it down never touches
  the dev stack ("python-monolith-shop") or its shop_db data.

  The CI stack uses the same ports as the dev stack, because the Keycloak realm and the
  token issuer are fixed to localhost:27402/27403. So the dev stack must be stopped while
  CI runs; the check-ports step fails early if it isn't.

.EXAMPLE
  .\ci\ci.ps1 -Step unit          # backend unit tests, no Docker needed
  .\ci\ci.ps1 -Step check-ports   # fail if the dev stack is running
  .\ci\ci.ps1 -Step up            # build and start the shop-ci stack, wait until healthy
  .\ci\ci.ps1 -Step stack-tests   # API + Selenium tests against it
  .\ci\ci.ps1 -Step down          # remove the shop-ci containers and volumes
#>
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('unit', 'check-ports', 'up', 'stack-tests', 'logs', 'down')]
    [string]$Step
)

# Windows PowerShell 5.1 can treat a native tool's stderr output (docker writes its
# progress there) as an error, so don't stop on errors. Check exit codes instead.
$ErrorActionPreference = 'Continue'

$root = Split-Path $PSScriptRoot -Parent
Set-Location $root
if (-not $env:COMPOSE_PROJECT_NAME) { $env:COMPOSE_PROJECT_NAME = 'shop-ci' }
$python = if ($env:PYTHON) { $env:PYTHON } else { 'python' }
$reports = Join-Path $root 'reports'
New-Item -ItemType Directory -Force $reports | Out-Null

function Assert-Ok([string]$what) {
    if ($LASTEXITCODE -ne 0) {
        Write-Host "FAILED: $what (exit code $LASTEXITCODE)"
        exit 1
    }
}

# Creates the venv if it's missing and installs the requirements into it.
function Initialize-Venv([string]$dir, [string]$requirements) {
    if (-not (Test-Path "$dir/Scripts/python.exe")) {
        & $python -m venv $dir
        Assert-Ok "create venv $dir"
    }
    & "$dir/Scripts/python.exe" -m pip install --quiet --disable-pip-version-check -r $requirements
    Assert-Ok "pip install -r $requirements"
}

switch ($Step) {
    'unit' {
        Initialize-Venv 'backend/.venv' 'backend/requirements-dev.txt'
        Push-Location backend
        & ./.venv/Scripts/python.exe -m pytest -q --junitxml="$reports/unit.xml"
        $code = $LASTEXITCODE
        Pop-Location
        if ($code -ne 0) { Write-Host "Unit tests failed"; exit 1 }
    }

    'check-ports' {
        $ports = 27402, 27403, 27432, 27450
        $busy = Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue |
            Where-Object { $ports -contains $_.LocalPort } |
            Select-Object -ExpandProperty LocalPort -Unique
        if ($busy) {
            Write-Host "Port(s) $($busy -join ', ') already in use: the dev stack is probably running."
            Write-Host "Stop it first with 'docker compose stop' in the repo, then run the build again."
            exit 1
        }
        Write-Host "Ports $($ports -join ', ') are free."
    }

    'up' {
        docker compose up -d --build --wait
        Assert-Ok 'docker compose up'
    }

    'stack-tests' {
        Initialize-Venv 'tests/.venv' 'tests/requirements.txt'
        Push-Location tests
        # Run both suites even if the first fails, so both reports are written.
        & ./.venv/Scripts/python.exe -m pytest api -q --junitxml="$reports/api.xml"
        $api = $LASTEXITCODE
        & ./.venv/Scripts/python.exe -m pytest ui -q --junitxml="$reports/ui.xml"
        $ui = $LASTEXITCODE
        Pop-Location
        if ($api -ne 0 -or $ui -ne 0) { Write-Host "API tests exit $api, UI tests exit $ui"; exit 1 }
    }

    'logs' {
        docker compose logs --no-color | Out-File -Encoding utf8 "$reports/compose.log"
    }

    'down' {
        if ($env:COMPOSE_PROJECT_NAME -eq 'python-monolith-shop') {
            Write-Host "Refusing to remove the dev stack's volumes (COMPOSE_PROJECT_NAME=python-monolith-shop)."
            exit 1
        }
        docker compose down -v --remove-orphans
        Assert-Ok 'docker compose down'
    }
}
exit 0
