# KOGA — KOji Gene Atlas · Especificação v0.1

Data: 2026-12-02. Status: rascunho para discussão. Complementa a seção 13 de
`KOIA_Koji_Information_Atlas_v03_Codex_Claude.md`.

## 1. Missão

O KOGA é o **registro central de genes de *A. oryzae*** do KOIA: uma ficha por
gene, como no SGD, que reúne de forma **sistemática e rastreável** o que se sabe
sobre o gene, e liga tudo ao resto do KOIA:

- **KOEXA:** expressão (o mesmo ID AO09 é a chave);
- **biblioma e patentes:** literatura e intervenções;
- **ortologia:** outras linhagens de *A. oryzae* e outras espécies;
- **D2Oryzae/chatbot:** perguntas e hipóteses.

Chave primária: **AO09 (RIB40, FungiDB v71, assembly GCF_000184455.2)**, a mesma
do KOEXA. Todos os outros IDs entram por uma tabela de aliases auditável.

## 2. Princípio: todo dado é uma afirmação rastreável

O KOGA não guarda "o valor". Guarda **afirmações** sobre um gene, cada uma com
sua origem. Exemplo: "AO090003001032 está no citosol" é uma afirmação, com fonte,
método e evidência. Duas fontes que discordam viram duas afirmações, e o conflito
fica visível.

Campos mínimos de cada afirmação:

| Campo | Exemplo |
|---|---|
| `gene_id` | AO090003001032 |
| `attribute` | `subcellular_location` |
| `value` | cytosol (GO:0005829) |
| `source` | UniProt / FungiDB / CAoGDX / artigo |
| `source_record` | P12345, PMID, URL da página |
| `source_release` | UniProt 2026_04, FungiDB 71 |
| `retrieved_at` | 2026-12-02 |
| `method` | experimental, predição (DeepLoc 2.0), transferência por ortologia, curadoria manual |
| `evidence_code` | ECO (ex.: ECO:0000269 experimental; ECO:0000501 IEA) |
| `organism_of_evidence` | *A. oryzae* RIB40 / *A. niger* (quando transferida) |
| `query_id` | qual busca registrada produziu isso |
| `curation_status` | automático, revisado, rejeitado |

### 2.1 Busca sistematizada

Cada coleta segue um protocolo, para que outra pessoa possa repeti-la:

1. **Registro de fontes** (`sources.yaml`): nome, URL, versão, licença, forma de
   acesso (download em massa, API, página), contato.
2. **Registro de buscas** (`queries`): texto exato da consulta, fonte, data,
   parâmetros, número de resultados. Nada entra no KOGA sem um `query_id`.
3. **Snapshot:** o arquivo bruto baixado é guardado com checksum (como já é feito
   no FungiDB v71 do KOEXA).
4. **Parser versionado:** o código que transforma o bruto em afirmações tem versão
   registrada.
5. **Relatório de cobertura:** por fonte, quantos genes têm cada campo, e quantos
   ficaram ausentes. "Ausente" nunca vira "não existe".

## 3. Identidade e aliases

### 3.1 O que já temos (verificado no KOEXA)

`FungiDB-71_AoryzaeRIB40_GeneAliases.txt` (11.971 linhas) traz **só aliases do
próprio RIB40**:

- IDs antigos AO070…/AO080… (CAoGD/DOGAN);
- `ASPL…` (AspGD);
- `AOR_1_…` (locus tags do NCBI, poucos);
- nomes de tRNA.

**Não há nenhum ID de outras linhagens.**

### 3.2 CAoGDX (NRIB, Japão): o que foi verificado em 2026-12-02

URL: https://nribf21.nrib.go.jp/CAoGDX/index.cgi?prj=01949&lang=en

- **23 genomas de *A. oryzae*:** RIB40 (nova montagem), CBS126860, NRRL2220,
  RIB1108, RIB1133, RIB1172, RIB1178, RIB1187, RIB128, RIB143, RIB163, RIB301,
  RIB306, RIB312, RIB315, RIB333, RIB338, RIB430, RIB802, RIB915, RIB941, RIB954
  e RIBOIS01. Também traz o RIB40 do AspGD (`aor0-5`) e 17 outras espécies
  (*A. niger*, *A. nidulans*, *A. flavus*, *A. fumigatus*, *S. cerevisiae*,
  *S. pombe*, *N. crassa*, *P. chrysogenum* etc.).
