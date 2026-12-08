# KOGA — KOji Gene Atlas

Registro central de genes de *Aspergillus oryzae* do KOIA. Chave: **AO09**
(RIB40, FungiDB v71, GCF_000184455.2), a mesma do KOEXA. Especificação em
[KOGA_SPEC.md](KOGA_SPEC.md).

## Estado (v0.1.0, 2026-12-02)

Banco `data/koga.duckdb`, construído com FungiDB v71, UniProt 2026_04,
STRING v12.5, KEGG (snapshot 2026-12-02) e MycoCosm Aspor1 (GeneCatalog
2012-08-08, baixado manualmente; os nomes JGI trazem o AO09, ligação direta).

## Acompanhar o KOGA (benchmark)

Duplo clique em `run_benchmark.ps1` (ou `powershell -File run_benchmark.ps1`):
reconstrói o banco, roda o benchmark e abre `reports/benchmark.html`.

- Cobertura de cada campo da ficha, por nível, com a variação desde a última execução.
- Indicadores de qualidade (descrições não informativas, aliases ambíguos, IDs fora da referência).
- Checagens de referência em `benchmarks/gold_genes.json`: fatos conferidos à mão que precisam continuar verdadeiros. Acrescente genes que você conhece bem.
- Histórico em `reports/benchmark_history.csv` (uma linha por execução).

## Site (todos os genes)

`build_site.ps1` gera `site/` para os 12.090 genes codificantes: `index.html`
(modelo em `mock/koga_gene_page.html`), `index.json` (índice de busca: símbolo,
AO09, IDs antigos, UniProt, nomes e descrição) e `g/NNN.json` (fichas em pedaços
de 100 genes, carregadas sob demanda) e `s/NNN.json` (sequências: região
genômica ±1 kb na orientação do gene, éxons/íntrons/UTR/CDS, proteína e motivos
do promotor provável; `scripts/export_sequences.py`). Exportador principal:
`scripts/export_site.py`. Publicado no mesmo artifact abaixo (≈148 MB em 244
arquivos; enviar em três partes, porque cada envio aceita até 64 MB).
Validação das sequências (2026-12-03): o CDS montado a partir da região traduz
exatamente na proteína do FungiDB em 12.077 de 12.090 genes; os 13 restantes são
mitocondriais (código genético mitocondrial de fungos).

## Protótipo da página do gene

`mock/koga_gene_page.html` (modelo) + `mock/koga_mock_data.json` (dados reais de
amyC, ndc80 e amyR) → `mock/koga_gene_page_built.html`. Publicado como artifact
privado: https://claude.ai/artifact/AUi1Z74GAe75Q6LEKsc4tK

| Tabela | Conteúdo |
|---|---|
| `genes` | 12.364 genes de referência (12.090 codificantes), coordenadas, descrição FungiDB |
| `sequences` | proteína, CDS e transcrito por gene |
| `gene_aliases` | 107 mil aliases com namespace, método, `ambiguous` e `in_reference` |
| `claims` | ~590 mil afirmações: atributo, valor, fonte, release, registro, método, evidência |
| `interactions` | 222 mil pares STRING (score ≥ 400), com canal direto × transferido |
| `sources` | cada arquivo bruto com URL, data e sha256 |
| `build_info` | versão e hash do script que gerou o banco |

## Reconstruir

Da pasta `KOGA` (usa o Python próprio do KOGA em .venv; dependências em requirements.lock.txt):

```bash
bash scripts/fetch_sources.sh                                        # baixa as fontes (pula o que já existe)
.venv/Scripts/python.exe scripts/build_koga.py              # recria data/koga.duckdb
.venv/Scripts/python.exe scripts/report_and_export.py       # reports/koga_qc.md + data/gene_cards/*.json
.venv/Scripts/python.exe scripts/inventory_sources.py       # reports/source_inventory.md
```

`report_and_export.py` aceita símbolos ou AO09 como argumentos
(ex.: `... report_and_export.py ndc80 AO090023000944`).

## Reanotação recorrente (PSIM)

`run_annotations.ps1` (sugestão: mensal ou bimestral) baixa um Pfam novo, se
houver, e um pfam2go novo; roda o Pfam (pyhmmer, limiar GA) em todas as
proteínas AO09 só se a combinação (release, proteínas) mudou; reconstrói o
banco e roda o benchmark. Cada rodada fica em `data/annotations/pfam/<run_id>/`
com `manifest.json` (versões, parâmetros, sha256). Nada é sobrescrito. Próximas
camadas planejadas em `KOGA_SPEC.md` 5.3 (eggNOG-mapper, localização, PTMs).

## Pendente

- **Pfam 39.0:** o download (628 MB) está lento no servidor do EBI (~10 KB/s em
  2026-12-02); quando terminar, rodar `run_annotations.ps1`.

- **CAoGDX:** o Bruno vai pedir ao NRIB a tabela de aliases/ortólogos das 23
  linhagens. Até lá, só os links por gene.
- **AlphaFold:** pLDDT por proteína via API.
