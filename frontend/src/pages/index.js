import { useState } from "react";
import ModelSelector from "../components/ModelSelector";
import TextInput from "../components/TextInput";
import SummaryOutput from "../components/SummaryOutput";
import api from "../services/api";

export default function Home() {
  const [text, setText] = useState("");
  const [mode, setMode] = useState("abstractive");
  const [model, setModel] = useState("bart");
  const [length, setLength] = useState("medium");
  const [topK, setTopK] = useState(3);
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
      const payload =
        mode === "abstractive"
          ? { text, mode, model, length }
          : { text, mode, model, length, top_k: topK };
      const response = await api.post("/summarize", payload);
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

      {mode === "abstractive" ? (
        <>
          <div className="flex flex-col gap-1">
            <label htmlFor="summary-model" className="text-sm text-gray-700">
              Model
            </label>
            <ModelSelector
              value={model}
              onChange={(event) => setModel(event.target.value)}
              disabled={loading}
            />
          </div>
          <div className="flex flex-col gap-1">
            <label htmlFor="summary-length" className="text-sm text-gray-700">
              Summary length
            </label>
            <select
              id="summary-length"
              className="max-w-xs rounded border border-gray-300 bg-white px-3 py-2 text-sm"
              value={length}
              onChange={(event) => setLength(event.target.value)}
              disabled={loading}
            >
              <option value="short">Short</option>
              <option value="medium">Medium</option>
              <option value="long">Long</option>
            </select>
          </div>
        </>
      ) : null}

      {mode === "extractive" ? (
        <div className="flex flex-col gap-1">
          <label htmlFor="top-k" className="text-sm text-gray-700">
            Number of sentences (top_k)
          </label>
          <input
            id="top-k"
            type="number"
            min={1}
            max={20}
            className="max-w-xs rounded border border-gray-300 bg-white px-3 py-2 text-sm"
            value={topK}
            onChange={(event) => setTopK(Number(event.target.value) || 1)}
            disabled={loading}
          />
        </div>
      ) : null}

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