- **Formato dos IDs por linhagem:** `<LINHAGEM>_0200xxxx` (ex.: `RIB40_02004261`,
  `CBS126860_02004173`, `RIB1108_02002006`).
- **Ligação com AO09 existe.** Buscar `AO090003001032` retornou 24 genes: o AO09,
  o `RIB40_02004261` e o gene correspondente em cada uma das 22 outras
  linhagens.
- **O alias AO09 vem com um % de identidade.** Na página de `RIB40_02004261`:
  `Alias AO090003001032 [AO09 Identity: 89 %], AO080506000138`. Ou seja, o
  mapeamento AO09 ↔ CAoGDX é **por similaridade, não por identidade exata**, e
  precisa entrar no KOGA com esse score.
- **Campos da página de gene:** ID, alias, símbolo (original/atribuído/curado),
  descrição (original/atribuída/curada), cromossomo e coordenadas, estrutura
  éxon-íntron, sequências (gene, RNA, proteína), literatura (PubMed/DOI), GO,
  KOG, COG, melhores hits no SwissProt, EC, Pfam, PRINTS, Prosite, hélices
  transmembrana, peptídeo sinal, âncora GPI, ortólogos em 11 limiares
  (`ort1_c70_e20` … `ort1_c70_e100`), variação, expressão (microarray antigo) e
  linhagens de deleção.
- **Download em massa:** a pasta `/CAoGDX/Download/` só tem FASTA/GTF de 2021
  (18 espécies, RIB40 = `aor0-5`). **O novo RIB40, as 22 linhagens e as tabelas
  de alias/ortólogos não estão lá.**
- **Licença:** "All rights reserved", sem licença aberta. O usuário responde pelos
  direitos.

**Conclusão:** o CAoGDX é a melhor fonte de aliases entre linhagens, mas não
pode ser raspado em massa sem permissão. Opções, em ordem:

1. Escrever ao NRIB (caogdx@nrib.go.jp) pedindo a tabela de aliases/ortólogos e a
   permissão de uso. *Só com autorização do Bruno.*
2. Enquanto isso, usar o CAoGDX só como link por gene (URL de busca por AO09) e
   para checagem manual.
3. Plano B reprodutível: se os genomas das linhagens estiverem no INSDC, calcular
   nós mesmos a correspondência (DIAMOND + OrthoFinder + sintenia).

### 3.3 Tabela de aliases

`gene_aliases(gene_id, namespace, alias, strain, source, source_release,
mapping_method, identity_pct, coverage_pct, relation, confidence)`

- `namespace`: AO090, AO080, AO070, ASPL, AOR_1, CAOGDX_RIB40, CAOGDX_<linhagem>,
  UniProt, NCBI_GeneID, NCBI_Protein, símbolo, nome.
- `relation`: `same_locus` (mesmo gene, outra anotação), `strain_ortholog`
  (gene de outra linhagem), `ambiguous`.
- Um alias pode apontar para vários genes. Não pode ser tratado como único.

## 4. O que a ficha do gene deve ter

Inspiração (estrutura conhecida desses bancos; conferir as páginas antes de
copiar um campo):

| Banco | O que vale copiar |
|---|---|
| **SGD** (levedura) | Resumo curado em texto livre; fenótipos de mutantes; interações; regulação; histórico do locus; literatura por tópico |
| **PomBase** (*S. pombe*) | Fenótipos com ontologia (FYPO); "annotation extensions" (contexto de cada GO); histórico de mudanças |
| **UniProt** | Função, reação catalisada (Rhea), cofator, localização com código de evidência, PTMs, estrutura |
| **NCBI Gene** | GeneRIFs (frases curtas de artigos ligadas a PMIDs); RefSeq |
| **FungiDB** | Descrição do produto, ortólogos entre fungos, dados ômicos |
| **CAoGDX** | IDs em 23 linhagens, ortólogos em vários limiares, linhagens de deleção |
| **GeneCards** (humano) | Modelo de *hub*: agrega dezenas de fontes, cada bloco com a fonte indicada |

