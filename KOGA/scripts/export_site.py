"""Exporta o site do KOGA para TODOS os genes codificantes: índice de busca + dados por gene em pedaços.

Lê data/koga.duckdb e as matrizes do KOEXA. Processa tudo em lote (não gene a gene).
Saídas em site/ (pasta da página):
  index.json          um registro por gene: [id, símbolo, termos de busca, descrição curta, classe, pedaço, anotações "Tipo valor;..."]
  g/NNN.json          {gene_id: ficha} para ~100 genes cada
Uso (da pasta KOGA): .venv/Scripts/python.exe scripts/export_site.py [--only AO09... ]  (--only = subconjunto, p/ teste)
"""
from __future__ import annotations

import argparse
import glob
import gzip
import json
import math
import re
import time
from collections import defaultdict
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
KX = ROOT.parent / "KOEXA"
SITE = ROOT / "site"
SHARD = 100
ap = argparse.ArgumentParser()
ap.add_argument("--only", nargs="*")
ap.add_argument("--out", default=str(SITE))
ap.add_argument("--no-expr", action="store_true", help="omite o bloco expr (quando embutido no app do KOEXA, que já tem a expressão)")
args = ap.parse_args()
OUT = Path(args.out)
t0 = time.time()
c = duckdb.connect(str(ROOT / "data" / "koga.duckdb"), read_only=True)
df = lambda sql, *a: c.execute(sql, list(a)).fetchdf()

genes = df("SELECT * FROM genes WHERE gene_type='protein_coding' ORDER BY gene_id")
if args.only:
    genes = genes[genes.gene_id.isin(args.only)]
GL = list(genes.gene_id)
LOCI = genes.set_index("gene_id").to_dict("index")
GS = set(GL)

# ------------------------------------------------------------------ afirmações agrupadas por gene/atributo
ATTRS = ["protein_name", "function", "description", "symbol", "subcellular_location", "compartments_location", "ec",
         "kegg_pathway", "reactome_pathway", "kegg_ko", "kog", "cazy", "pdb", "catalytic_activity", "rhea", "cofactor",
         "protein_mass_da", "signal_peptide", "glycosylation_site", "disulfide_bond", "lipidation", "modified_residue",
         "propeptide", "mature_chain", "alphafold"]
cl = df(f"""SELECT gene_id, attribute, value, value_label, source, method, evidence FROM claims
            WHERE in_reference AND attribute IN ({','.join("'" + a + "'" for a in ATTRS)})""")
CL = defaultdict(lambda: defaultdict(list))
for r in cl.itertuples(index=False):
    if r.gene_id in GS:
        s_ = lambda v: v if isinstance(v, str) else ""
        CL[r.gene_id][r.attribute].append({"value": s_(r.value), "value_label": s_(r.value_label), "source": r.source,
                                           "method": s_(r.method), "evidence": s_(r.evidence)})
del cl
GO = defaultdict(dict)
for r in df("""SELECT c.gene_id, c.value, t.name, t.namespace, c.source, c.evidence FROM claims c
               LEFT JOIN go_terms t ON t.go_id=c.value WHERE c.in_reference AND c.attribute LIKE 'go_%'""").itertuples(index=False):
    if r.gene_id in GS:
        e = GO[r.gene_id].setdefault(r.value, {"id": r.value, "name": r.name if isinstance(r.name, str) else r.value, "ns": r.namespace if isinstance(r.namespace, str) else "", "ev": set()})
        e["ev"].add((r.source, r.evidence if isinstance(r.evidence, str) else ""))
AL = defaultdict(lambda: defaultdict(set))
for r in df("SELECT gene_id, namespace, alias, ambiguous FROM gene_aliases WHERE in_reference").itertuples(index=False):
    if r.gene_id in GS:
        AL[r.gene_id][r.namespace].add((r.alias, bool(r.ambiguous)))
PSIM = {r["gene_id"]: r for r in df("SELECT * FROM psim").to_dict("records")}
ST = {r[0]: r[1:] for r in c.execute("SELECT gene_id, annotation_class, has_experimental, has_function, has_domain, rule_version FROM gene_status").fetchall()}
PLEN = dict(c.execute("SELECT gene_id, max(length) FROM sequences WHERE seq_type='protein' GROUP BY 1").fetchall())

