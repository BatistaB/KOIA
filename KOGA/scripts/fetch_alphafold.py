"""Baixa o resumo do AlphaFold DB (pLDDT médio e frações por faixa) para cada UniProt ligado a um gene AO09.

Retomável: o que já está no cache não é pedido de novo. Educado com o servidor (poucas conexões, pausa).
Uso (da pasta KOGA): .venv/Scripts/python.exe scripts/fetch_alphafold.py
Saída: data/raw/alphafold/<data>/summary.jsonl (uma linha por accession) + linha em PROVENANCE.tsv
"""
import hashlib
import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data" / "raw" / "alphafold"
FIELDS = ["entryId", "uniprotAccession", "latestVersion", "globalMetricValue", "fractionPlddtVeryHigh",
          "fractionPlddtConfident", "fractionPlddtLow", "fractionPlddtVeryLow", "modelCreatedDate", "sequenceChecksum"]

con = duckdb.connect(str(ROOT / "data" / "koga.duckdb"), read_only=True)
accs = sorted({a for (a,) in con.execute(
    "SELECT DISTINCT alias FROM gene_aliases WHERE namespace='UniProt' AND in_reference").fetchall()})
con.close()

existing = sorted(OUT_DIR.glob("*/summary.jsonl"))
out = existing[-1] if existing else OUT_DIR / datetime.now(timezone.utc).strftime("%Y-%m-%d") / "summary.jsonl"
out.parent.mkdir(parents=True, exist_ok=True)
done = set()
if out.exists():
    for line in open(out, encoding="utf-8"):
        done.add(json.loads(line)["acc"])
todo = [a for a in accs if a not in done]
print(f"{len(accs):,} accessions; {len(done):,} já no cache; {len(todo):,} a baixar -> {out}")


def get(acc):
    for attempt in range(4):
        try:
            req = urllib.request.Request(f"https://alphafold.ebi.ac.uk/api/prediction/{acc}",
                                         headers={"User-Agent": "KOGA-atlas/0.1 (research)"})
            with urllib.request.urlopen(req, timeout=40) as h:
                d = json.load(h)[0]
            return {"acc": acc, **{k: d.get(k) for k in FIELDS}}
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return {"acc": acc, "status": "no_model"}
            time.sleep(2 + attempt * 3)
        except Exception:
            time.sleep(2 + attempt * 3)
    return None  # falhou: fica para a próxima execução


n = 0
with open(out, "a", encoding="utf-8") as fh, ThreadPoolExecutor(max_workers=6) as ex:
    for r in ex.map(get, todo):
        if r:
            fh.write(json.dumps(r) + "\n")
            n += 1
            if n % 500 == 0:
                fh.flush()
                print(f"  {n:,}/{len(todo):,}")
print(f"baixados agora: {n:,}")

# proveniência (uma linha por estado do arquivo)
h = hashlib.sha256(out.read_bytes()).hexdigest()
prov = ROOT / "data" / "raw" / "PROVENANCE.tsv"
if h not in prov.read_text(encoding="utf-8"):
    with open(prov, "a", encoding="utf-8") as fh:
        fh.write("\t".join(["alphafold", out.parent.name, out.name, "https://alphafold.ebi.ac.uk/api/prediction/<accession>",
                            datetime.now(timezone.utc).isoformat(timespec="seconds"), str(out.stat().st_size), h]) + "\n")