### 4.1 Nível 1: núcleo (obrigatório, primeiro)

1. **Identidade:** AO09, símbolo, nome, tipo (proteína, tRNA, ncRNA), status da
   anotação.
2. **Descrição do que o gene faz:**
   - descrição da anotação (FungiDB, CAoGDX);
   - **resumo curado** em 2–4 frases, estilo SGD, com referências. Pode ser
     rascunhado por LLM a partir de fontes, mas só publicado com revisão humana
     e citações;
   - selo claro: "função demonstrada em *A. oryzae*" / "inferida de ortólogo" /
     "apenas predita".
3. **Localização subcelular** (se proteína): experimental (artigo, GO com
   evidência experimental) separada de predita (DeepLoc, TargetP, WoLF PSORT),
   mais peptídeo sinal (SignalP), hélices TM, âncora GPI. Para *A. oryzae*,
   **secreção** é um campo de destaque.
4. **Localização genômica:** cromossomo, coordenadas, fita, éxons.
5. **Sequências:** genômica (± região a montante), mRNA, CDS, proteína; com
   comprimento, MW e pI calculados.
6. **Aliases** (seção 3).
7. **Links externos:** FungiDB, CAoGDX, UniProt, NCBI Gene/Protein, AlphaFold DB,
   InterPro, KEGG, KOEXA.
8. **Literatura:** artigos que estudam o gene diretamente, separados dos que só o
   citam (ex.: o artigo do genoma).
9. **KOEXA:** classe de expressão global, faixa de TPM, condições de maior e menor
   expressão, link para a página do gene.

### 4.2 Nível 2: inferências (segunda etapa)

10. **Gene Ontology** com código de evidência (curado × eletrônico).
11. **Enzima e metabolismo:** EC, reação KEGG/Rhea, via KEGG, GPR em modelos
    metabólicos de *A. oryzae*.
12. **Domínios e famílias:** Pfam, InterPro, KOG/COG, CAZy (importante para enzimas
    secretadas), MEROPS (proteases).
13. **Estrutura:** PDB se houver; AlphaFold com pLDDT médio.
14. **Ortologia:**
    - entre as 23 linhagens de *A. oryzae* (presença/ausência, % de identidade);
    - com *A. niger*, *A. nidulans*, *T. reesei*, *S. cerevisiae* e outras;
    - tipo de relação (1:1, co-ortólogo, parálogo, não resolvido), como na seção
      13.2 do KOIA.
15. **Cluster de metabólito secundário** (antiSMASH): se o gene faz parte de um
    BGC, e qual. Relevante também para segurança (micotoxinas).
16. **Regulação:** fatores de transcrição conhecidos, módulos de coexpressão do
    KOEXA.

### 4.3 Nível 3: evidência experimental (vem do KOIA)

17. **Intervenções em *A. oryzae*:** deleção, superexpressão, mutação, com
    fenótipo, linhagem, condição, fonte (alimentado pela extração D2Cell-like).
18. **Intervenções em outras espécies** via ortólogo, sempre rotuladas como
    hipótese.
19. **Fenótipos** em vocabulário controlado (inspirado em FYPO/APO).
20. **Recursos disponíveis:** linhagens de deleção (o CAoGDX liga algumas),
    plasmídeos.
21. **Proteômica/secretoma** quando houver.
22. **Ausências explícitas:** "nenhuma intervenção encontrada nas fontes X, Y até a
    data Z".

### 4.4 Página do gene no estilo Human Protein Atlas

O HPA (proteinatlas.org) organiza cada gene em **abas temáticas**, e cada aba tem
uma frase-resumo no topo (ex.: "Mainly localized to the nucleoplasm"). Abas do
HPA, conferidas na página do TP53 em 2026-12-02: Summary, Tissue, Brain, Single
cell, Immune cell, Subcellular, Cancer, Blood, Cell line, Structure, Interaction,
Metabolic, Isoform, Evolutionary.

