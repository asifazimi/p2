import { useEffect, useState } from "react";
import ModelSelector from "../components/ModelSelector";
import TextInput from "../components/TextInput";
import SummaryOutput from "../components/SummaryOutput";
import api from "../services/api";

const countWords = (value) => value.trim().split(/\s+/).filter(Boolean).length;

export default function Home() {
  const [text, setText] = useState("");
  const [pdfFile, setPdfFile] = useState(null);
  const [uploadStatus, setUploadStatus] = useState("idle");
  const [uploadMessage, setUploadMessage] = useState("");
  const [mode, setMode] = useState("abstractive");
  const [model, setModel] = useState("bart");
  const [length, setLength] = useState("medium");
  const [topK, setTopK] = useState(3);
  const [summary, setSummary] = useState("");
  const [generatedSummary, setGeneratedSummary] = useState("");
  const [referenceSummary, setReferenceSummary] = useState("");
  const [evaluation, setEvaluation] = useState(null);
  const [evaluationMessage, setEvaluationMessage] = useState("");
  const [copyStatus, setCopyStatus] = useState("idle");
  const [segments, setSegments] = useState(null);
  const [loading, setLoading] = useState(false);
  const [evaluating, setEvaluating] = useState(false);
  const isUploading =
    uploadStatus === "uploading" || uploadStatus === "extracting";
  const isBusy = loading || evaluating || isUploading;
  const uploadButtonLabel =
    uploadStatus === "uploading"
      ? "Uploading..."
      : uploadStatus === "extracting"
        ? "Extracting..."
        : "Extract PDF Text";
  const sourceWords = text.trim() ? countWords(text) : 0;
  const summaryWords = generatedSummary.trim()
    ? countWords(generatedSummary)
    : 0;

  useEffect(() => {
    if (copyStatus === "idle") return undefined;
    const timer = setTimeout(() => setCopyStatus("idle"), 1500);
    return () => clearTimeout(timer);
  }, [copyStatus]);

  const handlePdfSelect = (event) => {
    const nextFile = event.target.files?.[0] ?? null;
    setPdfFile(nextFile);
    setUploadMessage("");
    setUploadStatus("idle");
  };

  const handlePdfUpload = async () => {
    if (!pdfFile) {
      setUploadMessage("Please choose a PDF file first.");
      return;
    }

    setUploadMessage("");
    setUploadStatus("uploading");

    const formData = new FormData();
    formData.append("file", pdfFile);

    try {
      const response = await api.post("/upload", formData, {
        headers: { "Content-Type": "multipart/form-data" },
        onUploadProgress: (progressEvent) => {
          if (
            progressEvent.total &&
            progressEvent.loaded >= progressEvent.total
          ) {
            setUploadStatus("extracting");
          }
        },
      });
      const extractedText = response.data.text ?? "";
      setText(extractedText);
      setUploadStatus("done");
      setUploadMessage(
        "PDF text extracted. Review input, then click Summarize.",
      );
    } catch (error) {
      const detail = error?.response?.data?.detail;
      const fallback =
        "Upload failed. Please use a text-based PDF and ensure backend is running.";
      setUploadStatus("error");
      setUploadMessage(typeof detail === "string" ? detail : fallback);
    }
  };

  const handleSummarize = async () => {
    if (!text.trim()) {
      setSummary("Please enter some text first.");
      setSegments(null);
      return;
    }

    setLoading(true);
    setSummary("");
    setGeneratedSummary("");
    setSegments(null);
    setEvaluation(null);
    setEvaluationMessage("");
    setCopyStatus("idle");

    try {
      const payload =
        mode === "abstractive"
          ? { text, mode, model, length }
          : { text, mode, model, length, top_k: topK };
      const response = await api.post("/summarize", payload);
      const outputSummary = response.data.summary ?? "";
      setSummary(outputSummary);
      setGeneratedSummary(outputSummary);
      setSegments(
        mode === "extractive" && Array.isArray(response.data.segments)
          ? response.data.segments
          : null,
      );
    } catch (error) {
      setSummary("Failed to summarize text. Make sure the backend is running.");
      setGeneratedSummary("");
      setSegments(null);
    } finally {
      setLoading(false);
    }
  };

  const handleCopySummary = async () => {
    if (!generatedSummary.trim()) {
      setCopyStatus("empty");
      return;
    }

    try {
      await navigator.clipboard.writeText(generatedSummary);
      setCopyStatus("copied");
    } catch (error) {
      setCopyStatus("error");
    }
  };

  const handleEvaluate = async () => {
    if (!generatedSummary.trim()) {
      setEvaluation(null);
      setEvaluationMessage("Generate summary first");
      return;
    }

    if (!referenceSummary.trim()) {
      setEvaluation(null);
      setEvaluationMessage("Please enter a reference summary");
      return;
    }

    setEvaluating(true);
    setEvaluation(null);
    setEvaluationMessage("");

    try {
      const response = await api.post("/evaluate", {
        summary: generatedSummary,
        reference: referenceSummary,
      });
      setEvaluation(response.data);
    } catch (error) {
      setEvaluationMessage(
        "Failed to evaluate summary. Make sure the backend is running.",
      );
    } finally {
      setEvaluating(false);
    }
  };

  return (
    <main className="app-shell">
      <section className="app-container">
        <header className="surface-card space-y-3">
          <span className="status-pill">NLP Assistant</span>
          <div className="space-y-1">
            <h1 className="text-3xl font-semibold tracking-tight text-slate-900">
              Text Summarization Studio
            </h1>
            <p className="text-sm leading-6 text-slate-600">
              Generate concise summaries, compare them with a reference, and
              inspect quality metrics in one place.
            </p>
          </div>
        </header>

        <div className="workspace-grid">
          <aside className="workspace-side">
            <section className="surface-card space-y-5">
              <div className="section-heading">
                <h2 className="section-title">Summary</h2>
                <p className="section-subtitle">
                  Review the generated summary and copy it when ready.
                </p>
              </div>

              <SummaryOutput
                summary={summary}
                segments={segments}
                onCopy={handleCopySummary}
                copyStatus={copyStatus}
                loading={loading}
              />
              <div className="flex items-center justify-between text-xs text-slate-500">
                <span>{summaryWords} words</span>
                <span>{generatedSummary.length} characters</span>
              </div>
            </section>
          </aside>

          <div className="workspace-main">
            <section className="surface-card space-y-5">
              <div className="section-heading">
                <h2 className="section-title">Input</h2>
                <p className="section-subtitle">
                  Paste text or upload a text-based PDF to summarize.
                </p>
              </div>
              <div className="upload-panel">
                <div className="field-group">
                  <label htmlFor="pdf-input" className="field-label">
                    PDF upload (text-based only)
                  </label>
                  <div className="upload-controls">
                    <input
                      id="pdf-input"
                      type="file"
                      accept="application/pdf,.pdf"
                      onChange={handlePdfSelect}
                      disabled={isBusy}
                      className="file-input"
                    />
                    <button
                      className="upload-btn"
                      onClick={handlePdfUpload}
                      disabled={isBusy || !pdfFile}
                    >
                      {uploadButtonLabel}
                    </button>
                  </div>
                  <p className="upload-meta">
                    {pdfFile
                      ? `Selected file: ${pdfFile.name}`
                      : "Choose a PDF file to autofill the input text area."}
                  </p>
                </div>
                {uploadMessage ? (
                  <p
                    className={`text-sm ${
                      uploadStatus === "error"
                        ? "text-rose-600"
                        : "text-slate-600"
                    }`}
                  >
                    {uploadMessage}
                  </p>
                ) : null}
              </div>
              <TextInput
                value={text}
                onChange={(event) => setText(event.target.value)}
                disabled={isBusy}
              />
              <div className="flex items-center justify-between text-xs text-slate-500">
                <span>{sourceWords} words</span>
                <span>{text.length} characters</span>
              </div>
            </section>

            <section className="surface-card space-y-5">
              <div className="section-heading">
                <h2 className="section-title">Settings</h2>
                <p className="section-subtitle">
                  Choose how the summary is generated.
                </p>
              </div>

              <div className="grid gap-4 sm:grid-cols-2">
                <div className="field-group">
                  <label htmlFor="summary-mode" className="field-label">
                    Summary mode
                  </label>
                  <select
                    id="summary-mode"
                    className="form-control"
                    value={mode}
                    onChange={(event) => setMode(event.target.value)}
                    disabled={isBusy}
                  >
                    <option value="extractive">Extractive</option>
                    <option value="abstractive">Abstractive</option>
                  </select>
                </div>

                {mode === "abstractive" ? (
                  <div className="field-group">
                    <label htmlFor="summary-model" className="field-label">
                      Model
                    </label>
                    <ModelSelector
                      value={model}
                      onChange={(event) => setModel(event.target.value)}
                      disabled={isBusy}
                    />
                  </div>
                ) : null}
              </div>

              {mode === "abstractive" ? (
                <div className="field-group max-w-sm">
                  <label htmlFor="summary-length" className="field-label">
                    Summary length
                  </label>
                  <select
                    id="summary-length"
                    className="form-control"
                    value={length}
                    onChange={(event) => setLength(event.target.value)}
                    disabled={isBusy}
                  >
                    <option value="short">Short</option>
                    <option value="medium">Medium</option>
                    <option value="long">Long</option>
                  </select>
                </div>
              ) : null}

              {mode === "extractive" ? (
                <div className="field-group max-w-sm">
                  <label htmlFor="top-k" className="field-label">
                    Number of sentences (top_k)
                  </label>
                  <input
                    id="top-k"
                    type="number"
                    min={1}
                    max={20}
                    className="form-control"
                    value={topK}
                    onChange={(event) => setTopK(Number(event.target.value) || 1)}
                    disabled={isBusy}
                  />
                </div>
              ) : null}

              <button
                className="primary-btn"
                onClick={handleSummarize}
                disabled={isBusy}
              >
                {loading ? "Summarizing..." : "Summarize"}
              </button>
            </section>

            <section className="surface-card space-y-5">
              <div className="section-heading">
                <h2 className="section-title">Evaluation</h2>
                <p className="section-subtitle">
                  Compare the generated summary with your reference summary.
                </p>
              </div>
              <div className="field-group">
                <label htmlFor="reference-summary" className="field-label">
                  Reference summary
                </label>
                <textarea
                  id="reference-summary"
                  className="form-control min-h-32"
                  placeholder="Paste reference summary here..."
                  value={referenceSummary}
                  onChange={(event) => setReferenceSummary(event.target.value)}
                  disabled={isBusy}
                />
              </div>

              <button
                className="secondary-btn"
                onClick={handleEvaluate}
                disabled={isBusy}
              >
                {evaluating ? "Evaluating..." : "Evaluate"}
              </button>

              {evaluationMessage ? (
                <div className="alert-warning">{evaluationMessage}</div>
              ) : null}

              {evaluation ? (
                <div className="metric-grid">
                  <article className="metric-card">
                    <p className="metric-label">ROUGE-1</p>
                    <p className="metric-value">
                      {evaluation.rouge.rouge_1.toFixed(2)}
                    </p>
                  </article>
                  <article className="metric-card">
                    <p className="metric-label">ROUGE-2</p>
                    <p className="metric-value">
                      {evaluation.rouge.rouge_2.toFixed(2)}
                    </p>
                  </article>
                  <article className="metric-card">
                    <p className="metric-label">ROUGE-L</p>
                    <p className="metric-value">
                      {evaluation.rouge.rouge_l.toFixed(2)}
                    </p>
                  </article>
                  <article className="metric-card">
                    <p className="metric-label">BERT Precision</p>
                    <p className="metric-value">
                      {evaluation.bertscore.precision.toFixed(4)}
                    </p>
                  </article>
                  <article className="metric-card">
                    <p className="metric-label">BERT Recall</p>
                    <p className="metric-value">
                      {evaluation.bertscore.recall.toFixed(4)}
                    </p>
                  </article>
                  <article className="metric-card">
                    <p className="metric-label">BERT F1</p>
                    <p className="metric-value">
                      {evaluation.bertscore.f1.toFixed(4)}
                    </p>
                  </article>
                </div>
              ) : null}
            </section>
          </div>
        </div>
      </section>
    </main>
  );
}
