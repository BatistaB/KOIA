import { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { loadKogaSequence, type KogaSequence } from "../../data/koga";

/*
 * "Sequence · RIB40" section of the Gene & Protein tab: gene model, sequence
 * viewer (genomic ±1 kb / mRNA / CDS / protein) with Copy FASTA, exon/intron
 * and promoter-motif tables. Clicking a row selects that stretch in the
 * genomic sequence. Port of the same section on the standalone KOGA page.
 */

type Tab = "genomic" | "mrna" | "cds" | "protein";
type Part = "fl" | "ut" | "cd" | "in";

const MOTIF_COLOR: Record<string, string> = {
  "TATA box": "#7a5af8",
  "CCAAT box": "#2b8a99",
  CreA: "#c0392b",
  AmyR: "#1f6b3a",
  XlnR: "#b0782c",
  AreA: "#4d6a12",
  PacC: "#8e44ad",
  "HacA (UPRE)": "#d35400",
};
const n = (v: number) => v.toLocaleString("en-US");

/** Segments [start, end, part] covering the oriented region. */
function parts(q: KogaSequence): [number, number, Part][] {
  const P: [number, number, Part][] = [];
  const push = (a: number, b: number, c: Part) => b > a && P.push([a, b, c]);
  const inCds = (i: number) => q.cds.some(([a, b]) => i >= a && i < b);
  const ex = q.exons;
  push(0, ex.length ? ex[0].a : q.up, "fl");
  ex.forEach((e, k) => {
    let i = e.a;
    while (i < e.b) {
      const c: Part = inCds(i) ? "cd" : "ut";
      let j = i;
      while (j < e.b && (inCds(j) ? "cd" : "ut") === c) j++;
      push(i, j, c);
      i = j;
    }
    if (k < ex.length - 1) push(e.b, ex[k + 1].a, "in");
  });
  push(ex.length ? ex[ex.length - 1].b : q.region.length - q.down, q.region.length, "fl");
  return P;
}

function seqText(q: KogaSequence, tab: Tab): string {
  if (tab === "genomic") return q.region;
  if (tab === "mrna") return q.exons.map((e) => q.region.slice(e.a, e.b)).join("");
  if (tab === "cds") return q.cds.map(([a, b]) => q.region.slice(a, b)).join("");
  return q.protein;
}

function useWidth<T extends HTMLElement>() {
  const ref = useRef<T>(null);
  const [w, setW] = useState(0);
  useLayoutEffect(() => {
    const el = ref.current;
    if (!el) return;
    const ro = new ResizeObserver(([e]) => setW(e.contentRect.width));
    ro.observe(el);
    return () => ro.disconnect();
  }, []);
  return [ref, w] as const;
}

function GeneModel({ q }: { q: KogaSequence }) {
  const [ref, W] = useWidth<HTMLDivElement>();
  const R = q.region.length;
  const m = 10;
  const x = (p: number) => m + (p / R) * Math.max(1, W - 2 * m);
  const y = 52;
  const H = 120;
  const strandTxt =
    q.strand === "+"
      ? "forward strand (+): gene runs with chromosome coordinates"
      : "reverse strand (−): shown reverse-complemented; chromosome coordinates decrease left → right";
  return (
    <div className="gs-model" ref={ref} style={{ height: H }}>
      {W > 0 && (
        <svg width={W} height={H} role="img" aria-label={`Gene model: ${q.exons.length} exons on the ${q.strand} strand`}>
          <line x1={m} x2={W - m} y1={y} y2={y} className="gs-axis" />
          <path d={`M${W - m - 8} ${y - 4} L${W - m} ${y} L${W - m - 8} ${y + 4}`} className="gs-axis" fill="none" />
          <text x={m} y={16} className="gs-muted">
            5′ · {n(q.up)} bp upstream (possible promoter)
          </text>
          <text x={W - m} y={16} textAnchor="end" className="gs-muted">
            {n(q.down)} bp downstream · 3′
          </text>
          {q.exons.slice(0, -1).map((e, k) => {
            const a = x(e.b);
            const b = x(q.exons[k + 1].a);
            return (
              <polyline key={k} points={`${a},${y} ${(a + b) / 2},${y - 9} ${b},${y}`} className="gs-axis" fill="none">
                <title>{`Intron ${k + 1}: ${q.exons[k + 1].a - e.b} bp`}</title>
              </polyline>
            );
          })}
          {parts(q)
            .filter((p) => p[2] === "ut" || p[2] === "cd")
            .map(([a, b, c]) => {
              const th = c === "cd" ? 18 : 10;
              return (
                <rect key={a} x={x(a)} y={y - th / 2} width={Math.max(1.5, x(b) - x(a))} height={th} rx={2} className={`gs-${c}`}>
                  <title>{`${c === "cd" ? "CDS" : "UTR"} ${a + 1}–${b}`}</title>
                </rect>
              );
            })}
          {q.motifs.map(([nm, rel, st, mm], i) => {
            const X = x(q.tss + rel);
            return (
              <line key={i} x1={X} x2={X} y1={y + 14} y2={y + 24} stroke={MOTIF_COLOR[nm] ?? "currentColor"} strokeWidth={2}>
                <title>{`${nm} ${rel} (${st}) ${mm}`}</title>
              </line>
            );
          })}
          <text x={x(q.tss)} y={y + 40} textAnchor="middle" className="gs-muted">
            TSS
          </text>
          {q.atg !== q.tss && (
            <text x={x(q.atg)} y={y - 18} textAnchor="middle" className="gs-muted">
              ATG
            </text>
          )}
          <text x={m} y={y + 58} className="gs-muted">
            {q.seqid}:{n(q.rstart)}–{n(q.rend)} · {strandTxt}
          </text>
        </svg>
      )}
    </div>
  );
}

const LINE = 60;

function SequenceText({ q, tab, mark }: { q: KogaSequence; tab: Tab; mark: [number, number] | null }) {
  const s = seqText(q, tab);
  const cls = useMemo(() => {
    if (tab !== "genomic") return null;
    const c: string[] = new Array(s.length);
    parts(q).forEach(([a, b, p]) => {
      for (let i = a; i < b; i++) c[i] = p;
    });
    q.motifs.forEach(([, rel, , m]) => {
      const at = q.tss + rel;
      for (let i = at; i < at + m.length; i++) if (c[i]) c[i] += " mo";
    });
    if (mark) for (let i = mark[0]; i < mark[1]; i++) if (c[i]) c[i] += " hit";
    return c;
  }, [q, tab, s.length, mark]);
  const pad = String(s.length).length;
  const lines = [];
  for (let i = 0; i < s.length; i += LINE) {
    const end = Math.min(i + LINE, s.length);
    let body: React.ReactNode;
    if (cls) {
      const spans = [];
      let j = i;
      while (j < end) {
        const c = cls[j];
        let k = j;
        while (k < end && cls[k] === c) k++;
        const chunk = s.slice(j, k);
        spans.push(
          <span key={j} className={c}>
            {c.startsWith("fl") || c.startsWith("in") ? chunk.toLowerCase() : chunk}
          </span>,
        );
        j = k;
      }
      body = spans;
    } else body = s.slice(i, end);
    lines.push(
      <span className="ln" key={i}>
        <span className="n">{String(i + 1).padStart(pad, " ")}  </span>
        {body}
      </span>,
    );
  }
  return <>{lines}</>;
}

export function GeneSequence({ geneId }: { geneId: string }) {
  const [state, setState] = useState<{ id: string; q: KogaSequence | null; error?: string } | null>(null);
  const [tab, setTab] = useState<Tab>("genomic");
  const [mark, setMark] = useState<{ a: number; b: number; label: string } | null>(null);
  const [copied, setCopied] = useState<string | null>(null);
  const preRef = useRef<HTMLPreElement>(null);

  useEffect(() => {
    let alive = true;
    setTab("genomic");
    setMark(null);
    loadKogaSequence(geneId).then(
      (q) => alive && setState({ id: geneId, q }),
      (e: Error) => alive && setState({ id: geneId, q: null, error: e.message }),
    );
    return () => {
      alive = false;
    };
  }, [geneId]);

  // after marking a stretch: scroll to it and select it so Ctrl+C copies it
  useEffect(() => {
    const pre = preRef.current;
    if (!mark || !pre) return;
    const hits = pre.querySelectorAll(".hit");
    if (!hits.length) return;
    const first = hits[0] as HTMLElement;
    pre.scrollTop = first.offsetTop - pre.offsetTop - pre.clientHeight / 3;
    pre.scrollIntoView({ block: "nearest", behavior: "smooth" });
    try {
      const r = document.createRange();
      r.setStartBefore(first);
      r.setEndAfter(hits[hits.length - 1]);
      const sel = window.getSelection();
      sel?.removeAllRanges();
      sel?.addRange(r);
    } catch {
      /* selection is a convenience */
    }
  }, [mark]);

  const q = state?.id === geneId ? state.q : null;

  const body = () => {
    if (!state || state.id !== geneId) return <div className="gp-empty">Loading sequences…</div>;
    if (state.error) return <div className="gp-empty">Could not load the sequences ({state.error}).</div>;
    if (!q) return <div className="gp-empty">No genomic model for this gene.</div>;

    const s = seqText(q, tab);
    const unit = tab === "protein" ? "aa" : "bp";
    const notes: Record<Tab, string> = {
      genomic: `${n(q.up)} bp upstream + gene + ${n(q.down)} bp downstream`,
      mrna: q.utr_annotated ? "exons joined, with annotated UTRs" : "exons joined · no UTR annotated in FungiDB v71 (mRNA = CDS)",
      cds: "ATG to stop codon",
      protein: "FungiDB v71 protein" + (/^AO0900020/.test(geneId) ? " · mitochondrial gene (mold mitochondrial genetic code)" : ""),
    };
    const info =
      mark && tab === "genomic"
        ? `${mark.label} · positions ${n(mark.a + 1)}–${n(mark.b)} of the region · ${n(mark.b - mark.a)} bp selected (Ctrl+C to copy)`
        : `${n(s.length)} ${unit} · ${notes[tab]}`;

    const copy = async () => {
      const lab = {
        genomic: `genomic region ±${n(q.up)} bp ${q.seqid}:${q.rstart}-${q.rend}(${q.strand})`,
        mrna: "mRNA",
        cds: "CDS",
        protein: "protein",
      }[tab];
      const fa = `>${geneId} ${lab}\n${s.match(/.{1,60}/g)?.join("\n") ?? ""}\n`;
      try {
        await navigator.clipboard.writeText(fa);
        setCopied(`Copied ${n(s.length)} ${unit} as FASTA.`);
      } catch {
        setCopied("Copy failed: the browser blocked clipboard access.");
      }
      window.setTimeout(() => setCopied(null), 3000);
    };

    const go = (a: number, b: number, label: string) => {
      setTab("genomic");
      setMark({ a, b, label });
    };

    const rows: { label: string; from: number; to: number; gs: number; ge: number; len: number; a: number; b: number }[] = [];
    q.exons.forEach((e, k) => {
      rows.push({ label: `Exon ${k + 1}`, from: e.a - q.atg, to: e.b - q.atg, gs: e.gs, ge: e.ge, len: e.b - e.a, a: e.a, b: e.b });
      if (k < q.exons.length - 1) {
        const nx = q.exons[k + 1];
        const gs = q.strand === "+" ? e.ge + 1 : nx.ge + 1;
        const ge = q.strand === "+" ? nx.gs - 1 : e.gs - 1;
        rows.push({ label: `Intron ${k + 1}`, from: e.b - q.atg, to: nx.a - q.atg, gs, ge, len: nx.a - e.b, a: e.b, b: nx.a });
      }
    });
    const minfo = Object.fromEntries(q.motifInfo.map(([nm, c, r]) => [nm, { c, r }]));
    const onKey = (fn: () => void) => (e: React.KeyboardEvent) => e.key === "Enter" && fn();

    return (
      <>
        <GeneModel q={q} />
        <div className="gs-tabs" role="tablist">
          {(
            [
              ["genomic", "Genomic ±1 kb"],
              ["mrna", "mRNA"],
              ["cds", "CDS"],
              ["protein", "Protein"],
            ] as const
          ).map(([k, l]) => (
            <button
              key={k}
              type="button"
              role="tab"
              aria-selected={tab === k}
              onClick={() => {
                setTab(k);
                setMark(null);
              }}
            >
              {l}
            </button>
          ))}
        </div>
        <div className="gs-bar">
          <span>{copied ?? info}</span>
          <button type="button" className="gs-copy" onClick={copy}>
            Copy FASTA
          </button>
        </div>
        <pre className="gs-seq" ref={preRef} tabIndex={0}>
          <SequenceText q={q} tab={tab} mark={mark && tab === "genomic" ? [mark.a, mark.b] : null} />
        </pre>
        {tab === "genomic" && (
          <div className="gs-legend">
            <span><i className="gs-l-fl" />flank (lowercase)</span>
            <span><i className="gs-l-ut" />UTR</span>
            <span><i className="gs-l-cd" />CDS exon (uppercase)</span>
            <span><i className="gs-l-in" />intron (lowercase)</span>
            <span><i className="gs-l-mo" />promoter motif match</span>
          </div>
        )}
        <div className="gs-two">
          <div>
            <p className="gp-h">Exons and introns</p>
            <div className="gp-scroll">
              <table className="gp-mx">
                <thead>
                  <tr>
                    <th>Feature</th>
                    <th>From ATG<small>gene orientation</small></th>
                    <th>{q.seqid}<small>chromosome</small></th>
                    <th>Length</th>
                  </tr>
                </thead>
                <tbody>
                  {rows.map((r) => (
                    <tr key={r.label} className="gs-go" tabIndex={0} title="Show in the sequence" onClick={() => go(r.a, r.b, r.label)} onKeyDown={onKey(() => go(r.a, r.b, r.label))}>
                      <th scope="row">{r.label}</th>
                      <td>
                        {r.from >= 0 ? "+" : ""}
                        {n(r.from + (r.from >= 0 ? 1 : 0))} … {r.to >= 0 ? "+" : ""}
                        {n(r.to)}
                      </td>
                      <td>
                        {n(r.gs)}–{n(r.ge)}
                      </td>
                      <td>{n(r.len)} bp</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
          <div>
            <p className="gp-h">Possible promoter · motif matches upstream of the transcription start</p>
            {q.motifs.length ? (
              <>
                <div className="gp-scroll gs-motifs">
                  <table className="gp-mx">
                    <thead>
                      <tr>
                        <th>Motif</th>
                        <th>Position<small>from TSS</small></th>
                        <th>Strand</th>
                        <th>Match</th>
                      </tr>
                    </thead>
                    <tbody>
                      {q.motifs
                        .slice()
                        .sort((a, b) => b[1] - a[1])
                        .map(([nm, rel, st, m], i) => {
                          const a = q.tss + rel;
                          const fn = () => go(a, a + m.length, `${nm} at ${rel}`);
                          return (
                            <tr key={i} className="gs-go" tabIndex={0} title="Show in the sequence" onClick={fn} onKeyDown={onKey(fn)}>
                              <th scope="row">
                                <i className="gs-dot" style={{ background: MOTIF_COLOR[nm] ?? "currentColor" }} />
                                {nm}
                                <small>
                                  {minfo[nm]?.r} · {minfo[nm]?.c}
                                </small>
                              </th>
                              <td>{rel}</td>
                              <td>{st}</td>
                              <td className="mono">{m}</td>
                            </tr>
                          );
                        })}
                    </tbody>
                  </table>
                </div>
                <p className="gp-note">
                  Consensus matches only, on both strands, up to 1 kb before the{" "}
                  {q.utr_annotated ? "annotated transcription start" : "start codon (no UTR annotated, so the TSS is unknown)"}. Short motifs occur by
                  chance; a match is a lead, not a binding site.
                </p>
              </>
            ) : (
              <div className="gp-empty">No motif matches in the upstream region.</div>
            )}
          </div>
        </div>
      </>
    );
  };

  return (
    <section id="gp-seq" className="gp-card gp-card--wide gs">
      <h3 className="gp-card__title">Sequence · RIB40</h3>
      <p className="gp-card__sum">
        {q
          ? `${q.seqid}:${n(q.gstart)}–${n(q.gend)} · ${q.strand === "+" ? "forward (+)" : "reverse (−)"} strand · ${q.exons.length} exon${
              q.exons.length > 1 ? "s" : ""
            }, ${q.introns.length} intron${q.introns.length !== 1 ? "s" : ""} · all sequences 5′→3′ in gene orientation.`
          : "Genomic region with 1 kb upstream and downstream, gene model, mRNA, CDS and protein, in gene orientation (5′→3′)."}
      </p>
      <div className="gs-body">{body()}</div>
    </section>
  );
}
