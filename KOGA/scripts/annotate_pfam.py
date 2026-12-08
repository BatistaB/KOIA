"""Anotação recorrente de domínios Pfam em todas as proteínas AO09 (FungiDB v71).

Cada rodada é identificada por (release do Pfam, sha256 do FASTA de proteínas). Se essa
combinação já foi rodada, o script não faz nada (seguro para agendar todo mês); use --force
para refazer. Nunca apaga rodadas anteriores: o banco guarda todas, com versão.

Uso (da pasta KOGA):
    .venv/Scripts/python.exe scripts/annotate_pfam.py            # usa o Pfam mais recente em data/raw/pfam/
    .venv/Scripts/python.exe scripts/annotate_pfam.py --force
Saída: data/annotations/pfam/<run_id>/domains.tsv.gz + manifest.json
Método: pyhmmer hmmsearch, limiares de inclusão "gathering" (GA) de cada família, como o Pfam/InterPro.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import os
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

import pyhmmer

ROOT = Path(__file__).resolve().parents[1]
PROTEINS = ROOT.parent / "KOEXA" / "database" / "FungiDB_v71" / "FungiDB-71_AoryzaeRIB40_AnnotatedProteins.fasta"
PFAM_DIR = ROOT / "data" / "raw" / "pfam"
OUT_DIR = ROOT / "data" / "annotations" / "pfam"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def latest_release() -> Path:
    rels = sorted((p for p in PFAM_DIR.iterdir() if (p / "Pfam-A.hmm.gz").exists()),
                  key=lambda p: [int(x) for x in p.name.split(".")])
    if not rels:
        raise SystemExit("Nenhum Pfam em data/raw/pfam/<release>/Pfam-A.hmm.gz")
    return rels[-1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--release", help="ex.: 39.0 (padrão: o mais recente baixado)")
    args = ap.parse_args()

    rel_dir = PFAM_DIR / args.release if args.release else latest_release()
    hmm_path = rel_dir / "Pfam-A.hmm.gz"
    prot_sha = sha256(PROTEINS)
    run_id = f"pfam{rel_dir.name}_fungidb71_{prot_sha[:10]}"
    run_dir = OUT_DIR / run_id
    manifest_path = run_dir / "manifest.json"
    if manifest_path.exists() and not args.force:
        print(f"Já rodado: {run_id}. Nada a fazer (use --force para refazer).")
        return
    run_dir.mkdir(parents=True, exist_ok=True)

    # clãs e descrições
    clans = {}
    with gzip.open(rel_dir / "Pfam-A.clans.tsv.gz", "rt", encoding="utf-8") as fh:
        for line in fh:
            p = line.rstrip("\n").split("\t")
            if len(p) >= 5:
                clans[p[0]] = (p[1], p[2])  # pfam acc -> (clan acc, clan id)

    alphabet = pyhmmer.easel.Alphabet.amino()
    with pyhmmer.easel.SequenceFile(str(PROTEINS), digital=True, alphabet=alphabet) as sf:
        seqs = sf.read_block()
    print(f"{len(seqs):,} proteínas; Pfam {rel_dir.name}; rodada {run_id}")

    t0 = time.time()
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    tmp = run_dir / "domains.tsv.gz.part"
    n_dom = n_fam = 0
    genes = set()
    cols = ["gene_id", "protein_id", "pfam_acc", "pfam_name", "pfam_description", "clan_acc", "clan_id",
            "env_from", "env_to", "ali_from", "ali_to", "hmm_from", "hmm_to", "hmm_length",
            "domain_score", "domain_bias", "i_evalue", "c_evalue", "sequence_score", "sequence_evalue"]
    with gzip.open(hmm_path, "rb") as raw, pyhmmer.plan7.HMMFile(raw) as hmms, \
            gzip.open(tmp, "wt", encoding="utf-8", newline="") as out:
        w = csv.writer(out, delimiter="\t")
        w.writerow(cols)
        for hits in pyhmmer.hmmsearch(hmms, seqs, bit_cutoffs="gathering", cpus=0):
            q = hits.query
            acc = q.accession.decode() if isinstance(q.accession, bytes) else q.accession
            name = q.name.decode() if isinstance(q.name, bytes) else q.name
            desc = q.description.decode() if isinstance(q.description, bytes) else (q.description or "")
            n_fam += 1
            clan = clans.get(acc.split(".")[0], ("", ""))
            for hit in hits.included:
                pid = hit.name.decode() if isinstance(hit.name, bytes) else hit.name
                gene = pid.split("-")[0]
                for d in hit.domains.included:
                    a = d.alignment
                    w.writerow([gene, pid, acc, name, desc, clan[0], clan[1],
                                d.env_from, d.env_to, a.target_from, a.target_to, a.hmm_from, a.hmm_to, len(q.consensus or "") or "",
                                round(d.score, 1), round(d.bias, 1), f"{d.i_evalue:.2e}", f"{d.c_evalue:.2e}",
                                round(hit.score, 1), f"{hit.evalue:.2e}"])
                    n_dom += 1
                    genes.add(gene)
    os.replace(tmp, run_dir / "domains.tsv.gz")

    manifest = {
        "run_id": run_id, "annotation": "Pfam-A domains",
        "started_utc": started, "finished_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "runtime_s": round(time.time() - t0), "host": platform.node(), "cpus": os.cpu_count(),
        "tool": {"name": "pyhmmer (HMMER3)", "version": pyhmmer.__version__, "function": "hmmsearch"},
        "parameters": {"bit_cutoffs": "gathering", "reported": "included hits and included domains only"},
        "database": {"name": "Pfam-A", "release": rel_dir.name, "file": str(hmm_path.relative_to(ROOT)),
                     "sha256": sha256(hmm_path)},
        "input": {"proteins": str(PROTEINS), "sha256": prot_sha, "n_proteins": len(seqs), "reference": "FungiDB v71 RIB40"},
        "results": {"families_searched": n_fam, "domains": n_dom, "proteins_with_domain": len(genes)},
        "output": {"file": "domains.tsv.gz", "sha256": sha256(run_dir / "domains.tsv.gz")},
    }
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest["results"]), f"{manifest['runtime_s']} s")


if __name__ == "__main__":
    main()
