"""Relatório de qualidade/conflitos do koga.duckdb e exportação de fichas JSON de genes-teste.

Uso (da pasta KOGA):
    ../KOEXA/.venv/Scripts/python.exe scripts/report_and_export.py [símbolo ou AO09 ...]
Saídas: reports/koga_qc.md e data/gene_cards/<AO09>.json
"""
import json
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
con = duckdb.connect(str(ROOT / "data" / "koga.duckdb"), read_only=True)
q = lambda sql, *a: con.execute(sql, list(a)).fetchall()
one = lambda sql, *a: q(sql, *a)[0][0]

DEFAULT = ["ndc80", "amyR", "creA", "prtR", "laeA", "veA", "brlA", "pyrG", "niaD", "hacA", "kojR", "glaA", "amyB"]
wanted = sys.argv[1:] or DEFAULT

out = []
p = out.append
b = q("SELECT build_version, built_utc FROM build_info")[0]
N = one("SELECT count(*) FROM genes")
p(f"# KOGA v{b[0]} — relatório de qualidade\n\nConstruído em {b[1]}. Gerado por `scripts/report_and_export.py`.\n")
p("## Genes de referência (FungiDB v71)\n\n| Tipo | Genes |\n|---|---|")
for t, c in q("SELECT gene_type, count(*) FROM genes GROUP BY 1 ORDER BY 2 DESC"):
    p(f"| {t} | {c:,} |")

p("\n## Cobertura: genes com ao menos uma afirmação, por atributo e fonte\n")
p("| Atributo | Fonte | Genes | % de 12.090 codificantes |\n|---|---|---|---|")
NPC = one("SELECT count(*) FROM genes WHERE gene_type='protein_coding'")
for a, s, c in q("""SELECT attribute, source, count(DISTINCT gene_id) FROM claims WHERE in_reference
                    GROUP BY 1,2 ORDER BY 1,2"""):
    p(f"| {a} | {s} | {c:,} | {100*c/NPC:.1f}% |")

p("\n## Descrição: quantas fontes descrevem cada gene\n")
p("| Nº de fontes com descrição/função | Genes |\n|---|---|")
for k, c in q("""WITH d AS (SELECT gene_id, count(DISTINCT source) n FROM claims
                 WHERE in_reference AND attribute IN ('description','protein_name','function') GROUP BY 1)
                 SELECT n, count(*) FROM d GROUP BY 1 ORDER BY 1"""):
    p(f"| {k} | {c:,} |")
weak = one("""SELECT count(*) FROM genes g WHERE gene_type='protein_coding' AND NOT EXISTS (
              SELECT 1 FROM claims c WHERE c.gene_id=g.gene_id AND c.attribute IN ('description','protein_name','function')
              AND NOT regexp_matches(lower(c.value), 'unknown function|uncharacterized|hypothetical|unnamed protein|predicted protein|^ortholog|^dna, sc'))""")
junk = one("SELECT count(*) FROM claims WHERE source='UniProt' AND attribute='protein_name' AND regexp_matches(lower(value), '^dna, sc')")
p(f"\n**Genes codificantes sem nenhuma descrição informativa** (só 'unknown', 'uncharacterized', "
  f"'hypothetical', 'Ortholog(s)…', 'DNA, SCxxx' ou nada): **{weak:,}** ({100*weak/NPC:.1f}%).")
p(f"\nNomes de proteína do UniProt (TrEMBL) que são só o nome do contig de sequenciamento ('DNA, SC023' etc.): "
  f"**{junk:,}**. Não são descrições e não contam como informativas.")
orth = one("""SELECT count(*) FROM genes WHERE fungidb_description LIKE 'Ortholog(s)%'""")
p(f"\nDescrições do FungiDB do tipo 'Ortholog(s) have…' (função transferida de ortólogo): {orth:,}.")
rev_orth = one("""SELECT count(DISTINCT g.gene_id) FROM genes g JOIN claims c USING(gene_id)
                  WHERE g.fungidb_description LIKE 'Ortholog(s)%' AND c.source='UniProt' AND c.evidence LIKE 'Swiss-Prot%'""")
p(f"Destes, {rev_orth:,} têm entrada revisada no Swiss-Prot com descrição própria (caso do ndc80).")

p("\n## Identificadores fora da referência e ambiguidades\n")
p("| Fonte | IDs AO09 citados que não existem no FungiDB v71 |\n|---|---|")
for s, c in q("SELECT source, count(DISTINCT gene_id) FROM claims WHERE NOT in_reference GROUP BY 1 ORDER BY 2 DESC"):
    p(f"| {s} | {c:,} |")
p("\n| Namespace | Aliases ambíguos (apontam para >1 gene) |\n|---|---|")
for ns, c in q("SELECT namespace, count(DISTINCT alias) FROM gene_aliases WHERE ambiguous GROUP BY 1 ORDER BY 2 DESC"):
    p(f"| {ns} | {c:,} |")

