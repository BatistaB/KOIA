"""PSIM v0.1 — Protein Sequence Information Matrix do KOGA.

Roda depois de build_koga.py, no mesmo banco. Junta três camadas, sempre como afirmações com fonte:
  1. Cálculo próprio a partir da sequência AO09 (FungiDB v71): massa, pI, GRAVY, cisteínas,
     sequons de N-glicosilação (N-X-S/T, X≠P). Reprodutível; versão = PSIM_SEQ_VERSION.
  2. UniProt (anotação, com evidência ECO): glicosilação, pontes dissulfeto, lipidação/GPI,
     resíduos modificados, propeptídeo, peptídeo de trânsito, cadeia madura, motivos etc.
  3. Snapshot canônico da PSIM (KOEXA Archive_9_PSIM_Aory.xlsx), gerado no trabalho de modelagem da rota
     secretora do Bruno: SignalP 6.0, NetNGlyc 1.0, NetOGlyc 4.0, NetGPI 1.1, DeepTMHMM 1.0 e DeepLoc 2.1
     (localização das proteínas sem anotação UniProt). A coluna "Prediction"=SP significa ROTA SECRETÓRIA
     (peptídeo sinal + membrana plasmática/Golgi/RE/vacúolo + GPI), não "tem peptídeo sinal".
     O gerador histórico não foi totalmente recuperado: valem o snapshot e seus campos auditados
     (proveniência no Material Suplementar S2 do trabalho).
Saídas: tabelas `psim` (uma linha por gene), `go_terms`, afirmações novas em `claims`,
e data/psim/psim_v<versão>.tsv.

Uso (da pasta KOGA): .venv/Scripts/python.exe scripts/build_psim.py
"""
from __future__ import annotations

import csv
import gzip
import re
from collections import defaultdict
from pathlib import Path

import duckdb
import pandas as pd
from Bio.SeqUtils.ProtParam import ProteinAnalysis

PSIM_SEQ_VERSION = "0.1.0"
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
DB = ROOT / "data" / "koga.duckdb"
LEGACY = ROOT.parent / "KOEXA" / "database" / "FungiDB_v71" / "Archive_9_PSIM_Aory.xlsx"
OBO = ROOT.parent / "KOEXA" / "database" / "GeneOntology" / "go-basic.obo"
AO = re.compile(r"AO09\d{10}")
ECO = re.compile(r"ECO:\d{7}")
csv.field_size_limit(10**9)

con = duckdb.connect(str(DB))
pc = {g for (g,) in con.execute("SELECT gene_id FROM genes WHERE gene_type='protein_coding'").fetchall()}
claims = []


def claim(g, attr, value, source, release, record, method, evidence, label=""):
    if g and value not in (None, ""):
        claims.append((g, attr, str(value), label, source, release, record, method, evidence, g in pc))


# ------------------------------------------------------------------ GO: nomes e aspectos
go = []
cur = {}
for line in open(OBO, encoding="utf-8"):
    line = line.rstrip("\n")
    if line == "[Term]":
        if cur.get("id"):
            go.append((cur["id"], cur.get("name", ""), cur.get("namespace", ""), cur.get("obsolete", False)))
        cur = {}
    elif line.startswith("id: GO:"):
        cur["id"] = line[4:]
    elif line.startswith("name: "):
        cur["name"] = line[6:]
    elif line.startswith("namespace: "):
        cur["namespace"] = line[11:]
    elif line == "is_obsolete: true":
        cur["obsolete"] = True
if cur.get("id"):
    go.append((cur["id"], cur.get("name", ""), cur.get("namespace", ""), cur.get("obsolete", False)))
obo_ver = next((l.split(":", 1)[1].strip() for l in open(OBO, encoding="utf-8") if l.startswith("data-version:")), "?")

