<div align="center">

# 🏘️ KV Property Chatbot

**Ask questions about Greater Klang Valley property and get short answers with cited sources.**

[![Open the live demo on Hugging Face Spaces](https://huggingface.co/datasets/huggingface/badges/resolve/main/open-in-hf-spaces-lg.svg)](https://huggingface.co/spaces/yazidyaakub/kv-property-chatbot)

[![Deploy to Hugging Face Space](https://github.com/YazidYaakub/csc649-group02-smart-property-chatbot/actions/workflows/deploy-space.yml/badge.svg)](https://github.com/YazidYaakub/csc649-group02-smart-property-chatbot/actions/workflows/deploy-space.yml)
[![Demo video](https://img.shields.io/badge/Demo_video-YouTube-FF0000?logo=youtube&logoColor=white)](https://youtu.be/TgO4EvhJEu0)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Gradio](https://img.shields.io/badge/UI-Gradio-F97316?logo=gradio&logoColor=white)](https://www.gradio.app/)
[![Model: Nemotron via OpenRouter](https://img.shields.io/badge/LLM-Nemotron_via_OpenRouter-76B900?logo=nvidia&logoColor=white)](https://openrouter.ai/)
[![Retrieval: MiniLM](https://img.shields.io/badge/Retrieval-all--MiniLM--L6--v2-FFD21E?logo=huggingface&logoColor=black)](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
[![FAQ pairs: 54](https://img.shields.io/badge/FAQ_pairs-54-2563EB)](data/faq.csv)
[![Offline tests: 28](https://img.shields.io/badge/Offline_tests-28_passing-16A34A)](#offline-regression-suite)

**Group 02** · **CSC649 Special Topics in Computer Science** · NBCS2309A

</div>

---

## 🔗 Quick links

| | |
|---|---|
| 🚀 **Live demo** | **https://huggingface.co/spaces/yazidyaakub/kv-property-chatbot** |
| 🎬 **Demo video** | [YouTube](https://youtu.be/TgO4EvhJEu0) |
| 🧪 **Test cases and UX review** | [docs/test-cases.md](docs/test-cases.md) |
| 📊 **Evaluation history** | [docs/evaluation.md](docs/evaluation.md) |
| 🏗️ **Architecture** | [docs/architecture.md](docs/architecture.md) |
| 📋 **Project board** | [GitHub Projects](https://github.com/users/YazidYaakub/projects/3) |

> **Note:** the live demo runs on free hosting. If it has been idle, the first visit can take a minute or two to wake up.

### 💬 Try these questions

| Question | What it shows |
|---|---|
| *What is the lowest asking price for a terrace house in Subang Jaya?* | An answer with its FAQ source |
| *And the highest?* (ask straight after) | Follow-up questions keep the context |
| *What is the median monthly rent for condos in Cyberjaya?* | Rental data |
| *Should I buy a condo in Mont Kiara now or wait until next year?* | The standard refusal for out-of-scope advice |

### ⚙️ Tech stack

| Part | Tool |
|---|---|
| Chat interface | Gradio |
| FAQ search | `all-MiniLM-L6-v2` (sentence-transformers, runs on CPU) |
| Answer generation | `nvidia/nemotron-3.5-super-vl:free` via OpenRouter |
| Hosting and CI/CD | Hugging Face Spaces, deployed by GitHub Actions on every merge to `main` |

## Contents

1. [Purpose](#1-purpose)
2. [Scope](#2-scope)
3. [Team and responsibilities](#3-team-and-responsibilities)
4. [Dataset](#4-dataset)
5. [How it works (architecture)](#5-how-it-works-architecture)
6. [Limitations](#6-limitations)
7. [Evaluation](#7-evaluation)
8. [Folder structure](#8-folder-structure)
9. [How to run](#9-how-to-run)
10. [How to work on this repo](#10-how-to-work-on-this-repo-please-read)
11. [Important dates](#11-important-dates)

---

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
| Yazid  | [YazidYaakub](https://github.com/YazidYaakub) | Project Leader     | Issues, board, README                                                  |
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
4. Send the question and retrieved FAQ pairs to OpenRouter. When chat context clarifies the question, include the clarification. The raw listings stay local.

Repository-wide raw-data privacy/sanitisation sign-off remains to be confirmed with the data owners before public release. FAQ-only context selection does not replace that check.


## 5. How it works (architecture)

The backend retrieves FAQ rows, asks OpenRouter for a reply, and checks each citation before Gradio displays it. [Component diagram and request flow](docs/architecture.md)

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
    P --> A["OpenRouter returns reply and source_ids as JSON"]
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
| Retrieval, prompts, source checks and error handling | `src/chatbot.py` |
| OpenRouter API request and response handling | `src/openrouter_api.py` |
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
| Generation model | `nvidia/nemotron-3.5-super-vl:free` in `src/openrouter_api.py` |
| Integration | HTTPX POST to OpenRouter’s `/api/v1/chat/completions` |
| API credential | `OPENROUTER_API_KEY` from the project-root `.env` or the process environment |
| Request timeout | 30 seconds per HTTPX network operation |
| Attempts | One API call per question that reaches generation |
| Output | Strict JSON schema with a text `reply` and a list of integer `source_ids` |
| Temperature, thinking and output-token limits | Not explicitly set; provider defaults apply |
| Embedding model | `sentence-transformers/all-MiniLM-L6-v2` on CPU |
| Similarity | Cosine similarity over normalised embeddings |
| Retrieval size | Top 3, capped at the FAQ count |

## 6. Limitations

- **Snapshot data.** Prices and listings come from datasets collected at one point in time. They are not live and may be out of date.
- **FAQ coverage.** Answers depend on the 54 curated FAQ pairs. Facts present only in raw datasets are unavailable to the answering pipeline.
- **Approximate counts.** Some counts depend on how a place name is matched in the raw data (e.g. area name vs full address), so a different filter can give a slightly different number.
- **Retrieval mistakes.** If the closest FAQ question is the wrong one, the answer will be wrong or the bot will refuse. Similar place names can be confused.
- **English-focused retrieval.** The selected MiniLM model is intended for English text; Malay retrieval/answer quality has not been evaluated.
- **Short conversation context.** OpenRouter can use the last four messages in the current chat to clarify a follow-up before FAQ search. This takes one additional request when recent context is available. If clarification fails, the app asks for the full question in a new chat.
- **Service access.** Answers require an OpenRouter key, network access and available model quota. If the request fails, the UI displays an error without sources.

## 7. Evaluation

On 4 December 2026, 10 chatbot test cases were run on `nvidia/nemotron-3.5-super-vl:free`: **8/10 passed**. Intent accuracy, response relevance, context retention and task completion all passed. Both sentiment cases failed, and the UX peer review averaged 4/5. [Test cases](docs/test-cases.md)

On 26 November 2026 (MYT), Qaiyum ran 33 cases against the 54-pair FAQ using the previous model, `liquid/lfm-3-1.7b:free`. The app now uses `nvidia/nemotron-3.5-super-vl:free`. All 15 unsupported questions received the exact refusal. Of the 18 supported questions, 17 returned cited answers for review and one received a refusal. There were zero service errors. A revised prompt later passed targeted checks for cases 13 and 16. The full run used the earlier prompt. [Results and review notes](docs/evaluation.md)

The earlier Gemini run recorded 11 reviewed passes and 22 service errors. Its results are kept in [the Gemini log](tests/evaluation_results.csv).

### Offline regression suite

All 28 offline tests passed, including a check that the evaluator defaults to the OpenRouter log. The tests mock OpenRouter HTTP calls.

After installing dependencies, run the complete offline suite without API calls or embedding downloads:

```bash
uv run python -m unittest discover -s tests -p 'test_*.py' -v
```

Validate the question CSV without calling the backend:

```bash
uv run python tests/run_tests.py
```

The full evaluation makes up to 33 live requests and writes to the OpenRouter log by default. Use `--output` to choose another results file.

```bash
uv run python tests/run_tests.py --run --start 1 --limit 33 --phase evaluation
```

The runner appends one row per attempt and waits 15 seconds between cases. It records the run ID, model and backend fingerprint. Review cited answers against the expected facts and FAQ text. [OpenRouter log](tests/evaluation_openrouter.csv)

## 8. Folder structure

| Folder | What goes inside | Owner |
|--------|------------------|-------|
| `data/` | `faq.csv` (the chatbot's knowledge) and the raw source datasets | Domain Specialist |
| `src/` | The chatbot "brain": loading the FAQ, finding similar questions, the system prompt, calling OpenRouter | Backend Developer |
| `app/` | The user interface (chat window) | Frontend Developer |
| `tests/` | Test questions with expected answers, plus a script that checks them | Domain Specialist + Leader |
| `docs/` | Architecture, evaluation report, test cases and presentation slides | Everyone |

## 9. How to run

Install [uv](https://docs.astral.sh/uv/) and create an [OpenRouter API key](https://openrouter.ai/settings/keys).

1. Clone the project.

   ```bash
   git clone https://github.com/YazidYaakub/csc649-group02-smart-property-chatbot.git
   cd csc649-group02-smart-property-chatbot
   ```

2. For a fresh checkout, copy `.env.example` to `.env`. On macOS or Linux, run `cp .env.example .env`. On Windows, run `copy .env.example .env`. If you already have a `.env`, edit it directly. Set `OPENROUTER_API_KEY` to your own key.
3. Install the dependencies and start Gradio.

   ```bash
   uv sync
   uv run app/app.py
   ```

Open the local URL printed in Terminal. The first question may take longer while MiniLM loads. Later questions reuse the FAQ index. Restart the app after editing the FAQ or backend.

To save chat messages, cited FAQ questions, and request timing to `app.log`, start the app with this command on macOS or Linux. Each turn has an ID shared by its question, backend activity, and reply.

```bash
uv run python -u app/app.py 2>&1 | tee -a app.log
```

### Deployment (Hugging Face Space)

The live demo is at [huggingface.co/spaces/yazidyaakub/kv-property-chatbot](https://huggingface.co/spaces/yazidyaakub/kv-property-chatbot).

Every merge to `main` runs `.github/workflows/deploy-space.yml`. It runs the offline test suite and, if it passes, uploads `src/`, `app/app.py`, `data/faq.csv` and the files in `deploy/space/` to the Space. You can also start it by hand from the repository's Actions tab.

- `deploy/space/app.py` adds the ZeroGPU setup the free Space hardware needs, then runs `app/app.py` unchanged.
- `deploy/space/requirements.txt` is the Space's own short dependency list. Do not list `gradio`, `spaces` or `torch` there. If you add a library to the app, add it here too.
- The workflow needs a write-access Hugging Face token saved as the `HF_TOKEN` repository secret. The OpenRouter key is a separate secret stored in the Space settings.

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
| `feat/` | add something new | `feat/openrouter-integration`, `feat/example-questions` |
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
