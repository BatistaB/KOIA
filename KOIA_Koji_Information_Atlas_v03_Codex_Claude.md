# KOIA — Koji Information Atlas

**D2Oryzae:** nome proposto para o assistente científico integrado ao KOIA. **KOEXA:** módulo de transcriptômica integrado ao Koji Gene Atlas (KOGA).

**Especificação científica e de implementação para Codex/Claude — v0.3 | 2 dezembro 2026**  
**Foco inicial:** *Aspergillus oryzae* como organismo-alvo, com evidências de outros fungos filamentosos industriais.  
**Estratégia de implantação:** protótipo privado de laboratório → colaboração → plataforma web pública.

## 1. Visão

Construir o **KOIA**, uma plataforma pública orientada a *Aspergillus oryzae*, para engenharia de fungos filamentosos que integre **artigos científicos, patentes, genes (KOGA), sequências, ortologia, transcriptômica (KOEXA), intervenções genéticas, fenótipos industriais e modelos mecanísticos**. A interface de consulta será um chatbot científico fundamentado em registros verificáveis, acompanhado de exploradores de genes, experimentos e estratégias.

A plataforma deve responder não só *o que já foi feito*, mas também *em que espécie, linhagem, condição e produto*, com qual efeito e qualidade de evidência, e se a estratégia é plausivelmente transferível para *A. oryzae*.

**Princípio central:** conhecimento estruturado e auditável primeiro; chatbot e predição depois. **Toda projeção entre espécies deve apontar para um gene de referência de *A. oryzae*, preservando o gene, organismo, linhagem e experimento de origem.**

## 2. Pergunta científica e hipóteses

### Pergunta-motriz de descoberta científica (prioridade máxima)

> **Quais genes de *Aspergillus oryzae* apresentam evidências de engenharia positiva em outras espécies, mas ainda não possuem intervenções experimentais documentadas em *A. oryzae*?**

O produto inicial não deve afirmar que um gene **nunca foi modificado**. Deve responder: **"nenhuma intervenção experimental em *A. oryzae* foi identificada nas fontes indexadas e examinadas até a data X"**, acompanhado de cobertura, consultas executadas, status de triagem e limitações. Ausência de evidência não é evidência de ausência.

A pergunta deve ser respondida por um fluxo **gene de origem → relação evolutiva → gene(s) candidato(s) de *A. oryzae* → intervenções e resultados externos → busca de intervenções diretas em *A. oryzae* → classificação da lacuna → priorização transparente**. O resultado é uma hipótese testável, não uma demonstração de transferência de fenótipo.


**Pergunta principal:** A integração de evidências de engenharia entre espécies, ortologia, transcriptômica e fenótipos industriais melhora a identificação e priorização de intervenções para produção de proteínas e metabólitos em *A. oryzae*?

**Objetivo principal:** Banco de dados de informação ded A. oryzae

**Hipóteses testáveis:**

1. Extração estruturada e curada de artigos e patentes recupera intervenções e condições que buscas por palavras-chave deixam dispersas.
2. Reconciliação de genes (KOGA) entre fungos identifica alvos ainda não testados em *A. oryzae*, preservando diferenças entre ortologia, paralogia e similaridade funcional.
3. Dados de expressão do KOEXA e fenótipos de processo ajudam a contextualizar — mas não provam — efeitos de intervenções.
4. Busca híbrida sobre registros estruturados e texto produz respostas mais verificáveis que RAG apenas sobre PDFs.
5. A priorização multimodal supera baselines bibliográficos simples em validação retrospectiva e, futuramente, prospectiva.

## 3. Escopo biológico

### 3.1 Organismo central

- *Aspergillus oryzae*: genes e genomas de referência, linhagens industriais, evidências diretas, transcriptômica, secreção, morfologia, metabolismo e fermentação.
- Usar CAoGDX, NCBI, UniProt e outros recursos como fontes potenciais, confirmando acesso, versões, licenças e cobertura antes da ingestão.

### 3.2 Espécies do núcleo comparativo

- *Aspergillus niger*: secreção de enzimas, ácidos orgânicos, proteases e engenharia industrial.
- *Aspergillus nidulans*: genética funcional, regulação, tráfego celular e biologia molecular.
- *Trichoderma reesei*: secreção de proteínas, regulação de celulases, morfologia e bioprocesso.

**Expansão controlada:** considerar *A. terreus*, *Penicillium* spp. e outros fungos apenas após justificar densidade de evidências, relevância industrial e qualidade das referências genômicas. Não assumir transferência funcional automática.

### 3.3 Produtos e objetivos

**Proteínas:** nativas e recombinantes; enzimas hidrolíticas, proteínas terapêuticas ou outras classes relevantes. Separar título (g/L), produtividade volumétrica (g/L/h), produtividade específica (mg/gDW/h), atividade (U/mL), rendimento, pureza e fração secretada.

**Metabólitos:** ácidos orgânicos (ex.: málico, cítrico), álcoois, terpenos e demais produtos, preservando unidades e método analítico.

**Fenótipos intermediários:** secreção, proteólise, folding/UPR, transporte vesicular, morfologia, parede celular, ciclo celular, crescimento, utilização de substratos, estresse e reologia. Um fenótipo intermediário não deve ser confundido com aumento demonstrado de produção.

### 3.4 Taxonomia de estratégias

- **Genética:** knockout, knockdown, CRISPRi/a, superexpressão, edição de promotores, alteração de número de cópias, integração genômica, combinação de intervenções.
- **Proteína e secreção:** peptídeo sinal, chaperonas, processamento, glicosilação, proteases, ERAD, tráfego vesicular e direcionamento vacuolar.
- **Metabólica:** precursores, cofatores, transporte, rotas concorrentes, metabolismo energético e engenharia de subprodutos.
- **Regulatória e celular:** fatores de transcrição, UPR, morfogênese, parede celular, ramificação, ciclo celular e resposta ao estresse.
- **Bioprocesso:** meio, fonte de carbono, alimentação, pH, temperatura, DO, kLa, mistura, escala e modo de cultivo.
- **Produto:** proteína nativa/recombinante ou metabólito; registrar o alvo molecular e a forma de quantificação.

Uma estratégia pode receber múltiplos rótulos; classificar **intervenção**, **mecanismo proposto** e **efeito observado** separadamente.

## 4. Fontes: biblioma de artigos E patentes

### 4.1 Núcleo *A. oryzae*

Ingerir artigos, revisões, materiais suplementares e patentes sobre engenharia, produção, fermentação, secreção e morfologia de *A. oryzae*. Indexar trabalhos positivos, negativos e sem efeito. Revisões servem para descoberta, mas resultados experimentais devem apontar para a fonte primária.

### 4.2 Evidência de espécies comparativas

Coletar artigos e patentes selecionados de *A. niger*, *A. nidulans* e *T. reesei*, com prioridade para intervenções em genes passíveis de mapeamento para *A. oryzae*. O biblioma é centrado em *A. oryzae*, **não exclusivo** dessa espécie.

### 4.3 Fontes e direitos

