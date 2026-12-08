# KOEXA — guia de passagem para um novo agente

Escrito em 2026-12-02, no dia em que a pasta foi movida de `D:\PanTranscriptome` para `D:\KOIA\KOEXA`.
Leia este arquivo primeiro, depois `AGENTS.md` (regras duras) e `README.md`. Em caso de conflito, vale
`PROJECT_MASTER_SPEC.md`. O dono do projeto é o Bruno (fala português; a documentação do repositório é
majoritariamente em inglês, e as conversas e `docs/ideias.md` em português).

Para o que o KOEXA compartilha com o KOGA — a chave AO09, o export que alimenta o app, a ordem de
reconstrução (`..\refresh_all.ps1`) e as mudanças que têm de ser feitas nos dois lados — veja
`..\INTEGRATION.md`, na raiz do KOIA.

## 1. O que é o KOEXA

**KOEXA — KOji EXpression Atlas:** atlas público e reproduzível de RNA-seq de *Aspergillus oryzae*.
Reúne experimentos públicos, reprocessa todos contra uma referência única (RIB40, FungiDB v71, `RIB40_v1`),
cura à mão as condições de cada amostra e serve o resultado como site e como matrizes para download.

Números atuais (do `README.md`, 2026-11): 12.078 genes (IDs canônicos AO09), 433 corridas, 423 amostras
biológicas independentes, 29 estudos, 37 cepas. Preview público (Cloudflare Workers):
https://koexa-preview.koexa-atlas.workers.dev (também distribui os arquivos de dados que o git não rastreia).

## 2. Para onde o projeto está indo (o pivô)

**A sequência definida pelo Bruno (2026-12-02):**

```
KOEXA  ──►  KOGA  ──►  D2Oryzae
```

1. **KOEXA** (este repositório): atlas de transcriptômica de *A. oryzae*.
2. **KOGA — Koji Gene Atlas:** liga muitas informações gênicas de vários bancos de dados, em torno do gene de
   *A. oryzae*. A ideia está no documento do KOIA (abaixo) e deve ser melhorada com o tempo, **com um agente
   próprio** para o KOGA.
3. **D2Oryzae:** base de conhecimento e chatbot inspirado no D2Cell, para *A. oryzae*. Reúne trabalhos sobre
   *A. oryzae* (produção de enzimas, morfologia, depois metabólitos, biologia sintética, cultivo etc.) somados aos
   artigos de engenharia metabólica de *A. niger*, *A. nidulans* e *Trichoderma* (que melhoraram produção de enzimas,
   morfologia, metabolismo, cultivo etc.).

Este repositório só cobre o primeiro passo. Os outros dois terão projetos e agentes próprios (as pastas
`D:\KOIA\KOGA` e `D:\KOIA\D2Oryzae` já existem).

O KOEXA passa a ser **um módulo**. O plano maior está em
`D:\KOIA\KOIA_Koji_Information_Atlas_v03_Codex_Claude.md` (v0.3, 2026-12-02), **fora deste repositório**:

- **KOIA** — Koji Information Atlas: plataforma de conhecimento sobre *A. oryzae* (artigos, patentes, genes,
  ortologia, transcriptômica, intervenções genéticas, fenótipos), com um chatbot científico fundamentado em
  registros verificáveis.