# ------------------------------------------------------------------ 1. cálculo próprio a partir da sequência
SEQ = ("KOGA PSIM seq", PSIM_SEQ_VERSION)
rows = {}
for gid, sid, seq in con.execute("SELECT gene_id, seq_id, sequence FROM sequences WHERE seq_type='protein'").fetchall():
    s = seq.rstrip("*").upper()
    clean = re.sub(r"[^ACDEFGHIKLMNPQRSTVWY]", "", s)
    pa = ProteinAnalysis(clean) if clean else None
    sequons = [m.start() + 1 for m in re.finditer(r"(?=N[^P][ST])", s)]
    r = dict(gene_id=gid, protein_id=sid, length=len(s),
             mw_kda=round(pa.molecular_weight() / 1000, 2) if pa else None,
             pi=round(pa.isoelectric_point(), 2) if pa else None,
             gravy=round(pa.gravy(), 3) if pa else None,
             cys=s.count("C"), n_glyc_sequons=len(sequons),
             n_glyc_sequon_positions=",".join(map(str, sequons)))
    rows[gid] = r
    m = "Biopython ProtParam" if pa else ""
    claim(gid, "mw_kda_calc", r["mw_kda"], *SEQ, sid, m, "calculado")
    claim(gid, "pi_calc", r["pi"], *SEQ, sid, m, "calculado")
    claim(gid, "gravy_calc", r["gravy"], *SEQ, sid, m, "calculado")
    claim(gid, "n_glyc_sequon", r["n_glyc_sequon_positions"], *SEQ, sid,
          "motivo N-X-S/T (X≠P); sequon não é sítio confirmado", "calculado", label=str(len(sequons)))

# ------------------------------------------------------------------ 2. UniProt: PTMs e processamento
ptm_path = sorted(RAW.glob("uniprot/*/uniprot_510516_ptm.tsv.gz"))[-1]
UP = ("UniProt", ptm_path.parent.name)
up2gene = defaultdict(set)
for acc, g in con.execute("SELECT alias, gene_id FROM gene_aliases WHERE namespace='UniProt'").fetchall():
    up2gene[acc].add(g)
FT = {"Glycosylation": "glycosylation_site", "Disulfide bond": "disulfide_bond", "Lipidation": "lipidation",
      "Modified residue": "modified_residue", "Cross-link": "cross_link", "Propeptide": "propeptide",
      "Transit peptide": "transit_peptide", "Chain": "mature_chain", "Topological domain": "topological_domain",
      "Intramembrane": "intramembrane", "Zinc finger": "zinc_finger", "Coiled coil": "coiled_coil", "Motif": "motif",
      "Repeat": "repeat", "DNA binding": "dna_binding", "Compositional bias": "compositional_bias"}
feat = defaultdict(lambda: defaultdict(list))
with gzip.open(ptm_path, "rt", encoding="utf-8") as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        gs = up2gene.get(r["Entry"], ())
        for col, attr in FT.items():
            for item in filter(None, re.split(r";\s*(?=[A-Z_]+ \d)", r.get(col, ""))):
                m = re.match(r"([A-Z_]+) (\d+)(?:\.\.(\d+))?", item)
                if not m:
                    continue
                a, b = int(m.group(2)), int(m.group(3) or m.group(2))
                note = (re.search(r'/note="([^"]*)"', item) or [None, ""])[1]
                ev = "; ".join(sorted(set(ECO.findall(item)))) or "UniProt"
                for g in gs:
                    claim(g, attr, f"{a}-{b}" if b != a else str(a), *UP, r["Entry"], note, ev, label=note)
                    feat[g][attr].append((a, b, note, ev))
        for g in gs:
            claim(g, "ptm_comment", r.get("Post-translational modification", "").removeprefix("PTM: "), *UP, r["Entry"], "UniProt PTM", "UniProt")
            claim(g, "biotechnological_use", r.get("Biotechnological use", "").removeprefix("BIOTECHNOLOGY: "), *UP, r["Entry"], "UniProt", "UniProt")
            claim(g, "protein_family", r.get("Protein families", ""), *UP, r["Entry"], "UniProt", "UniProt")
            for x in filter(None, r.get("GlyCosmos", "").split(";")):
                claim(g, "glycosmos", x, *UP, r["Entry"], "xref GlyCosmos (glicoproteína registrada)", "UniProt")

