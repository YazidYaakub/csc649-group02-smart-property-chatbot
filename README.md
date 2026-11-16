# Smart Property Chatbot

A domain-specific chatbot for answering questions about Malaysian property information using Retrieval-Augmented Generation (RAG).

Developed by **Group 02** for **CSC649 — Special Topics in Computer Science** (NBCS2309A)

> **Status: In development.**

## 1. Purpose

Property datasets contain information which is difficult to explore and understand. This project aims to provide a conversational interface to a curated set of property questions and answers.

## 2. Scope
### Coverage
For the first release, the chatbot will:

- Answer property questions supported by the approved Q&A dataset.
- Retrieve relevant Q&A pairs when users phrase questions differently.
- Generate a concise answer grounded in the retrieved information.
- Display the Q&A records used as sources.
- Decline questions that the available knowledge cannot answer.

### Boundaries

This is a **property FAQ assistant**. The chatbot **does not provide**:

- Live property availability or continuously updated prices.
- Price predictions or guaranteed investment returns.
- Personalised legal, financial, or mortgage advice.
- Answers unsupported by the approved dataset.

> [!NOTE]
> All prices, counts and property details are based on a dataset snapshot and do not reflect verified current market conditions.

When a question is outside the dataset, the chatbot replies with exactly:

> *"I am unable to provide the answer at this time, it is beyond my knowledge."*

## 3. Team and responsibilities

| Member | GitHub account                                | Role               | Main responsibilities                                                  |
| ------ | --------------------------------------------- | ------------------ | ---------------------------------------------------------------------- |
| Yazid  | [YazidYaakub](https://github.com/YazidYaakub) | Project Leader     | Issues, board, coordination, README, integration, submission           |
| Zubair | [ZubairAzimm](https://github.com/ZubairAzimm) | Domain Specialist  | Dataset preparation, source documentation, expected answers            |
| Qaiyum | [qai94](https://github.com/qai94)             | Backend Developer  | Data validation, retrieval, model integration, prompts, error handling |
| Syafiq | [mohdsyafiq](https://github.com/mohdsyafiq)   | Frontend Developer | Chat interface, guidance, examples, source presentation                |

## 4. Dataset

The chatbot's knowledge is **`data/faq.csv`**: 39 question and answer pairs about Malaysian residential property (columns: `Question`, `Answer`, UTF-8).

The Q&A pairs were written by the Domain Specialist from three public Kaggle datasets, kept in `data/`:

| File | What it contains | Rows | Source |
|------|------------------|------|--------|
| `Malaysia_property_data.csv` | Property listings for sale: price, property type, tenure, furnishing, location and nearby amenities | 7,353 | [Malaysia Residential Real Estate](https://www.kaggle.com/datasets/octopus69/malaysia-residential-real-estate) |
| `mudah-apartment-kl-selangor.csv` | Apartment and condominium rental listings in Kuala Lumpur and Selangor | 19,991 | [Rent Pricing Kuala Lumpur, Malaysia](https://www.kaggle.com/datasets/ariewijaya/rent-pricing-kuala-lumpur-malaysi) |
| `malaysia_house_price_data_2025.csv` | Median price, price per sq ft and number of transactions per township (2025) | 2,000 | [House Prices in Malaysia 2025](https://www.kaggle.com/datasets/lyhatt/house-prices-in-malaysia-2025) |

Numbers in the answers (prices, counts, distances) were calculated from these files and spot-checked against them.

`tests/questions.csv` contains 20 test questions with expected answers: 13 in-scope questions phrased differently from the FAQ, and 7 out-of-scope questions the chatbot should refuse.

## 5. How it works (architecture)

```mermaid
flowchart LR
    subgraph IDX["Indexing (once, at start-up)"]
        A["data/faq.csv<br/>39 Q&A pairs"] --> B["Load and validate<br/>load_faq()"]
        B --> C["Embed each Question<br/>all-MiniLM-L6-v2"]
        C --> D[("FAQ embeddings<br/>in memory")]
    end
    subgraph ANS["Answering (every question)"]
        Q["User question<br/>(Gradio chat page)"] --> E["Embed question"]
        E --> F["Retrieve top-3<br/>most similar Q&As"]
        D --> F
        F --> G["Prompt = system prompt<br/>+ retrieved Q&As + question"]
        G --> H["Gemini"]
        H --> R["Answer + sources<br/>or refusal message"]
    end
```

| Step | What happens | Where |
|------|--------------|-------|
| 1. Load | Read `data/faq.csv` and check columns, encoding, empty cells and the 30-row minimum | `src/data_loader.py` |
| 2. Embed | Turn every FAQ question into a list of numbers (an embedding) with the `all-MiniLM-L6-v2` sentence-transformers model. Done once when the app starts. | `src/chatbot.py` |
| 3. Retrieve | Embed the user's question and find the 3 FAQ questions with the closest meaning (cosine similarity) | `src/chatbot.py` |
| 4. Prompt | Combine the system prompt, the 3 retrieved Q&A pairs and the user's question | `src/chatbot.py` |
| 5. Generate | Gemini writes a short answer using **only** the retrieved Q&As, or returns the refusal message | `src/chatbot.py` |
| 6. Display | The chat page shows the answer and the FAQ questions used as sources | `app/app.py` |

The app only talks to the chatbot through one function, `answer(question) -> (reply, sources)`.

> ⚠️ **Do not change** the name, inputs or outputs of `answer(question) -> (reply, sources)` in `src/chatbot.py`. Everyone's code depends on it.

### Why there's no "chunking" step
The Week 5 RAG pipeline splits long documents into chunks before embedding. Our dataset is a Q&A CSV, so **each Q&A pair is already one chunk** ("Project RAG with a Q&A CSV" slide). Turning the raw property datasets into short Q&A pairs during data preparation replaces the chunking step.

## 6. Limitations

- **Snapshot data.** Prices and listings come from datasets collected at one point in time. They are not live and may be out of date.
- **Only what is in the FAQ.** The chatbot can only answer the 39 Q&A topics. Questions that the raw datasets could answer, but that are not in `faq.csv`, are refused.
- **Approximate counts.** Some counts depend on how a place name is matched in the raw data (e.g. area name vs full address), so a different filter can give a slightly different number.
- **Retrieval mistakes.** If the closest FAQ question is the wrong one, the answer will be wrong or the bot will refuse. Similar place names can be confused.
- **English only.** The embedding model is trained on English, so questions in Malay may not find the right Q&A.
- **No conversation memory.** Each question is answered on its own; follow-up questions like "what about Penang?" are not linked to the previous question.
- **Needs internet and a Gemini API key.** The free Gemini tier has rate limits, so many questions in a short time may return a "please try again" message.

## 7. Evaluation

The 16 November 2026 baseline covered 20 questions: **19 passed and 1 failed**
after factual, source and refusal review. A prompt clarification was followed
by successful targeted retests of cases 13 and 16, with two intervening
usage-limit errors retained as evidence. This is **not a fresh 20/20 run** of
the revised prompt.

See the [evaluation report](docs/evaluation.md) for configuration, findings,
limitations and test commands. The [consolidated results](tests/evaluation_results.csv)
preserve all 24 historical attempts and separate automatic checks from manual
verdicts. Future runs append under unique run IDs.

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

Open the link it prints (usually http://127.0.0.1:7860). The first start also downloads the embedding model, so it takes a minute.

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

| When | What |
|------|------|
| Week 5 | Pick and register our domain |
| **By 8 Nov** | Add lecturer (**tengkuzatul**) to the repo |
| 23–29 Nov | Submission |
| 30 Nov – 6 Dec | Presentation |