# domínios: rodada Pfam mais recente do KOGA + nomes InterPro do arquivo JGI
run = c.execute("SELECT run_id, database_release FROM annotation_runs WHERE annotation='pfam' ORDER BY finished_utc DESC LIMIT 1").fetchone()
DOM = defaultdict(list)
if run:
    for r in df("SELECT gene_id, accession, name, description, env_from, env_to FROM domain_hits WHERE run_id=? ORDER BY env_from", run[0]).itertuples(index=False):
        if r.gene_id in GS:
            DOM[r.gene_id].append({"id": r.accession.split(".")[0], "name": r.name, "desc": r.description,
                                   "start": int(r.env_from), "end": int(r.env_to), "src": f"Pfam {run[1]} (KOGA scan)"})
PF2IPR = {}
ipr_file = glob.glob(str(ROOT / "data/raw/mycocosm/*/Aspor1_GeneCatalog_proteins_*_IPR.tab.gz"))
for line in (gzip.open(ipr_file[0], "rt", encoding="utf-8") if ipr_file else []):
    f = line.rstrip("\n").split("\t")
    if len(f) > 5 and f[3] == "HMMPfam":
        PF2IPR.setdefault(f[4], (f[1], f[2]))

# nomes curtos (para parceiros de interação e para o índice)
SYM = {}
for g, v, s in c.execute("SELECT gene_id, value, source FROM claims WHERE attribute='symbol' AND in_reference ORDER BY source <> 'FungiDB'").fetchall():
    SYM.setdefault(g, v)
FDESC = dict(c.execute("SELECT gene_id, fungidb_description FROM genes").fetchall())
name_of = lambda g: SYM.get(g) or (FDESC.get(g) or g)[:40]

# interações: top 25 por gene (score >= 700) e contagens
it = df("""SELECT gene_a g, gene_b p, combined_score s, max_direct_channel d, experiments e, is_physical f FROM interactions WHERE combined_score>=700
           UNION ALL SELECT gene_b, gene_a, combined_score, max_direct_channel, experiments, is_physical FROM interactions WHERE combined_score>=700""")
it = it[it.g.isin(GS)].sort_values(["g", "s"], ascending=[True, False])
NINT = {g: (len(x), int((x.d > 0).sum())) for g, x in it.groupby("g")}
INTER = {g: [{"partner": r.p, "name": name_of(r.p), "score": int(r.s), "direct": bool(r.d > 0), "experiments": bool(r.e > 0),
              "physical": bool(r.f)} for r in x.head(25).itertuples(index=False)] for g, x in it.groupby("g")}
del it

# KOEXA
er = json.load(open(KX / "app/web/public/data/expression_rank.json", encoding="utf-8"))
RANK = {r[0]: dict(zip(er["columns"], r)) for r in er["rows"]}
COND = {x["condition_id"]: x.get("condition_label", x["condition_id"]) for x in json.load(open(KX / "app/web/public/data/conditions.json", encoding="utf-8"))}
MED = pd.read_parquet(KX / "matrices/condition_aggregates/gene_by_condition_median_TPM.parquet")
MED_COLS = list(MED.columns)

print(f"carregado em {time.time() - t0:.0f} s; {len(GL):,} genes")

# ------------------------------------------------------------------ regras de apresentação (iguais às do protótipo)
EXP = {"IDA", "IMP", "IPI", "IGI", "IEP", "EXP"}
WEAK = re.compile(r"unknown function|uncharacteri[sz]ed|hypothetical|unnamed protein|predicted protein|^dna, sc", re.I)


def kind(x):
    ev = x.get("evidence", "")
    if "ECO:0000269" in ev or ev in EXP:
        return "exp"
    if "Swiss-Prot" in ev or "ECO:0000250" in ev or "ECO:0000305" in ev or ev in {"TAS", "IC"}:
        return "cur"
    if x.get("method", "").startswith("transferência") or "ortholog" in x.get("value", "").lower()[:12]:
        return "orth"
    return "auto"


def go_kind(evs):
    codes = {e for _, e in evs}
    return "exp" if codes & EXP else ("cur" if codes & {"ISS", "IBA", "IC", "TAS"} else "auto")


def clean(o):
    if isinstance(o, float) and (math.isnan(o) or math.isinf(o)):
        return None
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if hasattr(o, "item"):  # numpy
        return clean(o.item())
    return o