# ------------------------------------------------------------------ 3. Snapshot canônico da PSIM (KOEXA Archive_9)
LG = ("PSIM snapshot", "KOEXA Archive_9")
SNAP = "snapshot PSIM; gerador histórico não totalmente recuperado (Material Suplementar S2)"
TOOLS = {"secretory_route_pred": "rota secretora: SignalP 6.0 + localização (UniProt/DeepLoc 2.1: membrana plasmática, Golgi, RE, vacúolo) + GPI (NetGPI 1.1)",
         "n_glyc_pred_count": "NetNGlyc 1.0 (treinado em glicoproteínas humanas; transferência entre espécies)",
         "o_glyc_pred_count": "NetOGlyc 4.0 (treinado em glicoproteínas humanas/mamíferos; transferência entre espécies)",
         "gpi_anchor_pred": "NetGPI 1.1",
         "disulfide_pred_count": "ferramenta não especificada no texto do snapshot",
         "location_pred": "UniProt quando anotada; DeepLoc 2.1 nas demais"}
legacy = {}
OLD2NEW = {o: n for o, n in con.execute("""SELECT alias, any_value(gene_id) FROM gene_aliases WHERE namespace='AO090_old'
    AND alias NOT IN (SELECT gene_id FROM genes) GROUP BY alias HAVING count(DISTINCT gene_id)=1""").fetchall()}
if LEGACY.exists():
    x = pd.read_excel(LEGACY)
    for _, r in x.iterrows():
        raw_ids = set(AO.findall(f"{r.get('Genes', '')} {r.get('Aliases', '')}"))
        ids = {OLD2NEW.get(i, i) for i in raw_ids}  # IDs antigos -> gene atual (alias FungiDB)
        for g in ids:
            sp = str(r["Prediction"]).strip()
            loc = str(r.get("Subcellular location [CC]", "") or "").strip()
            legacy[g] = dict(sp=sp, n=int(r["N Glyc Count"]), o=int(r["O Glyc Count"]), gpi=int(r["GPI anchored?"]),
                             dsb=int(r["Disulfide bond"]), loc=loc if loc.lower() != "nan" else "", ambiguous=len(ids) > 1)
            rec = str(r["Entry"])
            ev = "predição · " + SNAP + ("; linha cobre vários genes" if len(ids) > 1 else "")
            vals = {"secretory_route_pred": "sim" if sp == "SP" else "não", "n_glyc_pred_count": int(r["N Glyc Count"]),
                    "o_glyc_pred_count": int(r["O Glyc Count"]), "gpi_anchor_pred": "sim" if int(r["GPI anchored?"]) else "não",
                    "disulfide_pred_count": int(r["Disulfide bond"]), "location_pred": legacy[g]["loc"]}
            for a, v in vals.items():
                claim(g, a, v, *LG, rec, TOOLS[a], ev)

# ------------------------------------------------------------------ matriz por gene
def first(sql, *a):
    return {g: v for g, v in con.execute(sql, list(a)).fetchall()}


sp_up = first("SELECT gene_id, any_value(value) FROM claims WHERE attribute='signal_peptide' AND source='UniProt' GROUP BY 1")
tm_up = first("SELECT gene_id, any_value(value) FROM claims WHERE attribute='transmembrane' AND source='UniProt' GROUP BY 1")
loc_up = first("SELECT gene_id, any_value(value) FROM claims WHERE attribute='subcellular_location' GROUP BY 1")
run = con.execute("SELECT run_id, database_release FROM annotation_runs WHERE annotation='pfam' ORDER BY finished_utc DESC LIMIT 1").fetchone()
pf = first("""SELECT gene_id, string_agg(name || ' ' || env_from || '-' || env_to, '; ' ORDER BY env_from)
              FROM domain_hits WHERE run_id=? GROUP BY 1""", run[0]) if run else {}