- Artigos: Europe PMC, PubMed, Crossref, OpenAlex, repositórios e PDFs licenciados.
- Patentes: Lens, Espacenet/EPO OPS, Google Patents e fontes oficiais de escritórios de patentes, respeitando acesso e termos de uso.
- Metadados de patente: publicação, pedido, prioridade, família, jurisdição, titular, inventores, reivindicações, exemplos, situação legal com data de consulta e links.
- **Separar reivindicação de patente de demonstração experimental.** Uma reivindicação não constitui validação independente de ganho produtivo.
- Deduplicar documentos de uma mesma família e registrar conexões patente ↔ artigo ↔ exemplo experimental.
- Na versão pública, disponibilizar metadados, links, dados factuais e trechos apenas quando legalmente permitido; não redistribuir PDFs protegidos sem autorização. Verificar separadamente direitos de mineração e treinamento.

## 5. Pipeline inspirado no D2Cell

Li et al. (2026) estruturaram a extração em **NER → RE → EN**, construíram um banco de estratégias e disponibilizaram chatbot RAG e modelo preditivo híbrido. Nossa implementação adapta esse método e adiciona curadoria, reconciliação de sequências, evidência multiespécies e dados ômicos.

```text
ARTIGOS + PATENTES + SUPLEMENTOS
                 |
         coleta e deduplicação
                 |
    parsing de texto/tabelas/figuras
                 |
       NER: entidades científicas
                 |
   RE: intervenção → efeito → contexto
                 |
   EN: nomes, IDs, unidades e produtos
                 |
  ORTHOLOGY: identidade e homologia
                 |
  EVIDENCE QA: origem, revisão, incerteza
                 |
     BANCO DE EVIDÊNCIAS E GENES
           /        |          \
        KOEXA   Fenótipos    GEM/pcGEM
           \        |          /
           BUSCA HÍBRIDA + API
                 |
      WEB + CHATBOT + RANKING
```

### 5.1 NER — entidades

Espécie, linhagem, gene, locus, proteína, produto, promotor, tipo de intervenção, condição de cultivo, variável de processo, método analítico, tempo, unidade, valor, controle, fonte e evidência.

### 5.2 RE — relações

Extrair relações como `intervenção → gene → linhagem → produto → resultado`, associando a medida ao controle correto. Suportar intervenções múltiplas, efeitos contraditórios, efeitos nulos, condições dependentes e resultados sem quantificação.

### 5.3 EN — normalização

Normalizar identificadores, nomes históricos, taxonomia, unidades, produto, categoria experimental, ontologias e referências. Guardar valor original e valor normalizado. Não converter atividade enzimática em massa sem calibração apropriada.

### 5.4 Reconciliação molecular

1. Consolidar anotações de referência de *A. oryzae*, mantendo versões e coordenadas.
2. Construir índices de sequências proteicas das espécies-alvo.
3. Buscar candidatos com DIAMOND/BLASTP.
4. Inferir ortogrupos com OrthoFinder; examinar cobertura, identidade, domínios e árvores para casos ambíguos.
5. Representar relações 1:1, 1:N e N:M, inclusive parálogos.
6. Associar intervenções de outras espécies ao gene de *A. oryzae* apenas com rótulo de evidência transferida, nunca como efeito demonstrado.

### 5.5 Controle de qualidade

Cada afirmação deve incluir `source_id`, localização (página, tabela, exemplo, trecho), método de extração, versão do pipeline e status `extracted`, `reviewed` ou `validated`. Criar conjunto-ouro anotado manualmente para precisão, recall, F1 e erros de vinculação. Amostrar registros negativos e difíceis. Um LLM não deve preencher lacunas com suposições.

## 6. Modelo de dados mínimo

| Entidade | Campos principais |
|---|---|
| `Source` | source_id, type(article/patent), DOI/identificador, título, ano, URL, licença |
| `PatentFamily` | family_id, prioridade, jurisdições, publicações, reivindicações, exemplos |
| `Evidence` | evidence_id, source_id, localização, trecho permitido, status, confiança |
| `Organism` | taxon_id, espécie, versão de referência |
| `Strain` | strain_id, organismo, linhagem ancestral, genótipo |
| `Gene` | gene_id, locus, aliases, DNA/CDS/protein IDs, annotation_version |
| `Protein` | protein_id, sequência, domínios, localização, PTMs |
| `Homology` | gene_a, gene_b, tipo, método, identidade, cobertura, ortogrupo |
| `Experiment` | experiment_id, strain_id, condições, controle, replicatas |
| `Intervention` | intervention_id, experiment_id, gene_id, operação, intensidade, combinação |
| `Product` | product_id, tipo, identidade química/proteica, nativo/recombinante |
| `Measurement` | measurement_id, experiment_id, product_id, valor, unidade, tempo, erro, método |
| `Phenotype` | phenotype_id, experiment_id, classe, observação, condição |
| `OmicsDataset` | dataset_id, espécie, linhagem, tempo, contraste, acesso, processamento |
| `ExpressionResult` | dataset_id, gene_id, counts/TPM/log2FC, estatísticas, qualidade |
| `ModelPrediction` | model_id, intervenção, cenário, previsão, incerteza, versão |

**Regra de ouro:** uma fonte pode conter muitos experimentos; um experimento pode conter muitas intervenções e medidas; uma intervenção não é necessariamente responsável isoladamente por um efeito de uma combinação.

## 7. KOEXA e Omics Atlas

- Integrar matrizes de transcriptoma, contrastes, metadados de cultivo, versões de referência e pipelines de processamento.
- Mapear cada identificador de RNA ao gene reconciliado de *A. oryzae*.
- Disponibilizar expressão por condição/tempo, diferenças de expressão, módulos de coexpressão, possíveis reguladores e anotações funcionais.
- Permitir cruzamento `gene → expressão KOEXA → função *A. oryzae* → ortólogos → intervenções em outros fungos → fenótipos`.
- Preservar lote, replicatas, plataforma, normalização e incerteza; evitar comparar TPM entre estudos sem considerar efeitos de lote e desenho experimental.
- Planejar integração futura de proteômica, secretômica e dados de fosfoproteômica quando houver cobertura adequada.

**Limitação explícita:** correlação entre mRNA e produção não implica causalidade; o efeito de um knockout em outra espécie não se transfere automaticamente.

## 8. Industrial Phenotype Atlas

Registrar condições e séries temporais de fermentação: modo de cultivo, meio, carbono/nitrogênio, feed, pH, temperatura, DO, kLa, OUR, CER, biomassa, crescimento, pellet size, distribuição morfológica, área do core, ramificação, viscosidade, produção e atividade.

Distinguir:

- Resultado final de produção vs estado fisiológico intermediário.
- Produção intracelular vs extracelular.
- Massa proteica vs atividade enzimática.
- Título vs produtividade vs rendimento.
- Efeito absoluto vs relativo ao controle.
- Efeito demonstrado vs mecanismo hipotético.

## 9. Chatbot científico e aplicações web

### 9.1 Funcionalidades

- Busca de artigo e patente por gene, espécie, produto, intervenção ou fenótipo.
- Gene Explorer: identidade, sequência, função, ortólogos, expressão KOEXA, evidências diretas e transferidas.
- Strategy Explorer: KO/OE, peptídeo sinal, regulação, bioprocesso, secreção, morfologia, produção metabólica.
- Experiment Explorer: condições, controles, medições, intervenções combinadas.
- Chatbot RAG híbrido: busca textual + filtros SQL + navegação no grafo de evidências.
- Exportação CSV/JSON, API e identificadores persistentes na versão pública.

