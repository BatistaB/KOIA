import type { Gene } from "../../data/types";
import type { ChartPoint } from "./chartTypes";
import type { ChartScale } from "./ExpressionChart";
import { GeneHeader } from "./GeneHeader";
import { ExpressionChart } from "./ExpressionChart";
import { SampleTable } from "./SampleTable";
import { Skeleton } from "../common/Skeleton";
import { GeneProteinPanel } from "./GeneProteinPanel";
import "./GeneWorkspace.css";

interface GeneWorkspaceProps {
  gene: Gene;
  points: ChartPoint[];
  datasetColor: (bioproject: string) => string;
  scale: ChartScale;
  onScaleChange: (scale: ChartScale) => void;
  selectedSampleId: string | null;
  hoveredSampleId: string | null;
  onHoverSample: (id: string | null) => void;
  onSelectSample: (id: string) => void;
  onSelectDataset: (bioproject: string) => void;
  studyScope: string | null;
  onClearStudyScope: () => void;
  loading: boolean;
  onBack: () => void;
  onOpenGene: (id: string) => void;
  tab: GeneTab;
  onTabChange: (tab: GeneTab) => void;
}

export type GeneTab = "expression" | "protein";

export function GeneWorkspace({
  gene,
  points,
  datasetColor,
  scale,
  onScaleChange,
  selectedSampleId,
  hoveredSampleId,
  onHoverSample,
  onSelectSample,
  onSelectDataset,
  studyScope,
  onClearStudyScope,
  loading,
  onBack,
  onOpenGene,
  tab,
  onTabChange: setTab,
}: GeneWorkspaceProps) {
  return (
    <div className="gene-workspace">
      <button type="button" className="gene-workspace__back" onClick={onBack}>
        ← All genes
      </button>
      <GeneHeader gene={gene} />
      <div className="gene-workspace__tabs" role="tablist" aria-label="Gene views">
        <button type="button" role="tab" aria-selected={tab === "expression"} className="gene-workspace__tab" onClick={() => setTab("expression")}>
          Expression
        </button>
        <button type="button" role="tab" aria-selected={tab === "protein"} className="gene-workspace__tab" onClick={() => setTab("protein")}>
          Gene &amp; Protein
        </button>
      </div>
      {tab === "protein" ? (
        <GeneProteinPanel geneId={gene.canonical_gene_id} onOpenGene={onOpenGene} onShowExpression={() => setTab("expression")} />
      ) : (
      <>
      {studyScope && (
        <div className="gene-workspace__scope" role="status">
          <span className="gene-workspace__scope-dot" style={{ background: datasetColor(studyScope) }} />
          <span>
            Showing sample-level expression for study <strong className="mono">{studyScope}</strong> only
          </span>
          <button type="button" className="gene-workspace__scope-clear" onClick={onClearStudyScope}>
            Show all studies
          </button>
        </div>
      )}
      {loading ? (
        <div className="gene-workspace__skeleton-chart">
          <Skeleton height={320} />
        </div>
      ) : (
        <>
          <ExpressionChart
            points={points}
            datasetColor={datasetColor}
            scale={scale}
            onScaleChange={onScaleChange}
            selectedSampleId={selectedSampleId}
            hoveredSampleId={hoveredSampleId}
            onHoverSample={onHoverSample}
            onSelectSample={onSelectSample}
            onSelectDataset={onSelectDataset}
          />
          <SampleTable
            datasetColor={datasetColor}
            geneSymbol={gene.gene_symbol ?? gene.canonical_gene_id}
            points={points}
            selectedSampleId={selectedSampleId}
            hoveredSampleId={hoveredSampleId}
            onHoverSample={onHoverSample}
            onSelectSample={onSelectSample}
            onSelectDataset={onSelectDataset}
          />
        </>
      )}
      </>
      )}
    </div>
  );
}
