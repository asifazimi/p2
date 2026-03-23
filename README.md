# AI-Powered Web Application for Automatic Text Summarization

## Overview 🚀

This project is a **web-based text summarization system** that supports
**both extractive and abstractive** summarization. Users get concise
summaries from long documents using **Natural Language Processing (NLP)**.

- **Extractive summarization** selects the most important **sentences or
  phrases directly from the source text** (verbatim). It is fast,
  faithful to the original wording, and easy to trace back to the
  document—ideal when exact phrasing or citations matter.

- **Abstractive summarization** uses **Transformer-based models** to
  **generate new sentences** that paraphrase the main ideas. It can
  produce more fluent, compact summaries but does not guarantee every
  phrase appears in the source.

The application provides an intuitive **web interface** where users can
paste or upload text, **choose a summarization mode**, and receive the
corresponding summary.

---

# Features ✨

### Core Features

- 📝 **Extractive** text summarization (sentence selection from source)
- ✨ **Abstractive** text summarization (Transformer-generated summaries)
- 🔀 User-selectable summarization mode (extractive vs. abstractive)
- 🌐 Web-based user interface
- ⚡ Fast API backend using FastAPI
- 🤖 Transformer-based models
- 📄 Text input and file upload
- 🎚 Customizable summary length

### Advanced Features

- Support for multiple transformer models
- Optional evaluation using ROUGE and BERTScore
- PDF document summarization
- Download generated summaries

---

# Technologies Used 🧠

## Backend

- Python
- FastAPI
- PyTorch
- HuggingFace Transformers
- spaCy / NLTK

## Frontend

- React or Next.js
- TailwindCSS
- JavaScript

## NLP / Summarization

**Abstractive (generation)**

- BART
- T5

**Extractive (selection)**

- Graph-based ranking (e.g. TextRank-style) and/or frequency / TF-IDF
  scoring over sentences
- spaCy / NLTK for segmentation, tokenization, and lexical features
- Optional sentence-embedding similarity for ranking (when configured)

## Evaluation

- ROUGE Score
- BERTScore

---

# System Architecture 🏗

The system follows a **client--server architecture** where the frontend
communicates with a backend API that performs text preprocessing and
summarization.

```text
User Browser
  ↓
Frontend (React / Next.js)
  ↓
FastAPI Backend
  ↓
Text Preprocessing
  ↓
        ┌─────────────────┴─────────────────┐
        ↓                                   ↓
Extractive path                    Abstractive path
(sentence ranking / selection)     (BART / T5 generation)
        ↓                                   ↓
Selected sentences                 Generated summary
        └─────────────────┬─────────────────┘
                          ↓
                  Response to Frontend
```

---

# Model Pipelines

The backend routes each request to **either** the extractive or
abstractive pipeline based on user or API settings (see example request
below).

## Extractive summarization

Extractive methods **score and rank sentences** (or clauses) from the
input, then return the top-ranked units unchanged—often concatenated in
document order for readability.

```mermaid
flowchart LR

A[Input Text] --> B[Text Preprocessing]

B --> C[Sentence Segmentation]

C --> D[Scoring / Ranking]

D --> E[Top-K Sentences]

E --> F[Extractive Summary]
```

### Extractive pipeline steps

1.  **Input text** -- User provides a document or paragraph.
2.  **Preprocessing** -- Cleaning, normalization, optional stopword handling.
3.  **Segmentation** -- Split into sentences (spaCy, NLTK, or rules).
4.  **Scoring** -- Rank sentences (e.g. graph centrality, TF-IDF overlap
    with the document, or embedding similarity).
5.  **Selection** -- Choose top-_K_ sentences (and optionally cap total
    length with `max_length` or a sentence budget).
6.  **Output** -- Concatenate selected sentences as the summary.

## Abstractive summarization

The abstractive path uses a **Transformer-based seq2seq model** to
**generate** a new summary.

```mermaid
flowchart LR

A[Input Text] --> B[Text Preprocessing]

B --> C[Tokenizer]

C --> D[Token IDs]

D --> E[Transformer Encoder]

E --> F[Contextual Embeddings]

F --> G[Transformer Decoder]

G --> H[Generated Tokens]

H --> I[Detokenization]

I --> J[Abstractive Summary]
```

### Abstractive pipeline steps

1.  **Input text** -- User provides a document or paragraph.
2.  **Text preprocessing** -- Cleaning and normalization of the text.
3.  **Tokenization** -- Convert text into tokens using the model
    vocabulary.
4.  **Transformer encoder** -- Generates contextual embeddings.
5.  **Transformer decoder** -- Produces summary tokens sequentially.
6.  **Token generation** -- Model predicts the next token step by step.
7.  **Detokenization** -- Tokens converted back into readable text.
8.  **Final summary** -- Generated abstractive summary returned to the
    user.

---

# Project Structure 📂

    ├── README.md
    ├── requirements.txt
    ├── backend/
    │   ├── app/
    │   │   ├── main.py
    │   │   ├── api/
    │   │   ├── services/
    │   │   ├── models/
    │   │   ├── preprocessing/
    │   │   └── utils/
    │   └── tests/
    │
    ├── frontend/
    │   ├── package.json
    │   ├── public/
    │   └── src/
    │       ├── pages/
    │       ├── components/
    │       └── services/
    │
    ├── models/
    ├── data/
    └── docs/

---

# Installation ⚙️

## Clone the Repository

```bash
git clone https://github.com/asifazimi/p2.git
cd p2
```

## Create Virtual Environment

```bash
python -m venv venv
```

Activate:

Windows

```bash
venv\Scripts\activate
```

Mac/Linux

```bash
source venv/bin/activate
```

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Run Backend

```bash
uvicorn backend.app.main:app --reload
```

API Docs:

    http://127.0.0.1:8000/docs

---

# Run Frontend

```bash
cd frontend
npm install
npm run dev
```

Application:

    http://localhost:3000

---

# Example API Request

POST `/summarize`

Use **`mode`** (or equivalent field in your API contract) to choose
**`extractive`** or **`abstractive`**. For extractive calls, `model` may
select the ranking strategy or be ignored; for abstractive calls, `model`
selects BART, T5, etc.

**Abstractive**

```json
{
  "text": "Long article text...",
  "mode": "abstractive",
  "model": "bart",
  "max_length": 120
}
```

**Extractive**

```json
{
  "text": "Long article text...",
  "mode": "extractive",
  "model": "textrank",
  "max_sentences": 5
}
```

Response (shape can be extended with `mode` and source spans for
extractive results)

```json
{
  "summary": "Summary text (verbatim sentences for extractive, generated for abstractive)",
  "mode": "abstractive"
}
```

---

# Evaluation

Evaluation metrics:

- ROUGE-1
- ROUGE-2
- ROUGE-L
- BERTScore

---

# Future Improvements

- Highlight extractive sentences in the original text in the UI
- Hybrid summarization (extractive key sentences + abstractive rewrite)
- Multi-document summarization
- Long-document summarization
- Additional languages
- Model fine-tuning
- Cloud deployment

---

# Author 👨‍💻

Mohammad Asif Azimi\
University of Vienna\
Practical Course 2 Project
