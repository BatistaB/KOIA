"""Exporta, para cada gene codificante (RIB40, FungiDB v71), a região genômica com 1 kb antes e depois,
o modelo do gene (éxons, íntrons, UTRs, CDS), a proteína e uma varredura de motivos no promotor provável.

Tudo na orientação do gene (fita - é reverso-complementada). As sequências de mRNA e CDS são montadas na página
a partir da região + coordenadas, para não guardar a mesma sequência três vezes.
Saída: <out>/s/NNN.json, com a mesma divisão em pedaços do índice (<out>/index.json, gerado por export_site.py).
Uso (da pasta KOGA): .venv/Scripts/python.exe scripts/export_sequences.py [--out site]
"""
from __future__ import annotations

import argparse
import json
import re
import time
from collections import defaultdict
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
FDB = ROOT.parent / "KOEXA" / "database" / "FungiDB_v71"
GFF = FDB / "FungiDB-71_AoryzaeRIB40.gff"
GENOME = FDB / "FungiDB-71_AoryzaeRIB40_Genome.fasta"
PROT = FDB / "FungiDB-71_AoryzaeRIB40_AnnotatedProteins.fasta"
FLANK = 1000
ap = argparse.ArgumentParser()
ap.add_argument("--out", default=str(ROOT / "site"))
args = ap.parse_args()
OUT = Path(args.out)
t0 = time.time()

# Motivos de promotor (busca simples por consenso IUPAC nas duas fitas; NÃO são sítios validados).
# Janela: até 1 kb antes do início da transcrição (TSS) ou, sem UTR anotada, antes do ATG.
MOTIFS = [
    ("TATA box", "TATAWAW", "general", (-120, -20)),
    ("CCAAT box", "CCAAT", "general (HAP complex)", (-500, -30)),
    ("CreA", "SYGGRG", "carbon catabolite repression", None),
    ("AmyR", "CGGNNNNNNNNCGG", "amylolytic genes (CGG-N8-CGG)", None),
    ("XlnR", "GGCTAR", "xylanolytic / cellulolytic genes", None),
    ("AreA", "HGATAR", "nitrogen regulation (GATA)", None),
    ("PacC", "GCCARG", "ambient pH", None),
    ("HacA (UPRE)", "CAGNGTG", "unfolded protein response", None),
]
IUPAC = {"A": "A", "C": "C", "G": "G", "T": "T", "R": "[AG]", "Y": "[CT]", "S": "[CG]", "W": "[AT]", "K": "[GT]",
         "M": "[AC]", "B": "[CGT]", "D": "[AGT]", "H": "[ACT]", "V": "[ACG]", "N": "[ACGT]"}
COMP = str.maketrans("ACGTRYKMBVDHNacgtrykmbvdhn", "TGCAYRMKVBHDNtgcayrmkvbhdn")
rc = lambda s: s.translate(COMP)[::-1]
MOTIF_RE = [(n, cons, role, win, re.compile("(?=(" + "".join(IUPAC[c] for c in cons) + "))"),
             re.compile("(?=(" + "".join(IUPAC[c] for c in rc(cons)) + "))")) for n, cons, role, win in MOTIFS]

# ------------------------------------------------------------------ genoma
genome, name, buf = {}, None, []
for line in open(GENOME, encoding="utf-8"):
    if line.startswith(">"):
        if name:
            genome[name] = "".join(buf)
        name, buf = line[1:].split()[0].split("|")[0].strip(), []
    else:
        buf.append(line.strip().upper())
if name:
    genome[name] = "".join(buf)
prot = {}
pid = None
for line in open(PROT, encoding="utf-8"):
    if line.startswith(">"):
        m = re.search(r"gene=(\S+)", line)
        pid = m.group(1) if m else None
        prot.setdefault(pid, [])
    elif pid:
        prot[pid].append(line.strip())
prot = {k: "".join(v).rstrip("*") for k, v in prot.items()}

