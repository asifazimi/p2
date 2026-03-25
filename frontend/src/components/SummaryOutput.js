export default function SummaryOutput({ summary }) {
  return (
    <div className="w-full min-h-24 rounded border border-gray-300 p-3 whitespace-pre-wrap">
      {summary || "Summary will appear here."}
    </div>
  );
}

