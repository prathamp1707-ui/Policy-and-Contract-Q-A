# Policy and Contract Q&A

A citation-grounded Retrieval-Augmented Generation (RAG) demo. Upload a PDF, ask a question, and receive an answer grounded in retrieved passages with page references. If the evidence is insufficient, the application abstains.

## Architecture

1. PyMuPDF extracts text page by page and retains the original page number.
2. Sentence Transformers creates local embeddings.
3. Text is split into approximately 500-token chunks with 80-token overlap.
4. FAISS retrieves the most similar chunks.
5. Gemini generates an answer using only the retrieved passages.
6. The app validates returned source IDs and displays cited passages.

## Requirements

- Python 3.12
- Internet connection for installing packages, downloading the embedding model on first run, and calling Gemini.
- Gemini API key for answer generation.

## Windows / VS Code setup

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` and replace `put_your_api_key_here` with your own Gemini API key. Never commit `.env` to GitHub.

Run:

```powershell
streamlit run app.py
```

## Important limitations

- This starter version extracts selectable text. Scanned/image-only PDFs require OCR, which is not included.
- The FAISS index is held in memory and rebuilt when a new PDF is uploaded.
- A similarity threshold is a heuristic, not a guarantee of correctness. Tune `MIN_RETRIEVAL_SCORE` against your evaluation set.
- LLM answers can still be wrong. Verify the answer and its cited passage; report measured results rather than claiming zero hallucinations.
- Do not upload confidential contracts or employee records to an external AI service unless your organization permits it. Retrieved passages are sent to the configured Gemini API.

## Security checklist

- `.env` is excluded by `.gitignore`.
- Only PDF files with a PDF signature are accepted.
- Upload size is limited.
- Password-protected PDFs are rejected.
- Uploaded files are processed in memory and are not saved by this app.
- This is a learning/demo project, not a certified legal advice system.

## Evaluation

Use the 15-question starter set in `tests/test_questions.py` as a template. Rewrite the 10 answerable questions so the answers are explicitly present in your selected public documents. Keep 5 questions that cannot be answered from those documents.

For each question, record:
- expected answerability,
- actual answer / abstention,
- whether the answer is supported by the cited passage,
- whether the cited page is correct.

Hallucination rate = unsupported generated answers / total generated answers × 100.
Also report the number of correctly refused unanswerable questions. Do not count a correct refusal as a hallucination.

## GitHub

Before pushing, check that `.env` is not staged:

```powershell
git status
```

Then:

```powershell
git init
git add .
git commit -m "Build policy and contract Q&A RAG app"
git branch -M main
git remote add origin YOUR_PUBLIC_GITHUB_REPOSITORY_URL
git push -u origin main
```

Replace the remote URL with your own repository URL.
