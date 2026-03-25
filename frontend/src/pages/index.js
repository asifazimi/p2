import { useState } from "react";
import TextInput from "../components/TextInput";
import SummaryOutput from "../components/SummaryOutput";
import api from "../services/api";

export default function Home() {
  const [text, setText] = useState("");
  const [summary, setSummary] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSummarize = async () => {
    if (!text.trim()) {
      setSummary("Please enter some text first.");
      return;
    }

    setLoading(true);
    setSummary("");

    try {
      const response = await api.post("/summarize", { text });
      setSummary(response.data.summary ?? "");
    } catch (error) {
      setSummary("Failed to summarize text. Make sure the backend is running.");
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

      <button
        className="rounded bg-blue-600 px-4 py-2 text-white disabled:opacity-50"
        onClick={handleSummarize}
        disabled={loading}
      >
        {loading ? "Summarizing..." : "Summarize"}
      </button>

      <SummaryOutput summary={summary} />
    </main>
  );
}
