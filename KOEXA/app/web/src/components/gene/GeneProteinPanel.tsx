import { useEffect, useLayoutEffect, useRef, useState, type ReactNode } from "react";
import { loadKogaCard, type EvidenceKind, type KogaCard, type KogaGoTerm } from "../../data/koga";
import { Skeleton } from "../common/Skeleton";
import { GeneSequence } from "./GeneSequence";
import "./GeneProteinPanel.css";

/*
 * "Gene & Protein" tab: the KOGA gene card, laid out like the standalone KOGA
 * page (glance tiles, protein drawn to scale, PSIM matrix, metabolism table)
 * but styled with KOEXA's tokens so both atlases read as one platform.
 */

type Kind = EvidenceKind | "calc" | "pred";
const KIND_LABEL: Record<Kind, string> = {
  exp: "experimental",
  cur: "curated / reviewed",
  auto: "automatic",
  orth: "transferred from ortholog",
  calc: "calculated from sequence",
  pred: "predicted · PSIM snapshot",
};

const CLASS_RANK: Record<string, number> = {
  "Experimentally characterized": 1,
  "Function predicted": 2,
  "Domain only": 3,
  "Protein of unknown function": 4,
};
const CLASS_WHY: Record<number, string> = {
  1: "at least one experimental evidence of function",
  2: "informative name, EC or KO from a source, no experiment",
  3: "only protein domains; no function assigned",
  4: "no informative description, domain, EC, KO or experimental evidence in any indexed source",
};

const fmt = (n: unknown) =>
  n == null || n === "" ? "—" : Number(n).toLocaleString("en-US", { maximumFractionDigits: 1 });
const head = (t: string) => t.split(" (")[0].replace(/\.$/, "");
const stripEco = (t: string) => t.replace(/\s*\{ECO:[^}]*\}/g, "").replace(/^FUNCTION:\s*/, "");
const range = (v: string) => v.replace("..", "–").replace("-", "–");

function Ev({ k, label = true, text }: { k: Kind; label?: boolean; text?: string }) {
  return (
    <span className={`gp-ev gp-ev--${k}`} title={KIND_LABEL[k]}>
      <i />
      {label && (text ?? KIND_LABEL[k])}
    </span>
  );
}

function Ext({ href, children, className = "" }: { href: string; children: ReactNode; className?: string }) {
  return (
    <a className={`gp-ext ${className}`} href={href} target="_blank" rel="noreferrer">
      {children}
    </a>
  );
}

function Card({ id, title, summary, wide, children }: { id: string; title: string; summary?: ReactNode; wide?: boolean; children: ReactNode }) {
  return (
    <section id={id} className={`gp-card${wide ? " gp-card--wide" : ""}`}>
      <h3 className="gp-card__title">{title}</h3>
      {summary && <p className="gp-card__sum">{summary}</p>}
      <div className="gp-card__body">{children}</div>
    </section>
  );
}

function Empty({ children }: { children: ReactNode }) {
  return <div className="gp-empty">{children}</div>;
}

const NA = <span className="gp-na">—</span>;

/* ---------------------------------------------------------------- protein map */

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

