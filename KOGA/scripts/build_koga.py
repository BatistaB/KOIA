"""Constrói o banco KOGA v0.1 (data/koga.duckdb) a partir das fontes brutas.

Chave: AO09 (A. oryzae RIB40, FungiDB v71). Tudo o que não é identidade entra como
*afirmação* (tabela `claims`) com fonte, release, registro de origem, método e evidência.

Uso (da pasta KOGA):
    ../KOEXA/.venv/Scripts/python.exe scripts/build_koga.py
Recria o banco do zero a cada execução (é derivado; os brutos ficam em data/raw).
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote

import duckdb
import pandas as pd

csv.field_size_limit(10**9)
BUILD_VERSION = "0.1.0"
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
FDB = ROOT.parent / "KOEXA" / "database" / "FungiDB_v71"
DB = ROOT / "data" / "koga.duckdb"
AO = re.compile(r"AO09\d{10}")
ECO = re.compile(r"ECO:\d{7}")
FUNGIDB = ("FungiDB", "71")


def one(pattern: str) -> Path:
    hits = sorted(RAW.glob(pattern))
    if not hits:
        sys.exit(f"arquivo faltando: data/raw/{pattern}")
    return hits[-1]


def release_of(path: Path) -> str:
    return path.parent.name


def opener(path: Path):
    return gzip.open(path, "rt", encoding="utf-8") if path.suffix == ".gz" else open(path, encoding="utf-8")


claims: list[tuple] = []
aliases: list[tuple] = []


def claim(gene, attribute, value, source, release, record="", method="", evidence="", label=""):
    if gene and value not in (None, ""):
        claims.append((gene, attribute, str(value).strip(), label.strip(), source, release, record, method, evidence))


def alias(gene, namespace, value, source, release, method, relation="same_locus"):
    if gene and value:
        aliases.append((gene, namespace, value.strip(), source, release, method, relation))


# ------------------------------------------------------------------ FungiDB v71 (referência)
genes = {}
tx2gene = {}
for line in open(FDB / "FungiDB-71_AoryzaeRIB40.gff", encoding="utf-8"):
    if line.startswith("#"):
        continue
    f = line.rstrip("\n").split("\t")
    if len(f) < 9:
        continue
    attrs = dict(kv.split("=", 1) for kv in f[8].split(";") if "=" in kv)
    if f[2].endswith("_gene"):
        gid = attrs["ID"]
        genes[gid] = dict(gene_id=gid, gene_type=attrs.get("ebi_biotype", f[2]), seqid=f[0],
                          start=int(f[3]), end=int(f[4]), strand=f[6], fungidb_name=unquote(attrs.get("Name", "")),
                          fungidb_description=unquote(attrs.get("description", "")))
    elif "Parent" in attrs and f[2] in ("mRNA", "tRNA", "ncRNA", "rRNA"):
        tx2gene[attrs["ID"]] = attrs["Parent"]

for g in genes.values():
    d = g["fungidb_description"]
    method = ("transferência por ortólogo (texto automático)" if d.startswith("Ortholog(s)")
              else "anotação automática FungiDB")
    claim(g["gene_id"], "description", d, *FUNGIDB, g["gene_id"], method, "IEA")
    if g["fungidb_name"]:
        claim(g["gene_id"], "symbol", g["fungidb_name"], *FUNGIDB, g["gene_id"], "anotação FungiDB")

# histórico de produto b68 -> b71
with open(FDB / "FungiDB-71_AoryzaeRIB40_gene_product_updates_b71.txt", encoding="utf-8") as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        claim(r["gene_id"], "description_history", r["b68_product"], "FungiDB", "68", r["gene_id"],
              "produto anterior (substituído na b71)")

# sequências
seqs = []
for kind, fname in [("protein", "AnnotatedProteins"), ("cds", "AnnotatedCDSs"), ("transcript", "AnnotatedTranscripts")]:
    sid, buf, gene = None, [], None

    def flush():
        if sid:
            s = "".join(buf)
            seqs.append((gene, kind, sid, len(s), s, "FungiDB", "71"))

    for line in open(FDB / f"FungiDB-71_AoryzaeRIB40_{fname}.fasta", encoding="utf-8"):
        if line.startswith(">"):
            flush()
            sid = line[1:].split("|")[0].strip()
            m = re.search(r"gene=(\S+)", line)
            gene = m.group(1) if m else tx2gene.get(sid, sid.split("-")[0])
            buf = []
        else:
            buf.append(line.strip())
    flush()

# aliases do FungiDB (mesmo locus, anotações antigas)
for line in open(FDB / "FungiDB-71_AoryzaeRIB40_GeneAliases.txt", encoding="utf-8"):
    p = line.rstrip("\n").split("\t")
    for a in p[1:]:
        ns = ("AO070" if a.startswith("AO07") else "AO080" if a.startswith("AO08") else "AO090_old" if a.startswith("AO09")
              else "AspGD_ASPL" if a.startswith("ASPL") else "NCBI_locus_tag" if a.startswith("AOR_") else "name")
        alias(p[0], ns, a, *FUNGIDB, "arquivo GeneAliases")

# GO do FungiDB (com código de evidência)
seen = set()
for fname, tag in [("Curated_GO", "curado"), ("GO", "completo")]:
    for line in open(FDB / f"FungiDB-71_AoryzaeRIB40_{fname}.gaf", encoding="utf-8"):
        if line.startswith("!"):
            continue
        f = line.rstrip("\n").split("\t")
        key = (f[1], f[4], f[6], f[5])
        if key in seen or f[3].startswith("NOT"):
            continue
        seen.add(key)
        if f[6] == "ND":  # "no data": não é afirmação de função
            continue
        attr = {"P": "go_process", "F": "go_function", "C": "go_component"}[f[8]]
        claim(f[1], attr, f[4], *FUNGIDB, f[5], f"GAF {tag}; atribuído por {f[14]}", f[6])

# ------------------------------------------------------------------ UniProt
up_path = one("uniprot/*/uniprot_510516.tsv.gz")
UP = ("UniProt", release_of(up_path))
up2gene = defaultdict(set)
with opener(up_path) as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        acc = r["Entry"]
        found = {}
        for col, how in [("Gene Names (ordered locus)", "ordered locus"), ("Gene Names", "gene names"), ("KEGG", "xref KEGG")]:
            for a in AO.findall(r[col]):
                found.setdefault(a, how)
        if not found:
            continue
        status = r["Reviewed"]
        ev = "Swiss-Prot (revisado)" if status == "reviewed" else "TrEMBL (não revisado)"
        for gid, how in found.items():
            up2gene[acc].add(gid)
            alias(gid, "UniProt", acc, *UP, f"UniProt {how}")
            alias(gid, "UniProt_entry_name", r["Entry Name"], *UP, f"UniProt {how}")
            for x in filter(None, r["GeneID"].split(";")):
                alias(gid, "NCBI_GeneID", x, *UP, "xref UniProt")
            for x in filter(None, r["RefSeq"].split(";")):
                alias(gid, "RefSeq_protein", x.split(" ")[0], *UP, "xref UniProt")
            claim(gid, "symbol", r["Gene Names (primary)"], *UP, acc, "UniProt gene name", ev)
            claim(gid, "protein_name", r["Protein names"], *UP, acc, "UniProt protein name", ev)
            claim(gid, "function", r["Function [CC]"].removeprefix("FUNCTION: "), *UP, acc, "UniProt comentário",
                  "; ".join(sorted(set(ECO.findall(r["Function [CC]"])))) or ev)
            loc = r["Subcellular location [CC]"].removeprefix("SUBCELLULAR LOCATION: ")
            claim(gid, "subcellular_location", loc, *UP, acc, "UniProt comentário",
                  "; ".join(sorted(set(ECO.findall(loc)))) or ev)
            for col, attr in [("Catalytic activity", "catalytic_activity"), ("Cofactor", "cofactor"), ("Pathway", "pathway_text"),
                              ("Induction", "induction"), ("Disruption phenotype", "disruption_phenotype"),
                              ("Sequence similarities", "family"), ("Signal peptide", "signal_peptide"),
                              ("Transmembrane", "transmembrane"), ("Domain [FT]", "domain_feature"),
                              ("Active site", "active_site")]:
                claim(gid, attr, r[col], *UP, acc, f"UniProt {col}", "; ".join(sorted(set(ECO.findall(r[col])))) or ev)
            for x in filter(None, re.split(r";\s*", r["EC number"])):
                claim(gid, "ec", x, *UP, acc, "UniProt", ev)
            for x in filter(None, r["Rhea ID"].split()):
                claim(gid, "rhea", x, *UP, acc, "UniProt", ev)
            for col, attr in [("InterPro", "interpro"), ("Pfam", "pfam"), ("PDB", "pdb"), ("AlphaFoldDB", "alphafold"),
                              ("CAZy", "cazy"), ("MEROPS", "merops")]:
                for x in filter(None, r[col].split(";")):
                    claim(gid, attr, x, *UP, acc, f"xref UniProt {col}", ev)
            claim(gid, "protein_length", r["Length"], *UP, acc, "UniProt")
            claim(gid, "protein_mass_da", r["Mass"], *UP, acc, "UniProt")
            claim(gid, "uniprot_annotation_score", r["Annotation"], *UP, acc, "UniProt")

# ------------------------------------------------------------------ UniProt-GOA (GO com evidência ECO e quem atribuiu)
goa_files = sorted(RAW.glob("uniprot_goa/*/goa_510516.gpad"))
GO_NS = {}
_obo = ROOT.parent / "KOEXA" / "database" / "GeneOntology" / "go-basic.obo"
if _obo.exists():
    _cur = None
    for line in open(_obo, encoding="utf-8"):
        if line.startswith("id: GO:"):
            _cur = line[4:].strip()
        elif line.startswith("namespace:") and _cur:
            GO_NS[_cur] = line.split(":", 1)[1].strip()
GO_ATTR = {"biological_process": "go_process", "molecular_function": "go_function", "cellular_component": "go_component"}
# ECO -> código GO de 3 letras (para a página e o benchmark tratarem igual ao GAF do FungiDB)
ECO2CODE = {"ECO:0000314": "IDA", "ECO:0000315": "IMP", "ECO:0000316": "IGI", "ECO:0000353": "IPI", "ECO:0000270": "IEP",
            "ECO:0000269": "EXP", "ECO:0000250": "ISS", "ECO:0000318": "IBA", "ECO:0007826": "IEA", "ECO:0000256": "IEA",
            "ECO:0000501": "IEA", "ECO:0000265": "IEA", "ECO:0007322": "IEA", "ECO:0000366": "IEA", "ECO:0000305": "IC",
            "ECO:0000304": "TAS", "ECO:0000307": "ND"}
if goa_files:
    gp = goa_files[-1]
    for line in open(gp, encoding="utf-8"):
        if line.startswith("!"):
            continue
        f = line.rstrip("\n").split("\t")
        if len(f) < 10 or f[2].startswith("NOT"):
            continue
        code = ECO2CODE.get(f[5], f[5])
        if code == "ND":
            continue
        for gid in up2gene.get(f[1], ()):
            claim(gid, GO_ATTR.get(GO_NS.get(f[3], ""), "go_other"), f[3], "UniProt-GOA", gp.parent.name, f[1],
                  f"GOA {f[2]}; atribuído por {f[9]}; {f[4]}", code)

# ------------------------------------------------------------------ KEGG
kdir = one("kegg/*/list_aor.tsv").parent
KG = ("KEGG", kdir.name)


def kegg_rows(name):
    for line in open(kdir / f"{name}.tsv", encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if len(p) >= 2:
            yield p[0].removeprefix("aor:"), p[1:]


path_names = {k.removeprefix("path:"): v[0] for k, v in kegg_rows("list_pathway_aor")}
mod_names = {k.removeprefix("md:"): v[0] for k, v in kegg_rows("list_module")}
for gid, v in kegg_rows("list_aor"):
    alias(gid, "KEGG", f"aor:{gid}", *KG, "KEGG list")
    if len(v) >= 3:
        # formato KEGG: "<nome>; <produto>"; o nome GenBank do RIB40 é quase sempre "unnamed protein product"
        parts = [x for x in v[2].split("; ") if x.lower() not in ("unnamed protein product", "predicted protein")]
        claim(gid, "description", "; ".join(parts), *KG, f"aor:{gid}", "produto KEGG (GenBank)")
for gid, v in kegg_rows("link_ko_aor"):
    claim(gid, "kegg_ko", v[0].removeprefix("ko:"), *KG, f"aor:{gid}", "KEGG ortholog (KOALA)")
for gid, v in kegg_rows("link_pathway_aor"):
    p = v[0].removeprefix("path:")
    claim(gid, "kegg_pathway", p, *KG, f"aor:{gid}", "KEGG", label=path_names.get(p, ""))
for gid, v in kegg_rows("link_module_aor"):
    m = v[0].removeprefix("md:").split("_")[-1]
    claim(gid, "kegg_module", m, *KG, f"aor:{gid}", "KEGG", label=mod_names.get(m, ""))
for gid, v in kegg_rows("link_enzyme_aor"):
    claim(gid, "ec", v[0].removeprefix("ec:"), *KG, f"aor:{gid}", "KEGG")
for gid, v in kegg_rows("conv_ncbi-geneid_aor"):
    alias(gid, "NCBI_GeneID", v[0].removeprefix("ncbi-geneid:"), *KG, "KEGG conv")

# ------------------------------------------------------------------ STRING
info_path = one("string/*/510516.protein.info.*.txt.gz")
ST = ("STRING", release_of(info_path))
str2gene: dict[str, set] = defaultdict(set)
with opener(one("string/*/510516.protein.aliases.*.txt.gz")) as fh:
    next(fh)
    for line in fh:
        sid, a, _src = line.rstrip("\n").split("\t")
        if AO.fullmatch(a):
            str2gene[sid].add(a)
for sid, gs in str2gene.items():
    for g in gs:
        alias(g, "STRING", sid, *ST, "STRING aliases")
with opener(info_path) as fh:
    next(fh)
    for line in fh:
        sid, name, _size, ann = line.rstrip("\n").split("\t")
        for g in str2gene.get(sid, ()):
            if ann and "annotation not available" not in ann:
                claim(g, "description", ann, *ST, sid, "descrição STRING (derivada de UniProt)")
TERM_ATTR = {"Subcellular localization (COMPARTMENTS)": "compartments_location", "Reactome Pathways": "reactome_pathway",
             "Protein Domains (SMART)": "smart", "Annotated Keywords (UniProt)": "uniprot_keyword",
             "Local Network Cluster (STRING)": "string_cluster"}
with opener(one("string/*/510516.protein.enrichment.terms.*.txt.gz")) as fh:
    next(fh)
    for line in fh:
        sid, cat, term, desc = line.rstrip("\n").split("\t")
        if cat in TERM_ATTR:
            method, ev = cat, "STRING (integrado)"
            if cat == "Reactome Pathways":
                # "MAP-<n>" = via humana do Reactome (R-HSA-<n>) transferida pelo STRING por ortologia; não é dado de A. oryzae
                method = f"via humana Reactome R-HSA-{term.split('-')[-1]} transferida por ortologia (STRING)"
                ev = "transferência por ortologia (humano → A. oryzae)"
            for g in str2gene.get(sid, ()):
                claim(g, TERM_ATTR[cat], term, *ST, sid, method, ev, label=desc)
with opener(one("string/*/510516.protein.orthology.*.txt.gz")) as fh:
    next(fh)
    for line in fh:
        p = line.rstrip("\n").split("\t")
        if len(p) >= 3:
            for g in str2gene.get(p[0], ()):
                claim(g, "eggnog_group", p[2], *ST, p[0], f"eggNOG nível taxon {p[1]}")

# interações (score combinado >= 400 = confiança média), com evidência direta x transferida
DIRECT = ["neighborhood", "fusion", "cooccurence", "coexpression", "experiments", "database", "textmining"]
phys = set()
with opener(one("string/*/510516.protein.physical.links.detailed.*.txt.gz")) as fh:
    next(fh)
    for line in fh:
        a, b, *_ = line.split()
        phys.add((a, b))
inter = []
with opener(one("string/*/510516.protein.links.full.*.txt.gz")) as fh:
    head = next(fh).split()
    for line in fh:
        v = line.split()
        score = int(v[-1])
        if score < 400 or v[0] > v[1]:
            continue
        r = dict(zip(head, v))
        direct = {c: int(r[c]) for c in DIRECT}
        transferred = {c: int(r.get(f"{c}_transferred", 0)) for c in DIRECT}
        for ga in str2gene.get(v[0], ()):
            for gb in str2gene.get(v[1], ()):
                inter.append((ga, gb, score, max(direct.values()), max(transferred.values()),
                              int(r["experiments"]), int(r["experiments_transferred"]), int(r["database"]),
                              int(r["coexpression"]), int(r["textmining"]), (v[0], v[1]) in phys))

# ------------------------------------------------------------------ MycoCosm (JGI Aspor1, GeneCatalog 2012-08-08)
# Os nomes das proteínas JGI trazem o AO09 ("AO090009000001_mRNA"), então a ligação é direta.
myc_fa = one("mycocosm/*/Aspor1_GeneCatalog_proteins_*.aa.fasta.gz")
MC = ("MycoCosm", release_of(myc_fa))
jgi2gene = {}
with opener(myc_fa) as fh:
    for line in fh:
        if line.startswith(">"):
            _, _, pid, name = line[1:].strip().split("|", 3)
            m = AO.search(name)
            if m:
                jgi2gene[pid] = m.group(0)
                alias(m.group(0), "JGI_Aspor1_proteinId", pid, *MC, "nome da proteína JGI contém o AO09")


def myc_rows(kind):
    with opener(one(f"mycocosm/*/Aspor1_GeneCatalog_proteins_*_{kind}.tab.gz")) as fh:
        head = next(fh).lstrip("#").rstrip("\n").split("\t")
        for line in fh:
            r = dict(zip(head, line.rstrip("\n").split("\t")))
            g = jgi2gene.get(r["proteinId"])
            if g:
                yield g, r


for g, r in myc_rows("KOG"):
    # kogGroup é omitido: no arquivo JGI a classe "Cell cycle control…" vem com grupo "METABOLISM" (errado).
    claim(g, "kog", r["kogid"], *MC, r["proteinId"], f"KOG classe: {r['kogClass'].strip()}",
          "IEA", label=r["kogdefline"])
for g, r in myc_rows("IPR"):
    claim(g, "interpro", r["iprId"], *MC, r["proteinId"], "InterProScan JGI", "IEA", label=r["iprDesc"])
    if r["domainDb"] == "HMMPfam":
        pos = ";".join(f"{s}-{e}" for s, e in zip(r["domainStarts"].strip(",").split(","), r["domainEnds"].strip(",").split(",")))
        claim(g, "pfam", r["domainId"], *MC, r["proteinId"], f"InterProScan JGI; posições {pos}; score {r['score']}",
              "IEA", label=r["domainDesc"])
for g, r in myc_rows("GO"):
    attr = {"biological_process": "go_process", "molecular_function": "go_function",
            "cellular_component": "go_component"}.get(r["gotermType"], "go_other")
    claim(g, attr, r["goAcc"], *MC, r["proteinId"], "GO por InterPro2GO (JGI)", "IEA", label=r["goName"])
for g, r in myc_rows("KEGG"):
    claim(g, "ec", r["ecNum"], *MC, r["proteinId"], "JGI KEGG/EC", "IEA", label=r["definition"])
    if r["pathway"] not in ("", r"\N"):
        claim(g, "pathway_text", r["pathway"], *MC, r["proteinId"], f"JGI KEGG ({r['pathway_class']})", "IEA")

# ------------------------------------------------------------------ anotações próprias (rodadas recorrentes)
# Todas as rodadas entram em `domain_hits` (com run_id); só a mais recente de cada anotação vira afirmação.
import json as _json
runs, hits = [], []
for man in sorted((ROOT / "data" / "annotations").glob("*/*/manifest.json")):
    m = _json.loads(man.read_text(encoding="utf-8"))
    runs.append((m["run_id"], man.parent.parent.name, m["database"]["name"], m["database"]["release"],
                 m["tool"]["name"], m["tool"]["version"], _json.dumps(m["parameters"]), m["input"]["sha256"],
                 m["started_utc"], m["finished_utc"], m["results"]["domains"], m["results"]["proteins_with_domain"]))
    with gzip.open(man.parent / m["output"]["file"], "rt", encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            hits.append((m["run_id"], r["gene_id"], r["protein_id"], "Pfam", r["pfam_acc"], r["pfam_name"],
                         r["pfam_description"], r["clan_id"], int(r["env_from"]), int(r["env_to"]),
                         int(r["ali_from"]), int(r["ali_to"]), float(r["domain_score"]), float(r["i_evalue"])))
latest = {}
for run in runs:  # mais recente por anotação (ordem: data de término)
    if run[1] not in latest or run[9] > latest[run[1]][9]:
        latest[run[1]] = run
for h in hits:
    run = latest.get("pfam")
    if run and h[0] == run[0]:
        claim(h[1], "pfam", h[4].split(".")[0], "KOGA Pfam scan", f"Pfam {run[3]}", h[2],
              f"hmmsearch GA; env {h[8]}-{h[9]}; score {h[12]}; i-Evalue {h[13]:.1e}", "IEA", label=f"{h[5]}: {h[6]}")

# GO derivado do Pfam (pfam2go, mapeamento InterPro2GO do GO Consortium), aplicado à rodada Pfam mais recente
p2g_files = sorted((ROOT / "data" / "raw" / "go").glob("pfam2go_*/pfam2go"))
obo = ROOT.parent / "KOEXA" / "database" / "GeneOntology" / "go-basic.obo"
if latest.get("pfam") and p2g_files and obo.exists():
    ns, cur_id = {}, None
    for line in open(obo, encoding="utf-8"):
        if line.startswith("id: GO:"):
            cur_id = line[4:].strip()
        elif line.startswith("namespace:") and cur_id:
            ns[cur_id] = line.split(":", 1)[1].strip()
    p2g = defaultdict(list)
    p2g_rel = p2g_files[-1].parent.name
    for line in open(p2g_files[-1], encoding="utf-8"):
        m = re.match(r"Pfam:(PF\d+) \S+ > GO:(.+?) ; (GO:\d{7})", line)
        if m:
            p2g[m.group(1)].append((m.group(3), m.group(2)))
    ATTR = {"biological_process": "go_process", "molecular_function": "go_function", "cellular_component": "go_component"}
    run = latest["pfam"]
    done = set()
    for h in hits:
        if h[0] != run[0]:
            continue
        pf = h[4].split(".")[0]
        for go_id, go_name in p2g.get(pf, ()):
            if (h[1], go_id) in done:
                continue
            done.add((h[1], go_id))
            claim(h[1], ATTR.get(ns.get(go_id, ""), "go_other"), go_id, "KOGA pfam2go", f"Pfam {run[3]} + {p2g_rel}",
                  h[2], f"pfam2go via {pf} ({h[5]})", "IEA", label=go_name)

# ------------------------------------------------------------------ fontes
src_rows = []
with open(RAW / "PROVENANCE.tsv", encoding="utf-8") as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        src_rows.append((r["source"], r["release"], r["file"], r["url"], r["retrieved_utc"], int(r["bytes"]), r["sha256"]))
for line in open(FDB / "CHECKSUMS.sha256", encoding="utf-8"):
    if line.strip():
        h, fn = line.split(maxsplit=1)
        fn = fn.strip().lstrip("*")
        size = (FDB / fn).stat().st_size if (FDB / fn).exists() else None
        src_rows.append(("FungiDB", "71", fn, "https://fungidb.org (fornecido pelo usuário, 2026-09-20)", "2026-09-20", size, h))

# ------------------------------------------------------------------ gravar
DB.parent.mkdir(parents=True, exist_ok=True)
if DB.exists():
    DB.unlink()
con = duckdb.connect(str(DB))


def table(name, rows, cols):
    df = pd.DataFrame(rows, columns=cols).drop_duplicates()
    con.register("_df", df)
    con.execute(f"CREATE TABLE {name} AS SELECT * FROM _df")
    con.unregister("_df")
    return len(df)


n = {}
n["genes"] = table("genes", [tuple(g.values()) for g in genes.values()], list(next(iter(genes.values())).keys()))
n["sequences"] = table("sequences", seqs, ["gene_id", "seq_type", "seq_id", "length", "sequence", "source", "source_release"])
n["gene_aliases"] = table("gene_aliases", aliases, ["gene_id", "namespace", "alias", "source", "source_release", "mapping_method", "relation"])
n["claims"] = table("claims", claims, ["gene_id", "attribute", "value", "value_label", "source", "source_release",
                                       "source_record", "method", "evidence"])
n["interactions"] = table("interactions", inter, ["gene_a", "gene_b", "combined_score", "max_direct_channel",
                                                  "max_transferred_channel", "experiments", "experiments_transferred",
                                                  "database", "coexpression", "textmining", "is_physical"])
n["annotation_runs"] = table("annotation_runs", runs, ["run_id", "annotation", "database", "database_release", "tool",
                                                       "tool_version", "parameters", "proteins_sha256", "started_utc",
                                                       "finished_utc", "n_domains", "n_proteins_with_domain"])
n["domain_hits"] = table("domain_hits", hits, ["run_id", "gene_id", "protein_id", "database", "accession", "name",
                                               "description", "clan", "env_from", "env_to", "ali_from", "ali_to",
                                               "score", "i_evalue"])
n["sources"] = table("sources", src_rows, ["source", "release", "file", "url", "retrieved_utc", "bytes", "sha256"])

# IDs AO09 antigos citados por UniProt/KEGG/STRING etc. -> gene atual, pelo alias "AO090_old" do FungiDB.
# Só quando o ID antigo aponta para um único gene atual; o redirecionamento fica registrado no método.
con.execute("""CREATE TEMP TABLE old2new AS
  SELECT alias AS old_id, any_value(gene_id) AS new_id FROM gene_aliases
  WHERE namespace='AO090_old' AND alias NOT IN (SELECT gene_id FROM genes)
  GROUP BY alias HAVING count(DISTINCT gene_id)=1""")
n_remap = con.execute("SELECT count(*) FROM claims WHERE gene_id IN (SELECT old_id FROM old2new)").fetchone()[0]
con.execute("""UPDATE claims c SET method = coalesce(c.method,'') || ' [ID antigo ' || c.gene_id || ' → ' || o.new_id || ' via alias FungiDB]',
               gene_id = o.new_id FROM old2new o WHERE c.gene_id = o.old_id""")
con.execute("""UPDATE gene_aliases a SET mapping_method = a.mapping_method || ' [ID antigo ' || a.gene_id || ' → ' || o.new_id || ']',
               gene_id = o.new_id FROM old2new o WHERE a.gene_id = o.old_id AND a.namespace <> 'AO090_old'""")
con.execute("UPDATE interactions i SET gene_a = o.new_id FROM old2new o WHERE i.gene_a = o.old_id")
con.execute("UPDATE interactions i SET gene_b = o.new_id FROM old2new o WHERE i.gene_b = o.old_id")
con.execute("UPDATE domain_hits d SET gene_id = o.new_id FROM old2new o WHERE d.gene_id = o.old_id")
print(f"remapeadas      {n_remap:>10,} afirmações de IDs antigos para o gene atual")

# marcações de qualidade: genes fora da referência e aliases ambíguos
con.execute("""ALTER TABLE gene_aliases ADD COLUMN in_reference BOOLEAN;
UPDATE gene_aliases SET in_reference = gene_id IN (SELECT gene_id FROM genes);
ALTER TABLE gene_aliases ADD COLUMN ambiguous BOOLEAN;
UPDATE gene_aliases a SET ambiguous = (SELECT count(DISTINCT gene_id) > 1 FROM gene_aliases b
                                       WHERE b.namespace = a.namespace AND b.alias = a.alias);
ALTER TABLE claims ADD COLUMN in_reference BOOLEAN;
UPDATE claims SET in_reference = gene_id IN (SELECT gene_id FROM genes);""")

script_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
con.execute("CREATE TABLE build_info AS SELECT ? AS build_version, ? AS built_utc, ? AS script_sha256",
            [BUILD_VERSION, datetime.now(timezone.utc).isoformat(timespec="seconds"), script_hash])
con.close()
for k, v in n.items():
    print(f"{k:14s} {v:>10,}")
print(f"OK -> {DB}")
