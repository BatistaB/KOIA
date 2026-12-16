import type { KogaCard } from "../data/koga";

/**
 * One line for the Engineering card header: how many D2Oryzae events this gene
 * carries, and how many of them were done in A. oryzae itself rather than
 * carried over from an ortholog in another fungus.
 */
export function engineeringSummary(card: KogaCard): string {
  const events = card.eng ?? [];
  if (!events.length) return "Genetic interventions and phenotypes, in A. oryzae and in orthologs from other fungi.";
  const native = events.filter((e) => e.conf === "Native").length;
  const carried = events.length - native;
  return (
    `${events.length} event${events.length > 1 ? "s" : ""} from D2Oryzae ${events[0].release} · ` +
    `${native ? `${native} in A. oryzae itself` : "none in A. oryzae itself"}` +
    `${carried ? ` · ${carried} carried over from an ortholog in another fungus` : ""}.`
  );
}