### 9.2 Exemplo de pergunta

> Quais intervenções genéticas em *A. niger*, *A. nidulans* e *T. reesei* podem melhorar a secreção de β-xilosidase em *A. oryzae*, considerando expressão KOEXA, homologia, morfologia e resultados em patentes?

Resposta esperada: alvos, espécies e genes de origem, tipo de relação molecular, produto/linhagem/condição, efeito observado e unidades, nível de evidência, contradições, citações específicas, limitações e experimentos propostos.

### 9.3 Regras de resposta

1. Nunca confundir evidência direta com transferência entre espécies.
2. Nunca tratar reivindicação de patente como resultado experimental comprovado.
3. Informar ausência de dados e incerteza.
4. Citar a fonte exata de cada resultado.
5. Não afirmar que um gene aumenta secreção se o estudo só demonstrou mudança transcricional ou morfológica.
6. Separar sugestão heurística, previsão computacional e validação experimental.

## 10. Target Prioritization e modelos mecanísticos

**Caso de uso obrigatório:** descoberta de candidatos de engenharia em *A. oryzae* com efeitos positivos documentados em outros fungos, mas sem intervenção experimental direta identificada no corpus de *A. oryzae*. Detalhamento no § 23.


**Primeira etapa:** ranking explicável por evidência direta, qualidade de estudos, conservação molecular, relevância de produto, contexto de cultivo, KOEXA, efeitos adversos e viabilidade experimental. Não criar probabilidades calibradas sem dados para calibrá-las.

**Etapa futura:** integração com GEM/pcGEM de *A. oryzae* para avaliar custos de síntese, tradução, capacidade secretória e metabolismo. Fenótipos como tráfego, morfologia e ciclo celular exigirão módulos adicionais quando não representados no GEM.

**Treinamento preditivo:** apenas depois de auditar a densidade de dados. Comparar modelos contra ranking por frequência de literatura, similaridade e ortologia. Separar treino/teste por estudo, linhagem e famílias de evidência para evitar vazamento; manter testes prospectivos como validação mais forte.

## 11. Arquitetura tecnológica

- **Python** para ingestão, extração, análise ômica e pipelines reprodutíveis.
- **PostgreSQL** para registros científicos e proveniência; **pgvector** para embeddings.
- **FastAPI** como API desde o protótipo.
- **Streamlit** para interface inicial privada; frontend independente para publicação posterior.
- **BLASTP/DIAMOND + OrthoFinder** para homologia/ortologia.
- **Git + migrações + versões de datasets** para rastreabilidade.
- Armazenamento separado para arquivos brutos autorizados, sequências e matrizes.
- Autenticação e papéis de curadoria antes de permitir edição colaborativa.
- Publicar dados permitidos por licença, não os documentos completos por padrão.

## 12. Bibliome Census v0.1 — resultados reais e limites de interpretação

### 12.1 Dados observados em 1º de dezembro de 2026

O primeiro teste foi executado no Google Colab contra **Europe PMC**, com `--max-records-per-query 0` (somente contagens), quatro espécies e sete temas. **Os números abaixo foram fornecidos pelo usuário como saída real do script; não foram recontados aqui.**

| Tema | A. oryzae | A. niger | A. nidulans | T. reesei |
|---|---:|---:|---:|---:|
| `all` | 13.551 | 39.478 | 18.157 | 8.398 |
| `protein` | 11.461 | 27.659 | 15.249 | 7.922 |
| `metabolite` | 3.212 | 8.996 | 4.210 | 1.777 |
| `genetic_engineering` | 3.504 | 6.661 | 8.959 | 2.990 |
| `secretion` | 4.983 | 10.196 | 5.870 | 3.304 |
| `morphology_bioprocess` | 7.135 | 17.676 | 7.425 | 4.523 |
| `regulation_omics` | 5.520 | 11.651 | 11.653 | 3.810 |

A soma das quatro buscas `all` é **79.584 resultados de consulta**, **não** 79.584 artigos únicos. Temas se sobrepõem, artigos podem mencionar múltiplas espécies, e uma correspondência textual não demonstra experimento naquela espécie. Por exemplo, `protein` recuperou 11.461/13.551 (84,6%) de *A. oryzae*: provavelmente uma consulta ampla demais para representar especificamente produção de proteínas. Não afirmar contagens curadas ou relevância sem amostragem.

**Definições obrigatórias de métricas:** `search_hits` (resultado bruto por consulta), `retrieved_records` (registros efetivamente baixados), `unique_works` (deduplicados), `screened_relevant` (triados), `primary_experimental_works`, `open_fulltext_works`, `extractable_experiments`, `curated_evidence`, `patent_documents`, `simple_patent_families`. Nunca misturar métricas ou somar categorias sobrepostas.

### 12.2 Consulta inicial de patentes (Lens, informada pelo usuário)

- Consulta: `"Aspergillus oryzae" AND (secretion OR recombinant)`.
- Lens exibiu **22.496 documentos** e **7.117 simple families**.
- Trata-se de **resultados brutos da busca**, não de 7.117 invenções únicas comprovadas ou estratégias relevantes. Uma patente pode mencionar *A. oryzae* apenas numa lista de hospedeiros. Preservar consulta, data, modo de busca, filtros, idioma, tipo de família e link de origem.
- `simple_family` agrupa documentos com o mesmo conjunto de prioridades; não equivale rigorosamente a invenção independente. Contar documentos e famílias separadamente.
- Lens pode exigir credenciais/licença para API. **Não automatizar scraping que viole termos de serviço**; iniciar por importação manual de CSV/exportações autorizadas ou API habilitada. Considerar EPO OPS/Espacenet e fontes públicas conforme licença e limites.

### 12.3 Contrato da ferramenta Census existente

O protótipo atual é `bibliome_census/census.py` (também executado no Colab como `/content/bibliome_census.py`). Recebe `--sources`, `--species`, `--themes`, `--max-records-per-query`, `--sleep` e `--out`; grava `counts.csv`, `registry_sample.csv` e `summary.json`.

```bash
# Apenas contagens (28 consultas com Europe PMC):
python bibliome_census.py --sources europepmc \
  --species A_oryzae,A_niger,A_nidulans,T_reesei \
  --themes all,protein,metabolite,genetic_engineering,secretion,morphology_bioprocess,regulation_omics \
  --max-records-per-query 0 --sleep 0.5 --out results/counts

# Amostra de metadados: até 200 registros por consulta, NÃO 200 artigos totais:
python bibliome_census.py --sources europepmc \
  --species A_oryzae,A_niger,A_nidulans,T_reesei \
  --themes all,protein,metabolite,genetic_engineering,secretion,morphology_bioprocess,regulation_omics \
  --max-records-per-query 200 --sleep 0.5 --out results/sample200
```

`0` **não baixa metadados**; `200` permite até `4 × 7 × 200 = 5.600` registros pré-deduplicação. A amostra obtida por ordem de busca **não é aleatória** e não autoriza estimativa imparcial da relevância do universo. O script **não baixa PDFs**, **não integra Lens** e **não executa extração por IA**.