def card(g):
    cl = CL.get(g, {})
    L = lambda a: cl.get(a, [])
    descs = [{"t": x["value"], "src": x["source"], "attr": a, "k": kind(x), "weak": bool(WEAK.search(x["value"]))}
             for a in ["protein_name", "function", "description"] for x in L(a)]
    order = {"exp": 0, "cur": 1, "auto": 2, "orth": 3}
    good = sorted([d for d in descs if not d["weak"] and d["attr"] != "function"],
                  key=lambda d: (order[d["k"]], "domain-containing" in d["t"].lower(), -len(d["t"])))
    syms = list(dict.fromkeys([x["value"] for x in L("symbol") if x["source"] == "FungiDB"] + [x["value"] for x in L("symbol") if x["source"] != "FungiDB"]))
    loc = [{"t": re.sub(r"\s*\{ECO:[^}]*\}", "", x["value"]).strip(), "src": "UniProt", "k": kind(x)} for x in L("subcellular_location")]
    cat = []
    for x in L("catalytic_activity"):
        for blk in re.split(r"CATALYTIC ACTIVITY:\s*", x["value"]):
            if "Reaction=" in blk:
                txt = re.search(r"Reaction=(.*?);\s*(?:Xref=|EC=|Evidence=|$)", blk + ";")
                cat.append({"text": (txt.group(1) if txt else "").rstrip(".").strip(), "rhea": re.findall(r"Rhea:(RHEA:\d+)", blk),
                            "ec": (re.search(r"EC=([\d.\-n]+)", blk) or [None, ""])[1], "k": "exp" if "ECO:0000269" in blk else "cur"})
    cof = [{"name": m.group(1), "chebi": m.group(2), "k": "exp" if "ECO:0000269" in m.group(3) else "cur"}
           for x in L("cofactor") for m in re.finditer(r"Name=([^;]+); Xref=ChEBI:(CHEBI:\d+);\s*Evidence=\{([^}]*)\}", x["value"])]
    ec_src = defaultdict(set)
    for x in L("ec"):
        ec_src[x["value"]].add(x["source"])
    sp = None
    for x in L("signal_peptide"):
        m = re.search(r"SIGNAL (\d+)\.\.(\d+)", x["value"])
        if m:
            sp = [int(m.group(1)), int(m.group(2))]
    gos = sorted([dict(v, ev=sorted(v["ev"])) for v in GO.get(g, {}).values()], key=lambda t: (go_kind(t["ev"]) != "exp", t["name"].lower()))
    gog = {ns: [{"id": t["id"], "name": t["name"], "k": go_kind(t["ev"]), "ev": [f"{e} · {s}" for s, e in t["ev"]]} for t in gos if t["ns"] == ns]
           for ns in ("cellular_component", "molecular_function", "biological_process")}
    al = AL.get(g, {})
    aliases = [{"ns": k, "v": [{"a": a, "amb": amb} for a, amb in sorted(v)]} for k, v in sorted(al.items()) if k != "UniProt_entry_name"]
    up = sorted(a for a, _ in al.get("UniProt", ()))
    links = {"FungiDB": f"https://fungidb.org/fungidb/app/record/gene/{g}",
             "CAoGDX (23 strains)": f"https://nribf21.nrib.go.jp/CAoGDX/search.cgi?prj=01949&sobj=gen&sgen_freetxt={g}",
             "CAoGDX (gene)": f"https://nribf21.nrib.go.jp/CAoGDX/gen.cgi?prj=01949&gnm=aor0-5&gen={g}",
             "KEGG": f"https://www.kegg.jp/entry/aor:{g}"}
    for u in up:
        links[f"UniProt {u}"] = f"https://www.uniprot.org/uniprotkb/{u}"
        links[f"STRING {u}"] = f"https://string-db.org/network/510516.{u}"
    expr = None
    if not args.no_expr and g in MED.index and g in RANK:
        s = MED.loc[g]
        ss = s.sort_values(ascending=False)
        r = RANK[g]
        expr = {"cls": r["expression_class"], "med": r["median_TPM"], "rank": r["rank_most_expressed"], "prev": r["prevalence_TPM_1"],
                "tau": r["Tau"], "all": [round(float(v), 1) for v in s.values],
                "top": [[COND.get(k, k), round(float(v), 1)] for k, v in ss.head(6).items()]}
    st = ST.get(g)
    loc_row = LOCI[g]
    afm = sorted({x["value"].rstrip(";") for x in L("alphafold")})
    for u in afm:
        links[f"AlphaFold {u}"] = f"https://alphafold.ebi.ac.uk/entry/{u}"
    return {
        "id": g, "status": dict(zip(["cls", "exp", "fun", "dom", "rules"], st)) if st else None, "psim": PSIM.get(g, {}),
        "ptm": [{"attr": a, "value": x["value"], "note": x["value_label"], "ev": x["evidence"]} for a in
                ("glycosylation_site", "disulfide_bond", "lipidation", "modified_residue", "propeptide", "mature_chain") for x in L(a) if x["source"] == "UniProt"],
        "gog": gog, "sym": syms[0] if syms else g, "syms": syms, "best": good[0] if good else None,
        "fn": next((d["t"] for d in descs if d["attr"] == "function"), None), "descs": descs,
        "locus": {"seqid": loc_row["seqid"], "start": int(loc_row["start"]), "end": int(loc_row["end"]), "strand": loc_row["strand"],
                  "fungidb_description": loc_row["fungidb_description"]},
        "len": PLEN.get(g), "mass": (L("protein_mass_da") or [{"value": None}])[0]["value"], "sp": sp,
        "dom": [dict(d, ipr=PF2IPR.get(d["id"], ("", ""))[0], ipr_name=d.get("desc") or PF2IPR.get(d["id"], ("", ""))[1]) for d in DOM.get(g, [])],
        "afm": afm,
        "pdb": sorted({x["value"] for x in L("pdb")}),
        "loc": loc, "comp": [x["value_label"] or x["value"] for x in L("compartments_location")][:8],
        "ec": [[k, ""] for k in sorted(ec_src)], "ecs": [{"ec": e, "src": sorted(s)} for e, s in sorted(ec_src.items())],
        "ko": sorted({x["value"] for x in L("kegg_ko")}),
        "paths": [{"id": i, "name": n.replace(" - Aspergillus oryzae", "")} for i, n in sorted({(x["value"], x["value_label"] or x["value"]) for x in L("kegg_pathway")}, key=lambda t: t[1])],
        "react": [{"id": f"R-HSA-{n}", "name": l} for n, l in sorted({(x["value"].split("-")[-1], x["value_label"] or x["value"]) for x in L("reactome_pathway")}, key=lambda t: t[1])],
        "kog": [list(t) for t in sorted({(x["value"], x["value_label"]) for x in L("kog")})],
        "cazy": sorted({x["value"] for x in L("cazy")}), "cat": cat,
        "rhea": sorted({"RHEA:" + x["value"].split(":")[-1] for x in L("rhea")}), "cof": cof,
        "expr": expr, "inter": INTER.get(g, []), "nint": list(NINT.get(g, (0, 0))), "aliases": aliases, "links": links,
    }


