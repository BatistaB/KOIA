import json, re, gzip, glob
src = json.load(open("D:/KOIA/KOGA/mock/genes.json", encoding="utf-8"))
# Pfam -> InterPro (id e nome legível), do mesmo arquivo InterProScan do JGI
PF2IPR = {}
for line in gzip.open(glob.glob("D:/KOIA/KOGA/data/raw/mycocosm/*/Aspor1_GeneCatalog_proteins_*_IPR.tab.gz")[0], "rt", encoding="utf-8"):
    f = line.rstrip("\n").split("\t")
    if len(f) > 5 and f[3] == "HMMPfam":
        PF2IPR.setdefault(f[4], (f[1], f[2]))
EXP = {"IDA", "IMP", "IPI", "IGI", "IEP", "EXP"}
WEAK = re.compile(r"unknown function|uncharacterized|hypothetical|unnamed protein|predicted protein|^dna, sc", re.I)


def kind(c):
    ev = c.get("evidence", "") or ""
    if "ECO:0000269" in ev or ev in EXP:
        return "exp"
    if "Swiss-Prot" in ev or "ECO:0000250" in ev or "ECO:0000305" in ev or ev in {"TAS", "IC"}:
        return "cur"
    if c.get("method", "").startswith("transferência") or "ortholog" in c.get("value", "").lower()[:12]:
        return "orth"
    return "auto"


def lst(cl, a):
    return cl.get(a, [])


