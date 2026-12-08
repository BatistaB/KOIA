"""Registra arquivos brutos baixados em data/raw/PROVENANCE.tsv (fonte, release, arquivo, url, data, bytes, sha256).

Uso: python scripts/register_provenance.py <fonte> <release> <pasta> <url_base>
Arquivos já registrados (mesmo caminho e sha256) não são duplicados.
"""
import csv
import hashlib
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROV = ROOT / "data" / "raw" / "PROVENANCE.tsv"
source, release, folder, base = sys.argv[1:5]
folder = Path(folder) if Path(folder).is_absolute() else ROOT / folder
seen = {(r["source"], r["release"], r["file"], r["sha256"]) for r in csv.DictReader(open(PROV, encoding="utf-8"), delimiter="\t")}
with open(PROV, "a", encoding="utf-8", newline="") as fh:
    for f in sorted(folder.iterdir()):
        if not f.is_file() or f.suffix == ".part":
            continue
        h = hashlib.sha256(f.read_bytes()).hexdigest()
        if (source, release, f.name, h) in seen:
            continue
        ts = datetime.fromtimestamp(f.stat().st_mtime, timezone.utc).isoformat(timespec="seconds")
        fh.write("\t".join([source, release, f.name, f"{base.rstrip('/')}/{f.name}", ts, str(f.stat().st_size), h]) + "\n")
        print("registrado", f.name)