**Limitações do script que Codex/Claude deve corrigir antes de escalonar:**

1. Persistir um `query_run_id`, string de consulta exata, filtros, data/hora, versão do script, API, ordenação, paginação, erros e total de hits.
2. Separar a tabela de documentos da tabela de correspondências `document_query_match`; não perder IDs de fontes ao deduplicar. Preservar DOI, PMID, PMCID, OpenAlex ID, URL e aliases.
3. Distinguir busca de espécie em título/abstract de menção em texto integral; registrar `matched_field` quando disponível. Não usar `search_hits` como verdade taxonômica.
4. Deduplicar DOI normalizado e identificadores fortes primeiro; fuzzy matching de título apenas com revisão/limiar documentado; registrar merges e conflitos.
5. Tratar paginação, retries, backoff, rate limits e reexecução idempotente; exportar logs e resultados parciais.
6. Registrar tipo de publicação (review, research article, preprint etc.) e disponibilidade real de texto integral; URL de landing page não é PDF acessível.
7. Criar **amostragem aleatória reprodutível** para revisão de precisão, preferencialmente estratificada por espécie, tema, fonte e ano, com `random_seed` e tamanho explícitos.
8. Adicionar testes offline com respostas simuladas das APIs e fixtures; não depender da rede nos testes unitários.
9. Guardar `query_definition_version` e controlar diferenças semânticas entre OpenAlex e Europe PMC; contagens das bases não são diretamente comparáveis.
10. Separar o Census bibliográfico do **Patent Census**; agrupar documentos por família sem descartar documentos e exemplos.

### 12.4 Plano de medição de relevância

- Obter primeiro 200 registros por consulta para inspeção de campos, tipos de documentos, qualidade de DOI/abstract e bugs de deduplicação.
- Para estimar precisão da busca, sortear **amostras aleatórias do universo de resultados**, não simplesmente os primeiros 200. Quando a API não permitir sorteio uniforme, usar estratégia documentada (por exemplo, amostragem estratificada por ano e páginas aleatorizadas) e relatar o viés residual.
- Anotar ao menos: `organism_role` (experimental/mentioned/unclear), `study_type` (experimental/review/method/patent), `engineering_relevant`, `product_class`, `genetic_intervention_present`, `quantitative_phenotype_present`, `fulltext_access`, `screening_reason`.
- Fazer dupla anotação de subconjunto e medir concordância; resolver discordâncias com protocolo de curadoria.
- Relatar proporções e intervalos de confiança por estrato, deixando explícito quando amostra não for probabilística.
- Revisões científicas são **fontes de descoberta de estudos primários**, não evidências experimentais independentes. Patentes: separar *claims* de exemplos demonstrados.

### 12.5 Taxonomia operacional de busca

Uma publicação pode ter múltiplos temas. Diferenciar `topic_match` (palavra-chave), `document_classification` (classificador/curadoria) e `evidence_type` (resultado realmente demonstrado). Para proteína, distinguir `native_protein`, `heterologous_recombinant`, `homologous_overexpression`, `secretion_mechanism` e `activity_only`. Para metabólitos, identificar composto, CAS/InChIKey quando aplicável, via e quantificação. Para morfologia, não confundir efeito morfológico com ganho de produção.

---

## 13. Gene Atlas — especificação operacional prioritária

**Identidade do produto:** KOIA é a plataforma; Gene Atlas é o registro central de identidade molecular; KOEXA é um módulo de expressão; D2Oryzae é a interface de perguntas e geração de hipóteses. Não renomear datasets KOEXA existentes sem migração explícita. Cada evidência deve ser associada ao locus de *A. oryzae* por uma projeção versionada, nunca por substituição do gene original.


**Objetivo:** um catálogo versionado de genes de *A. oryzae* RIB40 semelhante ao PSIM, que permita consulta `gene → função → KOEXA → ortólogos → intervenções em outros fungos → evidências → hipóteses de engenharia`.

### 13.1 Fontes e ingestão

1. Escolher explicitamente assembly e anotação de referência RIB40; registrar accession, versão, data e checksums. CAoGDX é fonte candidata importante de IDs/aliases/anotações, mas verificar licença, disponibilidade e forma de download antes de implementar conector.
2. Importar FASTA de genoma, CDS e proteínas, GFF3/GTF e anotações. Não presumir correspondência 1 gene ↔ 1 proteína: manter `Gene`, `Transcript`, `ProteinIsoform` separados.
3. Criar tabela de aliases históricos (`identifier_namespace`, `identifier`, `gene_id`, `annotation_release`, `source`, `confidence`). Preservar IDs anteriores e nomes de genes.
4. Registrar sequência, comprimento, MW calculado, domínios, GO, EC, localização subcelular e sinais de secreção **quando houver dados ou predição identificada**. Integrar PSIM por ID e sequência com registro de método de correspondência; não substituir anotações por previsões silenciosamente.
5. Ingerir proteomas versionados de *A. niger*, *A. nidulans*, *T. reesei*. Registrar linhagem de referência e diferenças de versões.

### 13.2 Homologia e transferência de evidência

- DIAMOND/BLASTP para busca inicial; OrthoFinder para ortogrupos; para casos ambíguos usar filogenia, cobertura, identidade, domínios e, quando possível, sintenia.
- Registrar relações `ortholog_one_to_one`, `co_ortholog`, `paralog`, `homolog_unresolved`, `no_supported_match`; não inferir ortologia apenas de best BLAST hit.
- Manter **gene de origem**, **gene candidato em *A. oryzae***, método, scores e proveniência; múltiplos candidatos são permitidos.
- Efeito de KO/OE no fungo de origem **nunca vira efeito experimental de *A. oryzae***. O chatbot deverá apresentar explicitamente a transferência como hipótese.

### 13.3 Integração KOEXA

Mapear identificadores de expressão ao gene RIB40 com tabela de correspondência auditável. Preservar counts/TPM/CPM, contrastes, log2FC, FDR, replicatas, condição, tempo e método. mRNA é evidência de contexto/regulação, **não** prova de fenótipo nem de abundância proteica. Ausência de expressão pode decorrer de cobertura ou condições.

### 13.4 Contrato de saída do Gene Explorer

`gene_id`, `reference_release`, `aliases`, `sequences`, `function_evidence`, `koexa_expression`, `orthology_candidates`, `direct_interventions`, `cross_species_interventions`, `negative_evidence`, `conflicts`, `references`, `curation_status`. Exibir **nenhuma evidência encontrada** quando apropriado, sem inventar intervenções.

---

## 14. Extração de intervenções — contrato de dados e LLM

### 14.1 Unidade científica de extração

A unidade não é “um artigo = uma estratégia”. A hierarquia correta é `Source → Section/Passage/Table/PatentExample → Experiment → Strain/Control → InterventionSet → Measurement → EvidenceAssertion`.

Exemplo: uma linhagem com `ΔgeneA + OE(geneB)` e maior título tem um **efeito da combinação**, não evidência independente para cada gene. Guardar medidas absolutas, relativas, controle, método, replicatas, unidades, variabilidade e tempo.

