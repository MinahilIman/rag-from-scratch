# RAG from Scratch: scholarship questions with citations

Scholarship guidelines are long PDFs, and it is hard to find one rule in them. This tool answers questions about Hungary, Japan and Korea scholarships, cites the exact chunk, and says "I don't know" when the documents don't cover it. No RAG framework.

**Demo video (2 min):** https://www.loom.com/share/1de780d7037844ed9d07a05f346d076e

## Results

| Measure | Value |
|---|---|
| Recall@5 (final) | 9/16 = 0.56 |
| Cost per answer | about $0.0006 (about $0.60 per 1,000) |
| Average tokens | 1170 input, 102 output |

Golden set: 20 questions in `golden.json`, 4 of each type. The 4 must-refuse questions have no source, so recall is measured on the other 16.

| Type | v0 vector | v1 hybrid | Final (vector) |
|---|---|---|---|
| direct | 4/4 | 4/4 | 4/4 |
| paraphrase | 2/4 | 0/4 | 2/4 |
| exact_term | 3/4 | 4/4 | 3/4 |
| multi_part | 0/4 | 0/4 | 0/4 |
| **Total** | **9/16** | **8/16** | **9/16** |

Cost is measured on 10 golden questions (`cost.py`) with list prices of $0.30 input and $2.50 output per 1M tokens. Question embedding is not included.

## Architecture

```mermaid
flowchart LR
    A[PDFs in docs/] --> B[Extract text] --> C[Chunk 800/150] --> D[Embed] --> E[(index.json)]
    Q[Question] --> F[Embed] --> G[Cosine search, top 5]
    E --> G --> H[Gemini answers from those chunks]
    H --> I{Quote really in chunk?}
    I -->|yes| J[Answer with citations]
    I -->|no| K[I don't know]
```

## Decisions

- **Chunk size:** 800 characters with 150 overlap, so a sentence cut at a boundary still appears whole more often. I did not tune it.
- **Retriever:** plain vector search. I tried BM25 + vector (RRF) and it scored 8/16 against 9/16. One question is a very small difference, so I kept the simpler one.
- **k = 5:** recall is measured at 5, and it keeps the prompt small. I did not compare other values.
- **Refusal:** the model can say the question is unanswerable, and the code also drops any citation whose quote is not really in the chunk. With no valid citation left, the answer is "I don't know".

## A messy PDF

`Checklist_2027-hungary.pdf` is a table of which documents each applicant uploads. Normal text and footnotes came out fine. Some words broke (`Recommendatio n`, `secondar y`), and the table lost its layout, so the tick marks are no longer tied to a document name. The system can list the documents, but it can't reliably say which ones are needed for a given degree level.

## Limits

- All 4 multi-part questions failed: one search for two facts tends to find only one.
- A quote check proves the quote exists, not that it fully supports the answer.
- Guidelines change, so always check the official site before applying.

## Setup

1. Install [uv](https://docs.astral.sh/uv/)
2. Copy `.env.example` to `.env` and add your Gemini API key
3. Ask: `uv run ask.py "What is the age limit for the GKS graduate scholarship?"`
4. Re-run the numbers: `uv run eval.py` and `uv run cost.py`

`index.json` is committed, so a fresh clone does not need to embed the documents again.

## Documents

10 public scholarship guideline PDFs in `docs/`, downloaded 17 Dec 2026.

- Stipendium Hungaricum (5 files), from [stipendiumhungaricum.hu](https://stipendiumhungaricum.hu)
- MEXT (3 files), from the [MEXT site](https://www.mext.go.jp) and the [Japanese embassy](https://www.mh.emb-japan.go.jp)
- GKS graduate (2026 edition), a copy hosted on [esteri.it](https://www.esteri.it/wp-content/uploads/2026/02/2026-GKS-G-Application-Guidelines-English.pdf)
- GKS undergraduate (2027), a copy on a [third-party site](https://partiuintercambio.org/wp-content/uploads/2026/09/2027-GKS-U-bolsa-para-graduacao-na-coreia.pdf)