# ------------------------------------------------------------------ GFF: gene -> mRNA -> exon/CDS/UTR
genes, tx2gene = {}, {}
feats = defaultdict(lambda: defaultdict(list))
for line in open(GFF, encoding="utf-8"):
    if line.startswith("#"):
        continue
    f = line.rstrip("\n").split("\t")
    if len(f) < 9:
        continue
    a = dict(kv.split("=", 1) for kv in f[8].split(";") if "=" in kv)
    typ, s, e, strand = f[2], int(f[3]), int(f[4]), f[6]
    if typ == "protein_coding_gene":
        genes[a["ID"]] = {"seqid": f[0], "start": s, "end": e, "strand": strand}
    elif typ == "mRNA":
        tx2gene.setdefault(a["Parent"], a["ID"])  # primeiro transcrito = canônico
    elif typ in ("exon", "CDS", "five_prime_UTR", "three_prime_UTR"):
        feats[a["Parent"]][typ].append((s, e, f[7]))
print(f"genoma {len(genome)} seqs; {len(genes):,} genes; {time.time() - t0:.0f} s")


def to_local(s, e, rstart, rend, strand):
    """coordenadas genômicas (1-based, fechadas) -> posição 0-based meio-aberta na região orientada"""
    return (s - rstart, e - rstart + 1) if strand == "+" else (rend - e, rend - s + 1)


def record(gid):
    g = genes[gid]
    tx = tx2gene.get(gid)
    chrom = genome.get(g["seqid"])
    if not tx or chrom is None:
        return None
    ft = feats[tx]
    rstart, rend = max(1, g["start"] - FLANK), min(len(chrom), g["end"] + FLANK)
    region = chrom[rstart - 1:rend]
    if g["strand"] == "-":
        region = rc(region)
    up = g["start"] - rstart if g["strand"] == "+" else rend - g["end"]
    down = rend - g["end"] if g["strand"] == "+" else g["start"] - rstart
    loc = lambda s, e: to_local(s, e, rstart, rend, g["strand"])
    exons = sorted(loc(s, e) for s, e, _ in ft["exon"])
    cds = sorted(loc(s, e) for s, e, _ in ft["CDS"])
    gstart_genomic = {s: e for s, e, _ in ft["exon"]}
    exon_rows = []
    for i, (a, b) in enumerate(exons, 1):
        gs, ge = (rstart + a, rstart + b - 1) if g["strand"] == "+" else (rend - b + 1, rend - a)
        exon_rows.append({"n": i, "a": a, "b": b, "gs": gs, "ge": ge})
    introns = [(exons[i][1], exons[i + 1][0]) for i in range(len(exons) - 1)]
    tss = exons[0][0] if exons else up
    atg = cds[0][0] if cds else tss
    # varredura de motivos: 1 kb antes do TSS (ou do ATG), posições relativas ao TSS
    p0 = max(0, tss - FLANK)
    prom = region[p0:tss]
    hits = []
    for nm, cons, role, win, fw, rv in MOTIF_RE:
        for strand_lbl, pat in (("+", fw), ("-", rv)):
            for m in pat.finditer(prom):
                rel = (p0 + m.start()) - tss  # negativo = antes do TSS
                if win and not (win[0] <= rel <= win[1]):
                    continue
                hits.append([nm, rel, strand_lbl, m.group(1)])
    hits.sort(key=lambda h: (h[0], h[1]))
    return {"seqid": g["seqid"].replace("_A_oryzae_RIB40", ""), "strand": g["strand"], "rstart": rstart, "rend": rend,
            "gstart": g["start"], "gend": g["end"], "up": up, "down": down, "region": region,
            "exons": exon_rows, "introns": introns, "cds": cds, "tss": tss, "atg": atg,
            "utr_annotated": bool(ft["five_prime_UTR"] or ft["three_prime_UTR"]),
            "protein": prot.get(gid, ""), "motifs": hits, "tx": tx}


idx = json.load(open(OUT / "index.json", encoding="utf-8"))
shards = defaultdict(dict)
for r in idx["genes"]:
    rec = record(r[0]) if r[0] in genes else None
    if rec:
        shards[r[5]][r[0]] = rec
(OUT / "s").mkdir(parents=True, exist_ok=True)
for old in (OUT / "s").glob("*.json"):
    old.unlink()
total = 0
for s, d in shards.items():
    txt = json.dumps({"flank": FLANK, "motifs": [[n, c, r] for n, c, r, _ in MOTIFS], "genes": d}, separators=(",", ":"))
    (OUT / "s" / f"{s:03d}.json").write_text(txt, encoding="utf-8")
    total += len(txt)
print(f"{sum(len(d) for d in shards.values()):,} genes em {len(shards)} pedaços · {total / 1e6:.1f} MB · {time.time() - t0:.0f} s")