function ProteinMap({ g }: { g: KogaCard }) {
  const [ref, W] = useWidth<HTMLDivElement>();
  const L = g.len ?? 0;
  if (!L) return null;
  const m = 8;
  const x = (p: number) => m + (p / L) * Math.max(1, W - 2 * m);
  const y = 46;
  const below: { text: string; x: number; row: number }[] = [];
  const doms = g.dom.map((d) => {
    const w = x(d.end) - x(d.start);
    const fits = w > d.name.length * 7 + 10;
    if (!fits) below.push({ text: d.name, x: Math.max(m, Math.min(x(d.start), W - m - d.name.length * 6.6)), row: below.length + 1 });
    return { d, w, fits };
  });
  const H = y + 30 + below.length * 15 + (below.length ? 6 : 0) + 16;
  const ds = g.ptm.filter((f) => f.attr === "disulfide_bond");
  const gsites = new Set(g.ptm.filter((f) => f.attr === "glycosylation_site").map((f) => Number(f.value)));
  const sequons = String(g.psim.n_glyc_sequon_positions ?? "")
    .split(",")
    .filter(Boolean)
    .map(Number);
  const step = L > 600 ? 200 : 100;
  const ticks: number[] = [];
  for (let p = 0; p <= L - step * 0.4; p += step) ticks.push(p);

  return (
    <div className="gp-map" ref={ref} style={{ height: H }}>
      {W > 0 && (
        <svg width={W} height={H} role="img" aria-label={`Protein of ${L} amino acids with ${g.dom.length} Pfam domains`}>
          <rect x={m} y={y - 3} width={W - 2 * m} height={6} rx={3} className="gp-map__backbone" />
          {g.sp && (
            <>
              <rect x={x(g.sp[0] - 1)} y={y - 11} width={Math.max(4, x(g.sp[1]) - x(g.sp[0] - 1))} height={22} rx={3} className="gp-map__sp" />
              <text x={x(g.sp[0] - 1)} y={y - 18}>signal peptide 1–{g.sp[1]}</text>
            </>
          )}
          {doms.map(({ d, w, fits }, i) => (
            <a key={`${d.id}-${i}`} href={`https://www.ebi.ac.uk/interpro/entry/pfam/${d.id}/`} target="_blank" rel="noreferrer">
              <title>{`${d.id} ${d.name}: ${d.ipr_name || ""} (residues ${d.start}–${d.end}). Click to open in InterPro/Pfam.`}</title>
              <rect className="gp-map__dom" x={x(d.start)} y={y - 13} width={Math.max(3, w)} height={26} rx={5} />
              {fits && (
                <text x={x(d.start) + 8} y={y + 4} className="gp-map__in">
                  {d.name}
                </text>
              )}
            </a>
          ))}
          {below.map((b) => (
            <text key={b.text + b.row} x={b.x} y={y + 16 + b.row * 15}>
              {b.text}
            </text>
          ))}
          {ds.map((f, i) => {
            const [a, b] = f.value.split("-").map(Number);
            if (!b) return null;
            const xa = x(a);
            const xb = x(b);
            const h = Math.min(22, 6 + (xb - xa) / 6);
            return (
              <path key={i} d={`M${xa} ${y - 14} C ${xa} ${y - 14 - h}, ${xb} ${y - 14 - h}, ${xb} ${y - 14}`} className="gp-map__ss">
                <title>{`Disulfide bond Cys${a}–Cys${b} (UniProt)`}</title>
              </path>
            );
          })}
          {sequons.map((p) =>
            gsites.has(p) ? (
              <circle key={p} cx={x(p)} cy={y + 17} r={3.5} className="gp-map__glyc">
                <title>{`N-glycosylation at Asn${p} (UniProt)`}</title>
              </circle>
            ) : (
              <line key={p} x1={x(p)} x2={x(p)} y1={y + 14} y2={y + 19} className="gp-map__sequon">
                <title>{`N-X-S/T sequon at ${p} (motif only)`}</title>
              </line>
            ),
          )}
          {ticks.map((p) => (
            <text key={p} x={x(p)} y={H - 6} textAnchor={p ? "middle" : "start"} className="gp-map__tick">
              {p}
            </text>
          ))}
          <text x={W - m} y={H - 6} textAnchor="end" className="gp-map__tick">
            {L} aa
          </text>
        </svg>
      )}
    </div>
  );
}

/* ---------------------------------------------------------------- PSIM matrix */

