import type { ChromosomeExpression, Gene, GeneClassification } from "../data/types";

/**
 * Re-bins the chromosome map for a subset of genes (e.g. a curated gene set). Same definition as the exported map
 * (src/aoryzae_atlas/genome/karyotype.py): a gene belongs to the window holding its midpoint, and a window's value
 * is the mean of its genes' whole-atlas median TPM. Windows with none of the subset's genes have nGenes = 0.
 */
export function restrictChromosomeExpression(
  base: ChromosomeExpression,
  genes: Gene[],
  classification: Map<string, GeneClassification>,
): ChromosomeExpression {
  const size = base.binSizeBp;
  return {
    binSizeBp: size,
    chromosomes: base.chromosomes.map((track) => {
      const n = track.bins.length;
      const sum = new Float64Array(n);
      const count = new Uint32Array(n);
      const detected = new Uint32Array(n);
      for (const g of genes) {
        if (g.chromosome !== track.chromosome) continue;
        const i = Math.min(n - 1, Math.floor((g.start + g.end) / 2 / size));
        const tpm = classification.get(g.canonical_gene_id)?.median_TPM ?? 0;
        sum[i] += tpm;
        count[i] += 1;
        if (tpm > 0) detected[i] += 1;
      }
      return {
        ...track,
        bins: track.bins.map((bin, i) => {
          if (count[i] === 0) return { ...bin, nGenes: 0, nDetectedGenes: 0, meanTpm: null, log10MeanTpm: null };
          const mean = sum[i] / count[i];
          return { ...bin, nGenes: count[i], nDetectedGenes: detected[i], meanTpm: mean, log10MeanTpm: Math.log10(mean + 1) };
        }),
      };
    }),
  };
}
