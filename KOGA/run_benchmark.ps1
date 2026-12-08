# Reconstrói o banco KOGA, roda o benchmark e abre a página no navegador.
# Uso: clique direito > "Executar com o PowerShell", ou:  powershell -File D:\KOIA\KOGA\run_benchmark.ps1
# Parâmetro opcional: -Fetch  (baixa de novo fontes que faltarem antes de construir)
param([switch]$Fetch)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$py = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$env:PYTHONIOENCODING = "utf-8"
if ($Fetch) { bash scripts/fetch_sources.sh }
& $py scripts/build_koga.py
& $py scripts/build_psim.py
& $py scripts/report_and_export.py | Out-Null
& $py scripts/benchmark.py
Start-Process (Join-Path $PSScriptRoot "reports\benchmark.html")
