# Ejecuta las pruebas de Juice Shop.
#   .\run_tests.ps1            -> pruebas normales (navegador visible)
#   .\run_tests.ps1 -Zap       -> pruebas pasando por OWASP ZAP (127.0.0.1:8082)
#   .\run_tests.ps1 -Headless  -> sin abrir ventana (como en CI/CD)
param(
    [switch]$Zap,
    [switch]$Headless,
    [string]$ZapProxy = "http://127.0.0.1:8082",
    [string]$Url = "http://localhost:3000"
)

if (-not (Test-Path ".\venv")) {
    Write-Host "Creando entorno virtual e instalando dependencias..."
    python -m venv venv
    .\venv\Scripts\python.exe -m pip install --upgrade pip
    .\venv\Scripts\python.exe -m pip install -r requirements.txt
    .\venv\Scripts\python.exe -m playwright install chromium
}

$env:JUICE_SHOP_URL = $Url
if ($Zap) { $env:ZAP_PROXY = $ZapProxy; Write-Host "Trafico via ZAP: $ZapProxy" }
else { Remove-Item Env:ZAP_PROXY -ErrorAction SilentlyContinue }

$extra = @()
if (-not $Headless) { $extra += "--headed" }

.\venv\Scripts\python.exe -m pytest @extra
Write-Host "`nReporte: reporte\reporte.html  |  Videos: test-results\"
