/**
 * KOGA (KOji Gene Atlas) gene cards, served as static JSON under
 * public/data/koga/ by KOGA's scripts/export_site.py --no-expr --out <here>.
 *
 *   index.json   {genes: [id, symbol, search terms, short desc, class rank, shard]}
 *   g/NNN.json   {gene_id: card} for ~100 genes each
 *
 * KOGA keeps its own database (data/koga.duckdb); this app only reads the
 * export. Both atlases share the AO09 gene ID as key. Expression is not
 * duplicated here: the Expression tab already reads it from KOEXA.
 */

export type EvidenceKind = "exp" | "cur" | "auto" | "orth";

export interface KogaDomain {
  id: string;
  name: string;
  desc: string;
  start: number;
  end: number;
  src: string;
  ipr: string;
  ipr_name: string;
}

export interface KogaGoTerm {
  id: string;
  name: string;
  k: EvidenceKind;
  ev: string[];
}

export interface KogaPartner {
  partner: string;
  name: string;
  score: number;
  direct: boolean;
  experiments: boolean;
  physical: boolean;
}

export interface KogaCard {
  id: string;
  status: { cls: string; exp: boolean; fun: boolean; dom: boolean; rules: string } | null;
  psim: Record<string, string | number | boolean | null>;
  sym: string;
  syms: string[];
  best: { t: string; src: string; k: EvidenceKind } | null;
  fn: string | null;
  descs: { t: string; src: string; attr: string; k: EvidenceKind; weak: boolean }[];
  locus: { seqid: string; start: number; end: number; strand: string; fungidb_description: string | null };
  len: number | null;
  mass: string | null;
  sp: [number, number] | null;
  dom: KogaDomain[];
  afm: string[];
  pdb: string[];
  loc: { t: string; src: string; k: EvidenceKind }[];
  comp: string[];
  ecs: { ec: string; src: string[] }[];
  ko: string[];
  paths: { id: string; name: string }[];
  react: { id: string; name: string }[];
  kog: [string, string][];
  cazy: string[];
  cat: { text: string; rhea: string[]; ec: string; k: EvidenceKind }[];
  cof: { name: string; chebi: string; k: EvidenceKind }[];
  rhea: string[];
  gog: Record<"cellular_component" | "molecular_function" | "biological_process", KogaGoTerm[]>;
  ptm: { attr: string; value: string; note: string; ev: string }[];
  inter: KogaPartner[];
  nint: [number, number];
  aliases: { ns: string; v: { a: string; amb: boolean }[] }[];
  links: Record<string, string>;
  /** Engineering events from D2Oryzae (see KogaEngineeringEvent). */
  eng: KogaEngineeringEvent[];
  /** True only when a strain carrying this intervention was actually built. */
  engineered: boolean;
  /** KOEXA summary, present when exported without --no-expr. */
  expr: { cls: string; med: number; rank: number; prev: number; tau: number } | null;
}

/**
 * One genetic intervention indexed by D2Oryzae from the review literature and
 * attached to an A. oryzae gene. `conf` is "Native" when the intervention was
 * made in A. oryzae itself; otherwise the evidence comes from an ortholog in
 * another fungus and `conf` ("High"/"Medium"/"Low") grades that orthology call,
 * not the experiment.
 */
export interface KogaEngineeringEvent {
  /** D2Oryzae record id, e.g. "D2OR-0045". */
  row: string;
  /** The finding, followed by " Source: <review, page> | <primary citation>". */
  text: string;
  /** Gene and organism the evidence came from, e.g. "veA (Aspergillus spp.)". */
  src: string;
  /** "Native", or the confidence of the orthology call. */
  conf: string;
  /** Why this A. oryzae gene: OrthoMCL group, identity, coverage, RBH. */
  basis: string;
  /** D2Oryzae release, e.g. "v01". */
  release: string;
}

type IndexRow = [string, string, string, string, number, number];

const BASE = "/data/koga";
let indexPromise: Promise<Map<string, number>> | null = null;
const shards = new Map<number, Promise<Record<string, KogaCard>>>();

function loadIndex(): Promise<Map<string, number>> {
  indexPromise ??= fetch(`${BASE}/index.json`)
    .then((r) => {
      if (!r.ok) throw new Error(`KOGA index: ${r.status}`);
      return r.json() as Promise<{ genes: IndexRow[] }>;
    })
    .then((p) => new Map(p.genes.map((row) => [row[0], row[5]])))
    .catch((e) => {
      indexPromise = null; // allow a retry later
      throw e;
    });
  return indexPromise;
}