O Human Cell Atlas é mais um portal de dados e de padrões de metadados do que uma
ficha de gene. Serve de modelo para organizar os **dados** (esquema de metadados,
proveniência), não as páginas.

Adaptação para o KOGA (cada aba = uma frase-resumo + detalhes + fontes):

| Aba KOGA | Equivalente HPA | Fontes | Frase-resumo de exemplo |
|---|---|---|---|
| **Resumo** | Summary | todas | "Glioxilato redutase; secretada? não; expressa em 98% das amostras" |
| **Expressão** | Tissue/Cell line | KOEXA | "Constitutive Core; maior TPM em cultivo sólido" |
| **Localização e secreção** | Subcellular | UniProt, GO, predição | "Citosol (predito); sem peptídeo sinal" |
| **Estrutura** | Structure | AlphaFold, PDB, InterPro/Pfam | "Modelo AlphaFold, pLDDT 86; 2 domínios Pfam" |
| **Interação** | Interaction | STRING | "37 parceiros com score ≥ 700" |
| **Metabolismo** | Metabolic | KEGG, UniProt (EC, Rhea) | "EC 1.1.1.79; via do glioxilato" |
| **Evolução e linhagens** | Evolutionary | CAoGDX, STRING/eggNOG, KEGG KO | "Presente nas 23 linhagens; ortólogo 1:1 em *A. niger*" |
| **Engenharia** | (não existe no HPA) | biblioma e patentes do KOIA | "2 intervenções em *A. oryzae*; 5 em outros fungos" |
| **Literatura** | — | UniProt, CAoGDX, KOIA | "3 artigos que estudam o gene diretamente" |

O diferencial em relação ao HPA é a aba **Engenharia**, que é o objetivo do
KOIA.

### 4.5 Fontes por organismo: o que já foi baixado (2026-12-02)

Script: `scripts/fetch_sources.sh` (rodar de novo reproduz tudo). Cada arquivo
tem URL, data, tamanho e sha256 em `data/raw/PROVENANCE.tsv`. Cobertura em
`reports/source_inventory.md` (gerado por `scripts/inventory_sources.py`).

| Fonte | Release | O que traz | Licença | Status |
|---|---|---|---|---|
| FungiDB | v71 | Genoma, GFF, sequências, GO, aliases | livre | já no KOEXA (`KOEXA/database/FungiDB_v71`) |
| UniProt | 2026_04 | Função, localização, EC/Rhea, GO, domínios, links PDB/AlphaFold/CAZy/MEROPS, sequência | CC BY 4.0 | **baixado** (5,4 MB) |
| STRING | v12.5 | Descrição, aliases (UniProt/KEGG/NCBI), sequência; rede de interação por canal, com evidência direta × transferida (`links.full`); redes física e regulatória; eventos regulatórios; ortologia eggNOG; homologia interna; clusters; anotações (GO, COMPARTMENTS, Reactome, InterPro, Pfam, SMART, keywords UniProt); embeddings de rede e de sequência (ProtT5) | CC BY 4.0 | **baixado** (188 MB, todos os arquivos por espécie) |
| KEGG (`aor`) | snapshot 2026-12-02 | KO, vias, EC, módulos, conversão para UniProt/NCBI | uso acadêmico livre; sem redistribuição comercial | **baixado** (3,1 MB) |
| AlphaFold DB | v6 | Modelo 3D e pLDDT por proteína | CC BY 4.0 | API testada; baixar resumo por proteína depois (~11 mil chamadas) |
| CAoGDX | 2.1 | IDs nas 23 linhagens, ortólogos, literatura, linhagens de deleção | todos os direitos reservados | sem download em massa; pedir ao NRIB |
| MycoCosm (JGI) | — | Anotação JGI, KOG, clusters, comparativa de fungos | termos do JGI; exige login | **bloqueado** para download automático (anti-robô + login). O Bruno precisa baixar manualmente |

#### Cobertura dos genes AO09 (12.090 no FungiDB v71)

