import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import "./App.css";
import type { Gene } from "./data/types";
import { TopBar } from "./components/shell/TopBar";
import { RightPanel, type AtlasSummary, type DatasetDetail, type GeneSummary } from "./components/shell/RightPanel";
import { GeneWorkspace, type GeneTab } from "./components/gene/GeneWorkspace";
import { GeneRankingOverview } from "./components/overview/GeneRankingOverview";
import { ClassificationPieChart } from "./components/overview/ClassificationPieChart";
import { ExpressionRankSection } from "./components/overview/ExpressionRankSection";
import { ChromosomeExpressionMap } from "./components/overview/ChromosomeExpressionMap";
import { Skeleton } from "./components/common/Skeleton";
import type { ChartScale } from "./components/gene/ExpressionChart";
import { referenceVersion } from "./data/fixtures";
import { loadRealGenes } from "./data/realGenes";
import { EMPTY_EXPRESSION } from "./data/expressionMatrix";
import { loadRealAtlas, type RealAtlasData } from "./data/realAtlas";
import { buildChartPoints, buildGeneRankings, datasetColorAssignment, median } from "./lib/points";
import { shortConditionLabel } from "./lib/conditionLabel";
import { geneSetLabel } from "./lib/geneSets";
import { restrictChromosomeExpression } from "./lib/chromosomeBins";

const EMPTY_ATLAS: RealAtlasData = {
  datasets: [],
  conditions: [],
  samples: [],
  sampleQc: [],
  expression: EMPTY_EXPRESSION,
  classification: new Map(),
  expressionRank: null,
  chromosomeExpression: null,
  studyAnnotations: null,
  geneSets: null,
};

const PANEL_MIN = 240;
const PANEL_MAX = 720;
const PANEL_DEFAULT = 300;