- **KOGA** — Koji Gene Atlas (genes, sequências, ortologia).
- **KOEXA** — o módulo de transcriptômica, que é este repositório.
- **D2Oryzae** — nome proposto para o assistente científico.
- Pasta irmã `D:\KOIA\` contém `KOEXA`, `KOGA` (vazia até 2026-12-02) e `D2Oryzae` (notebook e CSV de bibliografia).

Leia o documento do KOIA antes de propor mudanças de rumo. Ele estabelece, por exemplo, que o conhecimento
estruturado e auditável vem antes do chatbot, e que toda projeção entre espécies deve apontar para um gene
de referência de *A. oryzae*.

## 3. Onde e como trabalhar (Windows)

- Pasta do projeto: `D:\KOIA\KOEXA` (git, branch `main`, remoto `github.com/BatistaB/KOEXA`, privado).
- Use **sempre** o ambiente do projeto: `D:\KOIA\KOEXA\.venv\Scripts\python.exe`, `atlas.exe`, `jupyter.exe`.
  O Python do sistema (`C:\Python314`) não tem pyarrow, scikit-learn, seaborn nem tabulate.
- Instalação (feita de novo em 2026-12-02 após a mudança de pasta): `.venv\Scripts\python.exe -m pip install -e ".[dev,analysis]"`.
  O `run_atlas.ps1` instala só as dependências base e trata avisos de pip como erro; prefira o comando acima.
- O pacote Python continua `src/aoryzae_atlas/` e o comando continua `atlas`. **Não renomeie**: o Bruno recusou
  esse refactor. Registros históricos mantêm "AOED" de propósito (ver `docs/decisions/*`, `reports/`).
- Quirks conhecidos:
  - `pytest` precisa de `--basetemp=<pasta temporária>` (o padrão dá PermissionError).
  - Texto com não-ASCII redirecionado a arquivo precisa de `PYTHONIOENCODING=utf-8` (console cp949).
  - `gene_symbol` está vazio em todos os genes de `database/atlas.duckdb`: consulte por id canônico (AO09...).
  - Heredocs de Python com aspas triplas podem quebrar no shell; escreva um script e rode.
- Frontend: `app/web` (React + TypeScript + Vite, ADR 0005). Precisa de Node 20.19+ ou 22.12+. Preview local:
  configuração `koexa-web` em `.claude/launch.json` (porta 5173).

## 4. Mapa do repositório

| Pasta/arquivo | O que tem |
|---|---|
| `AGENTS.md`, `PROJECT_MASTER_SPEC.md` | Regras duras e especificação (a especificação manda) |
| `TODO.md` | Checklist vivo por marco; mantenha atualizado |
| `docs/decisions/` | ADRs 0001–0010 (decisões de projeto) |
| `docs/ideias.md` | Banco de ideias do Bruno (regra na seção 7) |
| `src/aoryzae_atlas/` | Código: `rank/`, `coexpr/`, `genesets/`, `matrix/`, `webexport/`, `cli/` etc. |
| `tests/` | pytest |
| `metadata/` | Tabelas curadas (samples, conditions, gene_master, mapeamento de IDs, vocabulário de tags, `gene_sets/`, `study_annotations/`) |
| `database/atlas.duckdb` | Banco local (regenerável, não vai ao git); `database/FungiDB_v71/` e `GeneOntology/` são insumos baixados (só checksums e proveniência no git) |
| `matrices/`, `analysis/`, `results/` | Saídas geradas (regeneráveis; fora do git na maior parte) |
| `workflows/` | Notebook do Colab que baixa, faz QC e quantifica (fastp + Salmon) |
| `notebooks/` | Exploração e relatório (a lógica científica fica em `src/`) |
| `app/web/` | Site; os dados publicados ficam em `app/web/public/data/` (gitignorado, gerado por `atlas refresh`) |
| `Paper/`, `pesquisa/`, `runtime/` | Material de pesquisa e rascunhos em andamento, ainda não rastreados no git (ver seção 6) |

## 5. Como o dado é produzido

Descoberta no SRA (só metadados) → aprovação manual por corrida (`atlas sample approve`) → download, QC e
quantificação no Colab (fastp → Salmon contra índice com decoys, RIB40_v1) → curadoria de condições
(`metadata/conditions.tsv`) e anotação por estudo (`metadata/study_annotations/`) → `atlas refresh`
(recarrega o banco, ingere, recalcula classes de expressão e rede de co-expressão, exporta os dados do site).

Comandos principais (`atlas --help` lista todos): `discovery`, `sample` (approve/unapprove/exclude/queue),
`process`, `qc`, `matrix build`, `rank genes`, `coexpr build|query`, `geneset import|list`, `annotate`,
`database`, `app export-web|serve`, `report build`, `storage`.

## 6. Estado em 2026-12-02

- Último commit: `f361e07 Rewrite the README for the public preview`.
- **Há alterações não commitadas** (front-end do mapa de cromossomos e do ranking, `TODO.md`, e arquivos novos:
  `docs/ideias.md`, `Paper/`, `pesquisa/`, `app/web/public/downloads.html`, `runtime/...`). Veja `git status` e
  pergunte ao Bruno antes de commitar ou descartar qualquer coisa.
- `pesquisa/` e `Paper/` contêm material de capítulo/rascunho de artigo (por exemplo sobre AtrR, com `AUDITORIA.md`
  e `COMPARACAO_ATRR.md`). Não foram revisados na mudança; trate como trabalho em andamento do Bruno.
- Fora de escopo nesta mudança: o pivô KOIA ainda não gerou código; este repositório continua sendo só o KOEXA.
- Pendências pedidas pelo Bruno (no fim do `TODO.md`): descrições de função melhores (e estrutura do gene),
  Gene Ontology detalhada e pesquisável, melhorias de visualização e filtros.

## 7. Como o Bruno gosta de trabalhar

- **Ideias:** o arquivo `docs/ideias.md` guarda as ideias. As do Bruno entram direto. **Ideias sugeridas pelo
  agente só entram depois de aprovadas por ele.** Ideia aprovada para execução vai para o `TODO.md`.
- **Nunca invente** acessos, versões de referência ou metadados biológicos; valor desconhecido fica "desconhecido".
  Sem downloads ou processamento grandes sem aprovação explícita.
- **Replicatas biológicas nunca são promediadas** na ingestão; classificação nunca sobrescreve a medida.
- Chave primária de gene: ID canônico AO09. UniProt e aliases entram por tabela de mapeamento auditável.
- Escopo entre cepas: o atlas aprova amostras de **todas** as cepas de *A. oryzae*, não só da RIB40; cepa é um
  eixo de análise filtrável, não um filtro de entrada. As leituras são mapeadas na referência RIB40.
- **Tags de amostra** são palavras-chave de vocabulário solto (`metadata/sample_tag_vocabulary.tsv`): reaproveite,
  e crie novas à vontade.
- **Notebooks:** cada seção tem pergunta, resposta ao vivo e conclusão; escreva a conclusão só depois de ler a saída.
- Ao receber uma referência de artigo que não consegue abrir (muitos sites bloqueiam acesso automatizado), diga
  isso; não resuma de memória.
- Ações irreversíveis ou externas (apagar, publicar, e-mails, deploy no Cloudflare) só com confirmação.

## 8. Fontes externas em avaliação

- **CAoGDX** (NRIB, Japão; https://nribf21.nrib.go.jp/CAoGDX/): genomas de 23 cepas de *A. oryzae* e ferramentas
  de genoma comparado. Os genomas novos (RIB40 aor0-7 e as outras 22 cepas) não estão na pasta de download e não
  achamos acessos públicos; a licença não é aberta. Detalhes e próximos passos em `docs/ideias.md` (seção 5.1).
- **Cloudflare Workers:** o deploy do preview está configurado fora do repositório; pergunte ao Bruno antes de
  atualizá-lo.

## 9. Histórico de contexto

As conversas anteriores do projeto foram copiadas junto com a memória do Claude Code para a pasta de projeto
`C:\Users\bruno\.claude\projects\D--KOIA-KOEXA\`. A pasta antiga `D--PanTranscriptome` pode ser apagada depois
de confirmar que a memória está disponível numa sessão aberta em `D:\KOIA\KOEXA`.