function loadShard(n: number): Promise<Record<string, KogaCard>> {
  let p = shards.get(n);
  if (!p) {
    p = fetch(`${BASE}/g/${String(n).padStart(3, "0")}.json`).then((r) => {
      if (!r.ok) throw new Error(`KOGA shard ${n}: ${r.status}`);
      return r.json() as Promise<Record<string, KogaCard>>;
    });
    p.catch(() => shards.delete(n));
    shards.set(n, p);
  }
  return p;
}

/** Card for one gene, or null when KOGA has none (e.g. non-coding genes). */
export async function loadKogaCard(geneId: string): Promise<KogaCard | null> {
  const index = await loadIndex();
  const shard = index.get(geneId);
  if (shard === undefined) return null;
  const cards = await loadShard(shard);
  return cards[geneId] ?? null;
}

/* ---------------------------------------------------------------- search */

/** Per-gene KOGA search fields, joined into the KOEXA search by AO09 ID. */
export interface KogaSearchEntry {
  /** Symbols and aliases (UniProt, old AO IDs, AspGD, locus tags, names). */
  aliases: string[];
  /** Annotation tokens as [type, value], e.g. ["Pfam", "PF01055"], ["EC", "3.2.1.20"]. */
  annotations: [string, string][];
  /** Short KOGA description (best source). */
  description: string;
  /** Annotation class, 1 = experimental … 4 = unknown function, 0 = none. */
  classRank: number;
}

type FullIndexRow = [string, string, string, string, number, number, string?];
let searchPromise: Promise<Map<string, KogaSearchEntry>> | null = null;

export function loadKogaSearchIndex(): Promise<Map<string, KogaSearchEntry>> {
  searchPromise ??= fetch(`${BASE}/index.json`)
    .then((r) => {
      if (!r.ok) throw new Error(`KOGA index: ${r.status}`);
      return r.json() as Promise<{ genes: FullIndexRow[] }>;
    })
    .then(
      (p) =>
        new Map(
          p.genes.map(([id, sym, terms, desc, rank, , ann]) => [
            id,
            {
              aliases: [sym, ...(terms ? terms.split(" ") : [])].filter((t) => t && t !== id),
              annotations: (ann ? ann.split(";") : []).map((t) => {
                const i = t.indexOf(" ");
                return [t.slice(0, i), t.slice(i + 1)] as [string, string];
              }),
              description: desc,
              classRank: rank,
            },
          ]),
        ),
    )
    .catch((e) => {
      searchPromise = null;
      throw e;
    });
  return searchPromise;
}

/* ---------------------------------------------------------------- sequences */

/**
 * Per-gene sequence model from KOGA's s/NNN.json (same shard numbering as the
 * index). Positions a/b are 0-based half-open in `region`, which is the
 * genomic stretch ±flank already in gene orientation (reverse-complemented
 * for − strand genes).
 */
export interface KogaSequence {
  seqid: string;
  strand: "+" | "-";
  rstart: number;
  rend: number;
  gstart: number;
  gend: number;
  up: number;
  down: number;
  region: string;
  exons: { n: number; a: number; b: number; gs: number; ge: number }[];
  introns: [number, number][];
  cds: [number, number][];
  tss: number;
  atg: number;
  utr_annotated: boolean;
  protein: string;
  /** [name, position from TSS, strand, matched text] */
  motifs: [string, number, string, string][];
  /** From the shard root: [name, consensus, role] for every motif searched. */
  motifInfo: [string, string, string][];
}

interface SeqShard {
  flank: number;
  motifs: [string, string, string][];
  genes: Record<string, Omit<KogaSequence, "motifInfo">>;
}
const seqShards = new Map<number, Promise<SeqShard>>();

export async function loadKogaSequence(geneId: string): Promise<KogaSequence | null> {
  const shard = (await loadIndex()).get(geneId);
  if (shard === undefined) return null;
  let p = seqShards.get(shard);
  if (!p) {
    p = fetch(`${BASE}/s/${String(shard).padStart(3, "0")}.json`).then((r) => {
      if (!r.ok) throw new Error(`KOGA sequences ${shard}: ${r.status}`);
      return r.json() as Promise<SeqShard>;
    });
    p.catch(() => seqShards.delete(shard));
    seqShards.set(shard, p);
  }
  const d = await p;
  const g = d.genes[geneId];
  return g ? { ...g, motifInfo: d.motifs } : null;
}
