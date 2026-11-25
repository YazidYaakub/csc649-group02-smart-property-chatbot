# KV Property Chatbot

A domain-specific chatbot for answering questions about Klang Valley property using a curated FAQ dataset and Retrieval-Augmented Generation (RAG).

Developed by **Group 02** for **CSC649 — Special Topics in Computer Science** (NBCS2309A)

> **Checkpoint: 26 November 2026 (MYT).** Current FAQ has 54 valid pairs, all 27 offline tests passed.Current live UI/demo evidence remains pending.
## 1. Purpose

Help users explore Greater Klang Valley property snapshots through natural-language questions about asking prices, locations, property types, nearby amenities and rental summaries.

## 2. Scope

### Coverage
The chatbot is designed to:

- Answer property questions supported by the approved Q&A dataset.
- Retrieve relevant Q&A pairs when users phrase questions differently.
- Generate a concise answer grounded in the retrieved information.
- Display the Q&A records used as sources.
- Decline questions that the available knowledge cannot answer.

Agreed unsupported-question response is:

> I am unable to provide the answer at this time, it is beyond my knowledge.

### Boundaries

This is a **property FAQ assistant**. The chatbot **does not provide**:

- Live property availability or continuously updated prices.
- Price predictions or guaranteed investment returns.
- Personalised legal, financial, or mortgage advice.
- Answers unsupported by the approved dataset.
- Property info outside of Klang Valley

## 3. Team and responsibilities