mat = []
for g in sorted(pc):
    r = rows.get(g, {"gene_id": g})
    f, L = feat.get(g, {}), legacy.get(g, {})
    spu = sp_up.get(g, "")
    gpi_up = any("GPI" in n for _, _, n, _ in f.get("lipidation", []))
    mat.append(dict(
        gene_id=g, length_aa=r.get("length"), mw_kda=r.get("mw_kda"), pi=r.get("pi"), gravy=r.get("gravy"), cys=r.get("cys"),
        signal_peptide_uniprot=(re.search(r"SIGNAL (\d+\.\.\d+)", spu) or [None, ""])[1],
        secretory_route_snapshot=(None if not L else L.get("sp") == "SP"), location_snapshot=L.get("loc", ""),
        tm_helices_uniprot=len(re.findall(r"TRANSMEM", tm_up.get(g, ""))),
        location_uniprot=re.sub(r"\s*\{[^}]*\}", "", loc_up.get(g, "").removeprefix("SUBCELLULAR LOCATION: "))[:200],
        pfam_domains=pf.get(g, ""), pfam_release=(run[1] if run else ""),
        n_glyc_sequons=r.get("n_glyc_sequons"), n_glyc_sequon_positions=r.get("n_glyc_sequon_positions", ""), n_glyc_sites_uniprot=sum(1 for a, b, n, e in f.get("glycosylation_site", []) if "N-linked" in n),
        o_glyc_sites_uniprot=sum(1 for a, b, n, e in f.get("glycosylation_site", []) if "O-linked" in n),
        n_glyc_pred_snapshot=L.get("n"), o_glyc_pred_snapshot=L.get("o"),
        disulfide_bonds_uniprot=len(f.get("disulfide_bond", [])), disulfide_pred_snapshot=L.get("dsb"),
        gpi_uniprot=gpi_up, gpi_pred_snapshot=(None if not L else bool(L.get("gpi"))),
        snapshot_row_ambiguous=L.get("ambiguous"),
    ))

con.execute("DELETE FROM claims WHERE source IN ('KOGA PSIM seq','PSIM legado','PSIM snapshot') OR (source='UniProt' AND attribute IN ({}))".format(
    ",".join(f"'{a}'" for a in list(FT.values()) + ["ptm_comment", "biotechnological_use", "protein_family", "glycosmos"])))
df = pd.DataFrame(claims, columns=["gene_id", "attribute", "value", "value_label", "source", "source_release",
                                   "source_record", "method", "evidence", "in_reference"]).drop_duplicates()
con.register("_c", df)
con.execute("INSERT INTO claims SELECT * FROM _c")
for name, data in [("psim", pd.DataFrame(mat)),
                   ("go_terms", pd.DataFrame(go, columns=["go_id", "name", "namespace", "obsolete"]).assign(obo_version=obo_ver))]:
    con.register("_t", data)
    con.execute(f"CREATE OR REPLACE TABLE {name} AS SELECT * FROM _t")
    con.unregister("_t")
out = ROOT / "data" / "psim"
out.mkdir(parents=True, exist_ok=True)
pd.DataFrame(mat).to_csv(out / f"psim_v{PSIM_SEQ_VERSION}.tsv", sep="\t", index=False)
p = pd.DataFrame(mat)
print(f"psim: {len(p):,} genes · afirmações novas: {len(df):,} · GO terms: {len(go):,} (obo {obo_ver})")
print(f"  peptídeo sinal UniProt {int((p.signal_peptide_uniprot != '').sum())} · rota secretora (snapshot) {int(p.secretory_route_snapshot.fillna(False).astype(bool).sum())}")
print(f"  sequons N-glyc >0: {int((p.n_glyc_sequons > 0).sum())} · N-glyc UniProt: {int((p.n_glyc_sites_uniprot > 0).sum())} · NetNGlyc>0: {int((p.n_glyc_pred_snapshot.fillna(0) > 0).sum())} · NetOGlyc>0: {int((p.o_glyc_pred_snapshot.fillna(0) > 0).sum())}")
print(f"  dissulfeto UniProt: {int((p.disulfide_bonds_uniprot > 0).sum())} · snapshot: {int((p.disulfide_pred_snapshot.fillna(0) > 0).sum())}")
print(f"  GPI UniProt: {int(p.gpi_uniprot.sum())} · NetGPI (snapshot): {int(p.gpi_pred_snapshot.fillna(False).astype(bool).sum())}")
print(f"  genes com linha no snapshot: {int(p.secretory_route_snapshot.notna().sum())}")

