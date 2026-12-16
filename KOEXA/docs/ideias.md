# Banco de ideias do KOEXA

Ideias para usar o KOEXA e para melhorar o aplicativo. Nada aqui é decisão nem compromisso: quando uma ideia
for aprovada para execução, ela vai para o `TODO.md` e, se não for trivial, para `docs/decisions/`.

**Regra deste arquivo:** ideias novas sugeridas pelo agente são apresentadas na conversa e só entram aqui
depois de aprovadas. Ideias do Bruno entram direto.

Última atualização: 2026-12-09. A coluna "O que já existe" foi conferida no repositório em 2026-11-05.

## 1. Usos do KOEXA

| # | Ideia | O que já existe | O que falta |
|---|---|---|---|
| 1.1 | **Identificar bons promotores** a partir dos genes mais expressos | `rank_most_expressed` e a classe Constitutive High em `analysis/classification/gene_expression_rank.parquet` | Definir o critério de "bom promotor" e extrair as regiões promotoras |
| 1.2 | **Identificar housekeeping genes mais estáveis**, por exemplo para qPCR | `rank_most_stable` e scores de estabilidade no mesmo arquivo | A flag `housekeeping_candidate` está só descrita no `TODO.md`, não no código; falta também a lista de candidatos. Referência indicada pelo Bruno em 2026-11-18 (ainda não lida; o site bloqueou o acesso): https://www.sciencedirect.com/science/article/pii/S108718452500026X. Prévia em 2026-11-18: 4.218 genes com mediana de TPM ≥ 20 e prevalência ≥ 99%; entre os clássicos, EF-1α (AO090120000080) é estável (MAD 0,34; posição 70 em estabilidade) e GAPDH (AO090003001322) não (MAD 0,73; posição 3.858). Falta: ler a referência, confirmar o critério (por condição, por estudo), validar por qPCR |
| 1.3 | **Co-expressão: relacionar fatores de transcrição a grupos gênicos** | Rede de co-expressão (`atlas coexpr build`, `analysis/coexpression/`) | Lista de TFs do *A. oryzae* e o estudo em si |
| 1.4 | **Ranking de proteínas secretadas** | Conjunto `secreted` (`metadata/gene_sets/`, ADR 0010) e o export de 2026-10-27 em `reports/exports/rib40_secreted_proteins_sum_tpm.csv` (RIB40 selvagem, soma de TPM) | Já atendido como consulta avulsa |
| 1.5 | **Estudo da maquinaria de secreção por co-expressão** (interesse principal do Bruno): listar os genes da via secretora (translocação, UPR, ERAD, dobramento/glicosilação no RE, COPII/COPI, Golgi/vesículas, exocisto, SNARE/Rab), ver como se comportam nos transcriptomas, achar genes co-expressos e, para os de função desconhecida, buscar motivos nos promotores | Teste exploratório de 2026-11-12: os 418 genes dessa via (GO FungiDB v71) co-expressam acima do fundo (r mediano 0,35 vs 0,16 em genes aleatórios); lista semente gerada | Curar a lista semente (GO é só ponto de partida); rede/enriquecimento focados; extração de promotores; busca de motivos com controle positivo (UPR) |
| 1.6 | **Prever clusters gênicos co-regulados** (metabólitos secundários e outros) usando posição no genoma + co-expressão, inspirado no FunGeneClusterS (Vesth et al., 2016, https://www.sciencedirect.com/science/article/pii/S2405805X1530017X; artigo não lido, só o resumo) | Coordenadas dos genes (`gene_master.tsv`, GFF) e matriz de TPM. Teste de 2026-11-18 (9.474 genes, 421 amostras, centrado por estudo): vizinhos diretos têm r mediano 0,30 vs 0,16 em pares ao acaso, decaindo com a distância (0,18 a 10 genes) | Implementar a janela de co-expressão como função testada em `src/`; controles positivos (cluster do ácido kójico etc.); cruzar com EC/"Pathway" e, se possível, antiSMASH; ligar a 2.3 (rede de metabólitos). Cuidado: genes silenciosos ficam de fora |

## 2. Aplicativo

| # | Ideia | O que já existe | O que falta |
|---|---|---|---|
| 2.1 | **Enriquecimento de cada gene e outros dados** na página do gene | Enriquecimento GO da vizinhança de co-expressão por gene em `analysis/coexpression/coexpression_enrichment.parquet` | Levar para o app; definir quais são os "outros dados" |
| 2.2 | **Estrutura da proteína a partir do AlphaFold** ("talvez seja útil") | Acessos UniProt em `metadata/gene_id_mapping.tsv` | Tudo no app; verificar a cobertura de estruturas para o RIB40 |
| 2.3 | **Rede de metabólitos a partir das enzimas** (detalhes abaixo) | EC em 1.717 e via em 703 das 12.105 linhas de `Archive_9_PSIM_Aory.xlsx` | Tudo |
| 2.4 | **Co-expressão no app** (no pedido original veio com "novamente?") | A análise existe; o app ainda não mostra | Item já previsto no `TODO.md`: "Web network view" (tabela de arestas, troca de modo, filtros de mutual rank e de suporte, consulta por conjunto de genes, painel de enriquecimento, comunidades) |
| 2.5 | **Codon usage global do *A. oryzae*** | CDS em `database/FungiDB_v71/FungiDB-71_AoryzaeRIB40_AnnotatedCDSs.fasta` | Calcular e mostrar |
| 2.6 | **Fungo em 3D, didático:** desenhar a célula/hifa do fungo em 3D e colorir cada parte pela expressão das funções importantes (glicólise, via das pentoses-fosfato, metabolismo secundário, proteínas de membrana, núcleo, vesículas etc.), por estudo ou condição. Ideia do Bruno (2026-11-18), "possível ideia", com foco didático | Localização subcelular por gene na planilha UniProt (`Subcellular location [CC]`: núcleo, citoplasma, membrana, mitocôndria, RE, Golgi, vacúolo, peroxissomo, secretado), GO, EC e "Pathway"; expressão por gene e condição já no app. Front-end React + TypeScript + Vite (ADR 0005), sem biblioteca 3D hoje | Definir os conjuntos de genes por compartimento e por via (curados, não só GO); escolher a biblioteca 3D (por exemplo three.js); desenhar o modelo; agregar a expressão por conjunto (mediana ou média de TPM) e mostrar o número de genes por parte. Cuidado: a localização do UniProt é anotação/predição, e um gene pode estar em mais de um compartimento |
| 2.7 | **Filtro por faixa de massa (kDa)**, para ajudar a identificar bandas de gel. Ideia do Bruno (2026-12-09): no SDS-PAGE do sobrenadante aparecem proteínas secretadas e a gente quer saber quais poderiam ser aquelas bandas. Filtrar por uma faixa (ex.: 55–70 kDa), cruzando com o conjunto `secreted` e com a expressão na condição do experimento, dá uma lista de candidatos ordenada por TPM (detalhes abaixo) | Massa por proteína na ficha do KOGA (campo `mass`, e o peptídeo sinal em `sp`; ver `app/web/src/data/koga.ts`), conjunto `secreted` (`metadata/gene_sets/`, ADR 0010), expressão por condição e os filtros de cepa/condição já no app | Expor a faixa de massa como filtro na barra superior; decidir se filtra pela massa do precursor ou da proteína madura; ordenar os candidatos por TPM na condição escolhida |

### Detalhes do filtro por massa (2.7)

O caso de uso é concreto: rodou um gel do sobrenadante, apareceu uma banda forte em torno de 60 kDa, e a
pergunta é "que proteína é essa?". Hoje isso se responde na mão. A resposta útil é uma lista curta de
candidatos: proteínas **secretadas**, de massa compatível com a banda, **expressas naquela condição**.

Três cuidados, em ordem de importância:

1. **A massa do gel não é a massa do precursor.** O peptídeo sinal é clivado, então a proteína madura é
   menor — tipicamente 2 a 3 kDa a menos. O KOGA já guarda as coordenadas do peptídeo sinal (`sp`), então dá
   para calcular a massa madura, que é a que deve ser comparada com o gel.
2. **Glicosilação desloca a banda para cima**, às vezes muito. Em *A. oryzae*, proteína secretada
   N-glicosilada pode correr bem acima da massa calculada. Ou seja: a faixa do filtro precisa ser
   assimétrica, ou pelo menos o app deve avisar que a banda observada tende a ser maior que a prevista.
   Proteólise e processamento de pró-peptídeos puxam para o outro lado.
3. **Expressão alta não garante banda, e banda não garante expressão alta.** O TPM ordena os candidatos por
   plausibilidade; não prova identidade. A conclusão de verdade vem de espectrometria de massas — isto aqui
   é uma ferramenta para gerar hipóteses e decidir o que vale sequenciar.

Extensão natural: aceitar a massa observada e uma tolerância (ex.: 60 kDa ± 10%) em vez de uma faixa bruta, e
mostrar, ao lado de cada candidato, a massa do precursor e a da madura.

### Detalhes da rede de metabólitos (2.3)

Se temos uma enzima X da família Y, sabemos com quais metabólitos ela pode interagir. Com isso dá para montar
um mapa do que o *A. oryzae* pode "produzir", "processar" etc.

A mesma análise pode ser feita para cada estudo e condição, o que abre caminho para olhar classes de
metabólitos. Por exemplo: o fungo pode ser muito bom em produzir um terpeno que sirva como medicamento.

## 3. Integração com modelo metabólico em escala genômica (GEM)

Discutido em 2026-10-15. Modelo de partida: pAo (Gilis et al., 2026, *CSBJ* 35:0173, doi:10.34133/csbj.0173),
com as melhorias do doutorado. O resumo do pAo sugere que as diferenças de crescimento entre cepas vêm da
regulação, não da estrutura da rede, e regulação é o que o atlas mede.

**Passo zero, comum a todas:** cruzar os genes dos GPRs do modelo com os IDs AO09 do atlas.
Ainda em aberto: o que foi adicionado ao pAo, o formato do arquivo e o sistema de IDs dos genes.

### O modelo ajudando a interpretar o atlas
- 3.1 Subsistemas × classes de expressão: quais vias são constitutivas, quais dependem do contexto, quais genes do modelo nunca aparecem expressos.
- 3.2 Subsistemas do GEM como conjuntos de genes para enriquecimento, ao lado do GO.
- 3.3 Atividade de reação por condição via GPR (AND→min, OR→soma/max): um "atlas de reações", como aba no app ou mapas Escher.

### O atlas ajudando a curar o modelo
- 3.4 Isoenzimas: nos GPRs com OR, qual gene é dominante e constitutivo, qual é condicional.
- 3.5 Genes candidatos para reações órfãs ou de gap-filling: vizinhos de co-expressão de uma via inteira (transportadores, P450).
- 3.6 Rede × co-expressão: reações adjacentes têm genes mais coexpressos que o acaso? Onde não têm, pode haver GPR errado ou via alternativa.
- 3.7 Essencialidade in silico × constitutividade: gene essencial na FBA que aparece como Rare/Silent é suspeito.

### O atlas restringindo o modelo
- 3.8 Modelos específicos de contexto por condição: iMAT, GIMME, tINIT/ftINIT, FASTCORE.
- 3.9 "Modelo core" do pan-transcriptoma: reações sustentadas por genes constitutivos entram como conjunto obrigatório.
- 3.10 E-Flux2 ou similar nas condições com meio definido (glicose vs. lactato, glicose vs. acetato, maltose).

### Eixo cepa
- 3.11 Testar "regulação, não rede": expressão das vias de assimilação das 4 fontes de carbono do pAo nas cepas presentes nos dois lados.
- 3.12 Presença/ausência de genes por cepa (pan-GEM) para separar "gene ausente" de "gene silenciado" no atlas.
- 3.13 Genes acessórios: requantificar amostras não-RIB40 contra referência específica de cepa. Mudança grande: a referência `RIB40_v1` está congelada, então exige decisão registrada e aprovação de processamento.

### Restrições enzimáticas
- 3.14 Se o modelo tiver restrições enzimáticas (GECKO), usar TPM como prior ou ranking de abundância relativa, não como limite rígido.

### Limitações levantadas
- Meio de cultura quase sempre desconhecido, o que limita FBA quantitativa (na contagem de 2026-10-15, 94 de 108 condições sem fonte de carbono registrada).
- Cepa confundida com estudo.
- Falta checar quais cepas do atlas estão entre os 187 genomas do pAo e as 8 fenotipadas.
- O atlas não tem medidas de fluxo, crescimento ou consumo; TPM é relativo, e mRNA ≠ proteína ≠ fluxo.

## 4. Machine learning

Discutido em 2026-10-16. Conclusão principal: **genes como exemplos** de treino são muito mais promissores que
amostras. Amostras são poucas e confundidas com o estudo (na contagem da época, só 9 de 63 tags apareciam em 3
ou mais estudos, quase todos genéricos). Não encontramos ML sobre compêndio de RNA-seq em *A. oryzae*, numa
busca pontual, não sistemática.

- 4.1 **iModulons (ICA) do *A. oryzae*:** módulos co-regulados mapeados nos subsistemas do GEM. A busca não achou iModulons em fungos.
- 4.2 **Predição de função gênica para curar o modelo:** rótulos do GEM (GPR, subsistema, EC); features de expressão e co-expressão, com sequência como bloco opcional.
- 4.3 **Regulação + metabolismo (PROM/IDREAM):** rede TF→alvo inferida no estilo GRAsp, gerando um modelo que prevê knockouts de TFs. Conecta com 1.3 e 3.11.
- 4.4 **Promotor → comportamento de expressão:** prever nível e estabilidade a partir da sequência; começar com k-mers + gradient boosting. Conecta com 1.1.
- 4.5 **Estilo Culley (fluxos + expressão → fenótipo):** inviável hoje, por falta de fenótipo pareado. Exigiria RNA-seq das 8 cepas fenotipadas do pAo nas 4 fontes de carbono.
- 4.6 **Essencialidade estilo FlowGAT + expressão:** possível, mas sem rótulos de essencialidade para *A. oryzae*.

Cuidados para qualquer modelo:
- Validar deixando estudos inteiros de fora, quando amostras forem os exemplos.
- Evitar vazamento entre treino e teste: separar por região cromossômica ou família gênica.
- Não usar GO eletrônico como rótulo em modelos que veem a sequência.
- Resultados ficam em tabela derivada, sem nunca sobrescrever o TPM.

### Trabalhos de referência citados
- SVM para regulação por AoXlnR em *A. oryzae*: https://www.worldscientific.com/doi/10.1142/S0219720024500173
- Redes de co-expressão de *A. niger* (Schäpe et al.): https://pmc.ncbi.nlm.nih.gov/articles/PMC6344863
- GRAsp, *A. fumigatus* (mBio 2025): https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11898546/
- Culley et al. 2020, PNAS: https://pmc.ncbi.nlm.nih.gov/articles/PMC7414140
- Yeast9: https://research.chalmers.se/en/publication/542434
- FlowGAT: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10917767/
- FUN-PROSE: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10653424/
- iModulons em *P. putida*: https://www.frontiersin.org/articles/10.3389/fmicb.2021.753521/full

## 5. Fontes externas a investigar mais tarde

### 5.1 CAoGDX (NRIB, Japão) — olhar depois

Banco encontrado em 2026-11-06: https://nribf21.nrib.go.jp/CAoGDX/index.cgi?prj=01949&lang=en
(Comprehensive *Aspergillus oryzae* Genome Database across the clades; versão 2.1, 2026-03-27). Lido só pelas
páginas públicas; nada foi baixado.

**Ideias principais do banco**
- Visão da espécie inteira: 23 genomas de *A. oryzae* completos (RIB40 + 22 cepas, uma por clado) e 17 outras espécies para comparação.
- Novo genoma do RIB40 (aor0-7): 38,0 Mb, 9 contigs, 14.182 CDSs, anotação refinada com RNA-seq do próprio RIB40. Usa IDs próprios (`RIB40_02000010`), diferentes do AO09.
- Ferramentas: BLAST, dotplot, sintenia, ortólogos, análise diferencial entre genomas, categorias COG/KOG/EC.
- Página do gene com abas Locus, Transcript, CDS, Ortholog, Variation e Expression, literatura funcional ligada e links de cepas de deleção.
- Expressão: microarray antigo e RNA-seq só como visualizador de mapeamento ("View map"); sem tabela de TPM.

**Os dados são públicos?**
- Pasta Download (https://nribf21.nrib.go.jp/CAoGDX/Download/): FASTA, proteínas e GTF de 2021 para 18 espécies, incluindo RIB40 da AspGD (aor0-5). O genoma novo do RIB40 e as 22 outras cepas **não estão lá**.
- O site não cita acessos INSDC/DDBJ para os genomas novos nem para o RNA-seq usado na anotação. Uma busca rápida também não achou. Não consultei DDBJ/NCBI diretamente.
- Sem licença aberta no rodapé: diz que o uso foi autorizado pelos pesquisadores e que cada usuário responde pelos direitos autorais.

**Possíveis usos no KOEXA (a avaliar)**
- Presença/ausência de genes por cepa e referência específica por cepa (liga com 3.12 e 3.13).
- Ortólogos e sintenia na página do gene (2.1).
- Mapa de IDs entre `RIB40_0200xxxx` e AO09; as montagens e anotações são diferentes (12 sequências e 12.090 genes no FungiDB v71 vs. 9 contigs e 14.182 CDSs).

**Próximos passos possíveis**
- Perguntar ao NRIB (caogdx@nrib.go.jp) sobre acessos dos 23 genomas e do RNA-seq, e sobre a licença. Só com sua autorização.
- Procurar BioProjects do NRIB no DDBJ/NCBI.
- Baixar os arquivos do aor0-5 e de outras espécies só com aprovação (centenas de MB).

## 6. Revistas para publicação

Valores de APC e modelos de acesso a confirmar no site de cada revista antes da submissão.

| Revista | Escopo pensado | Custo |
|---|---|---|
| Fungal Biology (Elsevier) — https://www.sciencedirect.com/journal/fungal-biology/publish | KOEXA com algumas aplicações + a ferramenta | Sem APC no modelo por assinatura |
| Fungal Genetics and Biology (Elsevier) — https://www.sciencedirect.com/journal/fungal-genetics-and-biology | A ferramenta + possibilidades de aplicação | Sem APC no modelo por assinatura |
| Database (Oxford) — https://academic.oup.com/database/ | Database tool; já publicou o AFED (atlas de expressão de *A. flavus*) | ~US$ 2,1k na categoria database tool |
| Fungal Biology and Biotechnology (BMC) | Ferramenta + aplicações para engenharia de fungos industriais (koji) | OA; APC a confirmar (possíveis waivers) |
| Synthetic and Systems Biotechnology (KeAi/Elsevier) — https://www.sciencedirect.com/journal/synthetic-and-systems-biotechnology | Ângulo de biologia sintética/sistemas: loci de alta expressão, promotores, chassi | OA; APC a confirmar |

NAR Database Issue foi considerada e descartada: o ciclo de proposta prévia é longo demais.

## 6. Direção estratégica (ideia em aberto, do Bruno, 2026-11-19)

**Pivotar o KOEXA para um atlas de conhecimento de *A. oryzae*, com uma LLM por trás respondendo perguntas.**
Inspiração: "Leveraging large language models for metabolic engineering design"
(https://scholar.google.com/citations?view_op=view_citation&hl=pt-BR&user=Zn6Gy-IAAAAJ&sortby=pubdate&citation_for_view=Zn6Gy-IAAAAJ:JV2RwH3_ST0C;
artigo não lido por mim, só o link), como base de conhecimento de *A. oryzae*.

**Motivação:** o CAoGDX (NRIB, seção 5.1) já cobre genomas, anotação, ortólogos e ferramentas, e o Bruno acha que ele tem
o que o KOEXA tem, talvez mais completo. Observação de 2026-11-06 sobre o que o CAoGDX mostra de expressão: microarray antigo e
RNA-seq como visualizador de mapeamento, sem tabela multi-estudo de TPM. O que só o KOEXA tem hoje é o atlas de expressão
curado (condições, tags, classes, co-expressão); o ponto aqui é decidir o que mais agregar.

**Elementos citados:**
- LLM por trás respondendo (consultas em linguagem natural sobre genes, condições, estudos).
- Patentes (por exemplo, cepas, promotores, enzimas e processos de koji).
- Artigos ligados a genes e estudos (os `study_annotations` já guardam artigo, resumo e tags por estudo).
- Vários genomas (de cepas diferentes), possivelmente vindos do CAoGDX (ver 5.1 sobre acesso e licença).

**Pontos a decidir depois (sem compromisso):**
- Que perguntas a LLM deve responder e com que garantia: respostas ancoradas nos dados e nas fontes citadas, sem inventar acessos, valores ou metadados (a regra do projeto de nunca fabricar informação vale aqui também).
- Fontes e direitos: licença de artigos e patentes, e a permissão de uso do CAoGDX.
- Custo e hospedagem da LLM; onde ficam os dados (o preview atual está no Cloudflare Workers).
- Relação com o escopo atual (atlas de expressão e as pendências do `TODO.md`): complementar ou substituir.
