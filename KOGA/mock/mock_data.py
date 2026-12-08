import json, re, urllib.request
import duckdb, pandas as pd

KOGA = "D:/KOIA/KOGA/data/koga.duckdb"
KX = "D:/KOIA/KOEXA/"
CAT = {
 "Examples": ["AO090023000944", "AO090003000554", "AO090003001208"],
 "Secreted enzymes": ["AO090010000746", "AO090003000321", "AO090120000474", "AO090003001036", "AO090005000029", "AO090001000207", "AO090003001507", "AO090001000075", "AO090003001209"],
 "Regulators": ["AO090026000464", "AO090012000267", "AO090003001577", "AO090003000489", "AO090001000237"],
 "Development and conidiation": ["AO090005001041", "AO090003001587", "AO090009000260", "AO090026000532"],
 "UPR and secretion": ["AO090124000074", "AO090005000934", "AO090003000257", "AO090001000733", "AO090009000313"],
 "Kojic acid": ["AO090113000136", "AO090113000137", "AO090113000138"],
 "Genetic markers": ["AO090011000868", "AO090012001035"],
 "Little known (FungiDB: unknown function)": ["AO090001000008", "AO090001000036"],
}
GENE_CAT = {g: k for k, v in CAT.items() for g in v}
GENES = [g for v in CAT.values() for g in v]
c = duckdb.connect(KOGA, read_only=True)
q = lambda s, *a: c.execute(s, list(a)).fetchall()

er = json.load(open(KX + "app/web/public/data/expression_rank.json", encoding="utf-8"))
ercol = er["columns"]; rank = {r[0]: dict(zip(ercol, r)) for r in er["rows"]}
conds = {x["condition_id"]: x for x in json.load(open(KX + "app/web/public/data/conditions.json", encoding="utf-8"))}
med = pd.read_parquet(KX + "matrices/condition_aggregates/gene_by_condition_median_TPM.parquet")


def name_of(g):
    r = q("""SELECT value FROM claims WHERE gene_id=? AND attribute='symbol' LIMIT 1""", g)
    if r: return r[0][0]
    r = q("""SELECT value FROM claims WHERE gene_id=? AND attribute='description' AND source='FungiDB'""", g)
    return (r[0][0][:40] if r else g)


def af(acc):
    try:
        with urllib.request.urlopen(f"https://alphafold.ebi.ac.uk/api/prediction/{acc}", timeout=30) as h:
            d = json.load(h)[0]
        return {k: d[k] for k in ["globalMetricValue", "fractionPlddtVeryHigh", "fractionPlddtConfident",
                                  "fractionPlddtLow", "fractionPlddtVeryLow", "latestVersion", "entryId"]}
    except Exception as e:
        return {"error": str(e)}


out = []
for g in GENES:
    card = json.load(open(f"D:/KOIA/KOGA/data/gene_cards/{g}.json", encoding="utf-8"))
    cl = card["claims"]
    up = sorted({a["alias"] for a in card["aliases"] if a["namespace"] == "UniProt"})
    # domínios com posição (MycoCosm Pfam) + peptídeo sinal
    doms = []
    # preferir a rodada própria do KOGA (Pfam atual, com posição); cair para o MycoCosm se não houver
    run = q("SELECT run_id, database_release FROM annotation_runs WHERE annotation='pfam' ORDER BY finished_utc DESC LIMIT 1")
    if run:
        for acc, name, desc, s0, e0, sc, ev in q("""SELECT accession, name, description, env_from, env_to, score, i_evalue
                FROM domain_hits WHERE gene_id=? AND run_id=? ORDER BY env_from""", g, run[0][0]):
            doms.append({"id": acc.split(".")[0], "name": name, "desc": desc, "start": s0, "end": e0,
                         "score": sc, "evalue": ev, "src": f"Pfam {run[0][1]} (KOGA scan)"})
    for x in ([] if doms else cl.get("pfam", [])):
        m = re.search(r"posições ([\d;\-]+)", x.get("method", ""))
        if m:
            for seg in [x2 for x2 in m.group(1).split(";") if re.fullmatch(r"\d+-\d+", x2)]:
                s, e = seg.split("-"); doms.append({"id": x["value"], "name": x.get("value_label", ""), "start": int(s), "end": int(e)})
    sp = None
    for x in cl.get("signal_peptide", []):
        m = re.search(r"SIGNAL (\d+)\.\.(\d+)", x["value"])
        if m: sp = [int(m.group(1)), int(m.group(2))]
    s = med.loc[g] if g in med.index else None
    expr = None
    if s is not None:
        ss = s.sort_values(ascending=False)
        lab = lambda cid: conds.get(cid, {}).get("condition_label", cid)
        expr = {"rank": rank.get(g), "all": [round(float(v), 2) for v in s.values],
                "top": [[lab(k), round(float(v), 1)] for k, v in ss.head(6).items()],
                "low": [[lab(k), round(float(v), 2)] for k, v in ss.tail(3).items()],
                "n": int(len(s))}
    inter = [{"partner": i["partner"], "name": name_of(i["partner"]), "score": i["score"], "direct": i["max_direct"] > 0,
              "experiments": i["experiments"] > 0, "physical": i["physical"]} for i in card["interactions_score_ge_700"][:25]]
    nint = q("SELECT count(*), count(*) FILTER (WHERE max_direct_channel>0) FROM interactions WHERE (gene_a=? OR gene_b=?) AND combined_score>=700", g, g)[0]
    psim = c.execute("SELECT * FROM psim WHERE gene_id=?", [g]).fetchdf().to_dict("records")
    st = c.execute("SELECT annotation_class, has_experimental, has_function, has_domain, rule_version FROM gene_status WHERE gene_id=?", [g]).fetchone()
    # GO agrupado por termo: nome, aspecto, e todas as (fonte, evidência) que o afirmam
    go = {}
    for gid_, name, nsp, src, ev in q("""SELECT c.value, t.name, t.namespace, c.source, c.evidence FROM claims c
            LEFT JOIN go_terms t ON t.go_id=c.value WHERE c.gene_id=? AND c.attribute LIKE 'go_%'""", g):
        e = go.setdefault(gid_, {"id": gid_, "name": name or gid_, "ns": nsp or "", "ev": set()})
        e["ev"].add((src, ev))
    go = [dict(v, ev=sorted(v["ev"])) for v in go.values()]
    ptm = [dict(zip(["attr", "value", "note", "ev"], r)) for r in q("""SELECT attribute, value, value_label, evidence FROM claims
            WHERE gene_id=? AND source='UniProt' AND attribute IN ('glycosylation_site','disulfide_bond','lipidation','modified_residue','propeptide','mature_chain')""", g)]
    out.append({"gene_id": g, "group": GENE_CAT[g], "status": dict(zip(["cls", "exp", "fun", "dom", "rules"], st)) if st else None, "psim": psim[0] if psim else {}, "go": go, "ptm": ptm, "locus": card["locus"], "uniprot": up, "aliases": card["aliases"], "claims": cl,
                "sequences": card["sequences"], "domains": doms, "signal_peptide": sp, "expression": expr,
                "interactions": inter, "n_interactions": nint, "links": card["links"],
                "alphafold": af(up[0]) if up else None})
json.dump(out, open("D:/KOIA/KOGA/mock/genes.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0, default=str)
print([ (o["gene_id"], len(o["domains"]), o["signal_peptide"], o["alphafold"].get("globalMetricValue") if o["alphafold"] else None, o["expression"]["rank"]["expression_class"] if o["expression"] else None, o["n_interactions"]) for o in out])
