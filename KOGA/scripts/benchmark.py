"""Benchmark do KOGA: mede cobertura e qualidade do banco, guarda o histórico e gera uma página HTML.

Uso (da pasta KOGA):  ../KOEXA/.venv/Scripts/python.exe scripts/benchmark.py
Saídas:
    reports/benchmark_history.csv   uma linha por execução (para acompanhar a evolução)
    reports/benchmark.html          página única, abre no navegador com duplo clique
"""
from __future__ import annotations

import csv
import html
import json
from datetime import datetime, timezone
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "koga.duckdb"
KOEXA_DB = ROOT.parent / "KOEXA" / "database" / "atlas.duckdb"
HIST = ROOT / "reports" / "benchmark_history.csv"
OUT = ROOT / "reports" / "benchmark.html"
GOLD = ROOT / "benchmarks" / "gold_genes.json"

con = duckdb.connect(str(DB), read_only=True)
one = lambda sql, *a: con.execute(sql, list(a)).fetchone()[0]
N = one("SELECT count(*) FROM genes WHERE gene_type='protein_coding'")
PC = "gene_id IN (SELECT gene_id FROM genes WHERE gene_type='protein_coding')"
WEAK = "unknown function|uncharacterized|hypothetical|unnamed protein|predicted protein|^ortholog|^dna, sc"


def cov(where: str) -> int:
    return one(f"SELECT count(DISTINCT gene_id) FROM claims WHERE in_reference AND {PC} AND ({where})")


def cov_alias(ns: str) -> int:
    return one(f"SELECT count(DISTINCT gene_id) FROM gene_aliases WHERE in_reference AND {PC} AND namespace=?", ns)


koexa = 0
if KOEXA_DB.exists():
    con.execute(f"ATTACH '{KOEXA_DB.as_posix()}' AS kx (READ_ONLY)")
    # genes com medida de expressão (o catálogo do KOEXA lista todos; cópias idênticas, como amyB, ficam sem TPM próprio)
    koexa = one(f"SELECT count(*) FROM genes WHERE {PC} AND gene_id IN (SELECT DISTINCT canonical_gene_id FROM kx.gene_expression)")

