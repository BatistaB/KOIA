import type { Gene } from "../data/types";
import type { KogaSearchEntry } from "../data/koga";

export interface GeneSearchHit {
  gene: Gene;
  /** What matched, shown under the hit when it is not the ID or symbol. */
  matchedOn: string;
  score: number;
  /** KOGA short description, when the KOGA index is loaded. */
  description?: string;
}

/**
 * Unified KOIA gene search: one ranked scan over the KOEXA catalog (canonical
 * ID, symbol, name, aliases, UniProt, FungiDB alt ID) joined by AO09 ID with
 * the KOGA index (more aliases, Pfam/InterPro/CAZy/EC/KO/KOG annotations and
 * description words). The KOGA part is optional: without it the search works
 * as before. ~12k genes, flat per-gene scan on every keystroke.
 */
export function searchGenes(query: string, genes: Gene[], koga?: Map<string, KogaSearchEntry> | null): GeneSearchHit[] {
  const q = query.trim().toLowerCase();
  if (!q) return [];
  const words = q.split(/\s+/).filter(Boolean);
  // "pfam pf01055", "ec 3.2.1.20", "cazy gh31": a type prefix narrows annotation matches
  const typed = words.length === 2 ? { type: words[0], value: words[1] } : null;

  const hits: GeneSearchHit[] = [];

  for (const gene of genes) {
    let best: { field: string; score: number } | null = null;

    const consider = (value: string | null | undefined, field: string, weight: number) => {
      if (!value) return;
      const v = value.toLowerCase();
      let score = 0;
      if (v === q) score = 100 * weight;
      else if (v.startsWith(q)) score = 70 * weight;
      else if (v.includes(q)) score = 40 * weight;
      if (score > 0 && (!best || score > best.score)) best = { field, score };
    };

    consider(gene.canonical_gene_id, gene.canonical_gene_id, 1);
    consider(gene.gene_symbol, gene.gene_symbol ?? "", 1.2);
    consider(gene.gene_name, gene.gene_name ?? "", 0.9);
    consider(gene.uniprot_accession, `UniProt: ${gene.uniprot_accession}`, 0.85);
    consider(gene.fungidb_alt_id, `FungiDB: ${gene.fungidb_alt_id}`, 0.8);
    for (const alias of gene.aliases) consider(alias, `alias: ${alias}`, 0.85);

    const k = koga?.get(gene.canonical_gene_id);
    if (k) {
      for (const alias of k.aliases) consider(alias, `alias: ${alias}`, 0.85);
      for (const [type, value] of k.annotations) {
        consider(value, `${type}: ${value}`, 0.75);
        if (typed && type.toLowerCase() === typed.type && value.toLowerCase().startsWith(typed.value)) {
          const s = value.toLowerCase() === typed.value ? 90 : 65;
          if (!best || s > best.score) best = { field: `${type}: ${value}`, score: s };
        }
      }
      // free text: every word must appear in the description (e.g. "alpha glucosidase")
      if (!best && q.length > 2) {
        const d = k.description.toLowerCase();
        if (words.every((w) => d.includes(w))) best = { field: "description", score: 20 - k.classRank };
      }
    }

    if (best) {
      const b = best as { field: string; score: number };
      hits.push({ gene, matchedOn: b.field, score: b.score, description: k?.description });
    }
  }

  return hits.sort((a, b) => b.score - a.score);
}
