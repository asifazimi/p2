import { FiCheck, FiCopy } from "react-icons/fi";

const DIFFICULTY_LABELS = {
  beginner: "Beginner",
  intermediate: "Intermediate",
  academic: "Academic",
};

export default function SummaryOutput({
  summary,
  segments,
  onCopy,
  copyStatus = "idle",
  loading = false,
  difficulty = null,
  adjustingDifficulty = false,
}) {
  const hasHighlight = Array.isArray(segments) && segments.length > 0;
  const showCopyControl = typeof onCopy === "function";
  const titleMap = {
    idle: "Copy summary",
    copied: "Copied",
    empty: "No summary to copy",
    error: "Copy failed",
  };
  const title = titleMap[copyStatus] || "Copy summary";
  const iconColorClass =
    copyStatus === "copied" ? "text-emerald-600" : "text-gray-700";
  const CopyIcon = copyStatus === "copied" ? FiCheck : FiCopy;
  const difficultyBadge =
    difficulty && DIFFICULTY_LABELS[difficulty] ? (
      <span className="difficulty-badge">{DIFFICULTY_LABELS[difficulty]}</span>
    ) : null;
  const panelClassName = adjustingDifficulty
    ? "summary-panel summary-panel--busy whitespace-pre-wrap leading-relaxed"
    : "summary-panel whitespace-pre-wrap leading-relaxed";

  if (loading) {
    return (
      <div className="space-y-3">
        <div className="h-4 w-40 animate-pulse rounded bg-slate-200" />
        <div className="space-y-2 rounded-2xl border border-slate-200 bg-white p-4">
          <div className="h-3 w-full animate-pulse rounded bg-slate-200" />
          <div className="h-3 w-11/12 animate-pulse rounded bg-slate-200" />
          <div className="h-3 w-10/12 animate-pulse rounded bg-slate-200" />
          <div className="h-3 w-8/12 animate-pulse rounded bg-slate-200" />
        </div>
      </div>
    );
  }

  if (hasHighlight) {
    return (
      <div className="w-full space-y-3">
        {difficultyBadge}
        <p className="text-xs text-slate-500">
          Full text —{" "}
          <mark className="rounded bg-amber-200 px-1 py-0.5">highlighted</mark>{" "}
          sentences are the extractive summary.
        </p>
        <div className={panelClassName}>
          {showCopyControl ? (
            <button
              type="button"
              className={`copy-btn ${iconColorClass}`}
              onClick={onCopy}
              title={title}
              aria-label={title}
            >
              <CopyIcon size={15} />
            </button>
          ) : null}
          {segments.map((seg, i) => (
            <span key={`${i}-${seg.text.slice(0, 24)}`}>
              {i > 0 ? " " : null}
              {seg.selected ? (
                <mark className="rounded bg-amber-200 px-1 py-0.5">{seg.text}</mark>
              ) : (
                <span>{seg.text}</span>
              )}
            </span>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-2">
      {difficultyBadge}
      <div
        key={`${difficulty ?? "none"}-${summary}`}
        className={panelClassName}
      >
        {showCopyControl ? (
          <button
            type="button"
            className={`copy-btn ${iconColorClass}`}
            onClick={onCopy}
            title={title}
            aria-label={title}
          >
            <CopyIcon size={15} />
          </button>
        ) : null}
        {summary || "Summary will appear here."}
      </div>
    </div>
  );
}