# ------------------------------------------------------------------ classe de anotação (regras versionadas)
# Ordem de prioridade; o primeiro critério atendido define a classe. Mudou a regra -> mude a versão.
CLASS_RULES = "1.0.0"
WEAK_RE = r"unknown function|uncharacteri[sz]ed|hypothetical|unnamed protein|predicted protein|^ortholog|^dna, sc|domain-containing|^conserved protein"
EXP_GO = "('IDA','IMP','IGI','IPI','IEP','EXP')"
con.execute(f"""CREATE OR REPLACE TABLE gene_status AS
WITH pcg AS (SELECT gene_id FROM genes WHERE gene_type='protein_coding'),
exp AS (SELECT DISTINCT gene_id FROM claims WHERE in_reference AND (
          (attribute LIKE 'go_%' AND evidence IN {EXP_GO})
          OR (source='UniProt' AND attribute IN ('function','catalytic_activity','subcellular_location') AND evidence LIKE '%ECO:0000269%')
          OR attribute='disruption_phenotype')),
fun AS (SELECT DISTINCT gene_id FROM claims WHERE in_reference AND (
          (attribute IN ('description','protein_name','function') AND NOT regexp_matches(lower(value), '{WEAK_RE}'))
          OR attribute IN ('ec','kegg_ko'))),
dom AS (SELECT DISTINCT gene_id FROM domain_hits UNION SELECT DISTINCT gene_id FROM claims WHERE in_reference AND attribute IN ('pfam','interpro'))
SELECT p.gene_id,
  CASE WHEN e.gene_id IS NOT NULL THEN 'Experimentally characterized'
       WHEN f.gene_id IS NOT NULL THEN 'Function predicted'
       WHEN d.gene_id IS NOT NULL THEN 'Domain only'
       ELSE 'Protein of unknown function' END AS annotation_class,
  CASE WHEN e.gene_id IS NOT NULL THEN 1 WHEN f.gene_id IS NOT NULL THEN 2 WHEN d.gene_id IS NOT NULL THEN 3 ELSE 4 END AS class_rank,
  (e.gene_id IS NOT NULL) AS has_experimental, (f.gene_id IS NOT NULL) AS has_function, (d.gene_id IS NOT NULL) AS has_domain,
  '{CLASS_RULES}' AS rule_version
FROM pcg p LEFT JOIN exp e USING(gene_id) LEFT JOIN fun f USING(gene_id) LEFT JOIN dom d USING(gene_id)""")
con.execute("DELETE FROM claims WHERE attribute='annotation_class'")
con.execute(f"""INSERT INTO claims SELECT gene_id, 'annotation_class', annotation_class, '', 'KOGA rules', 'annotation_class {CLASS_RULES}',
  gene_id, 'regras: experimental > função predita > só domínio > desconhecida', 'derivado', TRUE FROM gene_status""")
con.execute("CREATE OR REPLACE TABLE psim AS SELECT p.*, s.annotation_class FROM psim p LEFT JOIN gene_status s USING(gene_id)")
con.execute(f"COPY psim TO '{(out / f'psim_v{PSIM_SEQ_VERSION}.tsv').as_posix()}' (HEADER, DELIMITER '\t')")
for cls, n in con.execute("SELECT annotation_class, count(*) FROM gene_status GROUP BY 1, class_rank ORDER BY class_rank").fetchall():
    print(f"  {cls:30s} {n:>6,}")