| Campo | Fonte | Genes |
|---|---|---|
| Tem entrada | UniProt | 95,1% |
| Revisado (Swiss-Prot) | UniProt | 4,8% |
| Texto de função | UniProt | 12,3% |
| Localização subcelular | UniProt | 30,1% |
| EC | UniProt / KEGG | 13,9% / 16,4% |
| GO | UniProt | 66,1% |
| InterPro / Pfam | UniProt | 79,8% / 74,1% |
| Modelo AlphaFold | UniProt | 92,8% |
| Estrutura PDB | UniProt | 0,2% |
| Fenótipo de deleção | UniProt | 0,4% |
| Na rede STRING | STRING | 95,0% |
| Parceiro com score ≥ 700 | STRING | 43,7% |
| KO / via KEGG | KEGG | 36,3% / 20,5% |

Anotações do STRING, em proteínas (de 12.052): localização COMPARTMENTS
10.339; InterPro 9.965; GO 8.890–9.798; keywords UniProt 8.137; Reactome
7.259; Pfam 6.965; SMART 2.419. Dos 63.906 pares com score ≥ 700, só **16.002
têm algum canal direto**; o resto vem só de transferência de outras espécies ou
de mineração de texto. A aba Interação deve mostrar essa diferença.

#### Exemplo: um gene, três descrições (ndc80, AO090003000554, Q2UL45)

| Fonte | Descrição |
|---|---|
| FungiDB v71 | "Ortholog(s) have structural constituent of cytoskeleton activity" (automática, por ortólogo) |
| UniProt / STRING | "Probable kinetochore protein ndc80; Acts as a component of the essential kinetochore-associated NDC80 complex…" |
| KEGG | "Kinetochore protein NDC80" / "Centromere-associated protein HEC1" |
| CAoGDX | Original: igual ao FungiDB; Assigned: "Centromere-associated protein HEC1"; mesmo símbolo ndc80 nas 23 linhagens |

O CAoGDX também dá os IDs antigos do mesmo gene: AO080504000052 (alias) e
AO070288000035.

**Como ligar ao CAoGDX:** a busca do CAoGDX aceita o ID AO09 do RIB40, mas não
o UniProt. O KOGA converte UniProt → AO09 (pelo UniProt `gene_oln`, pelos
aliases do STRING ou pelo `conv/uniprot` do KEGG) e monta os links por gene:

- busca nas 23 linhagens:
  `https://nribf21.nrib.go.jp/CAoGDX/search.cgi?prj=01949&sobj=gen&sgen_freetxt=<AO09>`
- página do gene (anotação AspGD):
  `https://nribf21.nrib.go.jp/CAoGDX/gen.cgi?prj=01949&gnm=aor0-5&gen=<AO09>`

Mostrar links é permitido. Copiar o conteúdo das páginas para os 12 mil genes
seria raspagem, e só deve ser feito com a permissão do NRIB.

É por isso que o KOGA guarda **afirmações com fonte** (seção 2) e não um só
campo "descrição": as três aparecem, cada uma com origem e tipo de evidência, e
o Resumo do KOGA diz qual é a mais específica e por quê.

Pontos de atenção:

- **Função descrita em texto existe para só 12% dos genes.** A aba Resumo
  precisará juntar descrição do FungiDB, domínios, KO e ortólogos, deixando
  claro o que é inferido.
- **"PubMed" no UniProt cobre 95%, mas quase sempre é só o artigo do genoma.**
  Não serve como literatura do gene.
- **565 IDs AO09 do KEGG não existem no FungiDB v71** (IDs antigos ou
  aposentados). Entram pela tabela de aliases, não como genes novos.
- **39 entradas UniProt apontam para mais de um AO09.** Ficam marcadas como
  ambíguas.

## 5. Decisões

### 5.1 Tomadas (Bruno, 2026-12-02)

1. **Referência permanente:** AO09 (RIB40, FungiDB v71) é e sempre será a
   referência do KOGA. Todo dado se liga a um AO09.
2. **CAoGDX é anotação alternativa:** os IDs `RIB40_0200xxxx` e os das outras
   linhagens entram só como aliases, com % de identidade, nunca como chave.
