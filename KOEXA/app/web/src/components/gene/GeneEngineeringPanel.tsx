import { useEffect, useState } from "react";
import { loadKogaCard, type KogaCard, type KogaEngineeringEvent } from "../../data/koga";
import { Skeleton } from "../common/Skeleton";
import "./GeneEngineeringPanel.css";

/*
 * "Engineering" tab: genetic interventions indexed by D2Oryzae from the review
 * literature, shown against this A. oryzae gene.
 *
 * Most events were not performed in A. oryzae: they were carried over from an
 * ortholog in another fungus (A. niger, A. nidulans, T. reesei, N. crassa...),
 * which is the whole point -- a gene engineered elsewhere but not here is a
 * candidate, not a result. So every event states where it came from, how the
 * ortholog was called, and the literal sentence it was read from, and an empty
 * tab never claims the gene was never modified.
 */

/** Splits "<finding> Source: <where> | <citation>" into its two halves. */
function splitSource(text: string): [string, string] {
  const i = text.indexOf(" Source: ");
  return i < 0 ? [text, ""] : [text.slice(0, i), text.slice(i + 1)];
}

function EngineeringEvent({ event }: { event: KogaEngineeringEvent }) {
  const [finding, source] = splitSource(event.text);
  const native = event.conf === "Native";
  return (
    <article className="ge__event">
      <header className="ge__event-head">
        <span
          className={`ge__conf ge__conf--${event.conf.toLowerCase()}`}
          title={native ? "Engineered in A. oryzae itself" : "Evidence from an ortholog; this grades the orthology call, not the experiment"}
        >
          {native ? "In A. oryzae" : `${event.conf} confidence`}
        </span>
        <b className="ge__source-gene">{event.src}</b>
        <span className="ge__row mono">{event.row}</span>
      </header>
      <p className="ge__finding">{finding}</p>
      {source && <p className="ge__cite">{source}</p>}
      <details className="ge__basis">
        <summary>{native ? "Why this gene" : "Why this A. oryzae gene (orthology)"}</summary>
        <p>{event.basis}</p>
      </details>
    </article>
  );
}

interface Props {
  geneId: string;
}

export function GeneEngineeringPanel({ geneId }: Props) {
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
      <div className="ge">
        <Skeleton height={120} />
        <Skeleton height={200} />
      </div>
    );
  }
  if (state.error) {
    return (
      <div className="ge">
        <p className="ge__empty">
          <b>Engineering data (KOGA / D2Oryzae) could not be loaded</b> ({state.error}). Run <code>refresh_all.ps1</code> from the KOIA root, which
          rebuilds KOGA and exports it into KOEXA.
        </p>
      </div>
    );
  }

  const events = state.card?.eng ?? [];
  if (!events.length) {
    return (
      <div className="ge">
        <p className="ge__empty">
          <b>No engineering events indexed for this gene.</b> An empty tab does not mean the gene has never been modified &mdash; only that none of
          the reviews D2Oryzae has read so far reported one, in <i>A. oryzae</i> or in an ortholog.
        </p>
      </div>
    );
  }

  const native = events.filter((e) => e.conf === "Native").length;
  const carried = events.length - native;
  const built = state.card?.engineered ?? false;

  return (
    <div className="ge">
      <p className="ge__summary">
        <b>
          {events.length} event{events.length > 1 ? "s" : ""}
        </b>{" "}
        from D2Oryzae {events[0].release} &middot; {native ? `${native} in A. oryzae itself` : "none in A. oryzae itself"}
        {carried ? ` · ${carried} carried over from an ortholog in another fungus` : ""}.
      </p>
      {!built && (
        <p className="ge__caveat">
          No strain was built for any of these: they are proposed targets or expression measurements only, so this gene is not marked as engineered.
        </p>
      )}
      {!native && built && (
        <p className="ge__caveat">
          Nothing here was done in <i>A. oryzae</i>. Each event is a candidate transferred from another fungus, and the orthology call is the weakest
          link &mdash; open &ldquo;Why this <i>A. oryzae</i> gene&rdquo; before trusting one.
        </p>
      )}
      <div className="ge__events">
        {events.map((event) => (
          <EngineeringEvent key={`${event.row}-${event.src}`} event={event} />
        ))}
      </div>
    </div>
  );
}