# (id, nível, rótulo, genes cobertos ou None = ainda não implementado, fontes)
FIELDS = [
    ("description", 1, "Descrição informativa",
     cov(f"attribute IN ('description','protein_name','function') AND NOT regexp_matches(lower(value), '{WEAK}')"), "FungiDB, UniProt, KEGG, STRING"),
    ("curated_function", 1, "Função descrita em texto (UniProt)", cov("attribute='function'"), "UniProt"),
    ("reviewed", 1, "Entrada revisada (Swiss-Prot)", cov("source='UniProt' AND evidence LIKE 'Swiss-Prot%'"), "UniProt"),
    ("location", 1, "Localização subcelular", cov("attribute IN ('subcellular_location','compartments_location','go_component')"),
     "UniProt, STRING/COMPARTMENTS, GO"),
    ("location_exp", 1, "Localização com evidência experimental",
     cov("attribute IN ('subcellular_location','go_component') AND (evidence LIKE '%ECO:0000269%' OR evidence IN ('IDA','IMP','IPI','IGI','IEP'))"),
     "UniProt, GO"),
    ("secretion", 1, "Peptídeo sinal anotado", cov("attribute='signal_peptide'"), "UniProt"),
    ("sequence", 1, "Sequência de proteína",
     one(f"SELECT count(DISTINCT gene_id) FROM sequences WHERE seq_type='protein' AND {PC}"), "FungiDB"),
    ("uniprot_link", 1, "Ligado ao UniProt", cov_alias("UniProt"), "UniProt"),
    ("koexa", 1, "Com expressão no KOEXA", koexa, "KOEXA (433 corridas)"),
    ("literature", 1, "Literatura específica do gene", None, "biblioma KOIA (pendente)"),
    ("go", 2, "Gene Ontology (qualquer)", cov("attribute LIKE 'go_%'"), "FungiDB, UniProt, MycoCosm"),
    ("go_exp", 2, "GO com evidência experimental", cov("attribute LIKE 'go_%' AND evidence IN ('IDA','IMP','IPI','IGI','IEP','EXP')"), "FungiDB"),
    ("ec", 2, "EC (enzima)", cov("attribute='ec'"), "UniProt, KEGG, MycoCosm"),
    ("pathway", 2, "Via metabólica", cov("attribute IN ('kegg_pathway','reactome_pathway')"), "KEGG, Reactome"),
    ("ko", 2, "KEGG Orthology (KO)", cov("attribute='kegg_ko'"), "KEGG"),
    ("domains", 2, "Domínios (InterPro/Pfam)", cov("attribute IN ('interpro','pfam')"), "UniProt, MycoCosm"),
    ("pfam_pos", 2, "Domínios Pfam com posição (rodada KOGA)",
     one(f"""SELECT count(DISTINCT gene_id) FROM domain_hits WHERE {PC} AND run_id = (SELECT run_id FROM annotation_runs
             WHERE annotation='pfam' ORDER BY finished_utc DESC LIMIT 1)""") if one("SELECT count(*) FROM annotation_runs WHERE annotation='pfam'") else None,
     "KOGA Pfam scan (pyhmmer)"),
    ("kog", 2, "KOG", cov("attribute='kog'"), "MycoCosm"),
    ("structure", 2, "Estrutura (AlphaFold/PDB)", cov("attribute IN ('alphafold','pdb')"), "UniProt"),
    ("pdb", 2, "Estrutura experimental (PDB)", cov("attribute='pdb'"), "UniProt"),
    ("interactions", 2, "Interação STRING ≥ 700",
     one(f"SELECT count(DISTINCT g) FROM (SELECT gene_a g FROM interactions WHERE combined_score>=700 UNION SELECT gene_b FROM interactions WHERE combined_score>=700) WHERE g IN (SELECT gene_id FROM genes WHERE gene_type='protein_coding')"),
     "STRING"),
    ("orthology", 2, "Ortologia (eggNOG/KOG)", cov("attribute IN ('eggnog_group','kog')"), "STRING, MycoCosm"),
    ("strains", 2, "Genes nas 23 linhagens", None, "CAoGDX (aguardando NRIB)"),
    ("psim_seq", 2, "PSIM: propriedades calculadas (MW, pI, GRAVY, sequons)", cov("source='KOGA PSIM seq' AND attribute='pi_calc'"), "KOGA PSIM seq"),
    ("ptm_uniprot", 2, "PSIM: PTM anotada (glicosilação, dissulfeto, lipidação)",
     cov("source='UniProt' AND attribute IN ('glycosylation_site','disulfide_bond','lipidation','modified_residue')"), "UniProt"),
    ("psim_pred", 2, "PSIM: predições próprias versionadas (SignalP, GPI, glicosilação)", None, "a fazer (seção 5.3)"),
    ("phenotype", 3, "Fenótipo de mutante", cov("attribute='disruption_phenotype'"), "UniProt"),
    ("interventions", 3, "Intervenções de engenharia", None, "biblioma KOIA (pendente)"),
]

QUALITY = [
    ("weak_only", "Genes sem descrição informativa", N - FIELDS[0][3], "menor é melhor"),
    ("ortholog_text", "Descrição FungiDB só 'Ortholog(s) have…'", one("SELECT count(*) FROM genes WHERE fungidb_description LIKE 'Ortholog(s)%'"), "contexto"),
    ("cls_exp", "Classe: Experimentally characterized", one("SELECT count(*) FROM gene_status WHERE class_rank=1"), "maior é melhor"),
    ("cls_pred", "Classe: Function predicted", one("SELECT count(*) FROM gene_status WHERE class_rank=2"), "contexto"),
    ("cls_dom", "Classe: Domain only", one("SELECT count(*) FROM gene_status WHERE class_rank=3"), "contexto"),
    ("cls_unknown", "Classe: Protein of unknown function", one("SELECT count(*) FROM gene_status WHERE class_rank=4"), "menor é melhor"),
    ("ambiguous_alias", "Aliases ambíguos (>1 gene)", one("SELECT count(DISTINCT namespace||alias) FROM gene_aliases WHERE ambiguous"), "menor é melhor"),
    ("out_of_ref", "IDs AO09 citados fora da referência", one("SELECT count(DISTINCT gene_id) FROM claims WHERE NOT in_reference"), "menor é melhor"),
    ("direct_pct", "Interações com dado direto de A. oryzae (%)",
     round(100 * one("SELECT avg(CASE WHEN max_direct_channel>0 THEN 1 ELSE 0 END) FROM interactions"), 1), "contexto"),
    ("claims", "Afirmações no banco", one("SELECT count(*) FROM claims"), "contexto"),
    ("sources", "Arquivos de fonte registrados", one("SELECT count(*) FROM sources"), "contexto"),
]

