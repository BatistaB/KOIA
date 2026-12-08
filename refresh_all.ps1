# KOIA — reconstrói a plataforma inteira (KOEXA + KOGA) em um comando só.
#
# Ordem (ver INTEGRATION.md secao 3): o KOGA le o KOEXA, e o app do KOEXA le o
# export do KOGA. Por isso o KOEXA vem primeiro e o export do KOGA vem por ultimo.
#
#   .\refresh_all.ps1              # KOEXA refresh + export do KOGA (uso normal)
#   .\refresh_all.ps1 -BuildKoga   # idem, reconstruindo antes o banco do KOGA
#                                  # (so quando as fontes mudaram: demora)
#   .\refresh_all.ps1 -SkipKoexa   # so o lado do KOGA
#
# Cada passo que nao puder rodar e reportado como PULADO, nao derruba os outros.

[CmdletBinding()]
param(
  [switch]$BuildKoga,
  [switch]$SkipKoexa
)

$ErrorActionPreference = "Continue"
$root    = $PSScriptRoot
$koexa   = Join-Path $root "KOEXA"
$koga    = Join-Path $root "KOGA"
$atlas   = Join-Path $koexa ".venv\Scripts\atlas.exe"
$kogaPy  = Join-Path $koga  ".venv\Scripts\python.exe"
$env:PYTHONIOENCODING = "utf-8"

$ran = @(); $skipped = @()

function Invoke-Step {
  param([string]$Label, [string]$WorkDir, [scriptblock]$Body, [string[]]$Needs)

  foreach ($p in $Needs) {
    if (-not (Test-Path $p)) {
      Write-Host "PULADO: $Label -- nao encontrei $p" -ForegroundColor Yellow
      $script:skipped += $Label
      return
    }
  }
  Write-Host "`n=== $Label ===" -ForegroundColor Cyan
  Push-Location $WorkDir
  try {
    & $Body
    if ($LASTEXITCODE -ne 0 -and $null -ne $LASTEXITCODE) { throw "saiu com codigo $LASTEXITCODE" }
    $script:ran += $Label
  } catch {
    Write-Host "PULADO: $Label -- $($_.Exception.Message)" -ForegroundColor Yellow
    $script:skipped += $Label
  } finally {
    Pop-Location
    $global:LASTEXITCODE = 0
  }
}

# 1) KOEXA: banco, matrizes, classificacao e os JSON do app.
if (-not $SkipKoexa) {
  Invoke-Step -Label "KOEXA: atlas refresh" -WorkDir $koexa -Needs @($atlas) -Body {
    & $atlas refresh
  }
} else {
  Write-Host "PULADO (por opcao): KOEXA: atlas refresh" -ForegroundColor Yellow
  $skipped += "KOEXA: atlas refresh"
}

# 2) KOGA: banco proprio. So com -BuildKoga, porque baixa/reprocessa fontes.
if ($BuildKoga) {
  Invoke-Step -Label "KOGA: build_koga.py" -WorkDir $koga -Needs @($kogaPy, (Join-Path $koga "scripts\build_koga.py")) -Body {
    & $kogaPy scripts/build_koga.py
  }
}

# 3) KOGA: gera site/ E exporta as fichas para dentro do app do KOEXA.
#    E este passo que faz a juncao; sem ele o app mostra fichas velhas.
Invoke-Step -Label "KOGA: build_site.ps1 (site + export para o KOEXA)" -WorkDir $koga -Needs @((Join-Path $koga "build_site.ps1")) -Body {
  & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $koga "build_site.ps1")
}

# Resumo, e uma conferida em se o export chegou mesmo no app.
Write-Host "`n--------------------------------------------" -ForegroundColor Cyan
Write-Host "$($ran.Count) passo(s) rodaram, $($skipped.Count) pulado(s)."
foreach ($s in $skipped) { Write-Host "  pulado: $s" -ForegroundColor Yellow }

$kogaIndex = Join-Path $koexa "app\web\public\data\koga\index.json"
if (Test-Path $kogaIndex) {
  $age = (Get-Date) - (Get-Item $kogaIndex).LastWriteTime
  Write-Host ("export do KOGA no app: atualizado ha {0:N0} min" -f $age.TotalMinutes)
  if ($age.TotalHours -gt 1) {
    Write-Host "AVISO: o export nao foi regravado agora -- o app pode estar com fichas velhas." -ForegroundColor Yellow
  }
} else {
  Write-Host "AVISO: o app esta sem o export do KOGA (public/data/koga/index.json)." -ForegroundColor Yellow
}

Write-Host "`nPara ver o app:  cd KOEXA\app\web; npm run dev    ->  http://localhost:5173"