3. **Banco e app próprios do KOGA**, separados do `atlas.duckdb` do KOEXA.
4. **Uma plataforma só para o usuário:** no mesmo app, navega-se entre KOEXA e
   KOGA; dados do KOGA aparecem na página do gene no KOEXA e vice-versa. **A
   forma de integração ainda não está definida.** Até lá, a única exigência é
   que os dois usem AO09 como chave comum e exponham os dados por gene de forma
   que o outro possa ler.

5. **Interface em inglês.** Todas as páginas do KOGA/KOIA ficam em inglês.

### 5.2 Reanotação planejada: os dados serão atualizados e completados

O banco não é uma foto fixa. Algumas anotações serão **refeitas por nós** sobre
as proteínas do AO09 (FungiDB v71), e outras serão completadas:

- **Domínios:** rodar de novo o Pfam/InterProScan atual. Hoje os domínios com
  posição vêm do InterProScan que o JGI rodou em 2012 (MycoCosm Aspor1).
- **Gene Ontology:** reanotação ainda a definir (por exemplo, InterPro2GO ou
  outro método), além do GO do FungiDB, do UniProt e do MycoCosm.

Regras para isso funcionar:

1. Cada rodada nova entra como **novas afirmações**, com fonte, versão da
   ferramenta e do banco (ex.: `KOGA-InterProScan 5.x / Pfam 37.x`) e data.
   Nunca sobrescreve as afirmações antigas.
2. A página mostra a versão mais recente e permite ver as anteriores e as
   diferenças (domínio novo, removido, posição alterada).
3. O benchmark registra a mudança de cobertura no histórico, para ver o que
   cada reanotação acrescentou.
4. Comandos, parâmetros e versões de cada rodada ficam registrados junto dos
   arquivos brutos, como nas outras fontes.

### 5.3 PSIM: Protein Sequence Information Matrix (próximas anotações próprias)

Ideia: uma matriz por proteína AO09, calculada **por nós** a partir da
sequência, com ferramentas versionadas e rodadas recorrentes (mensal ou
bimestral), como o Pfam. O KOEXA já tem uma versão anterior em
`KOEXA/database/FungiDB_v71/Archive_9_PSIM_Aory.xlsx`, com as colunas
Prediction (localização), N Glyc Count, O Glyc Count, GPI anchored?,
Disulfide bond, Subcellular location, EC, Pathway, GO, Model Function e
Translation Reaction. A PSIM do KOGA retoma essa ideia, agora rastreável.

| Camada | O que dá | Ferramentas candidatas (a decidir) | Status |
|---|---|---|---|
| Domínios | famílias e posições | Pfam (pyhmmer, GA) | **feito** (rodada mensal/bimestral) |
| Domínios extra | SMART, CDD, PANTHER etc. | InterProScan (WSL/Linux) | ideia |
| Localização | compartimento predito | DeepLoc 2, WoLF PSORT, TargetP | **em breve** |
| Secreção | peptídeo sinal | SignalP 6 | em breve |
| Membrana | hélices TM | DeepTMHMM / TMHMM | em breve |
| N-glicosilação | sítios N-X-S/T | NetNGlyc ou motivo + acessibilidade | ideia |
| O-glicosilação | sítios S/T | NetOGlyc | ideia |
| Pontes dissulfeto (DSB) | pares de cisteína | predição ou AlphaFold (distância Cys–Cys) | ideia |
| Âncora GPI | sinal C-terminal | NetGPI / PredGPI | ideia |
| GO por domínio | termos GO (IEA) | pfam2go (GO Consortium) sobre a rodada Pfam | **feito** (roda junto com o Pfam) |
| Anotação por ortologia | GO, KEGG KO, EC, COG, nome de gene sugerido | **eggNOG-mapper** (local, via WSL Ubuntu; banco de dezenas de GB) | **próximo**: mesma rotina mensal/bimestral |

**PSIM v0.1 (2026-12-02), `scripts/build_psim.py`:** tabela `psim` (uma linha
por gene, exportada em `data/psim/psim_v0.1.0.tsv`) com três camadas:
cálculo próprio (MW, pI, GRAVY, cisteínas, sequons N-X-S/T), PTMs anotadas no
UniProt (glicosilação, dissulfeto, lipidação/GPI, resíduos modificados, cadeia
madura, propeptídeo; com ECO) e o **snapshot canônico da PSIM** (KOEXA
`Archive_9_PSIM_Aory.xlsx`), gerado no trabalho de modelagem da rota secretora
do Bruno (abordagem de Feizi et al. 2013 e Gutierrez et al. 2020; proveniência
no Material Suplementar S2 desse trabalho):