### 14.2 JSON mínimo por afirmação

```json
{
  "source_id": "DOI-or-patent-publication-id",
  "source_kind": "article",
  "evidence_locator": {"section": "Results", "page": null, "table": "Table 2", "example": null},
  "organism": {"name": "Aspergillus niger", "strain": "reported-strain"},
  "gene_mentions": [{"verbatim": "geneX", "resolved_id": null, "status": "unresolved"}],
  "intervention_set": [{"type": "knockout", "target_verbatim": "geneX"}],
  "product": {"name": "target enzyme", "class": "recombinant_protein"},
  "phenotype": {"type": "extracellular_activity", "direction": "increase"},
  "measurement": {"value": null, "unit": null, "control": null, "time_h": null},
  "support_type": "experimentally_demonstrated",
  "extraction_status": "machine_extracted",
  "uncertainty_notes": "illustrative schema only; not a real experiment"
}
```

### 14.3 Pipeline e validação

1. **Discovery/Registry:** APIs e metadados; deduplicação.
2. **Document acquisition:** texto aberto/licenciado e suplementos; proveniência, permissões e hashes; parsing estruturado de XML/JATS/HTML/PDF e tabelas quando possível.
3. **NER:** organismos, linhagens, genes, intervenções, produtos, medidas, unidades, controles e condições.
4. **RE:** relacionar intervenção, genótipo, controle, medida e resultado no experimento correto.
5. **EN:** normalizar taxonomia, genes, compostos, proteínas e unidades; nunca completar campos desconhecidos por suposição.
6. **Cross-species:** inferir possíveis ortólogos separadamente da extração documental.
7. **QA:** validação de esquema, consistência de unidades, localização de evidência, confiança e revisão humana.
8. **Serving:** SQL + busca textual/vetorial + citações; somente dados aprovados alimentam recomendações fortes.

D2Cell inspira NER→RE→EN, **não** autoriza supor que seu pipeline foi validado para patentes, morfologia, ortologia ou secreção fúngica. Fazer benchmark local. Para texto completo, priorizar *Methods*, *Results*, tabelas e suplementos. Não afirmar que abstract basta para efeitos quantitativos.

---

## 15. Instruções de execução para Codex/Claude — começar aqui

### 15.1 Prioridade imediata: PR-001 (Bibliome Census confiável)

**Nova regra de planejamento:** PR-001 (Census) e PR-003 (Gene Atlas) são trilhas paralelas; o **primeiro vertical slice deve responder à pergunta-motriz do § 23**, usando dados curados de exemplo antes de escalar a extração. O chatbot completo continua posterior à validação dos registros e da ortologia.


**Não construir chatbot, treinar LLM ou implementar predição antes desta entrega.** Reutilizar o script/Colab existente como ponto de partida, mas modularizar o projeto.

Entregáveis obrigatórios:

1. `README.md` com instalação e comandos locais/Colab; `pyproject.toml` com dependências fixadas e ferramentas de teste.
2. `src/bibliome/providers/europepmc.py` e `openalex.py`, com interfaces padronizadas, retry/backoff, paginação, timeouts, erros auditáveis e credenciais por variáveis de ambiente.
3. `src/bibliome/census.py` para contagens, `registry.py` para ingestão e deduplicação, `screening.py` para amostragem/triagem, `schemas.py` para validação de tipos e `cli.py`.
4. `config/queries.yaml` versionado com espécies, sinônimos, categorias, consultas exatas, filtros e escopo; **não modificar silenciosamente** as consultas que geraram o baseline de 2026-12-01.
5. Persistência inicial em SQLite ou DuckDB (escolher e justificar); exportação CSV/Parquet e JSON; migração para PostgreSQL só quando necessária. Tabelas mínimas `query_runs`, `documents`, `document_identifiers`, `document_query_matches`, `screening_decisions`, `patent_families`, `patent_publications`.
6. CLI com subcomandos `count`, `fetch`, `sample`, `export`, `report`; flag `--seed`, `--max-records-per-query`, `--resume`, `--dry-run` e `--source`.
7. `notebooks/Bibliome_Census_Colab.ipynb` executável do início ao fim, salvando resultados no Drive opcionalmente, com configuração numa célula, sem segredos no código e opção de download de ZIP.
8. Relatório Markdown/HTML com números brutos, cobertura de metadados, deduplicação, distribuição temporal, estratos e avisos metodológicos; **não** somar categorias.
9. `tests/` com fixtures simuladas para API, paginação, rate-limit, DOI, duplicatas, resultados sem abstract e consultas sem hits.
10. `docs/data_dictionary.md`, `docs/curation_protocol.md`, `docs/query_methodology.md` e `docs/limitations.md`.

**Critérios de aceite de PR-001:**

- `pytest` passa offline; comandos CLI retornam códigos de saída coerentes.
- Modo `count` retorna 28 linhas para 4 espécies × 7 temas em Europe PMC, quando API acessível; falhas são registradas sem fabricar zero.
- Modo `fetch --max-records-per-query 200` recupera **no máximo 200 por consulta**, deduplica registros sem perder associações de busca e preserva metadados originais.
- `--resume` não duplica documentos nem consultas já concluídas.
- Relatório identifica `search_hits` como contagens brutas e `unique_works` como amostra deduplicada.
- Executa em Colab com instruções claras e não exige token do Lens.

### 15.2 PR-002 (Patent Census manual + importação)

- Criar template CSV com `query_id`, `query_text`, `query_date`, `lens_url`, `patent_document_count`, `simple_family_count`, `filters`, `notes`.
- Importar a primeira observação Lens de **22.496 documentos / 7.117 famílias**, rotulada como *user-reported, unverified, query-specific*.
- Importar exports autorizados de patentes; deduplicar publicação e família; preservar `claims` vs `examples`; não coletar Lens automaticamente sem acesso permitido.
- Testes com publicações de mesma família e exemplos múltiplos.

### 15.3 PR-003 (Gene Atlas RIB40)

- Conectores versionados para FASTA/GFF3/annotations e mapeamento CAoGDX/PSIM.
- Banco `genes`, `transcripts`, `proteins`, `gene_aliases`, `annotation_releases`, `orthology_links`.
- Busca por ID histórico, nome, sequência e ortogrupo; testes para duplicidade, isoformas e mapeamento 1:N.

### 15.4 PR-004 (Extração de evidência piloto)

- Selecionar 50 artigos completos + 10 patentes com permissão de processamento; incluir quatro espécies e casos negativos.
- Criar conjunto-ouro com anotação humana; executar NER/RE/EN e avaliar **precisão, recall e F1 por entidade/relação**.
- Proibir criação de evidência sem fonte e localizador; diferenciar `claim`, `experiment`, `review_summary`, `prediction`.

### 15.5 PR-005 (Cross-species + KOEXA + protótipo de chatbot)

- Construir ortogrupos, integrar KOEXA e implementar primeiro caso `gene de origem → ortólogo em *A. oryzae* → intervenção → fenótipo → fonte`.
- Chatbot deve citar evidência específica e rotular recomendações como hipótese quando transferidas.
- Validar retrospectivamente com estudos de *A. oryzae* **ocultados durante a seleção de candidatos**; separar por estudo/linhagem para reduzir vazamento.

