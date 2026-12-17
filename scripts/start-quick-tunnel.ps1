$ErrorActionPreference = "Stop"

$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$python = Join-Path $root ".venv\Scripts\python.exe"

if (-not (Test-Path $python)) {
    $python = (Get-Command python -ErrorAction Stop).Source
}

if (-not (Get-Command cloudflared -ErrorAction SilentlyContinue)) {
    throw "cloudflared не знайдено. Встановіть його з https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/"
}

$appProcess = Start-Process `
    -FilePath $python `
    -ArgumentList "app.py" `
    -WorkingDirectory $root `
    -PassThru

try {
    $ready = $false
    for ($attempt = 0; $attempt -lt 30; $attempt++) {
        try {
            Invoke-WebRequest `
                -Uri "http://127.0.0.1:5000/healthz" `
                -UseBasicParsing `
                -TimeoutSec 2 | Out-Null
            $ready = $true
            break
        } catch {
            Start-Sleep -Seconds 1
        }
    }

    if (-not $ready) {
        throw "Застосунок не відповів на http://127.0.0.1:5000/healthz"
    }

    Write-Host "Публічний URL з'явиться нижче. Не закривайте це вікно."
    & cloudflared tunnel --no-autoupdate --url "http://127.0.0.1:5000"
} finally {
    if ($appProcess -and -not $appProcess.HasExited) {
        Stop-Process -Id $appProcess.Id
    }
}
