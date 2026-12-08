# Regenera o protótipo da página do gene (33 genes) a partir do banco KOGA e do KOEXA.
# Saídas: koga_gene_page_built.html (dados embutidos, para abrir localmente) e site/ (index.html + genes.json, para publicar).
$ErrorActionPreference = "Stop"
$py = Join-Path $PSScriptRoot "..\.venv\Scripts\python.exe"
$env:PYTHONIOENCODING = "utf-8"
Push-Location (Join-Path $PSScriptRoot "..\..\KOEXA")   # mock_data lê matrizes do KOEXA por caminho relativo
& $py (Join-Path $PSScriptRoot "mock_data.py")
& $py (Join-Path $PSScriptRoot "mock_compact.py")
Pop-Location
& $py -c @"
t=open(r'$PSScriptRoot\koga_gene_page.html',encoding='utf-8').read(); d=open(r'$PSScriptRoot\koga_mock_data.json',encoding='utf-8').read()
open(r'$PSScriptRoot\koga_gene_page_built.html','w',encoding='utf-8').write(t.replace('__DATA__',d.replace('</','<'+chr(92)+'/')))
import os; os.makedirs(r'$PSScriptRoot\site',exist_ok=True)
open(r'$PSScriptRoot\site\index.html','w',encoding='utf-8').write(t.replace('__DATA__',''))
open(r'$PSScriptRoot\site\genes.json','w',encoding='utf-8').write(d)
"@
Write-Host "ok: mock regenerado"