function PsimMatrix({ g }: { g: KogaCard }) {
  const s = g.psim;
  const ptm = (a: string) => g.ptm.filter((x) => x.attr === a);
  const kx = (e: string): Kind => (/ECO:0000269|ECO:0007744/.test(e || "") ? "exp" : "cur");
  const C = (v: ReactNode, k?: Kind | "") =>
    v == null || v === "" ? (
      NA
    ) : (
      <>
        {k && <Ev k={k} label={false} />}
        <span>{v}</span>
      </>
    );
  const yn = (v: unknown) => (v == null || v === "" ? "" : v ? "yes" : "no");
  const gl = ptm("glycosylation_site");
  const nG = gl.filter((x) => /N-linked/.test(x.note));
  const oG = gl.filter((x) => /O-linked/.test(x.note));
  const ds = ptm("disulfide_bond");
  const gpi = ptm("lipidation").filter((x) => /GPI/.test(x.note));
  const ch = ptm("mature_chain");
  const pp = ptm("propeptide");
  const loc = g.loc[0] ? g.loc[0].t.replace(/Note=.*/, "").replace(/\.\s*$/, "") : "";
  const nseq = Number(s.n_glyc_sequons ?? 0);

  const rows: [string, ReactNode, ReactNode, ReactNode][] = [
    ["Length · mass", C(s.length_aa != null ? `${s.length_aa} aa · ${fmt(s.mw_kda)} kDa` : ""), NA, NA],
    ["pI · GRAVY", C(s.pi != null ? `${fmt(s.pi)} · ${s.gravy}` : ""), NA, NA],
    ["Signal peptide", NA, C(s.signal_peptide_uniprot ? range(String(s.signal_peptide_uniprot)) : ""), NA],
    ["Secretory route", NA, NA, C(yn(s.secretory_route_snapshot))],
    ["Localization", NA, C(loc, loc ? "cur" : ""), C(String(s.location_snapshot ?? ""))],
    ["TM helices", NA, C(s.tm_helices_uniprot ? String(s.tm_helices_uniprot) : ""), NA],
    [
      "N-glycosylation",
      C(nseq ? `${nseq} sequon${nseq > 1 ? "s" : ""}` : "0"),
      C(nG.map((x) => "N" + x.value).join(", "), nG.length ? kx(nG[0].ev) : ""),
      C(s.n_glyc_pred_snapshot != null ? String(s.n_glyc_pred_snapshot) : ""),
    ],
    [
      "O-glycosylation",
      NA,
      C(oG.map((x) => x.value).join(", "), oG.length ? kx(oG[0].ev) : ""),
      C(
        s.o_glyc_pred_snapshot != null ? (
          <>
            {String(s.o_glyc_pred_snapshot)} <span className="gp-warn" title="NetOGlyc was trained on human/mammalian glycoproteins">†</span>
          </>
        ) : (
          ""
        ),
      ),
    ],
    [
      "Disulfide bonds",
      C(s.cys != null ? `${s.cys} Cys` : ""),
      C(ds.map((x) => range(x.value)).join(", "), ds.length ? kx(ds[0].ev) : ""),
      C(s.disulfide_pred_snapshot != null ? String(s.disulfide_pred_snapshot) : ""),
    ],
    ["GPI anchor", NA, C(gpi.length ? "yes" : "", gpi.length ? kx(gpi[0].ev) : ""), C(yn(s.gpi_pred_snapshot))],
    [
      "Mature chain",
      NA,
      C(ch.length ? range(ch[0].value) + (pp.length ? ` · propeptide ${range(pp[0].value)}` : "") : "", ch.length ? kx(ch[0].ev) : ""),
      NA,
    ],
  ];

  return (
    <>
      <div className="gp-scroll">
        <table className="gp-mx">
          <thead>
            <tr>
              <th>Feature</th>
              <th>
                KOGA<small>calculated</small>
              </th>
              <th>
                UniProt<small>annotated</small>
              </th>
              <th>
                PSIM snapshot<small>predicted</small>
              </th>
            </tr>
          </thead>
          <tbody>
            {rows.map(([f, ...c]) => (
              <tr key={f}>
                <th scope="row">{f}</th>
                {c.map((v, i) => (
                  <td key={i}>{v}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="gp-note">
        <Ev k="exp" /> in UniProt. Snapshot tools: SignalP 6.0, NetNGlyc 1.0, NetOGlyc 4.0, NetGPI 1.1, DeepTMHMM 1.0, DeepLoc 2.1.{" "}
        <span className="gp-warn">†</span> glycosylation predictors trained on human/mammalian proteins. Sequons are motifs, not confirmed sites.
        {s.snapshot_row_ambiguous ? " The snapshot row for this gene is ambiguous (identical copies)." : ""}
      </p>
    </>
  );
}

/* ---------------------------------------------------------------- small pieces */

function GoTag({ t }: { t: KogaGoTerm }) {
  const codes = [...new Set(t.ev.map((e) => e.split(" · ")[0]))].join(", ");
  return (
    <span className="gp-tag" title={t.ev.join("\n")}>
      <Ext href={`https://amigo.geneontology.org/amigo/term/${t.id}`}>{t.name}</Ext> <Ev k={t.k} text={codes} />
    </span>
  );
}

function GeneLink({ id, onOpen, children }: { id: string; onOpen: (id: string) => void; children?: ReactNode }) {
  return (
    <button type="button" className="gp-gene" onClick={() => onOpen(id)}>
      {children ?? id}
    </button>
  );
}

function MetabolismTable({ g }: { g: KogaCard }) {
  const rows: [string, ReactNode][] = [];
  if (g.ecs.length)
    rows.push([
      "Enzyme",
      g.ecs.map((e) => (
        <div key={e.ec}>
          <Ext href={`https://enzyme.expasy.org/EC/${e.ec}`}>EC {e.ec}</Ext> <small>{e.src.join(", ")}</small>
        </div>
      )),
    ]);
  g.cat.forEach((r, i) =>
    rows.push([
      i === 0 ? "Reaction" : "",
      <>
        <Ev k={r.k} label={false} /> {r.text}
        <small>
          {r.rhea.length
            ? r.rhea.map((x, j) => (
                <span key={x}>
                  {j > 0 && ", "}
                  <Ext href={`https://www.rhea-db.org/rhea/${x.split(":")[1]}`}>{x}</Ext>
                </span>
              ))
            : r.ec && (
                <>
                  no Rhea ID linked · <Ext href={`https://www.rhea-db.org/rhea?query=ec:${r.ec}`}>find reactions for EC {r.ec}</Ext>
                </>
              )}
        </small>
      </>,
    ]),
  );
  if (!g.cat.length && g.rhea.length)
    rows.push(["Reaction", g.rhea.map((x) => <Ext key={x} href={`https://www.rhea-db.org/rhea/${x.split(":")[1]}`}>{x} </Ext>)]);
  if (g.cof.length)
    rows.push([
      "Cofactor",
      g.cof.map((c) => (
        <span key={c.chebi}>
          <Ev k={c.k} label={false} /> <Ext href={`https://www.ebi.ac.uk/chebi/searchId.do?chebiId=${c.chebi}`}>{c.name}</Ext>{" "}
        </span>
      )),
    ]);
  if (g.ko.length) rows.push(["KEGG Orthology", g.ko.map((k) => <Ext key={k} href={`https://www.kegg.jp/entry/${k}`}>{k} </Ext>)]);
  if (g.cazy.length) rows.push(["CAZy family", g.cazy.map((c) => <Ext key={c} href={`http://www.cazy.org/${c}.html`}>{c} </Ext>)]);
  if (!rows.length) return null;
  return (
    <div className="gp-scroll">
      <table className="gp-mx gp-mx--kv">
        <tbody>
          {rows.map(([f, v], i) => (
            <tr key={i}>
              <th scope="row">{f}</th>
              <td>{v}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

/* ---------------------------------------------------------------- panel */

interface Props {
  geneId: string;
  onOpenGene: (id: string) => void;
  onShowExpression: () => void;
}

export function GeneProteinPanel({ geneId, onOpenGene, onShowExpression }: Props) {
  const [state, setState] = useState<{ id: string; card: KogaCard | null; error: string | null } | null>(null);

  useEffect(() => {
    let alive = true;
    loadKogaCard(geneId)
      .then((card) => alive && setState({ id: geneId, card, error: null }))
      .catch((e: Error) => alive && setState({ id: geneId, card: null, error: e.message }));
    return () => {
      alive = false;
    };
  }, [geneId]);

  if (!state || state.id !== geneId) {
    return (
      <div className="gp">
        <Skeleton height={140} />
        <Skeleton height={320} />
      </div>
    );
  }
  if (state.error) {
    return (
      <div className="gp">
        <Empty>
          <b>Gene and protein data (KOGA) could not be loaded</b> ({state.error}). Run KOGA's <code>build_site.ps1</code>, which also exports into
          KOEXA.
        </Empty>
      </div>
    );
  }
  const g = state.card;
  if (!g) {
    return (
      <div className="gp">
        <Empty>
          <b>No KOGA gene card for {geneId}.</b> KOGA covers the 12,090 protein-coding genes of the FungiDB v71 reference.
        </Empty>
      </div>
    );
  }

  const st = g.status;
  const rank = st ? CLASS_RANK[st.cls] ?? 0 : 0;
  const up = g.aliases.find((a) => a.ns === "UniProt")?.v ?? [];
  const locTile = g.sp ? "secreted" : g.loc[0] ? head(g.loc[0].t).split(".")[0] : g.comp[0] || "—";
  const amb = g.aliases.some((a) => a.v.some((x) => x.amb));
  const allGo = [...g.gog.molecular_function, ...g.gog.biological_process, ...g.gog.cellular_component];
  const nd = g.nint[0] - g.nint[1];
  const e = g.expr;

  const jump = (id: string) => () => document.getElementById(id)?.scrollIntoView({ behavior: "smooth", block: "start" });
  const tiles: [string, string, () => void][] = [
    [g.len ? `${g.len} aa` : "—", `${g.mass ? fmt(Number(g.mass) / 1000) + " kDa · " : ""}protein`, jump("gp-psim")],
    [locTile, "localization", jump("gp-loc")],
    [e ? e.cls : "Expression", e ? `KOEXA · rank ${e.rank.toLocaleString("en-US")} · open tab` : "open the Expression tab", onShowExpression],
    [
      g.pdb.length ? `${g.pdb.length} PDB` : g.afm.length ? "AlphaFold model" : "—",
      g.pdb.length ? "experimental structures" : g.afm.length ? "predicted structure" : "no structure linked",
      jump("gp-ids"),
    ],
    [String(g.nint[0]), `partners ≥ 700 · ${g.nint[1]} with direct data`, jump("gp-int")],
    [g.ecs.length ? `EC ${g.ecs[0].ec}` : g.ko[0] || "—", g.ecs.length ? "enzyme" : g.ko[0] ? "KEGG Orthology" : "no EC/KO", jump("gp-met")],
  ];

  return (
    <div className="gp">
      {/* ---- hero */}
      <div className="gp-hero">
        <div className="gp-hero__main">
          {st && (
            <span className={`gp-cls gp-cls--${rank}`} title={`KOGA annotation class (rules v${st.rules})`}>
              <i />
              {st.cls}
            </span>
          )}
          {st && <div className="gp-clswhy">{CLASS_WHY[rank]} · rules v{st.rules}</div>}
          <p className="gp-lead">{rank === 4 ? "Protein of unknown function" : g.best ? head(g.best.t) : "No informative description in the indexed sources."}</p>
          {g.best && (
            <div className="gp-why">
              Description shown: {g.best.src} <Ev k={g.best.k} />
              <span>
                · {g.descs.length} descriptions from {new Set(g.descs.map((d) => d.src)).size} sources below
              </span>
            </div>
          )}
          <div className="gp-ids mono">
            {g.syms.length > 1 && `also ${g.syms.slice(1).join(", ")} · `}
            {up.map((u) => u.a).join(", ") || "no UniProt"}
          </div>
        </div>
        <div className="gp-glance">
          {tiles.map(([b, s, on]) => (
            <button key={s} type="button" onClick={on}>
              <b title={b}>{b}</b>
              <span>{s}</span>
            </button>
          ))}
        </div>
        <div className="gp-hero__protein">
          <ProteinMap g={g} />
          {g.dom.length > 0 && (
            <div className="gp-doms">
              {g.dom.map((d, i) => (
                <div className="gp-dm" key={`${d.id}-${i}`}>
                  <span className="gp-dm__sw" />
                  <div>
                    <Ext href={`https://www.ebi.ac.uk/interpro/entry/pfam/${d.id}/`}>
                      <b>{d.name}</b>
                    </Ext>{" "}
                    {d.ipr_name}
                    <small>
                      residues {d.start}–{d.end} · Pfam <span className="mono">{d.id}</span>
                      {d.ipr && (
                        <>
                          {" "}
                          · InterPro <Ext href={`https://www.ebi.ac.uk/interpro/entry/InterPro/${d.ipr}/`}>{d.ipr}</Ext>
                        </>
                      )}
                    </small>
                  </div>
                </div>
              ))}
              <p className="gp-dsrc">Source: {g.dom[0].src}. Click a domain to read what it is.</p>
            </div>
          )}
        </div>
      </div>

      {/* ---- section nav */}
      <nav className="gp-nav" aria-label="Sections">
        {[
          ["gp-desc", "Description"],
          ["gp-seq", "Sequence"],
          ["gp-loc", "Localization"],
          ["gp-psim", "PSIM"],
          ["gp-go", "GO"],
          ["gp-int", "Interactions"],
          ["gp-met", "Metabolism"],
          ["gp-evo", "Evolution"],
          ["gp-eng", "Engineering"],
          ["gp-ids", "Identifiers"],
        ].map(([id, l]) => (
          <button key={id} type="button" onClick={jump(id)}>
            {l}
          </button>
        ))}
      </nav>

      {/* ---- cards */}
      <div className="gp-grid">
        <Card
          id="gp-desc"
          wide
          title="Description"
          summary={
            g.best?.k === "cur"
              ? "A reviewed description exists; the other sources are listed for comparison."
              : "No reviewed source; the description shown is the most specific automatic one."
          }
        >
          {g.descs
            .filter((d) => d.attr !== "function")
            .map((d, i) => (
              <div key={i} className={`gp-row${g.best && d.t === g.best.t ? " gp-row--chosen" : ""}`}>
                <div className={d.weak ? "gp-weak" : ""}>
                  {d.t}
                  {d.weak && <span className="gp-warn"> not informative</span>}
                </div>
                <div className="gp-src">
                  {d.src} · <Ev k={d.k} />
                </div>
              </div>
            ))}
          {g.fn && (
            <p className="gp-fn">
              <b>Function (UniProt):</b> {stripEco(g.fn)}
            </p>
          )}
        </Card>

        <GeneSequence geneId={g.id} />

        <Card id="gp-loc" title="Localization" summary={g.sp ? `Signal peptide at residues 1–${g.sp[1]}: enters the secretory pathway.` : "No signal peptide annotated."}>
          {g.loc.map((l, i) => (
            <div key={i} className="gp-row">
              <div>{l.t}</div>
              <div className="gp-src">
                UniProt · <Ev k={l.k} />
              </div>
            </div>
          ))}
          {g.psim.location_snapshot && (
            <div className="gp-row">
              <div>{String(g.psim.location_snapshot)}</div>
              <div className="gp-src">
                DeepLoc 2.1 · <Ev k="pred" />
              </div>
            </div>
          )}
          {g.gog.cellular_component.length > 0 && (
            <>
              <p className="gp-h">GO cellular component</p>
              {g.gog.cellular_component.slice(0, 8).map((t) => (
                <GoTag key={t.id} t={t} />
              ))}
            </>
          )}
          {g.comp.length > 0 && (
            <>
              <p className="gp-h">COMPARTMENTS (STRING, integrated)</p>
              {g.comp.slice(0, 6).map((c) => (
                <span key={c} className="gp-tag">
                  {c}
                </span>
              ))}
            </>
          )}
        </Card>

        <Card id="gp-psim" title="Protein features · PSIM" summary="Protein Sequence Information Matrix: one row per feature, one column per source.">
          <PsimMatrix g={g} />
        </Card>

        <Card
          id="gp-go"
          title="Gene Ontology"
          summary={`${allGo.length} terms, ${allGo.filter((t) => t.k === "exp").length} with experimental evidence. Hover a term to see every source and evidence code.`}
        >
          {allGo.length === 0 && <Empty>No GO terms in the indexed sources.</Empty>}
          {(
            [
              ["molecular_function", "Molecular function"],
              ["biological_process", "Biological process"],
              ["cellular_component", "Cellular component"],
            ] as const
          ).map(([k, l]) =>
            g.gog[k].length ? (
              <div key={k}>
                <p className="gp-h">{l}</p>
                {g.gog[k].map((t) => (
                  <GoTag key={t.id} t={t} />
                ))}
              </div>
            ) : null,
          )}
        </Card>

        <Card
          id="gp-int"
          title="Interactions · STRING"
          summary={
            g.nint[0]
              ? `${g.nint[0]} partners with score ≥ 700. ${
                  nd ? `${nd} rely only on evidence transferred from other species or on text mining.` : "All have some A. oryzae data."
                } Click a partner to open it.`
              : "No STRING partners with score ≥ 700."
          }
        >
          {g.inter.length ? (
            g.inter.map((p) => (
              <div className="gp-p" key={p.partner}>
                <div>
                  <GeneLink id={p.partner} onOpen={onOpenGene}>
                    <b>{p.name}</b>
                  </GeneLink>
                  <small>
                    <span className="mono">{p.partner}</span> · {p.direct ? "direct data" : "transferred only"}
                    {p.physical ? " · physical" : ""}
                  </small>
                </div>
                <div className="gp-bar">
                  <i style={{ width: `${p.score / 10}%` }} />
                </div>
                <div className="gp-num">{p.score}</div>
              </div>
            ))
          ) : (
            <Empty>No high-confidence partners. This may reflect missing data for this gene, not absence of interactions.</Empty>
          )}
        </Card>

        <Card
          id="gp-met"
          title="Metabolism"
          summary={
            g.ecs.length
              ? `Enzyme ${g.ecs.map((x) => x.ec).join(", ")}.`
              : g.ko.length
                ? `KEGG ortholog ${g.ko.join(", ")}, no enzyme activity annotated.`
                : "No metabolic annotation."
          }
        >
          <MetabolismTable g={g} />
          {g.paths.length > 0 && (
            <>
              <p className="gp-h">
                KEGG pathways · from the KO assigned to this gene <Ev k="auto" />
              </p>
              {g.paths.map((x) => (
                <div className="gp-pw" key={x.id}>
                  <Ext href={`https://www.kegg.jp/pathway/${x.id}`}>{x.name}</Ext>
                  <span className="gp-src mono">{x.id}</span>
                </div>
              ))}
            </>
          )}
          {g.react.length > 0 && (
            <>
              <p className="gp-h">
                Reactome · human pathways mapped by orthology <Ev k="orth" />
              </p>
              {g.react.map((x) => (
                <div className="gp-pw" key={x.id}>
                  <Ext href={`https://reactome.org/content/detail/${x.id}`}>{x.name}</Ext>
                  <span className="gp-src mono">{x.id}</span>
                </div>
              ))}
              <p className="gp-note">Reactome curates human biology; these are hypotheses for the fungus, not demonstrated pathways.</p>
            </>
          )}
        </Card>

        <Card id="gp-evo" title="Evolution and strains" summary="Families and orthology; presence across the 23 strains will come from CAoGDX.">
          <dl className="gp-kv">
            {g.kog.length > 0 && (
              <>
                <dt>KOG</dt>
                <dd>
                  {g.kog.map(([k, l]) => (
                    <div key={k}>
                      <span className="mono">{k}</span> {l}
                    </div>
                  ))}
                </dd>
              </>
            )}
            <dt>Strains</dt>
            <dd>
              <Ext href={g.links["CAoGDX (23 strains)"]}>view in CAoGDX</Ext> <span className="gp-muted">· table requested from NRIB</span>
            </dd>
          </dl>
        </Card>

        <Card id="gp-eng" title="Engineering" summary="Genetic interventions and phenotypes, in A. oryzae and in orthologs from other fungi.">
          <Empty>
            <b>No interventions indexed in this version.</b> This section will come from the KOIA literature and patent corpus, not yet integrated. An
            empty section does not mean the gene has never been modified.
          </Empty>
        </Card>

        <Card
          id="gp-ids"
          wide
          title="Identifiers and sources"
          summary={amb ? <span className="gp-warn">Some identifiers are ambiguous: they point to more than one gene (identical copies).</span> : "No ambiguous identifiers."}
        >
          <dl className="gp-kv">
            <dt>Locus</dt>
            <dd className="mono">
              {g.locus.seqid.replace("_A_oryzae_RIB40", "")}:{g.locus.start.toLocaleString("en-US")}–{g.locus.end.toLocaleString("en-US")} ({g.locus.strand})
            </dd>
            {g.aliases.map((a) => (
              <FragmentKV key={a.ns} label={a.ns.replace(/_/g, " ")}>
                {a.v.map((x, i) => (
                  <span key={x.a}>
                    {i > 0 && ", "}
                    {x.a}
                    {x.amb && <span className="gp-warn"> ambiguous</span>}
                  </span>
                ))}
              </FragmentKV>
            ))}
          </dl>
          <div className="gp-links">
            {Object.entries(g.links).map(([k, u]) => (
              <Ext key={k} href={u}>
                {k}
              </Ext>
            ))}
            <a className="gp-ext" href={`/koga/index.html#${g.id}`}>
              Standalone KOGA page
            </a>
          </div>
        </Card>
      </div>

      <footer className="gp-foot">
        <div className="gp-legend">
          <Ev k="exp" />
          <Ev k="cur" />
          <Ev k="auto" />
          <Ev k="orth" />
          <Ev k="pred" />
        </div>
        Gene and protein data from KOGA (KOji Gene Atlas): UniProt, Pfam, STRING, KEGG, MycoCosm, GO and the PSIM. All IDs are AO09 (FungiDB v71).
      </footer>
    </div>
  );
}

function FragmentKV({ label, children }: { label: string; children: ReactNode }) {
  return (
    <>
      <dt>{label}</dt>
      <dd className="mono">{children}</dd>
    </>
  );
}
