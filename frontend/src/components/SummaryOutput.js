export default function SummaryOutput({ summary, segments }) {
  const hasHighlight = Array.isArray(segments) && segments.length > 0;

  if (hasHighlight) {
    return (
      <div className="w-full space-y-2">
        <p className="text-xs text-gray-600">
          Full text — <mark className="bg-amber-200 rounded px-0.5">highlighted</mark>{" "}
          sentences are the extractive summary.
        </p>
        <div className="min-h-24 rounded border border-gray-300 p-3 whitespace-pre-wrap leading-relaxed">
          {segments.map((seg, i) => (
            <span key={i}>
              {i > 0 ? " " : null}
              {seg.selected ? (
                <mark className="bg-amber-200 rounded px-0.5">{seg.text}</mark>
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
    <div className="w-full min-h-24 rounded border border-gray-300 p-3 whitespace-pre-wrap">
      {summary || "Summary will appear here."}
    </div>
  );
}
