import { useEffect, useRef, useState } from "react";
import GlossaryPanel from "../components/GlossaryPanel";
import ModelSelector from "../components/ModelSelector";
import TextInput from "../components/TextInput";
import SummaryOutput from "../components/SummaryOutput";
import api from "../services/api";

const countWords = (value) => value.trim().split(/\s+/).filter(Boolean).length;

export default function Home() {
  const [text, setText] = useState("");
  const [articleUrl, setArticleUrl] = useState("");
  const [urlStatus, setUrlStatus] = useState("idle");
  const [urlMessage, setUrlMessage] = useState("");
  const [pdfFile, setPdfFile] = useState(null);
  const [uploadStatus, setUploadStatus] = useState("idle");
  const [uploadMessage, setUploadMessage] = useState("");
  const [mode, setMode] = useState("abstractive");
  const [model, setModel] = useState("bart");
  const [length, setLength] = useState("medium");
  const [topK, setTopK] = useState(3);
  const [difficulty, setDifficulty] = useState("intermediate");
  const [summary, setSummary] = useState("");
  const [baseSummary, setBaseSummary] = useState("");
  const [generatedSummary, setGeneratedSummary] = useState("");
  const [glossary, setGlossary] = useState([]);
  const [adjustingDifficulty, setAdjustingDifficulty] = useState(false);
  const baseSummaryRef = useRef("");
  const baseSegmentsRef = useRef(null);
  const [referenceSummary, setReferenceSummary] = useState("");
  const [evaluation, setEvaluation] = useState(null);
  const [evaluationMessage, setEvaluationMessage] = useState("");
  const [copyStatus, setCopyStatus] = useState("idle");
  const [segments, setSegments] = useState(null);
  const [loading, setLoading] = useState(false);
  const [evaluating, setEvaluating] = useState(false);
  const [coherence, setCoherence] = useState(null);
  const [coherenceMessage, setCoherenceMessage] = useState("");
  const [evaluatingCoherence, setEvaluatingCoherence] = useState(false);
  const isUploading =
    uploadStatus === "uploading" || uploadStatus === "extracting";
  const isExtractingUrl = urlStatus === "extracting";
  const isBusy =
    loading || evaluating || evaluatingCoherence || isUploading || isExtractingUrl || adjustingDifficulty;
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

  const handleUrlExtract = async () => {
    const nextUrl = articleUrl.trim();
    if (!nextUrl) {
      setUrlStatus("error");
      setUrlMessage("Please paste a URL first.");
      return;
    }

    try {
      const parsed = new URL(nextUrl);
      if (!["http:", "https:"].includes(parsed.protocol)) {
        throw new Error("invalid");
      }
    } catch (_error) {
      setUrlStatus("error");
      setUrlMessage("Invalid URL. Please enter a valid http(s) URL.");
      return;
    }

    setUrlStatus("extracting");
    setUrlMessage("");

    try {
      const response = await api.post("/extract-url", { url: nextUrl });
      const extractedText = response.data.text ?? "";
      const warning = response.data.warning;

      setText(extractedText);
      setUrlStatus("done");
      setUploadMessage("");
      setUploadStatus("idle");
      setUrlMessage(
        typeof warning === "string" && warning.trim()
          ? warning
          : "URL text extracted. Review input, then click Summarize.",
      );
    } catch (error) {
      const detail = error?.response?.data?.detail;
      setUrlStatus("error");
      setUrlMessage(
        typeof detail === "string"
          ? detail
          : "Failed to extract URL text. Please try another article page.",
      );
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
    setBaseSummary("");
    baseSummaryRef.current = "";
    baseSegmentsRef.current = null;
    setGlossary([]);
    setSegments(null);
    setEvaluation(null);
    setEvaluationMessage("");
    setCoherence(null);
    setCoherenceMessage("");
    setCopyStatus("idle");

    try {
      const payload =
        mode === "abstractive"
          ? { text, mode, model, length, difficulty }
          : { text, mode, model, length, top_k: topK, difficulty };
      const response = await api.post("/summarize", payload);
      const outputSummary = response.data.summary ?? "";
      const rawBaseSummary =
        response.data.base_summary ?? response.data.baseSummary ?? outputSummary;
      const nextSegments =
        mode === "extractive" && Array.isArray(response.data.segments)
          ? response.data.segments
          : null;

      baseSummaryRef.current = rawBaseSummary;
      baseSegmentsRef.current = nextSegments
        ? nextSegments.map((segment) => ({ ...segment }))
        : null;

      setSummary(outputSummary);
      setGeneratedSummary(outputSummary);
      setBaseSummary(rawBaseSummary);
      setGlossary(Array.isArray(response.data.glossary) ? response.data.glossary : []);
      setSegments(nextSegments);
    } catch (error) {
      setSummary("Failed to summarize text. Make sure the backend is running.");
      setGeneratedSummary("");
      setBaseSummary("");
      baseSummaryRef.current = "";
      baseSegmentsRef.current = null;
      setGlossary([]);
      setSegments(null);
    } finally {
      setLoading(false);
    }
  };

  const handleDifficultyChange = async (nextDifficulty) => {
    const rawBase = baseSummaryRef.current?.trim() || baseSummary.trim();
    if (!rawBase || !text.trim()) {
      setDifficulty(nextDifficulty);
      return;
    }

    setAdjustingDifficulty(true);
    setCopyStatus("idle");

    try {
      const payload = {
        base_summary: rawBase,
        source_text: text,
        difficulty: nextDifficulty,
      };
      if (Array.isArray(baseSegmentsRef.current) && baseSegmentsRef.current.length > 0) {
        payload.segments = baseSegmentsRef.current;
      }

      const response = await api.post("/adjust-difficulty", payload);
      const outputSummary = response.data.summary ?? "";

      setDifficulty(nextDifficulty);
      setSummary(outputSummary);
      setGeneratedSummary(outputSummary);
      setGlossary(Array.isArray(response.data.glossary) ? response.data.glossary : []);

      if (Array.isArray(response.data.segments) && response.data.segments.length > 0) {
        setSegments(response.data.segments);
      }
    } catch (_error) {
      setSummary("Failed to adjust reading level. Make sure the backend is running.");
    } finally {
      setAdjustingDifficulty(false);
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

  const handleEvaluateCoherence = async () => {
    if (!generatedSummary.trim()) {
      setCoherence(null);
      setCoherenceMessage("Generate a summary first.");
      return;
    }

    setEvaluatingCoherence(true);
    setCoherence(null);
    setCoherenceMessage("");

    try {
      const rawBase = baseSummaryRef.current?.trim() || baseSummary?.trim();
      const response = await api.post("/evaluate/coherence", {
        summary: rawBase || generatedSummary,
      });
      setCoherence(response.data);
    } catch (error) {
      setCoherenceMessage(
        "Failed to evaluate coherence. Make sure the backend is running.",
      );
    } finally {
      setEvaluatingCoherence(false);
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
              Summarize research papers and articles, then simplify them for
              students with reading levels and a key-term glossary.
            </p>
          </div>
        </header>

        <div className="workspace-grid">
          <aside className="workspace-side">
            <section className="surface-card space-y-5">
              <div className="section-heading">
                <h2 className="section-title">Summary</h2>
                <p className="section-subtitle">
                  Student-friendly summary with reading level and key-term glossary.
                </p>
              </div>

              <SummaryOutput
                summary={summary}
                segments={segments}
                onCopy={handleCopySummary}
                copyStatus={copyStatus}
                loading={loading}
                difficulty={baseSummaryRef.current || baseSummary ? difficulty : null}
                adjustingDifficulty={adjustingDifficulty}
              />
              <div className="flex items-center justify-between text-xs text-slate-500">
                <span>{summaryWords} words</span>
                <span>{generatedSummary.length} characters</span>
              </div>
              <GlossaryPanel
                glossary={glossary}
                loading={loading || adjustingDifficulty}
                difficulty={difficulty}
              />
            </section>
          </aside>

          <div className="workspace-main">
            <section className="surface-card space-y-5">
              <div className="section-heading">
                <h2 className="section-title">Input</h2>
                <p className="section-subtitle">
                  Paste text, upload a PDF, or extract from an article URL.
                </p>
              </div>
              <div className="upload-panel">
                <div className="field-group">
                  <label htmlFor="url-input" className="field-label">
                    Article URL (news/blog/text-heavy pages)
                  </label>
                  <div className="upload-controls">
                    <input
                      id="url-input"
                      type="url"
                      className="form-control"
                      placeholder="Paste article URL..."
                      value={articleUrl}
                      onChange={(event) => {
                        setArticleUrl(event.target.value);
                        if (urlStatus !== "extracting") {
                          setUrlStatus("idle");
                          setUrlMessage("");
                        }
                      }}
                      disabled={isBusy || isExtractingUrl}
                    />
                    <button
                      className="upload-btn"
                      onClick={handleUrlExtract}
                      disabled={isBusy || isExtractingUrl || !articleUrl.trim()}
                    >
                      {isExtractingUrl ? "Extracting..." : "Extract URL Text"}
                    </button>
                  </div>
                  <p className="upload-meta">
                    Designed for article-style pages; dynamic or login pages may
                    fail.
                  </p>
                </div>
                {urlMessage ? (
                  <p
                    className={`text-sm ${
                      urlStatus === "error" ? "text-rose-600" : "text-slate-600"
                    }`}
                  >
                    {urlMessage}
                  </p>
                ) : null}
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

              <div className="field-group max-w-sm">
                <label htmlFor="reading-level" className="field-label">
                  Reading level
                </label>
                <select
                  id="reading-level"
                  className="form-control"
                  value={difficulty}
                  onChange={(event) => handleDifficultyChange(event.target.value)}
                  disabled={isBusy}
                >
                  <option value="beginner">Beginner — plain language</option>
                  <option value="intermediate">Intermediate — balanced</option>
                  <option value="academic">Academic — original style</option>
                </select>
                <p className="text-xs text-slate-500">
                  {baseSummary
                    ? "Switch level to instantly rewrite the summary and glossary."
                    : "Applied after summarization to simplify complex language."}
                </p>
              </div>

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
                <h2 className="section-title">Coherence Check</h2>
                <p className="section-subtitle">
                  Evaluate how well the summary flows — no reference needed.
                </p>
              </div>

              <button
                className="secondary-btn"
                onClick={handleEvaluateCoherence}
                disabled={isBusy}
              >
                {evaluatingCoherence ? "Checking..." : "Check Coherence"}
              </button>

              {coherenceMessage ? (
                <div className="alert-warning">{coherenceMessage}</div>
              ) : null}

              {coherence ? (
                <div className="metric-grid">
                  <article className="metric-card">
                    <p className="metric-label">Coherence Score</p>
                    <p className="metric-value">{coherence.score.toFixed(2)}</p>
                  </article>
                  <article className="metric-card">
                    <p className="metric-label">Rating</p>
                    <p className="metric-value">{coherence.label}</p>
                  </article>
                  <article className="metric-card">
                    <p className="metric-label">Sentences</p>
                    <p className="metric-value">{coherence.sentence_count}</p>
                  </article>
                </div>
              ) : null}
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