### 15.6 Regras gerais para agentes de programação

- Não inventar dados científicos, IDs gênicos, resultados de patentes, URLs de download ou valores de expressão.
- Não confundir a soma de hits com documentos únicos; não confundir correspondência textual com organismo experimental.
- Não inferir causalidade de mRNA; não inferir conservação de fenótipo apenas por BLAST.
- Guardar todo registro com origem, versão, data e status de curadoria.
- Não usar scraping de plataformas com restrições sem autorização; evitar publicar textos protegidos.
- Implementar incrementos pequenos e testáveis, com commits/PRs e resumo do que foi realmente executado versus apenas preparado.
- Em caso de dependência externa bloqueada, gerar teste com fixture e reportar limitação, sem fingir execução real.

---

## 16. Roadmap e critérios de aceite

### M0 — Census, inventário e desenho (2–3 semanas, estimativa)

- Implementar primeiro PR-001 e PR-002; preservar baseline observado de Europe PMC e Lens como contagens brutas, não dados curados.

- Definir taxonomia de estratégias, entidades e ontologias.
- Selecionar 20–30 documentos piloto, incluindo artigos e patentes, positivos e negativos, em diferentes espécies.
- Criar esquema SQL e manual de anotação.
- **Aceite:** documentos e exemplos classificados manualmente; esquema revisado.

### M1 — Extração D2Cell-like (4–6 semanas, estimativa)

- Implementar parsing, NER, RE, EN, deduplicação de patentes e revisão humana.
- Criar conjunto-ouro e medir qualidade por campo e por relação.
- **Aceite:** pipeline reproduzível, relatórios de erro e rastreabilidade por evidência.

### M2 — Gene Atlas e ortologia (4–6 semanas, estimativa)

- Importar referências de *A. oryzae* e três espécies comparativas.
- Reconciliar IDs e gerar ortogrupos; revisar casos ambíguos.
- **Aceite:** busca por gene e visualização de evidência direta vs transferida.

### M3 — KOEXA e chatbot MVP (4–6 semanas, estimativa)

- Integrar datasets processados e metadados KOEXA.
- Implementar busca híbrida e respostas com fontes.
- **Aceite:** perguntas de referência respondidas com rastreabilidade e sem confundir espécie, intervenção e efeito.

### M4 — Fenótipos, avaliação e piloto colaborativo

- Incluir dados de fermentação e morfologia.
- Comparar qualidade do chatbot com baselines e revisar recomendações por especialistas.
- **Aceite:** avaliação reproduzível de recuperação, factualidade e priorização.

### M5 — Plataforma pública

- API documentada, downloads, licença, política de atualização, identificadores, curadoria colaborativa e documentação de implantação.
- **Aceite:** um pesquisador externo consegue reproduzir uma consulta e rastrear a origem dos dados.

Os prazos são estimativas de planejamento, não compromissos de entrega.

## 17. Métricas de sucesso

- Cobertura: fontes, famílias de patentes, genes, intervenções, espécies, produtos e resultados quantitativos.
- Extração: precisão/recall/F1 por entidade e relação; erros de associação intervenção→medida.
- Reconciliação: concordância de IDs e ortólogos com conjunto curado.
- RAG: recall@k de evidências, precisão de citações, factualidade, taxa de abstenção apropriada.
- Priorização: enriquecimento de alvos conhecidos em validação retrospectiva, desempenho em estudos não vistos e, futuramente, validação experimental.
- Reprodutibilidade: versão de fonte, código, banco, modelos e análises.

## 18. Riscos e mitigação

| Risco | Mitigação |
|---|---|
| Poucos dados quantitativos de *A. oryzae* | Priorizar busca/curadoria e transferência cautelosa; adiar predição supervisionada |
| Alucinação ou associação incorreta de LLM | Esquemas rígidos, localização de evidência, revisão e testes |
| Parálogos confundidos com ortólogos | Ortogrupos, filogenia/domínios e relações com confiança explícita |
| Patentes duplicadas ou apenas reivindicadas | Famílias, exemplos, status de evidência e datas |
| Viés para resultados positivos | Coletar efeitos nulos/negativos e registrar ausência de evidência |
| Incompatibilidade entre estudos de RNA-seq | Metadados, desenho experimental, QC e controle de lote |
| Direitos autorais e termos de uso | Auditoria de licença, redistribuição restrita, links às fontes |
| Sobreengenharia de infraestrutura | PostgreSQL + FastAPI + Streamlit no MVP; ampliar por necessidade |

## 19. Estrutura sugerida de repositório

```text
fungal-engineering-platform/
├── README.md
├── docs/
│   ├── scientific_scope.md
│   ├── data_dictionary.md
│   ├── curation_guidelines.md
│   └── evaluation_protocol.md
├── config/
├── ingestion/
│   ├── papers/
│   └── patents/
├── extraction/
│   ├── ner/
│   ├── relation_extraction/
│   └── normalization/
├── genomics/
│   ├── annotations/
│   └── orthology/
├── omics/
│   └── koexa/
├── phenotypes/
├── database/
│   ├── schema/
│   └── migrations/
├── api/
├── web/
├── chatbot/
├── modeling/
├── evaluation/
├── tests/
└── data/  # arquivos locais autorizados; não publicar PDFs protegidos
```

## 20. Primeira demonstração científica (vertical slice)

**Demonstração prioritária v0.3:** executar a pergunta-motriz do § 23 com um pequeno conjunto curado de genes e intervenções entre espécies. Mostrar tanto candidatos elegíveis quanto casos excluídos por evidência direta em *A. oryzae*, ortologia ambígua ou literatura insuficientemente examinada. A demonstração de secreção abaixo permanece como segundo cenário.


**Caso de uso:** aumentar secreção de uma proteína heteróloga em *A. oryzae*.

1. Importar uma publicação e uma patente com intervenções relevantes.
2. Extrair genes, estratégias, linhagens, proteína, controles, condições e efeitos.
3. Associar os genes de origem a loci de *A. oryzae* com evidência molecular.
4. Consultar expressão no KOEXA sob condições comparáveis.
5. Mostrar resultados em uma página de gene e no chatbot, com referências específicas.
6. Propor alvos priorizados, diferenciando observação direta, transferência hipotética e lacuna experimental.

**Segundo caso:** ácido málico ou outro metabólito, para testar se o esquema suporta produtos não proteicos sem forçar campos de secreção.

## 21. Referências e recursos iniciais

1. Li X. et al. (2026). *Leveraging large language models for metabolic engineering design*. Trends in Biotechnology 44:3104–3125. DOI: https://doi.org/10.1016/j.tibtech.2026.03.026
2. D2Cell — código: https://github.com/LiLabTsinghua/D2Cell
3. D2Cell — dataset: https://zenodo.org/records/18240770
4. D2Cell — portal: https://digitallifethu.com/d2cell
5. CAoGDX — https://nribf21.nrib.go.jp/CAoGDX/index.cgi?prj=01949&menu=about&lang=en
6. Europe PMC — https://europepmc.org/
7. OpenAlex — https://openalex.org/
8. Crossref — https://www.crossref.org/
9. EPO OPS — https://www.epo.org/en/searching-for-patents/data/web-services/ops
10. OrthoFinder — https://github.com/davidemms/OrthoFinder