out = []
for g in src:
    cl = g["claims"]
    descs = []
    for a in ["protein_name", "function", "description"]:
        for c in lst(cl, a):
            t = c["value"]
            descs.append({"t": t, "src": c["source"], "attr": a, "k": kind(c), "weak": bool(WEAK.search(t))})
    # escolha da melhor descrição: revisada > específica não-ortóloga > resto
    order = {"exp": 0, "cur": 1, "auto": 2, "orth": 3}
    good = sorted([d for d in descs if not d["weak"] and d["attr"] != "function"], key=lambda d: (order[d["k"]], "domain-containing" in d["t"].lower(), -len(d["t"])))
    best = good[0] if good else None
    fn = next((d["t"] for d in descs if d["attr"] == "function"), None)
    # símbolo da referência (FungiDB) primeiro; os das outras fontes depois
    syms = list(dict.fromkeys([c["value"] for c in lst(cl, "symbol") if c["source"] == "FungiDB"] +
                              [c["value"] for c in lst(cl, "symbol") if c["source"] != "FungiDB"]))
    loc = []
    for c in lst(cl, "subcellular_location"):
        loc.append({"t": re.sub(r"\s*\{ECO:[^}]*\}", "", c["value"]).strip(), "src": "UniProt", "k": kind(c), "ev": c.get("evidence", "")})
    comp = [c.get("value_label", c["value"]) for c in lst(cl, "compartments_location")]
    go_c = sorted({(c.get("value_label") or c["value"], c.get("evidence", ""), c["source"]) for c in lst(cl, "go_component")})
    ec = sorted({(c["value"], c.get("value_label", "")) for c in lst(cl, "ec")})
    ecs = {}
    for v, l in ec:
        ecs.setdefault(v, l)
    paths = sorted({(c["value"], c.get("value_label") or c["value"]) for c in lst(cl, "kegg_pathway")}, key=lambda x: x[1])
    paths = [{"id": i, "name": n.replace(" - Aspergillus oryzae", "")} for i, n in paths]
    react = sorted({(c["value"].split("-")[-1], c.get("value_label") or c["value"]) for c in lst(cl, "reactome_pathway")}, key=lambda x: x[1])
    react = [{"id": f"R-HSA-{n}", "name": l} for n, l in react]
    ko = sorted({c["value"] for c in lst(cl, "kegg_ko")})
    kog = sorted({(c["value"], c.get("value_label", "")) for c in lst(cl, "kog")})
    cazy = sorted({c["value"] for c in lst(cl, "cazy")})
    pdb = sorted({c["value"] for c in lst(cl, "pdb")})
    # reações: texto limpo, EC, Rhea e evidência (UniProt "CATALYTIC ACTIVITY")
    cat = []
    for c in lst(cl, "catalytic_activity"):
        for blk in re.split(r"CATALYTIC ACTIVITY:\s*", c["value"]):
            if "Reaction=" not in blk:
                continue
            txt = re.search(r"Reaction=(.*?);\s*(?:Xref=|EC=|Evidence=|$)", blk + ";")
            cat.append({"text": (txt.group(1) if txt else "").rstrip(".").strip(),
                        "rhea": re.findall(r"Rhea:(RHEA:\d+)", blk),
                        "ec": (re.search(r"EC=([\d.\-n]+)", blk) or [None, ""])[1],
                        "k": "exp" if "ECO:0000269" in blk else "cur"})
    rhea_ids = sorted({("RHEA:" + c["value"].split(":")[-1]) for c in lst(cl, "rhea")})
    cof = []
    for c in lst(cl, "cofactor"):
        for m in re.finditer(r"Name=([^;]+); Xref=ChEBI:(CHEBI:\d+);\s*Evidence=\{([^}]*)\}", c["value"]):
            cof.append({"name": m.group(1), "chebi": m.group(2), "k": "exp" if "ECO:0000269" in m.group(3) else "cur"})
    ec_src = {}
    for c in lst(cl, "ec"):
        ec_src.setdefault(c["value"], set()).add(c["source"])
    ecs_full = [{"ec": e, "src": sorted(s)} for e, s in sorted(ec_src.items())]
    al = {}
    for a in g["aliases"]:
        if a["namespace"] in ("UniProt_entry_name",):
            continue
        al.setdefault(a["namespace"], set()).add((a["alias"], bool(a["ambiguous"])))
    aliases = [{"ns": k, "v": [{"a": x, "amb": amb} for x, amb in sorted(v)]} for k, v in sorted(al.items())]
    by_src = {}
    for a, cs in cl.items():
        for c in cs:
            by_src[c["source"]] = by_src.get(c["source"], 0) + 1
    e = g["expression"]
    r = e["rank"] if e else None
    EXPC = {"IDA", "IMP", "IPI", "IGI", "IEP", "EXP"}
    def go_kind(evs):
        codes = {e for _, e in evs}
        return "exp" if codes & EXPC else ("cur" if codes & {"ISS", "IBA", "IC", "TAS"} else "auto")
    gos = sorted(g["go"], key=lambda t: (go_kind(t["ev"]) != "exp", t["name"].lower()))
    gogroups = {ns: [{"id": t["id"], "name": t["name"], "k": go_kind(t["ev"]),
                      "ev": [f"{e} · {s}" for s, e in t["ev"]]} for t in gos if t["ns"] == ns]
                for ns in ("cellular_component", "molecular_function", "biological_process")}
    out.append({
        "id": g["gene_id"], "group": g.get("group", ""), "status": g.get("status"), "psim": g["psim"], "ptm": g["ptm"], "gog": gogroups, "sym": (syms[0] if syms else g["gene_id"]), "syms": syms,
        "best": best, "fn": fn, "descs": descs,
        "locus": {k: g["locus"][k] for k in ["seqid", "start", "end", "strand", "fungidb_description"]},
        "len": g["sequences"]["protein"]["length"], "mass": (lst(cl, "protein_mass_da") or [{"value": None}])[0]["value"],
        "sp": g["signal_peptide"],
        "dom": [dict(d, ipr=PF2IPR.get(d["id"], ("", ""))[0], ipr_name=d.get("desc") or PF2IPR.get(d["id"], ("", ""))[1],
                     src=d.get("src", "JGI MycoCosm InterProScan (Aspor1, 2012)")) for d in g["domains"]], "af": g["alphafold"], "pdb": pdb,
        "loc": loc, "comp": comp[:8], "goc": [list(x) for x in go_c][:8],
        "ec": [[k, v] for k, v in ecs.items()], "ko": ko, "paths": paths, "react": react, "kog": [list(x) for x in kog],
        "cazy": cazy, "cat": cat, "rhea": rhea_ids, "cof": cof, "ecs": ecs_full,
        "expr": None if not e else {"cls": r["expression_class"], "med": r["median_TPM"], "rank": r["rank_most_expressed"],
                                   "prev": r["prevalence_TPM_1"], "tau": r["Tau"], "all": e["all"], "top": e["top"], "low": e["low"]},
        "inter": g["interactions"], "nint": g["n_interactions"], "aliases": aliases, "links": g["links"], "bysrc": by_src,
    })
import math
def clean(o):
    if isinstance(o, float) and (math.isnan(o) or math.isinf(o)):
        return None
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, list):
        return [clean(v) for v in o]
    return o
s = json.dumps(clean(out), ensure_ascii=False, separators=(",", ":"), allow_nan=False)
open("D:/KOIA/KOGA/mock/koga_mock_data.json", "w", encoding="utf-8").write(s)
print(len(s), [o["best"]["t"][:50] if o["best"] else None for o in out])
