import { useState } from "react";
import TextInput from "../components/TextInput";
import SummaryOutput from "../components/SummaryOutput";
import api from "../services/api";

export default function Home() {
  const [text, setText] = useState("");
  const [mode, setMode] = useState("abstractive");
  const [summary, setSummary] = useState("");
  const [segments, setSegments] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSummarize = async () => {
    if (!text.trim()) {
      setSummary("Please enter some text first.");
      setSegments(null);
      return;
    }

    setLoading(true);
    setSummary("");
    setSegments(null);

    try {
      const response = await api.post("/summarize", { text, mode });
      setSummary(response.data.summary ?? "");
      setSegments(
        mode === "extractive" && Array.isArray(response.data.segments)
          ? response.data.segments
          : null,
      );
    } catch (error) {
      setSummary("Failed to summarize text. Make sure the backend is running.");
      setSegments(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="max-w-2xl mx-auto p-6 space-y-4">
      <h1 className="text-2xl font-semibold">Text Summarization</h1>

      <TextInput
        value={text}
        onChange={(event) => setText(event.target.value)}
      />

      <div className="flex flex-col gap-1">
        <label htmlFor="summary-mode" className="text-sm text-gray-700">
          Summary mode
        </label>
        <select
          id="summary-mode"
          className="max-w-xs rounded border border-gray-300 bg-white px-3 py-2 text-sm"
          value={mode}
          onChange={(event) => setMode(event.target.value)}
          disabled={loading}
        >
          <option value="extractive">Extractive</option>
          <option value="abstractive">Abstractive</option>
        </select>
      </div>

      <button
        className="rounded bg-blue-600 px-4 py-2 text-white disabled:opacity-50"
        onClick={handleSummarize}
        disabled={loading}
      >
        {loading ? "Summarizing..." : "Summarize"}
      </button>

      <SummaryOutput summary={summary} segments={segments} />
    </main>
  );
}