function App() {
  const searchRef = useRef<HTMLInputElement>(null);
  const [allGenes, setAllGenes] = useState<Gene[]>([]);
  const [atlas, setAtlas] = useState<RealAtlasData>(EMPTY_ATLAS);
  const [catalogLoading, setCatalogLoading] = useState(true);
  const [catalogError, setCatalogError] = useState<string | null>(null);
  // URL: #gene=AO09...&tab=protein -- shareable gene links, also used by the
  // standalone KOGA page to link back here.
  const initialHash = useMemo(() => new URLSearchParams(window.location.hash.slice(1)), []);
  const [selectedGeneId, setSelectedGeneId] = useState<string | null>(() => initialHash.get("gene"));
  const [geneTab, setGeneTab] = useState<GeneTab>(() => (initialHash.get("tab") === "protein" ? "protein" : "expression"));
  const [strainFilter, setStrainFilter] = useState("all");
  const [conditionFilter, setConditionFilter] = useState("all");
  const [scale, setScale] = useState<ChartScale>("log");
  const [selectedSampleId, setSelectedSampleId] = useState<string | null>(null);
  const [hoveredSampleId, setHoveredSampleId] = useState<string | null>(null);
  const [selectedBioproject, setSelectedBioproject] = useState<string | null>(null);
  // When set, the gene view shows only this study's samples (reached by clicking a study segment on the home ranking).
  const [studyScope, setStudyScope] = useState<string | null>(null);
  // Curated gene set (e.g. "secreted") restricting the home ranking and the expression-behavior views; null = all genes.
  const [activeGeneSet, setActiveGeneSet] = useState<string | null>(null);
  // Study the home ranking is restricted to (set by clicking a study in its legend); null = every study.
  const [rankingStudy, setRankingStudy] = useState<string | null>(null);
  const [panelWidth, setPanelWidth] = useState(() => {
    const saved = Number(localStorage.getItem("koexa.panelWidth"));
    return saved >= PANEL_MIN && saved <= PANEL_MAX ? saved : PANEL_DEFAULT;
  });
  const [loading, setLoading] = useState(false);
  // Estimated counts load on first gene open (home page never needs them); this re-renders once they arrive.
  const [countsReady, setCountsReady] = useState(false);

  const { datasets, conditions, samples, sampleQc, expression: geneExpression, classification, expressionRank, chromosomeExpression, studyAnnotations, geneSets } = atlas;

  useEffect(() => {
    let cancelled = false;
    Promise.all([loadRealGenes(), loadRealAtlas()])
      .then(([realGenes, realAtlas]) => {
        if (cancelled) return;
        setAllGenes(realGenes);
        setAtlas(realAtlas);
      })
      .catch((err: unknown) => {
        if (cancelled) return;
        setCatalogError(err instanceof Error ? err.message : "Failed to load the atlas");
      })
      .finally(() => {
        if (!cancelled) setCatalogLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        searchRef.current?.focus();
      }
    };
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  }, []);

  useEffect(() => {
    if (!selectedGeneId || geneExpression.countsLoaded) return;
    let cancelled = false;
    geneExpression.ensureCounts().then(() => !cancelled && setCountsReady(true));
    return () => {
      cancelled = true;
    };
  }, [selectedGeneId, geneExpression]);

  useEffect(() => {
    if (!selectedGeneId) return;
    setLoading(true);
    const timer = window.setTimeout(() => setLoading(false), 160);
    return () => window.clearTimeout(timer);
  }, [selectedGeneId]);

  useEffect(() => {
    const h = selectedGeneId ? `#gene=${selectedGeneId}${geneTab === "protein" ? "&tab=protein" : ""}` : "";
    if (window.location.hash !== h) window.history.replaceState(null, "", h || window.location.pathname + window.location.search);
  }, [selectedGeneId, geneTab]);

  useEffect(() => {
    const onHash = () => {
      const q = new URLSearchParams(window.location.hash.slice(1));
      const id = q.get("gene");
      if (id) {
        setSelectedGeneId(id);
        setGeneTab(q.get("tab") === "protein" ? "protein" : "expression");
      }
    };
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, []);

  const selectedGene = useMemo(
    () => allGenes.find((g) => g.canonical_gene_id === selectedGeneId) ?? null,
    [allGenes, selectedGeneId],
  );

  const chromosomeOrder = useMemo(
    () =>
      chromosomeExpression?.chromosomes.map((c) => c.chromosome) ??
      [...new Set(allGenes.map((g) => g.chromosome).filter((c) => c.startsWith("Chr")))].sort(),
    [chromosomeExpression, allGenes],
  );

  const colorFor = useMemo(() => datasetColorAssignment(datasets), [datasets]);
  const strains = useMemo(() => Array.from(new Set(samples.map((s) => s.strain))).sort(), [samples]);

  // Drag the divider between the page and the side panel (double-click resets); the width is remembered.
  const startPanelResize = (e: React.PointerEvent<HTMLDivElement>) => {
    e.preventDefault();
    const startX = e.clientX;
    const startWidth = panelWidth;
    let latest = startWidth;
    const onMove = (ev: PointerEvent) => {
      latest = Math.min(PANEL_MAX, Math.max(PANEL_MIN, startWidth + (startX - ev.clientX)));
      setPanelWidth(latest);
    };
    const onUp = () => {
      window.removeEventListener("pointermove", onMove);
      window.removeEventListener("pointerup", onUp);
      localStorage.setItem("koexa.panelWidth", String(latest));
    };
    window.addEventListener("pointermove", onMove);
    window.addEventListener("pointerup", onUp);
  };

  const goHome = () => {
    setSelectedGeneId(null);
    setStudyScope(null);
    setSelectedSampleId(null);
    setSelectedBioproject(null);
  };

  const selectGene = useCallback((gene: Gene, bioproject?: string) => {
    setSelectedGeneId(gene.canonical_gene_id);
    setStudyScope(bioproject ?? null);
    setSelectedSampleId(null);
    setSelectedBioproject(null);
  }, []);

  const selectSample = (id: string) => {
    setSelectedBioproject(null);
    setSelectedSampleId((cur) => (cur === id ? null : id));
  };

  const selectDataset = (bioproject: string) => {
    setSelectedSampleId(null);
    setSelectedBioproject((cur) => (cur === bioproject ? null : bioproject));
  };

  const filteredSamples = useMemo(
    () =>
      samples.filter(
        (s) =>
          (strainFilter === "all" || s.strain === strainFilter) &&
          (conditionFilter === "all" || s.condition_id === conditionFilter),
      ),
    [samples, strainFilter, conditionFilter],
  );

  const visibleDatasets = useMemo((): [string, string][] => {
    const seen = new Map<string, string>();
    for (const s of filteredSamples) {
      if (!seen.has(s.bioproject)) {
        const ds = datasets.find((d) => d.bioproject === s.bioproject);
        seen.set(s.bioproject, ds?.publication_title ?? s.bioproject);
      }
    }
    return Array.from(seen.entries());
  }, [filteredSamples, datasets]);

  const rankedGenes = useMemo(() => {
    const members = activeGeneSet ? geneSets?.get(activeGeneSet)?.genes : undefined;
    return members ? allGenes.filter((g) => members.has(g.canonical_gene_id)) : allGenes;
  }, [allGenes, geneSets, activeGeneSet]);

  const rankingSamples = useMemo(
    () => (rankingStudy ? samples.filter((s) => s.bioproject === rankingStudy) : samples),
    [samples, rankingStudy],
  );

  // With a gene set active the chromosome map shows only that set's genes (where they sit and how strongly they are expressed).
  const mapExpression = useMemo(
    () => (activeGeneSet && chromosomeExpression ? restrictChromosomeExpression(chromosomeExpression, rankedGenes, classification) : chromosomeExpression),
    [activeGeneSet, chromosomeExpression, rankedGenes, classification],
  );

  const rankings = useMemo(
    () => buildGeneRankings(rankedGenes, rankingSamples, datasets, geneExpression, strainFilter, conditionFilter),
    [rankedGenes, rankingSamples, datasets, geneExpression, strainFilter, conditionFilter],
  );

  const selectRankingStudy = (bioproject: string) => {
    const next = rankingStudy === bioproject ? null : bioproject;
    setRankingStudy(next);
    setSelectedSampleId(null);
    setSelectedBioproject(next);
  };

  const scopedSamples = useMemo(
    () => (studyScope ? samples.filter((s) => s.bioproject === studyScope) : samples),
    [samples, studyScope],
  );

  const points = useMemo(() => {
    if (!selectedGene) return [];
    return buildChartPoints(
      selectedGene,
      scopedSamples,
      conditions,
      datasets,
      geneExpression,
      strainFilter,
      conditionFilter,
    );
  }, [selectedGene, scopedSamples, conditions, datasets, geneExpression, strainFilter, conditionFilter, countsReady]);

  useEffect(() => {
    if (selectedSampleId && !points.some((p) => p.sample.sample_id === selectedSampleId)) {
      setSelectedSampleId(null);
    }
  }, [points, selectedSampleId]);

  const scopedFilteredCount = useMemo(
    () => (studyScope ? filteredSamples.filter((s) => s.bioproject === studyScope).length : filteredSamples.length),
    [filteredSamples, studyScope],
  );

  const geneSummary: GeneSummary | null = useMemo(() => {
    if (!selectedGene) return null;
    const detected = points.filter((p) => p.tpm > 0);
    return {
      gene: selectedGene,
      sampleCount: points.length,
      conditionCount: new Set(points.map((p) => p.condition.condition_id)).size,
      datasetCount: new Set(points.map((p) => p.sample.bioproject)).size,
      detectionRate: scopedFilteredCount ? detected.length / scopedFilteredCount : 0,
      medianTpm: median(points.map((p) => p.tpm)),
      classification: classification.get(selectedGene.canonical_gene_id) ?? null,
      rank: expressionRank?.byGene.get(selectedGene.canonical_gene_id) ?? null,
      rankTotal: expressionRank?.rows.length ?? 0,
      geneSetNames: geneSets ? [...geneSets].filter(([, set]) => set.genes.has(selectedGene.canonical_gene_id)).map(([name]) => name) : [],
    };
  }, [selectedGene, points, scopedFilteredCount, classification, expressionRank, geneSets]);

  const atlasSummary: AtlasSummary = useMemo(
    () => ({
      geneCount: allGenes.length,
      sampleCount: filteredSamples.length,
      conditionCount: new Set(filteredSamples.map((s) => s.condition_id)).size,
      datasetCount: new Set(filteredSamples.map((s) => s.bioproject)).size,
    }),
    [allGenes, filteredSamples],
  );

  const selection = useMemo(() => {
    if (!selectedSampleId) return null;
    const point = points.find((p) => p.sample.sample_id === selectedSampleId);
    if (!point) return null;
    const qc = sampleQc.find((q) => q.sample_id === selectedSampleId);
    return {
      sample: point.sample,
      condition: point.condition,
      dataset: point.dataset,
      qc,
      tpm: point.tpm,
      estimatedCounts: point.estimatedCounts,
    };
  }, [selectedSampleId, points, sampleQc]);

  const datasetDetail: DatasetDetail | null = useMemo(() => {
    if (!selectedBioproject) return null;
    const dataset = datasets.find((d) => d.bioproject === selectedBioproject);
    if (!dataset) return null;
    const relatedSamples = samples.filter((s) => s.bioproject === selectedBioproject);
    return {
      dataset,
      sampleCount: relatedSamples.length,
      conditionCount: new Set(relatedSamples.map((s) => s.condition_id)).size,
      annotation: studyAnnotations?.byBioproject.get(selectedBioproject) ?? null,
      tagCategories: studyAnnotations?.tagCategories ?? {},
    };
  }, [selectedBioproject, datasets, samples, studyAnnotations]);

  const filterSummary = useMemo(() => {
    const bits: string[] = [];
    bits.push(strainFilter === "all" ? "all strains" : `strain ${strainFilter}`);
    if (conditionFilter !== "all") {
      const c = conditions.find((cd) => cd.condition_id === conditionFilter);
      bits.push(c ? `condition ${shortConditionLabel(c)}` : "selected condition");
    } else {
      bits.push("all conditions");
    }
    if (rankingStudy) bits.push(`study ${rankingStudy} only`);
    if (activeGeneSet) bits.push(`${geneSetLabel(activeGeneSet).toLowerCase()} genes only`);
    return `Filter: ${bits.join(" · ")}.`;
  }, [strainFilter, conditionFilter, conditions, activeGeneSet, rankingStudy]);

  return (
    <div className="app-shell">
      <TopBar
        genes={allGenes}
        onSelectGene={selectGene}
        searchRef={searchRef}
        strains={strains}
        strain={strainFilter}
        onStrainChange={setStrainFilter}
        conditions={conditions}
        conditionId={conditionFilter}
        onConditionChange={setConditionFilter}
        referenceVersion={referenceVersion}
        sampleCount={samples.length}
        geneCount={allGenes.length}
        catalogLoading={catalogLoading}
        onBrandClick={goHome}
      />
      <div className="app-shell__body" style={{ "--right-panel-width": `${panelWidth}px` } as React.CSSProperties}>
        <main className="app-shell__main">
          {selectedGene ? (
            <GeneWorkspace
              gene={selectedGene}
              points={points}
              datasetColor={(bioproject) => colorFor.get(bioproject) ?? "var(--series-1)"}
              scale={scale}
              onScaleChange={setScale}
              selectedSampleId={selectedSampleId}
              hoveredSampleId={hoveredSampleId}
              onHoverSample={setHoveredSampleId}
              onSelectSample={selectSample}
              onSelectDataset={selectDataset}
              studyScope={studyScope}
              onClearStudyScope={() => setStudyScope(null)}
              loading={loading}
              onBack={goHome}
              tab={geneTab}
              onTabChange={setGeneTab}
              onOpenGene={(id) => {
                const g = allGenes.find((x) => x.canonical_gene_id === id);
                if (g) selectGene(g);
              }}
            />
          ) : catalogLoading ? (
            <div style={{ padding: 24 }}>
              <Skeleton height={20} width={280} style={{ marginBottom: 12 }} />
              <Skeleton height={340} />
            </div>
          ) : (
            <>
              <GeneRankingOverview
                rankings={rankings}
                datasets={visibleDatasets}
                datasetColor={(bioproject) => colorFor.get(bioproject) ?? "var(--series-1)"}
                onSelectGene={selectGene}
                onSelectDataset={selectRankingStudy}
                activeDataset={rankingStudy}
                onClearDataset={() => {
                  setRankingStudy(null);
                  setSelectedBioproject(null);
                }}
                filterSummary={
                  catalogError ? `${filterSummary} Failed to load the atlas — ${catalogError}` : filterSummary
                }
              />
              {expressionRank ? (
                <ExpressionRankSection
                  expressionRank={expressionRank}
                  genes={allGenes}
                  geneSets={geneSets}
                  activeSet={activeGeneSet}
                  onActiveSetChange={setActiveGeneSet}
                  chromosomeOrder={chromosomeOrder}
                  onSelectGene={selectGene}
                />
              ) : (
                <ClassificationPieChart classification={classification} genes={allGenes} onSelectGene={selectGene} />
              )}
              <ChromosomeExpressionMap
                chromosomeExpression={mapExpression}
                genes={rankedGenes}
                setLabel={activeGeneSet ? geneSetLabel(activeGeneSet).toLowerCase() : null}
                classification={classification}
                samples={samples}
                datasets={datasets}
                geneExpression={geneExpression}
                strainFilter={strainFilter}
                conditionFilter={conditionFilter}
                datasetColor={(bioproject) => colorFor.get(bioproject) ?? "var(--series-1)"}
                onSelectGene={selectGene}
                onSelectDataset={selectDataset}
              />
            </>
          )}
        </main>
        <div
          className="app-shell__resizer"
          role="separator"
          aria-orientation="vertical"
          aria-label="Resize the side panel (double-click to reset)"
          onPointerDown={startPanelResize}
          onDoubleClick={() => {
            setPanelWidth(PANEL_DEFAULT);
            localStorage.removeItem("koexa.panelWidth");
          }}
        />
        <RightPanel
          geneSummary={geneSummary}
          selection={selection}
          atlasSummary={atlasSummary}
          datasetDetail={datasetDetail}
          onCloseDataset={() => setSelectedBioproject(null)}
          onSelectDataset={selectDataset}
        />
      </div>
    </div>
  );
}

export default App;