| Campo do snapshot | Ferramenta |
|---|---|
| Prediction = SP | **rota secretora**, não "peptídeo sinal": SignalP 6.0 (976 proteínas) + localização em membrana plasmática, Golgi, RE ou vacúolo + GPI. Conferido: todas as 1.574 GPI e todas as 2.554 com esses locais estão em SP |
| N Glyc Count | NetNGlyc 1.0 |
| O Glyc Count | NetOGlyc 4.0 |
| GPI anchored? | NetGPI 1.1 |
| Subcellular location | UniProt quando anotada; DeepLoc 2.1 nas demais |
| Disulfide bond | ferramenta não especificada; no amyC coincide com o UniProt |
| hélices TM | DeepTMHMM 1.0 (não está nas colunas do arquivo) |

O gerador histórico do snapshot não foi totalmente recuperado; valem o snapshot
e seus campos auditados. Os preditores de glicosilação foram treinados em
glicoproteínas humanas/mamíferas, então aplicá-los a um fungo é transferência
entre espécies (a página avisa). Ponto a investigar: 1.525 GPI preditas (12,6%)
parece alto para fungo.

Regras: as mesmas da seção 5.2 (rodada versionada, afirmações novas, nada
sobrescrito, mudanças visíveis no benchmark). Para GO em particular: predito
(IEA) nunca se mistura com experimental; a página mostra um GO slim e deixa a
lista completa nos detalhes; as releases novas do FungiDB e do UniProt também
são baixadas, porque trazem o GO curado de artigos. Várias dessas ferramentas têm
licença acadêmica (DTU: SignalP, DeepLoc, NetNGlyc, NetOGlyc, NetGPI); conferir
a licença antes de incluir cada uma. **Como sistematizar ainda será
discutido.**

### 5.4 Classe de anotação e filtros

Cada gene codificante recebe uma **classe de anotação**, calculada por regras
fixas e versionadas (`gene_status`, regras v1.0.0, em `scripts/build_psim.py`).
O primeiro critério atendido define a classe:

| Classe | Regra | Genes (2026-12-02) |
|---|---|---|
| Experimentally characterized | GO com IDA/IMP/IGI/IPI/IEP/EXP, UniProt ECO:0000269 em função, reação ou localização, ou fenótipo de deleção | 296 |
| Function predicted | nome/descrição informativa, EC ou KO, sem experimento | 7.731 |
| Domain only | só domínio Pfam/InterPro; sem função atribuída | 2.663 |
| **Protein of unknown function** | nenhum dos anteriores em nenhuma fonte indexada | 1.400 |

"Informativa" exclui: unknown function, uncharacterized, hypothetical, unnamed
protein, predicted protein, "Ortholog(s)…", "DNA, SCxxx" e nomes só de domínio
("…domain-containing protein"). A classe é recalculada a cada reconstrução, e o
benchmark guarda a contagem de cada uma no histórico; assim dá para rastrear as
"Protein of unknown function" e ver quantas ganham função a cada reanotação.

**Filtros (futuro).** O banco já guarda o necessário para consultas facetadas,
por exemplo: todas as proteínas com domínio de ligação a DNA do tipo dedo de
zinco (Pfam zf-C2H2, Zn_clus), todas as "Protein of unknown function"
secretadas, todas as GH13 expressas em cultivo sólido. Base: `domain_hits`,
`claims`, `psim`, `gene_status` e as matrizes do KOEXA. A interface de filtros
ainda será desenhada.

### 5.5 Em aberto

1. Escrever ao NRIB pedindo a tabela de aliases e a permissão de uso?
2. O resumo curado (item 2 da seção 4.1) será escrito por quem: curadoria humana,
   LLM com revisão, ou só as descrições das fontes no início?
3. Como integrar KOGA e KOEXA numa só plataforma (API comum, app único lendo dois
   bancos, ou outra forma).
