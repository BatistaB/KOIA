import { useEffect, useState } from "react";
import { loadKogaCard, type KogaCard } from "../../data/koga";

/** Namespace -> URL for one alias, where a stable page exists. */
const ALIAS_URL: Record<string, (a: string) => string> = {
  UniProt: (a) => `https://www.uniprot.org/uniprotkb/${a}`,
  STRING: (a) => `https://string-db.org/network/${a}`,
  KEGG: (a) => `https://www.kegg.jp/entry/${a}`,
  NCBI_GeneID: (a) => `https://www.ncbi.nlm.nih.gov/gene/${a}`,
  RefSeq_protein: (a) => `https://www.ncbi.nlm.nih.gov/protein/${a}`,
};

/**
 * Identity rows from KOGA (every alias namespace + external links), shown in
 * the right panel under KOEXA's own identity rows. Reads the same cached card
 * as the Gene & Protein tab, so opening a gene costs at most one shard fetch.
 */
export function KogaIdentityRows({ geneId }: { geneId: string }) {
  const [card, setCard] = useState<{ id: string; c: KogaCard | null } | null>(null);

  useEffect(() => {
    let alive = true;
    loadKogaCard(geneId).then(
      (c) => alive && setCard({ id: geneId, c }),
      () => alive && setCard({ id: geneId, c: null }),
    );
    return () => {
      alive = false;
    };
  }, [geneId]);

  const c = card?.id === geneId ? card.c : null;
  if (!c) return null;

  const links = Object.entries(c.links).filter(([k]) => !k.startsWith("STRING ") && !k.startsWith("UniProt "));

  return (
    <>
      {c.aliases.map((a) => {
        const url = ALIAS_URL[a.ns];
        return (
          <div className="right-panel__row" key={a.ns}>
            <span className="right-panel__row-label">{a.ns.replace(/_/g, " ")}</span>
            <span className="right-panel__row-value mono">
              {a.v.map((x, i) => (
                <span key={x.a}>
                  {i > 0 && ", "}
                  {url ? (
                    <a className="right-panel__ext" href={url(x.a)} target="_blank" rel="noreferrer">
                      {x.a}
                    </a>
                  ) : (
                    x.a
                  )}
                  {x.amb && (
                    <span className="right-panel__amb" title="Ambiguous: shared with other genes (identical copies)">
                      *
                    </span>
                  )}
                </span>
              ))}
            </span>
          </div>
        );
      })}
      {links.length > 0 && (
        <div className="right-panel__links">
          {links.map(([k, u]) => (
            <a key={k} className="right-panel__ext" href={u} target="_blank" rel="noreferrer">
              {k}
            </a>
          ))}
        </div>
      )}
    </>
  );
}
