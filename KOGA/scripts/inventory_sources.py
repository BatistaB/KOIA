"""Inventário de cobertura por gene AO09 das fontes brutas do KOGA.

Uso (da pasta KOGA):  python scripts/inventory_sources.py > reports/source_inventory.md
Lê data/raw/* e o GFF do FungiDB v71 do KOEXA. Só leitura; não altera nada.
"""
import csv, gzip, re, sys
from collections import defaultdict
from pathlib import Path

csv.field_size_limit(10**9)
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
GFF = ROOT.parent / "KOEXA" / "database" / "FungiDB_v71" / "FungiDB-71_AoryzaeRIB40.gff"
AO = re.compile(r"AO09\d{10}")


def one(pattern):
    hits = sorted(RAW.glob(pattern))
    if not hits:
        sys.exit(f"faltando: {pattern}")
    return hits[-1]


# ---- referência: genes AO09 do FungiDB v71
ref, ref_protein = set(), set()
for line in open(GFF, encoding="utf-8"):
    if line.startswith("#"):
        continue
    f = line.rstrip("\n").split("\t")
    if len(f) < 9:
        continue
    m = re.search(r"ID=([^;]+)", f[8])
    if f[2].endswith("gene") and m and AO.fullmatch(m.group(1)):
        ref.add(m.group(1))
        if f[2] == "protein_coding_gene":
            ref_protein.add(m.group(1))
N = len(ref)
rows = []


def pct(s):
    s = set(s) & ref
    return f"{len(s):,} ({100 * len(s) / N:.1f}%)"


# ---- UniProt
uni = defaultdict(set)
total_uni = reviewed = 0
with gzip.open(one("uniprot/*/uniprot_510516.tsv.gz"), "rt", encoding="utf-8") as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        total_uni += 1
        ids = set(AO.findall(r["Gene Names (ordered locus)"] + " " + r["Gene Names"]))
        if r["Reviewed"] == "reviewed":
            reviewed += 1
            uni["reviewed"] |= ids
        uni["any entry"] |= ids
        for col, key in [("Function [CC]", "function text"), ("Subcellular location [CC]", "subcellular location"),
                         ("EC number", "EC number"), ("Rhea ID", "Rhea reaction"), ("Gene Ontology IDs", "GO term"),
                         ("Signal peptide", "signal peptide"), ("Transmembrane", "transmembrane"),
                         ("PDB", "PDB structure"), ("AlphaFoldDB", "AlphaFold model"), ("InterPro", "InterPro"),
                         ("Pfam", "Pfam"), ("CAZy", "CAZy"), ("MEROPS", "MEROPS"),
                         ("Disruption phenotype", "disruption phenotype"), ("PubMed ID", "PubMed (any)")]:
            if r.get(col, "").strip():
                uni[col and key] |= ids
        if len(ids) > 1:
            uni["entry maps to >1 AO09"] |= ids
rows.append(("UniProt", f"{total_uni:,} entradas, {reviewed} revisadas (Swiss-Prot)"))

# ---- STRING
str_ids, str_map = set(), {}
with gzip.open(one("string/*/510516.protein.info.*.txt.gz"), "rt", encoding="utf-8") as fh:
    next(fh)
    for line in fh:
        sid, name = line.split("\t")[:2]
        str_ids.add(sid)
        m = AO.search(sid + " " + name)
        if m:
            str_map[sid] = m.group(0)
with gzip.open(one("string/*/510516.protein.aliases.*.txt.gz"), "rt", encoding="utf-8") as fh:
    next(fh)
    for line in fh:
        sid, alias = line.split("\t")[:2]
        if sid not in str_map and AO.fullmatch(alias):
            str_map[sid] = alias
links = links700 = phys = 0
partners = defaultdict(int)
with gzip.open(one("string/*/510516.protein.links.detailed.*.txt.gz"), "rt") as fh:
    next(fh)
    for line in fh:
        a, b, *_, score = line.split()
        links += 1
        if int(score) >= 700:
            links700 += 1
            partners[a] += 1
with gzip.open(one("string/*/510516.protein.physical.links.detailed.*.txt.gz"), "rt") as fh:
    phys = sum(1 for _ in fh) - 1
rows.append(("STRING", f"{len(str_ids):,} proteínas; {links // 2:,} pares de interação "
                       f"({links700 // 2:,} com score ≥ 700); {phys // 2:,} pares físicos"))
string_ao = set(str_map.values())
string_hi = {str_map[s] for s in partners if s in str_map}

# ---- KEGG
def kegg(name):
    out = defaultdict(set)
    for line in open(one(f"kegg/*/{name}.tsv"), encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if len(p) >= 2:
            g = p[0].replace("aor:", "")
            out[g].add(p[1])
    return out

k_list = kegg("list_aor"); k_ko = kegg("link_ko_aor"); k_path = kegg("link_pathway_aor")
k_ec = kegg("link_enzyme_aor"); k_mod = kegg("link_module_aor"); k_uni = kegg("conv_uniprot_aor")
rows.append(("KEGG (aor)", f"{len(k_list):,} genes; {len({p for v in k_path.values() for p in v}):,} vias"))

# ---- saída
print("# KOGA — inventário das fontes brutas\n")
print(f"Referência: FungiDB v71 RIB40, **{N:,} genes AO09** ({len(ref_protein):,} codificam proteína).\n")
print("Gerado por `scripts/inventory_sources.py`. Proveniência dos arquivos em `data/raw/PROVENANCE.tsv`.\n")
print("## Fontes\n\n| Fonte | Conteúdo |\n|---|---|")
for a, b in rows:
    print(f"| {a} | {b} |")
print("\n## Cobertura por gene AO09\n\n| Fonte | Campo | Genes AO09 cobertos |\n|---|---|---|")
for k in ["any entry", "reviewed", "function text", "subcellular location", "EC number", "Rhea reaction",
          "GO term", "signal peptide", "transmembrane", "InterPro", "Pfam", "CAZy", "MEROPS", "PDB structure",
          "AlphaFold model", "disruption phenotype", "PubMed (any)", "entry maps to >1 AO09"]:
    print(f"| UniProt | {k} | {pct(uni[k])} |")
print(f"| STRING | proteína ligada a AO09 | {pct(string_ao)} |")
print(f"| STRING | ≥1 parceiro com score ≥ 700 | {pct(string_hi)} |")
for lab, d in [("gene listado", k_list), ("KO (ortologia KEGG)", k_ko), ("via (pathway)", k_path),
               ("EC", k_ec), ("módulo", k_mod), ("ligado a UniProt", k_uni)]:
    print(f"| KEGG | {lab} | {pct(d)} |")
extra = {g for g in k_list if AO.fullmatch(g)} - ref
print(f"\nIDs AO09 do KEGG ausentes no FungiDB v71: {len(extra)}"
      f"{' (ex.: ' + ', '.join(sorted(extra)[:5]) + ')' if extra else ''}.")