# ---- gold set
gold = json.loads(GOLD.read_text(encoding="utf-8"))["checks"]
results = []
for c in gold:
    if c["kind"] == "alias":
        ok = one("SELECT count(*) FROM gene_aliases WHERE gene_id=? AND namespace=? AND alias=?", c["gene"], c["namespace"], c["value"]) > 0
    elif c["kind"] == "ambiguous":
        ok = one("SELECT count(*) FROM gene_aliases WHERE gene_id=? AND namespace=? AND alias=? AND ambiguous", c["gene"], c["namespace"], c["value"]) > 0
    elif c["value"] == "*":
        ok = one("SELECT count(*) FROM claims WHERE gene_id=? AND attribute=?", c["gene"], c["attribute"]) > 0
    else:
        ok = one("SELECT count(*) FROM claims WHERE gene_id=? AND attribute=? AND value=?", c["gene"], c["attribute"], c["value"]) > 0
    results.append((c["label"], c["gene"], ok))
passed = sum(ok for *_, ok in results)

# ---- histórico
build_version, built_utc, script_sha = con.execute("SELECT * FROM build_info").fetchone()
run = {"run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "build_version": build_version,
       "built_utc": built_utc, "build_script_sha256": script_sha[:12], "protein_coding_genes": N,
       "gold_passed": passed, "gold_total": len(results)}
run.update({f"cov_{k}": ("" if v is None else v) for k, _, _, v, _ in FIELDS})
run.update({f"q_{k}": v for k, _, v, _ in QUALITY})
HIST.parent.mkdir(exist_ok=True)
rows = list(csv.DictReader(open(HIST, encoding="utf-8"))) if HIST.exists() else []
rows.append({k: str(v) for k, v in run.items()})
cols = list(dict.fromkeys(k for r in rows for k in r))
with open(HIST, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)

# ---- HTML
prev = rows[-2] if len(rows) > 1 else None


def delta(key, val):
    if not prev or val in (None, "") or prev.get(key) in (None, ""):
        return ""
    d = float(val) - float(prev[key])
    if abs(d) < 1e-9:
        return '<span class="d0">=</span>'
    return f'<span class="{"up" if d > 0 else "dn"}">{"+" if d > 0 else "−"}{abs(d):,.0f}</span>'


def spark(key):
    vals = [float(r[key]) for r in rows if r.get(key) not in (None, "")]
    if len(vals) < 2:
        return ""
    lo, hi = min(vals), max(vals)
    pts = " ".join(f"{i * 60 / (len(vals) - 1):.1f},{16 - (v - lo) / ((hi - lo) or 1) * 14:.1f}" for i, v in enumerate(vals))
    return f'<svg class="spark" viewBox="-1 0 62 18" aria-hidden="true"><polyline points="{pts}"/></svg>'


tiers = {1: "Nível 1 · Núcleo", 2: "Nível 2 · Inferências", 3: "Nível 3 · Evidência experimental"}
blocks = []
for t, name in tiers.items():
    trs = []
    for k, tier, label, v, src in FIELDS:
        if tier != t:
            continue
        if v is None:
            bar, num = '<div class="bar pending"></div>', '<span class="pend">pendente</span>'
        else:
            pct = 100 * v / N
            bar = f'<div class="bar"><i style="width:{pct:.1f}%"></i></div>'
            num = f'<b>{pct:.1f}%</b><span class="n">{v:,}</span>'
        trs.append(f'<tr><td class="lab">{html.escape(label)}<small>{html.escape(src)}</small></td>'
                   f'<td class="barc">{bar}</td><td class="num">{num}</td>'
                   f'<td class="dl">{delta("cov_" + k, v)}{spark("cov_" + k)}</td></tr>')
    blocks.append(f'<section><h2>{name}</h2><table>{"".join(trs)}</table></section>')

qrows = "".join(f'<tr><td class="lab">{html.escape(l)}<small>{h}</small></td><td class="num"><b>{v:,}</b></td>'
                f'<td class="dl">{delta("q_" + k, v)}{spark("q_" + k)}</td></tr>' for k, l, v, h in QUALITY)
grows = "".join(f'<tr><td><span class="dot {"ok" if ok else "bad"}"></span>{html.escape(l)}</td>'
                f'<td class="mono">{g}</td></tr>' for l, g, ok in results)