# ------------------------------------------------------------------ escrita
(OUT / "g").mkdir(parents=True, exist_ok=True)
for old in (OUT / "g").glob("*.json"):
    old.unlink()
index, shard, buf, total = [], 0, {}, 0
SEARCH_NS = ("UniProt", "UniProt_entry_name", "AO070", "AO080", "AO090_old", "AspGD_ASPL", "NCBI_locus_tag", "name")


def flush():
    global buf, shard, total
    if buf:
        s = json.dumps(clean(buf), ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        (OUT / "g" / f"{shard:03d}.json").write_text(s, encoding="utf-8")
        total += len(s)
        shard += 1
        buf = {}


for i, g in enumerate(GL):
    cd = card(g)
    buf[g] = cd
    terms = set(cd["syms"]) | {a for ns in SEARCH_NS for a, _ in AL.get(g, {}).get(ns, ())}
    rank = {"Experimentally characterized": 1, "Function predicted": 2, "Domain only": 3, "Protein of unknown function": 4}.get((cd["status"] or {}).get("cls"), 0)
    desc = "Protein of unknown function" if rank == 4 else (cd["best"]["t"].split(" (")[0] if cd["best"] else (FDESC.get(g) or ""))
    # termos de anotação para a busca, "Tipo valor" separados por ";" (Pfam, InterPro, CAZy, EC, KO, KOG)
    ann = [f"Pfam {d['id']}" for d in cd["dom"]] + [f"Pfam {d['name']}" for d in cd["dom"]] + [f"InterPro {d['ipr']}" for d in cd["dom"] if d["ipr"]]
    ann += [f"CAZy {z}" for z in cd["cazy"]] + [f"EC {e['ec']}" for e in cd["ecs"]] + [f"KO {k}" for k in cd["ko"]] + [f"KOG {k}" for k, _ in cd["kog"]]
    index.append([g, cd["sym"], " ".join(sorted(terms - {g, cd["sym"]})), desc[:90], rank, shard, ";".join(dict.fromkeys(ann))])
    if len(buf) >= SHARD:
        flush()
flush()
idx = json.dumps({"version": "KOGA site 0.1", "built": time.strftime("%Y-%m-%d"), "n": len(index), "shard_size": SHARD, "genes": index},
                 ensure_ascii=False, separators=(",", ":"))
(OUT / "index.json").write_text(idx, encoding="utf-8")
print(f"{len(index):,} genes · {shard} pedaços · dados {total / 1e6:.1f} MB · índice {len(idx) / 1e6:.2f} MB · {time.time() - t0:.0f} s")