> **Nota metodológica:** o artigo D2Cell fundamenta NER→RE→EN, o banco estruturado, o chatbot RAG e a ideia de modelo híbrido. A integração de patentes, ortologia entre fungos, KOEXA, morfologia e classificação de proteínas/metabólitos são extensões propostas para este projeto, ainda a implementar e validar.

## 22. Próximas decisões

- Escolher codinome e nome público apenas após validar escopo e disponibilidade.
- Executar PR-001 e medir relevância do Census; selecionar conjunto piloto de documentos e os primeiros 20–30 genes/ortogrupos de interesse.
- Definir protocolo de anotação e critérios para distinguir evidência direta, transferida e reivindicada.
- Definir os primeiros contrastes KOEXA e o genoma de referência canônico.
- Implementar M0 antes de treinar modelos ou construir uma interface sofisticada.


---

## 23. KOIA Discovery Engine — identificar oportunidades de engenharia não documentadas em *A. oryzae* (NOVA PRIORIDADE)

### 23.1 Objetivo científico e contrato semântico

**Pergunta canônica:** "Quais genes de *A. oryzae* apresentam evidências de engenharia positiva em outras espécies, mas ainda não possuem intervenções experimentais documentadas em *A. oryzae*?"

O sistema deve separar quatro conceitos que não são intercambiáveis:

1. **Efeito positivo externo observado:** intervenção específica (KO, OE, knockdown, edição, promotor etc.) com melhora quantificada ou qualitativa de um desfecho definido, em uma linhagem e condição específicas de outro organismo.
2. **Projeção ortológica:** associação verificável entre gene(s) de origem e gene(s) de *A. oryzae*, com relação 1:1, 1:N, N:1, parálogos ou relação não resolvida. Não equiparar homologia a ortologia nem ortologia a conservação de fenótipo.
3. **Evidência direta em *A. oryzae*:** intervenção experimental relatada para o gene-alvo ou seu equivalente inequívoco, mesmo que o efeito seja negativo, nulo ou em produto diferente. Uma intervenção direta **não é sinônimo de efeito positivo direto**.
4. **Lacuna de literatura:** nenhuma intervenção direta localizada após buscas e triagem documentadas. Isso **não demonstra ineditismo absoluto**.

### 23.2 Perguntas e filtros do usuário

- Pergunta principal acima; filtros por produto (proteína heteróloga/nativa, ácido orgânico etc.), fenótipo (título, produtividade, secreção, crescimento), espécie-fonte, intervenção, ortologia, linhagem, meio e ano.
- "Quais knockouts melhoraram secreção em *A. niger* e têm ortólogo 1:1 em RIB40, mas nenhum knockout documentado em *A. oryzae*?"
- "Quais candidatos têm evidência positiva independente em pelo menos duas espécies?"
- "Quais genes têm efeitos contraditórios, pleiotropia ou possível custo de crescimento?"
- "Quais candidatos aparecem como diferencialmente expressos no KOEXA sob condições relevantes?" (contexto, não prova causal).
- "Quais genes foram estudados em *A. oryzae*, mas **não** com a intervenção específica sugerida?" — modo **lacuna por intervenção**, separado de **lacuna por gene**.

### 23.3 Modelo de dados obrigatório

Entidades/tabelas (nomes ilustrativos; migrations e chaves estrangeiras são obrigatórias):

- `organisms`, `strains`, `genome_releases`, `genes`, `transcripts`, `protein_isoforms`, `gene_identifiers`, `annotations`, `annotation_provenance`.
- `orthogroups`, `gene_relationships`: gene origem, gene destino RIB40, tipo de relação, algoritmo, versão, identidade, cobertura, suporte filogenético/sintenia quando disponível, status de curadoria. Permitir 1:N e múltiplos genomas de *A. oryzae*; **RIB40 é o eixo canônico inicial, não representa toda diversidade intraespécie**.
- `documents`, `document_versions`, `document_identifiers`, `document_search_matches`, `fulltext_access`, `screening_decisions`, `search_runs`, `corpus_snapshots`.
- `experiments`, `experiment_interventions`, `intervention_targets`, `experiment_outcomes`, `measurements`, `evidence_spans`, `evidence_reviews`: permitir vários genes e intervenções no mesmo experimento, controle explícito, valores/unidades e localização precisa em figura/tabela/texto.
- `gene_evidence_projections`: relação entre evidência original e gene RIB40, com `projection_method`, `mapping_version`, `transfer_status`, `confidence_components` e `review_status`; **não duplicar o experimento como se tivesse sido realizado em *A. oryzae***.
- `novelty_assessments`: `target_gene_id`, `target_release`, `scope` (`gene_any_intervention` ou `specific_intervention`), `searched_at`, `corpus_snapshot_id`, `direct_evidence_count`, `screening_coverage`, `search_coverage`, `assessment_status`, `limitations`, `algorithm_version`.
- `candidate_rankings`: `candidate_id`, `target_gene_id`, `source_evidence_ids`, `orthology_link_ids`, `novelty_assessment_id`, `rank_version`, `component_scores`, `exclusion_reasons`, `explanation`.

Manter namespaces e releases de identificadores (CAoGDX/AO090/AO080 etc.), sem assumir que aliases são globalmente únicos. Metadados de GO, KEGG, EC, GPR/GEM, kcat, localização, estrutura PDB/AlphaFold e domínios são extensões **provenance-aware**: origem, método, organismo, versão, evidência experimental versus predita e licenças. Valores ausentes permanecem ausentes; kcat de outro organismo não é kcat experimental de RIB40.

### 23.4 Algoritmo reproduzível de descoberta

1. **Selecionar evidências externas elegíveis:** intervenção genética experimental com desfecho positivo na métrica solicitada, controle identificável e fonte rastreável. Registrar resultados nulos e negativos para identificar conflitos; excluir revisões sem experimento primário e reivindicações de patentes sem exemplo experimental do conjunto de evidências diretas.
2. **Normalizar identidade do gene-fonte:** gene, proteína, locus, espécie, linhagem e versão de anotação; resolver aliases com curadoria quando ambíguos.
3. **Projetar em *A. oryzae* RIB40:** recuperar ortólogos/ortogrupos, tipo de relação e suporte. Em 1:N, apresentar todos os candidatos ou exigir revisão; nunca escolher automaticamente apenas o melhor BLAST hit.
4. **Pesquisar evidências diretas:** consultar registros experimentais de *A. oryzae* para o locus canônico, aliases históricos, nomes de proteínas e linhagens relevantes; incluir artigos, patentes com exemplos experimentais e suplementos. Verificar se a intervenção é realmente sobre o gene-alvo e não uma simples menção.
5. **Classificar a lacuna** de forma mutuamente inteligível:
   - `DIRECT_INTERVENTION_FOUND`: existe intervenção experimental em *A. oryzae*; excluir do modo "gene nunca documentado" mesmo se o efeito foi negativo.
   - `NO_DIRECT_INTERVENTION_FOUND_WITH_COVERAGE`: nenhuma intervenção identificada, e critérios mínimos configuráveis de cobertura/triagem atendidos; **candidato a lacuna documentada**, não prova de ineditismo.
   - `INSUFFICIENT_SEARCH_COVERAGE`: corpus ou triagem insuficiente; não rotular como candidato inédito.
   - `AMBIGUOUS_GENE_MAPPING`: identificação ou ortologia não resolvida; requer curadoria.
   - `CONFLICTING_EXTERNAL_EVIDENCE`: resultados externos contraditórios; apresentar conflito e não marcar como melhoria universal.