p("\n## Interações STRING (score ≥ 400)\n")
tot, direct, exp_d, phys = q("""SELECT count(*), count(*) FILTER (WHERE max_direct_channel>0),
                                count(*) FILTER (WHERE experiments>0), count(*) FILTER (WHERE is_physical)
                                FROM interactions""")[0]
p(f"- Pares: {tot:,}\n- Com algum canal direto (dados do próprio *A. oryzae*): {direct:,} ({100*direct/tot:.1f}%)\n"
  f"- Com experimento direto: {exp_d:,}\n- Na sub-rede física: {phys:,}")
p("\nCanal direto não quer dizer experimento em *A. oryzae*: inclui coexpressão, vizinhança genômica e "
  "mineração de texto. Só `experiments` > 0 indica evidência experimental do próprio organismo.")


# ------------------------------------------------------------------ fichas
def resolve(term):
    if term.upper().startswith("AO09"):
        return [term.upper()]
    rows = q("""SELECT DISTINCT gene_id FROM claims WHERE attribute='symbol' AND lower(value)=lower(?) AND in_reference
                UNION SELECT DISTINCT gene_id FROM gene_aliases WHERE lower(alias)=lower(?) AND in_reference""", term, term)
    return sorted(r[0] for r in rows)


def card(gid):
    g = con.execute("SELECT * FROM genes WHERE gene_id=?", [gid]).fetchdf().to_dict("records")[0]
    cols = ["attribute", "value", "value_label", "source", "source_release", "source_record", "method", "evidence"]
    claims = [dict(zip(cols, r)) for r in q(f"SELECT {', '.join(cols)} FROM claims WHERE gene_id=? ORDER BY 1,4,2", gid)]
    grouped = {}
    for c in claims:
        grouped.setdefault(c.pop("attribute"), []).append({k: v for k, v in c.items() if v})
    al = [dict(namespace=n, alias=a, source=s, method=m, ambiguous=amb) for n, a, s, m, amb in
          q("SELECT namespace, alias, source, mapping_method, ambiguous FROM gene_aliases WHERE gene_id=? ORDER BY 1,2", gid)]
    seqs = {t: dict(id=i, length=l) for t, i, l in q("SELECT seq_type, seq_id, length FROM sequences WHERE gene_id=?", gid)}
    inter = q("""SELECT CASE WHEN gene_a=? THEN gene_b ELSE gene_a END, combined_score, max_direct_channel, experiments, is_physical
                 FROM interactions WHERE (gene_a=? OR gene_b=?) AND combined_score>=700 ORDER BY 2 DESC LIMIT 25""", gid, gid, gid)
    up = sorted({a["alias"] for a in al if a["namespace"] == "UniProt"})
    links = {"FungiDB": f"https://fungidb.org/fungidb/app/record/gene/{gid}",
             "CAoGDX (23 strains)": f"https://nribf21.nrib.go.jp/CAoGDX/search.cgi?prj=01949&sobj=gen&sgen_freetxt={gid}",
             "CAoGDX (gene)": f"https://nribf21.nrib.go.jp/CAoGDX/gen.cgi?prj=01949&gnm=aor0-5&gen={gid}",
             "KEGG": f"https://www.kegg.jp/entry/aor:{gid}"}
    for u in up:
        links[f"UniProt {u}"] = f"https://www.uniprot.org/uniprotkb/{u}"
        links[f"AlphaFold {u}"] = f"https://alphafold.ebi.ac.uk/entry/{u}"
        links[f"STRING {u}"] = f"https://string-db.org/network/510516.{u}"
    return {"gene_id": gid, "reference": "A. oryzae RIB40, FungiDB v71 (GCF_000184455.2)", "locus": g,
            "aliases": al, "sequences": seqs, "claims": grouped,
            "interactions_score_ge_700": [dict(partner=a, score=s, max_direct=d, experiments=e, physical=bool(ph))
                                          for a, s, d, e, ph in inter],
            "links": links, "koexa": {"gene_id": gid, "note": "mesma chave AO09; ligação a definir"},
            "absent": "Atributo ausente = nenhuma afirmação nas fontes indexadas nesta versão, não 'não existe'."}


outdir = ROOT / "data" / "gene_cards"
outdir.mkdir(parents=True, exist_ok=True)
p("\n## Fichas de teste exportadas\n\n| Busca | AO09 | Arquivo |\n|---|---|---|")
for term in wanted:
    ids = resolve(term)
    if not ids:
        p(f"| {term} | não encontrado | — |")
    for gid in ids:
        (outdir / f"{gid}.json").write_text(json.dumps(card(gid), ensure_ascii=False, indent=1, default=str), encoding="utf-8")
        p(f"| {term} | {gid} | `data/gene_cards/{gid}.json` |")

(ROOT / "reports").mkdir(exist_ok=True)
(ROOT / "reports" / "koga_qc.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out))
