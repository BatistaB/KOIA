# KOGA — inventário das fontes brutas

Referência: FungiDB v71 RIB40, **12,090 genes AO09** (12,090 codificam proteína).

Gerado por `scripts/inventory_sources.py`. Proveniência dos arquivos em `data/raw/PROVENANCE.tsv`.

## Fontes

| Fonte | Conteúdo |
|---|---|
| UniProt | 12,067 entradas, 597 revisadas (Swiss-Prot) |
| STRING | 12,052 proteínas; 1,307,913 pares de interação (63,906 com score ≥ 700); 91,635 pares físicos |
| KEGG (aor) | 12,102 genes; 158 vias |

## Cobertura por gene AO09

| Fonte | Campo | Genes AO09 cobertos |
|---|---|---|
| UniProt | any entry | 11,498 (95.1%) |
| UniProt | reviewed | 584 (4.8%) |
| UniProt | function text | 1,482 (12.3%) |
| UniProt | subcellular location | 3,644 (30.1%) |
| UniProt | EC number | 1,677 (13.9%) |
| UniProt | Rhea reaction | 1,266 (10.5%) |
| UniProt | GO term | 7,992 (66.1%) |
| UniProt | signal peptide | 966 (8.0%) |
| UniProt | transmembrane | 1,973 (16.3%) |
| UniProt | InterPro | 9,649 (79.8%) |
| UniProt | Pfam | 8,964 (74.1%) |
| UniProt | CAZy | 44 (0.4%) |
| UniProt | MEROPS | 112 (0.9%) |
| UniProt | PDB structure | 30 (0.2%) |
| UniProt | AlphaFold model | 11,222 (92.8%) |
| UniProt | disruption phenotype | 50 (0.4%) |
| UniProt | PubMed (any) | 11,498 (95.1%) |
| UniProt | entry maps to >1 AO09 | 39 (0.3%) |
| STRING | proteína ligada a AO09 | 11,484 (95.0%) |
| STRING | ≥1 parceiro com score ≥ 700 | 5,278 (43.7%) |
| KEGG | gene listado | 11,509 (95.2%) |
| KEGG | KO (ortologia KEGG) | 4,387 (36.3%) |
| KEGG | via (pathway) | 2,478 (20.5%) |
| KEGG | EC | 1,984 (16.4%) |
| KEGG | módulo | 404 (3.3%) |
| KEGG | ligado a UniProt | 10,788 (89.2%) |

IDs AO09 do KEGG ausentes no FungiDB v71: 565 (ex.: AO090001000022, AO090001000023, AO090001000047, AO090001000048, AO090001000271).
