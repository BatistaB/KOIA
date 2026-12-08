#!/usr/bin/env bash
# KOGA — download reprodutível das fontes abertas por organismo (A. oryzae RIB40, taxon 510516).
# Cada arquivo vai para data/raw/<fonte>/<release>/ e ganha uma linha em data/raw/PROVENANCE.tsv
# (fonte, release, arquivo, url, data UTC, bytes, sha256). Rodar da pasta KOGA:  bash scripts/fetch_sources.sh
set -euo pipefail
cd "$(dirname "$0")/.."
RAW=data/raw
PROV=$RAW/PROVENANCE.tsv
mkdir -p "$RAW"
[ -f "$PROV" ] || printf "source\trelease\tfile\turl\tretrieved_utc\tbytes\tsha256\n" > "$PROV"

fetch() { # fonte release arquivo url
  local dir="$RAW/$1/$2"; mkdir -p "$dir"; local out="$dir/$3"
  if [ -s "$out" ]; then echo "skip $out"; return; fi
  echo "get  $out"
  curl -sSfL --retry 3 -m 900 -o "$out.part" "$4" && mv "$out.part" "$out"
  printf "%s\t%s\t%s\t%s\t%s\t%s\t%s\n" "$1" "$2" "$3" "$4" "$(date -u +%FT%TZ)" \
    "$(wc -c < "$out" | tr -d ' ')" "$(sha256sum "$out" | cut -d' ' -f1)" >> "$PROV"
}

# ---- UniProt (CC BY 4.0). Release lida do cabeçalho da API.
UNI_REL=$(curl -sI "https://rest.uniprot.org/uniprotkb/search?query=organism_id:510516&size=1" | tr -d '\r' | awk -F': ' 'tolower($1)=="x-uniprot-release"{print $2}')
UNI_REL=${UNI_REL:-unknown}
FIELDS="accession,id,reviewed,annotation_score,gene_names,gene_primary,gene_oln,protein_name,length,mass,ec,cc_function,cc_catalytic_activity,cc_cofactor,cc_pathway,cc_subcellular_location,cc_induction,cc_disruption_phenotype,cc_similarity,ft_signal,ft_transmem,ft_domain,ft_act_site,ft_binding,go_id,go_p,go_f,go_c,rhea,xref_pdb,xref_alphafolddb,xref_interpro,xref_pfam,xref_kegg,xref_string,xref_cazy,xref_merops,xref_eggnog,xref_geneid,xref_refseq,lit_pubmed_id,sequence"
fetch uniprot "$UNI_REL" uniprot_510516.tsv.gz \
  "https://rest.uniprot.org/uniprotkb/stream?query=organism_id:510516&format=tsv&compressed=true&fields=$FIELDS"
# Modificações pós-traducionais e processamento (camada PSIM)
PTM_FIELDS="accession,ft_carbohyd,ft_disulfid,ft_lipid,ft_mod_res,ft_crosslnk,ft_propep,ft_transit,ft_peptide,ft_chain,ft_intramem,ft_topo_dom,cc_ptm,ft_zn_fing,ft_coiled,ft_motif,ft_region,ft_compbias,ft_repeat,ft_dna_bind,cc_biotechnology,protein_families,xref_glycosmos,xref_brenda,xref_ensemblfungi"
fetch uniprot "$UNI_REL" uniprot_510516_ptm.tsv.gz \
  "https://rest.uniprot.org/uniprotkb/stream?query=organism_id:510516&format=tsv&compressed=true&fields=$PTM_FIELDS"
fetch uniprot "$UNI_REL" proteome_UP000006564.tsv \
  "https://rest.uniprot.org/proteomes/search?query=upid:UP000006564&format=tsv&fields=upid,organism,organism_id,protein_count,busco,cpd,genome_assembly"

