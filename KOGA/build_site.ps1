# Gera o site do KOGA para todos os genes codificantes, a partir do banco (data/koga.duckdb) e do KOEXA.
# Saída: site/index.html (página), site/index.json (índice de busca), site/g/NNN.json (fichas, ~100 genes cada).
# Rodar depois de build_koga.py + build_psim.py (ou de run_annotations.ps1). Publicar a pasta site/ como artifact.
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$py = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$env:PYTHONIOENCODING = "utf-8"
# 1) site standalone (publicável como artifact). $env:KOEXA_URL, se definido, liga o botão "Open in KOEXA".
& $py scripts/export_site.py
& $py scripts/export_sequences.py
& $py -c "import os; t=open('mock/koga_gene_page.html',encoding='utf-8').read(); open('site/index.html','w',encoding='utf-8').write(t.replace('__DATA__','').replace('__BASE__','').replace('__KOEXA__',os.environ.get('KOEXA_URL','')))"
Write-Host "ok: site/ pronto para publicar"

# 2) dentro do app do KOEXA (plataforma única): dados em public/data/koga/, página em public/koga/
$kx = Join-Path $PSScriptRoot "..\KOEXA\app\web\public"
if (Test-Path $kx) {
  & $py scripts/export_site.py --no-expr --out (Join-Path $kx "data\koga")
  & $py scripts/export_sequences.py --out (Join-Path $kx "data\koga")
  New-Item -ItemType Directory -Force (Join-Path $kx "koga") | Out-Null
  & $py -c "import sys; t=open('mock/koga_gene_page.html',encoding='utf-8').read(); open(sys.argv[1],'w',encoding='utf-8').write(t.replace('__DATA__','').replace('__BASE__','../data/koga/').replace('__KOEXA__','../'))" (Join-Path $kx "koga\index.html")
  Write-Host "ok: KOGA exportado para o KOEXA (public/data/koga + public/koga)"
}