page = f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>KOGA Benchmark</title>
<style>
:root{{--bg:#f7f7f5;--card:#fff;--ink:#1c1d1f;--mut:#6b6f76;--line:#e6e6e1;--acc:#2f6f5e;--acc2:#cfe3dc;--bad:#b4432f;--warn:#a87b16}}
@media (prefers-color-scheme:dark){{:root{{--bg:#141516;--card:#1c1e20;--ink:#e8e8e6;--mut:#9a9ea5;--line:#2c2f32;--acc:#6fbfa6;--acc2:#24453c;--bad:#e07a65;--warn:#d9ad4f}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:14px/1.45 system-ui,-apple-system,Segoe UI,sans-serif}}
main{{max-width:980px;margin:0 auto;padding:32px 16px 64px}}
header{{display:flex;justify-content:space-between;align-items:flex-end;flex-wrap:wrap;gap:12px;margin-bottom:24px}}
h1{{font-size:22px;margin:0;letter-spacing:-.01em}}h1 span{{color:var(--mut);font-weight:400}}
.meta{{color:var(--mut);font-size:12px;text-align:right}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin-bottom:20px}}
.kpi{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px}}
.kpi b{{display:block;font-size:24px;font-variant-numeric:tabular-nums}}.kpi span{{color:var(--mut);font-size:12px}}
section{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin-bottom:16px}}
h2{{font-size:13px;text-transform:uppercase;letter-spacing:.06em;color:var(--mut);margin:0 0 8px;font-weight:600}}
table{{width:100%;border-collapse:collapse}}td{{padding:8px 6px;border-top:1px solid var(--line);vertical-align:middle}}
tr:first-child td{{border-top:0}}.lab small{{display:block;color:var(--mut);font-size:11.5px}}
.barc{{width:38%}}.bar{{height:8px;border-radius:4px;background:var(--line);overflow:hidden}}.bar i{{display:block;height:100%;background:var(--acc)}}
.bar.pending{{background:repeating-linear-gradient(90deg,var(--line) 0 6px,transparent 6px 10px)}}
.num{{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}}.num .n{{color:var(--mut);font-size:12px;margin-left:8px}}
.pend{{color:var(--warn);font-size:12px}}.dl{{width:110px;text-align:right;white-space:nowrap;font-size:12px}}
.up{{color:var(--acc)}}.dn{{color:var(--bad)}}.d0{{color:var(--mut)}}
.spark{{width:60px;height:18px;margin-left:6px;vertical-align:middle}}.spark polyline{{fill:none;stroke:var(--mut);stroke-width:1.4}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}@media(max-width:760px){{.two{{grid-template-columns:1fr}}.barc{{width:30%}}}}
.dot{{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:8px}}.dot.ok{{background:var(--acc)}}.dot.bad{{background:var(--bad)}}
.mono{{font-family:ui-monospace,Consolas,monospace;font-size:12px;color:var(--mut);text-align:right}}
footer{{color:var(--mut);font-size:12px;margin-top:8px}}
</style></head><body><main>
<header><h1>KOGA <span>· benchmark do atlas de genes</span></h1>
<div class="meta">execução {run['run_utc']}<br>banco v{build_version} · construído {built_utc} · script {script_sha[:12]}</div></header>
<div class="kpis">
<div class="kpi"><b>{N:,}</b><span>genes codificantes (AO09, FungiDB v71)</span></div>
<div class="kpi"><b>{100 * FIELDS[0][3] / N:.1f}%</b><span>com descrição informativa</span></div>
<div class="kpi"><b>{100 * FIELDS[2][3] / N:.1f}%</b><span>revisados (Swiss-Prot)</span></div>
<div class="kpi"><b>{passed}/{len(results)}</b><span>checagens de referência OK</span></div>
<div class="kpi"><b>{len(rows)}</b><span>execuções no histórico</span></div>
</div>
{"".join(blocks)}
<div class="two"><section><h2>Qualidade</h2><table>{qrows}</table></section>
<section><h2>Checagens de referência</h2><table>{grows}</table></section></div>
<footer>Cobertura = % dos genes codificantes com ao menos uma afirmação daquele campo. Setas comparam com a execução anterior; a linha mostra o histórico.
Ausência de dado não significa ausência biológica. Gerado por <code>scripts/benchmark.py</code>; histórico em <code>reports/benchmark_history.csv</code>.</footer>
</main></body></html>"""
OUT.write_text(page, encoding="utf-8")
print(f"gold {passed}/{len(results)} · {OUT}")
for label, g, ok in results:
    if not ok:
        print("FALHOU:", label, g)
