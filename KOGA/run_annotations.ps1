# Rodada recorrente de reanotação do KOGA (sugestão: mensal ou bimestral).
# 1) verifica se saiu Pfam novo e baixa; 2) roda o Pfam se a combinação (release, proteínas) for nova;
# 3) reconstrói o banco; 4) roda o benchmark (o histórico mostra o que a rodada acrescentou).
# Uso: powershell -File D:\KOIA\KOGA\run_annotations.ps1
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$py = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$env:PYTHONIOENCODING = "utf-8"

# --- Pfam: descobre a release atual no FTP do EBI
$base = "https://ftp.ebi.ac.uk/pub/databases/Pfam/current_release"
$notes = (Invoke-WebRequest "$base/relnotes.txt" -UseBasicParsing).Content
if ($notes -notmatch "RELEASE\s+([0-9]+\.[0-9]+)") { throw "Não consegui ler a release do Pfam" }
$rel = $Matches[1]
$dir = "data\raw\pfam\$rel"
if (-not (Test-Path "$dir\Pfam-A.hmm.gz")) {
    Write-Host "Pfam $rel novo: baixando (~630 MB)..."
    New-Item -ItemType Directory -Force $dir | Out-Null
    foreach ($f in "Pfam-A.hmm.gz", "Pfam-A.clans.tsv.gz", "Pfam.version.gz", "relnotes.txt") {
        # curl.exe retoma downloads interrompidos (-C -); o EBI às vezes derruba a conexão
        $ok = $false
        foreach ($i in 1..5) {
            curl.exe -sSfL -C - --retry 5 --retry-delay 10 -o "$dir\$f.part" "$base/$f"
            if ($LASTEXITCODE -eq 0) { $ok = $true; break }
            Write-Host "  $f : tentativa $i falhou, retomando..."
        }
        if (-not $ok) { throw "Falha ao baixar $f" }
        Move-Item -Force "$dir\$f.part" "$dir\$f"
    }
} else { Write-Host "Pfam $rel já baixado." }
& $py scripts/register_provenance.py pfam $rel $dir $base

# --- pfam2go (GO Consortium): baixa se a versão mudou
$p2gUrl = "http://current.geneontology.org/ontology/external2go/pfam2go"
$tmp = Join-Path $env:TEMP "pfam2go.txt"
curl.exe -sSfL --retry 5 -o $tmp $p2gUrl
$head = Get-Content $tmp -TotalCount 1
if ($head -match "version date:\s*(\d{4})/(\d{2})/(\d{2})") {
    $p2gDir = "data\raw\go\pfam2go_$($Matches[1])-$($Matches[2])-$($Matches[3])"
    if (-not (Test-Path "$p2gDir\pfam2go")) {
        New-Item -ItemType Directory -Force $p2gDir | Out-Null
        Move-Item -Force $tmp "$p2gDir\pfam2go"
        & $py scripts/register_provenance.py go (Split-Path $p2gDir -Leaf) $p2gDir "http://current.geneontology.org/ontology/external2go"
        Write-Host "pfam2go novo: $p2gDir"
    } else { Write-Host "pfam2go sem mudança." }
}

& $py scripts/annotate_pfam.py --release $rel
& $py scripts/build_koga.py
& $py scripts/build_psim.py
& $py scripts/report_and_export.py | Out-Null
& $py scripts/benchmark.py
