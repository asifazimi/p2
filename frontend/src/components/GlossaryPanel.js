export default function GlossaryPanel({ glossary, loading = false, difficulty = "intermediate" }) {
  if (loading) {
    return (
      <div className="glossary-panel space-y-3">
        <div className="h-4 w-28 animate-pulse rounded bg-slate-200" />
        <div className="space-y-2">
          <div className="h-10 animate-pulse rounded-xl bg-slate-200" />
          <div className="h-10 animate-pulse rounded-xl bg-slate-200" />
        </div>
      </div>
    );
  }

  if (!Array.isArray(glossary) || glossary.length === 0) {
    return (
      <div className="glossary-panel">
        <p className="text-xs text-slate-500">
          Key terms from your document will appear here after summarization.
        </p>
      </div>
    );
  }

  const levelLabel =
    difficulty === "beginner"
      ? "simple definitions"
      : difficulty === "academic"
        ? "technical definitions"
        : "clear definitions";

  return (
    <div className="glossary-panel space-y-3">
      <div className="flex items-center justify-between gap-2">
        <h3 className="text-sm font-semibold text-slate-900">Glossary</h3>
        <span className="text-xs text-slate-500">{levelLabel}</span>
      </div>
      <ul className="glossary-list">
        {glossary.map((item) => (
          <li key={item.term} className="glossary-item">
            <span className="glossary-term">{item.term}</span>
            <span className="glossary-definition">{item.definition}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