# ---- UniProt-GOA (GPAD com evidência ECO e quem atribuiu), só A. oryzae RIB40. Snapshot por data.
GOA_DIR="$RAW/uniprot_goa/$(date -u +%F)"; GOA_URL="https://www.ebi.ac.uk/QuickGO/services/annotation/downloadSearch?taxonId=510516&taxonUsage=exact&downloadLimit=2000000"
if [ ! -s "$GOA_DIR/goa_510516.gpad" ]; then
  mkdir -p "$GOA_DIR"
  # o QuickGO só devolve GPAD quando o formato é pedido no cabeçalho Accept
  curl -sSfL --retry 3 -m 900 -H "Accept: text/gpad" -o "$GOA_DIR/goa_510516.gpad.part" "$GOA_URL" && mv "$GOA_DIR/goa_510516.gpad.part" "$GOA_DIR/goa_510516.gpad"
  printf "%s\t%s\t%s\t%s\t%s\t%s\t%s\n" uniprot_goa "$(date -u +%F)" goa_510516.gpad "$GOA_URL (Accept: text/gpad)" "$(date -u +%FT%TZ)" \
    "$(wc -c < "$GOA_DIR/goa_510516.gpad" | tr -d ' ')" "$(sha256sum "$GOA_DIR/goa_510516.gpad" | cut -d' ' -f1)" >> "$PROV"
fi

# ---- STRING v12.5 (CC BY 4.0), espécie 510516
S=12.5
# Interação: "detailed" = score por canal; "full" = separa evidência direta (A. oryzae) de transferida (interólogos).
# Os arquivos "simples" (só score combinado) são subconjuntos dos "detailed" e não são baixados.
for f in protein.info protein.aliases \
         protein.links.detailed protein.links.full \
         protein.physical.links.detailed protein.physical.links.full \
         protein.regulatory.links.detailed protein.regulatory.links.full protein.regulatory.events \
         protein.orthology protein.homology protein.enrichment.terms \
         clusters.proteins clusters.info clusters.tree; do
  fetch string "v$S" "510516.$f.v$S.txt.gz" "https://stringdb-downloads.org/download/$f.v$S/510516.$f.v$S.txt.gz"
done
fetch string "v$S" "510516.protein.sequences.v$S.fa.gz" "https://stringdb-downloads.org/download/protein.sequences.v$S/510516.protein.sequences.v$S.fa.gz"
# Embeddings (HDF5): rede alinhada entre eucariotos (SPACE) e sequência (ProtT5).
fetch string "v$S" "510516.protein.network.embeddings.v$S.h5" "https://stringdb-downloads.org/download/protein.network.embeddings.eukaryota.v$S/510516.protein.network.embeddings.v$S.h5"
fetch string "v$S" "510516.protein.sequence.embeddings.v$S.h5" "https://stringdb-downloads.org/download/protein.sequence.embeddings.eukaryota.v$S/510516.protein.sequence.embeddings.v$S.h5"
# Globais pequenos: lista e árvore de espécies (para interpretar interólogos e ortologia).
fetch string "v$S" "species.v$S.txt" "https://stringdb-downloads.org/download/species.v$S.txt"
fetch string "v$S" "species.tree.v$S.txt" "https://stringdb-downloads.org/download/species.tree.v$S.txt"

# ---- KEGG REST, organismo "aor" (uso acadêmico livre; sem redistribuição comercial)
# info/aor não traz número de release: usa-se a data do snapshot.
KEGG_REL="snapshot_$(date -u +%F)"
for p in list/aor list/pathway/aor link/pathway/aor link/ko/aor link/enzyme/aor link/module/aor list/module \
         conv/uniprot/aor conv/ncbi-geneid/aor conv/ncbi-proteinid/aor info/aor; do
  fetch kegg "$KEGG_REL" "$(echo "$p" | tr '/' '_').tsv" "https://rest.kegg.jp/$p"
  sleep 1
done
echo "OK. Proveniência em $PROV"