6. **Priorizar candidatos elegíveis:** combinação explicável de número de estudos independentes, replicação entre espécies, força do efeito com unidades e incerteza, qualidade experimental, conservação de função, correspondência do produto/condições, riscos de crescimento e suporte contextual KOEXA. Pesos são parâmetros transparentes, não probabilidades calibradas. Não contar várias publicações do mesmo experimento ou família de patentes como réplicas independentes.
7. **Exibir resposta auditável:** locus RIB40, aliases, gene(s) de origem, espécie/linhagem, intervenção, produto, magnitude/unidade, referência e localizador, relação ortológica, resultado de busca direta, cobertura/data, alertas, hipóteses e próximo experimento proposto.

### 23.5 Definição de "positivo" e limitações

- Positivo é **relativo a uma métrica e objetivo explícitos**: título, rendimento, produtividade específica, atividade, fração secretada, estabilidade ou crescimento. Não agregar diretamente U/mL com g/L, nem aumento de mRNA com produção proteica.
- Se o objetivo é aumentar secreção, maior atividade extracelular pode refletir atividade específica/estabilidade, não maior massa secretada; rotular adequadamente.
- Evidência externa deve carregar magnitude, controle, direção, intervalo de confiança/erro e contexto quando disponíveis; valores ausentes não devem ser inventados.
- **Falta de intervenção documentada** depende de data, cobertura das bases, disponibilidade de texto completo, idioma, sinônimos, patentes e erros de extração. Atualizações do corpus devem invalidar/recalcular a avaliação de lacuna.
- Revisões podem direcionar a fontes primárias; patentes distinguem `claim` de `worked_example`; experimentos sem medida de produto não devem ser classificados automaticamente como ganhos de produção.

### 23.6 Contrato de API e interface

- `GET /genes/{gene_id}`: página gene-oriented com IDs/aliases, sequência, anotação, KOEXA, ortólogos, evidência direta e projetada.
- `GET /discover/targets?product=...&intervention=...&source_species=...&novelty_scope=gene_any_intervention`: retorna candidatos paginados, status de cobertura, explicação e filtros.
- `GET /discover/targets/{candidate_id}/evidence`: cadeia auditável `source → experiment → gene mapping → target → novelty assessment`.
- `POST /discover/assessments`: recalcula avaliação em snapshot/versionamento explícito, sem afirmar resultado de execução antes de completar o processamento.
- Interface: tabela filtrável + cartão de gene + painel "Por que este alvo?" + "Por que não foi classificado como inédito?" + links para fonte/figura/tabela + aviso de evidência transferida.
- Chatbot D2Oryzae: deve usar **consulta estruturada ao motor de descoberta**, e só depois RAG para explicar; não inferir "nunca testado" apenas pela ausência de resultados em busca vetorial.

### 23.7 Testes obrigatórios e validação científica

Criar fixtures sintéticas (identificadores claramente fictícios):

- KO em espécie externa aumenta produto, ortólogo 1:1 em RIB40, cobertura suficiente e nenhuma intervenção direta → candidato elegível.
- Mesmo gene RIB40 já sofreu OE em *A. oryzae*: **excluído** em `gene_any_intervention`; pode permanecer no modo `specific_intervention` se KO não documentado.
- Ortologia 1:N: não colapsar em um gene nem transferir confiança automaticamente.
- Evidência externa negativa ou contraditória: não atribuir benefício inequívoco.
- Gene mencionado em artigo sobre *A. oryzae* sem intervenção: não marcar como intervenção direta.
- Patente com reivindicação genérica, sem exemplo: não contar como experimento.
- Busca incompleta ou HTTP 503: status `INSUFFICIENT_SEARCH_COVERAGE`, nunca `NO_DIRECT_INTERVENTION_FOUND_WITH_COVERAGE`.
- Aliases históricos e isoformas: resolver por release e detectar ambiguidades.
- Duas publicações do mesmo experimento: deduplicar a evidência para ranking.
- Nova publicação após snapshot: invalidar ou atualizar o status da lacuna.

**Avaliação retrospectiva sem vazamento:** escolher intervenções de *A. oryzae* com data de publicação conhecida, ocultar os estudos diretos posteriores a um corte temporal, gerar ranking usando apenas evidências disponíveis antes do corte e verificar recuperação dos alvos revelados depois. Comparar com baselines (BLAST best-hit, frequência de citações, ortologia sem contexto, busca textual). Separar experimentos duplicados, preprints e patentes correlatas; medir precision@k, recall@k e calibração de status de cobertura, reportando vieses de publicação e seleção. Não alegar capacidade de prever magnitude de efeito sem avaliação específica.

### 23.8 Primeiro vertical slice (entrega prioritária de Codex/Claude)

1. Gene Atlas mínimo RIB40 com IDs/aliases, proteína e release versionados.
2. 10–20 intervenções externas **curadas manualmente** e 5–10 intervenções diretas em *A. oryzae*, incluindo exemplos negativos, ambiguidades e ausência de cobertura.
3. Tabela de relações entre espécies curada e versionada; não depender inicialmente de inferência automática de ortologia para validar o fluxo.
4. Endpoint `/discover/targets` e uma interface tabular que responde à pergunta canônica com citações, ressalvas e exclusões.
5. Testes automatizados para todos os casos de § 23.7; conjunto-ouro de avaliação humana.
6. Só depois expandir para inferência ortológica em escala, extração LLM do Bibliome, KOEXA, estruturas proteicas, modelos GEM/pcGEM e chatbot conversacional.

**Critério de aceite central:** para cada candidato, um pesquisador deve conseguir reconstruir **qual experimento externo sustentou a hipótese, como o gene foi associado ao locus de *A. oryzae*, qual busca foi feita para intervenções diretas, por que a lacuna foi atribuída e quais condições poderiam invalidar a transferência**. Se não conseguir, o candidato não deve aparecer como recomendação fundamentada.

## 24. Instrução executiva atualizada para agentes de código

**Objetivo da próxima sessão:** construir o KOIA Gene Atlas + Discovery Engine com a pergunta canônica como teste de ponta a ponta. Primeiro ler este documento integralmente, auditar repositório e datasets disponíveis, elaborar plano curto e implementar o menor vertical slice com fixtures e testes. Manter o Census em trilha paralela e preservar as observações históricas. Não alegar que foram encontrados genes verdadeiramente inéditos até executar buscas abrangentes, verificar a correspondência molecular e revisar a evidência direta.

**Ordem recomendada:** (A) identidade RIB40/aliases e esquema; (B) evidência experimental normalizada; (C) ortologia/projeção; (D) avaliação auditável de lacuna; (E) API/interface; (F) KOEXA e Bibliome em escala; (G) chatbot. Evitar começar pelo chatbot ou por rankings opacos.