| Member | GitHub account                                | Role               | Main responsibilities                                                  |
| ------ | --------------------------------------------- | ------------------ | ---------------------------------------------------------------------- |
| Yazid  | [YazidYaakub](https://github.com/YazidYaakub) | Project Leader     | Issues, board, coordination, README, integration, submission           |
| Zubair | [ZubairAzimm](https://github.com/ZubairAzimm) | Domain Specialist  | Dataset preparation, source documentation, expected answers            |
| Qaiyum | [qai94](https://github.com/qai94)             | Backend Developer  | Data validation, retrieval, model integration, prompts, error handling |
| Syafiq | [mohdsyafiq](https://github.com/mohdsyafiq)   | Frontend Developer | Chat interface, guidance, examples, source presentation                |

## 4. Dataset

The chatbot's knowledge is **[data/faq.csv](data/faq.csv)**: **54 question-answer pairs** focused on Greater Klang Valley residential property (columns: `Question`, `Answer`, UTF-8).
The Q&A pairs were written by the Domain Specialist from three public Kaggle datasets, kept in `data/`:

| File | What it contains | Rows | Source |
|------|------------------|------|--------|
| `Malaysia_property_data.csv` | Property listings for sale: price, property type, tenure, furnishing, location and nearby amenities | 7,353 | [Malaysia Residential Real Estate](https://www.kaggle.com/datasets/octopus69/malaysia-residential-real-estate) |
| `mudah-apartment-kl-selangor.csv` | Apartment and condominium rental listings in Kuala Lumpur and Selangor | 19,991 | [Rent Pricing Kuala Lumpur, Malaysia](https://www.kaggle.com/datasets/ariewijaya/rent-pricing-kuala-lumpur-malaysi) |
| `malaysia_house_price_data_2025.csv` | Median price, price per sq ft and number of transactions per township (2025) | 2,000 | [House Prices in Malaysia 2025](https://www.kaggle.com/datasets/lyhatt/house-prices-in-malaysia-2025) |

### Dataset scope and preparation

The FAQ's Greater Klang Valley sales summaries describe a **filtered subset of 3,030 sales records**. Rental summaries refer to advertised monthly rent; the 2025 township data describes transaction statistics. Keep the geography, property type and measurement attached to each value. The backend retrieves prepared FAQ answers and does not filter or calculate totals from the raw tables at question time.

The source note is in [data/datasource_note.md](data/datasource_note.md).

### Runtime preparation

1. Validate required columns, missing/blank values, duplicate Q&A pairs and a minimum of 30 valid pairs.
2. Trim question/answer whitespace and retain row alignment when building the index.
3. Treat each FAQ pair as one context unit; embed its question.
4. Send only the retrieved FAQ questions/answers and the user's question to Gemini. Raw source tables are not sent by this backend.

Repository-wide raw-data privacy/sanitisation sign-off remains to be confirmed with the data owners before public release. FAQ-only context selection does not replace that check.


## 5. How it works (architecture)

```mermaid
flowchart TD
    U["User question"] --> G{"Input and key valid?"}
    G -->|No| M["Guidance or setup message; no sources"]
    G -->|Yes| R["Retrieve top-3 FAQ matches"]
    subgraph IDX["First retrieval in each process"]
        F["data/faq.csv"] --> V["Validate FAQ"]
        V --> E["Encode FAQ questions with MiniLM"]
        E --> C["Cache FAQ rows and embeddings in memory"]
    end
    C --> R
    R --> P["Build labelled FAQ context and system instructions"]
    P --> A["Gemini returns reply and source_ids as JSON"]
    A --> S["Validate response and map selected IDs to FAQ questions"]
    S --> O["Reply and supporting sources, or exact refusal"]
    R -->|Preparation failure| X["Friendly error; no sources"]
    A -->|Service or response failure| X
    S -->|Invalid answer or sources| X
    O --> UI["Gradio display"]
    M --> UI
    X --> UI
```


| Component | Implementation |
|---|---|
| FAQ loading and validation | `src/data_loader.py` |
| Cached embedder and FAQ index | `src/embedding_index.py` |
| Retrieval, prompts, generation, sources and error handling | `src/chatbot.py` |
| Gradio chat interface | `app/app.py` |

Embedding/index creation is **lazy: first retrieval, not application startup**. Model and FAQ-index caches are process-local. Restart the app after changing the FAQ or embedding model; no automatic dataset refresh or persisted vector index is implemented.

The integration contract remains:

```python
answer(question: str) -> tuple[str, list[str]]
```

Source strings are supporting **FAQ questions**, not external source URLs. Numeric `[FAQ N]` labels are used internally. Validation rejects invalid source IDs and removes duplicates; it does not independently prove every factual claim is supported.

### Model and API settings

| Setting | Current value |
|---|---|
| Generation model | `gemini-3.6-flash`, configured in `src/chatbot.py` |
| Integration | `google-genai`, `client.models.generate_content()` |
| API credential | `GEMINI_API_KEY` from the project-root `.env` or the process environment |
| Request timeout | 120,000 milliseconds / 120 seconds |
| Attempts | Up to 2 attempts with backoff for HTTP 500, 502, 503, 504 and SDK-transient transport errors. HTTP 429 stops immediately. |
| Output | JSON with `reply` and integer `source_ids` |
| Temperature, thinking and output-token limits | Not explicitly set; provider defaults apply |
| Embedding model | `sentence-transformers/all-MiniLM-L6-v2` on CPU |
| Similarity | Cosine similarity over normalised embeddings |
| Retrieval size | Top 3, capped at the FAQ count |

Gemini 3.6 Flash was selected after a real connection test succeeded for this project. This is an observed working choice, not a comparative model benchmark. The implementation currently uses one Gemini model; configurable model selection, automatic fallback and other providers are not implemented.

## 6. Limitations

- **Snapshot data.** Prices and listings come from datasets collected at one point in time. They are not live and may be out of date.
- **FAQ coverage.** Answers depend on the 54 curated FAQ pairs. Facts present only in raw datasets are unavailable to the answering pipeline.
- **Approximate counts.** Some counts depend on how a place name is matched in the raw data (e.g. area name vs full address), so a different filter can give a slightly different number.
- **Retrieval mistakes.** If the closest FAQ question is the wrong one, the answer will be wrong or the bot will refuse. Similar place names can be confused.
- **English-focused retrieval.** The selected MiniLM model is intended for English text; Malay retrieval/answer quality has not been evaluated.
- **No conversation memory.** Each question is answered on its own; follow-up questions like "what about Cyberjaya?" are not linked to the previous question.
- **Service dependency.** Internet access, a configured Gemini API key and available project/model quota are needed. The current evaluation encountered usage-limit, timeout and temporary-unavailable messages. Each attempt has a 120-second timeout. A transient service failure can trigger one retry.

## 7. Evaluation

### Current FAQ evaluation — 26 November 2026 (MYT)

[tests/questions.csv](tests/questions.csv) contains **33 cases: 18 supported and 15 unsupported**. It retains the original 20 questions with six removed-coverage cases reclassified as unsupported, adds all nine current UI examples, and includes geographic distinction, partial-coverage and conflicting-instruction checks.

Qaiyum executed the complete run using `gemini-3.6-flash`; the saved replies and FAQ sources were subsequently reviewed with ChatGPT assistance, identified in each review note.

| Reviewed outcome | Count | Interpretation |
| --- | ---: | --- |
| PASS | 11 | Three supported answers with matching FAQ sources and eight exact refusals without sources. |
| FAIL | 0 | No incorrect answer was identified among the usable replies received. |
| ERROR | 22 | No usable answer: 14 usage-limit messages, four timeouts and four temporary-unavailable messages. These cases have no accuracy verdict. |

### Offline regression suite

**All 27 test methods passed again on 26 November 2026:** 13 backend methods and 14 recording-runner methods, with additional subcases. These verify input/data validation, source parsing, mocked API/transport failures and recording behaviour. They do not measure live model accuracy. The actual current FAQ loader and a fresh **54 × 384** embedding index were also checked.

After installing dependencies, run the complete offline suite without API calls or embedding downloads:

```bash
uv run python -m unittest discover -s tests -p 'test_*.py' -v
```

Validate the question CSV without calling the backend:

```bash
uv run python tests/run_tests.py
```

Once service access is available, an explicit small retest batch consumes API usage:

```bash
uv run python tests/run_tests.py --run --start 3 --limit 2 --phase retest
```

Real runs append to `tests/evaluation_results.csv` with a unique run ID, phase, UTC date, model and backend fingerprint. `--phase retest` labels a retest; `--output` selects another compatible log. Use one writer at a time. Existing logs are validated before backend access, manual reviews are preserved and completed attempts are flushed progressively. Automatic resume is not implemented. Stop additional batches if usage-limit errors persist; retain failed/error attempts and append later retests under new run IDs.

The [evaluation report](docs/evaluation.md) contains the full method, commands, configuration, examples and limits. UI integration and independent setup verification remain separate from these tests.

## 8. Folder structure

| Folder | What goes inside | Owner |
|--------|------------------|-------|
| `data/` | `faq.csv` (the chatbot's knowledge) and the raw source datasets | Domain Specialist |
| `src/` | The chatbot "brain": loading the FAQ, finding similar questions, the system prompt, calling Gemini | Backend Developer |
| `app/` | The user interface (chat window) | Frontend Developer |
| `tests/` | Test questions with expected answers, plus a script that checks them | Domain Specialist + Leader |
| `docs/` | Architecture diagram, slides, meeting notes | Everyone |

## 9. How to run

We use **[uv](https://docs.astral.sh/uv/)** to manage Python and libraries. You don't need to install Python yourself; uv does it.

### First time only

```bash
# 1. Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh                        # Mac / Linux
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"   # Windows
#    then close and reopen your terminal

# 2. Download the project
git clone https://github.com/YazidYaakub/csc649-group02-smart-property-chatbot.git
cd csc649-group02-smart-property-chatbot

# 3. Add your Gemini API key
cp .env.example .env             # Windows: copy .env.example .env
#    then open .env and paste your key from https://aistudio.google.com/apikey
```

### Every time

```bash
uv sync            # install / update libraries (the first run takes a few minutes)
uv run app/app.py  # start the chatbot
```

Open the link it prints (usually http://127.0.0.1:7860). The first question that reaches retrieval downloads the MiniLM embedding model if it is not already cached, so that reply can take longer. Later questions reuse the model and FAQ index in memory. Restart the app after changing `data/faq.csv` so it rebuilds the index from the updated data.

### Adding a new library

```bash
uv add <library-name>     # e.g. uv add numpy
uv export --no-hashes --no-header --no-emit-project -o requirements.txt
```
Commit `pyproject.toml`, `uv.lock` **and** `requirements.txt` together.

> `requirements.txt` is **generated** by uv for anyone not using uv (`pip install -r requirements.txt`). Don't edit it by hand.

## 10. How to work on this repo (please read)

The lecturer checks our GitHub history, so **everyone must commit from their own account**. Tasks are tracked as Issues on the [project board](https://github.com/users/YazidYaakub/projects/3).

### Rules
- ✅ **Commit from your own GitHub account**, not someone else's laptop
- ✅ **At least 10 meaningful commits each**, on **5+ different days**, across **3+ weeks**. Commit after each step of your task. Don't do it all on the last day.
- ✅ **One GitHub Issue per task.** Take an Issue, then work on it.
- ✅ **Every change gets its own new branch** (made from `main`), then a Pull Request (PR) back into `main`. A teammate must review it before it is merged.
- ✅ **Merge with "Create a merge commit"**, not "Squash and merge", so everyone's commits are kept.
- ❌ **Never commit API keys.** Put your key in `.env` (copy `.env.example`). `.env` is already ignored by git.
- ❌ **Never push directly to `main`.** Always use a Pull Request.
- ❌ **Never force-push.**
- ❌ **Only edit files in your own folder** unless you agreed it with the team.

### Branch names

Never work directly on `main`. Make a **new branch for every change**, named `<type>/<short-description>`:

| Prefix | Use it when you… | Example |
|--------|------------------|---------|
| `feat/` | add something new | `feat/gemini-retrieval`, `feat/example-questions` |
| `fix/` | fix a bug | `fix/empty-input-crash` |
| `chore/` | tidy up, update docs, data or setup (no new feature) | `chore/update-readme`, `chore/add-30-qa-pairs` |
| `perf/` | make it faster or better without new features | `perf/cache-embeddings` |

Use lowercase and dashes, no spaces.

### Step by step (each task)
```bash
# 1. Get the latest code
git checkout main
git pull

# 2. Make a new branch for your task
git checkout -b feat/example-questions

# 3. Do your work, then save it (put the issue number in the message)
git add app/app.py
git commit -m "feat: add example questions to chat page (#14)"

# 4. Upload your branch
git push -u origin feat/example-questions
```
5. On GitHub, click **"Compare & pull request"**. Make sure the base branch is **`main`**, write what you changed, and ask a teammate to review.
6. Once it is approved, merge it. Done!

### Using AI tools (ChatGPT / Claude / Cursor, etc.)
That's fine, but:
- Tell the AI which folder you own and ask it **not to touch other folders**
- **Read and understand** what it wrote. You will have to explain your part in the presentation.
- Test it before you open a PR

## 11. Important dates

| When, 2026            | Requirement or checkpoint                                                 |
| --------------------- | ------------------------------------------------------------------------- |
| Week 5: 26 Oct–1 Nov  | Group/domain/repository setup                                             |
| By 8 Nov              | Lecturer `tengkuzatul` collaborator access; leader to retain confirmation |
| Week 8: 16–22 Nov     | Initial integration, testing and documentation work                       |
| Week 9: 23–29 Nov     | Submission window; follow the exact announced uFuture cutoff              |
| Week 10: 30 Nov–6 Dec | Presentation window                                                       |
