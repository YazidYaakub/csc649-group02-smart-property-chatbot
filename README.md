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


==🟡All prices, counts, and property details is based on dataset snapshot and does not reflect the verified current market conditions.==

## 3. Team and responsibilities

| Member | GitHub account                                | Role               | Main responsibilities                                                  |
| ------ | --------------------------------------------- | ------------------ | ---------------------------------------------------------------------- |
| Yazid  | [YazidYaakub](https://github.com/YazidYaakub) | Project Leader     | Issues, board, coordination, README, integration, submission           |
| Zubair | [ZubairAzimm](https://github.com/ZubairAzimm) | Domain Specialist  | Dataset preparation, source documentation, expected answers            |
| Qaiyum | [qai94](https://github.com/qai94)             | Backend Developer  | Data validation, retrieval, model integration, prompts, error handling |
| Syafiq | [mohdsyafiq](https://github.com/mohdsyafiq)   | Frontend Developer | Chat interface, guidance, examples, source presentation                |


## 4. Folder structure

| Folder | What goes inside | Owner |
|--------|------------------|-------|
| `data/` | Our Q&A CSV file (columns: `Question`, `Answer`, **at least 30 rows**) and a note saying where the data came from | Domain Specialist |
| `src/` | The chatbot "brain": finding similar questions, the system prompt, calling the AI model | Backend Developer |
| `app/` | The user interface (chat window) | Frontend Developer |
| `tests/` | Test questions with expected answers, plus a script that checks them | Domain Specialist + Leader |
| `docs/` | Architecture diagram, slides, meeting notes | Everyone |

### Starter files (placeholders, to be replaced)

| File | What it is now | What it should become |
|------|----------------|-----------------------|
| `src/chatbot.py` | `answer()` returns a fake reply | Real RAG: search `data/faq.csv` and ask Gemini |
| `app/app.py` | Basic chat page that already works | Nicer page: hints, example questions, sources |
| `data/faq.csv` | 3 example rows showing the format | 30+ real Q&A pairs from our domain |
| `tests/questions.csv` | 3 example test questions | ~20 questions incl. out-of-scope ones (bot should refuse) |

Look for `# TODO (your role)` comments in the code. Those are your tasks.

> ⚠️ **Do not change** the name, inputs or outputs of `answer(question) -> (reply, sources)` in `src/chatbot.py`. Everyone's code depends on it.

### Why there's no "chunking" step
Our dataset is a Q&A CSV, so **each Q&A row is already one chunk**. Long documents (web pages, PDFs) must be turned into Q&A pairs during data preparation.

## How to work on this repo (please read)

The lecturer checks our GitHub history, so **everyone must commit from their own account**.

### Rules
- ✅ **Commit from your own GitHub account**, not someone else's laptop
- ✅ **At least 10 meaningful commits each**, on **5+ different days**, across **3+ weeks**. Commit a little every week. Don't do it all on the last day.
- ✅ **One GitHub Issue per task.** Take an Issue, then work on it.
- ✅ **Every change gets its own new branch** (made from `main`), then a Pull Request (PR) back into `main`. A teammate must review it before it is merged.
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

# 3. Do your work, then save it
git add .
git commit -m "Add example questions to chat page (#12)"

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

## Important dates

| When | What |
|------|------|
| Week 5 | Pick and register our domain |
| **By 8 Nov** | Add lecturer (**tengkuzatul**) to the repo |
| 23–29 Nov | Submission |
| 30 Nov – 6 Dec | Presentation |

## How to run

We use **[uv](https://docs.astral.sh/uv/)** to manage Python and libraries. You don't need to install Python yourself; uv does it.

### First time only

```bash
# 1. Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh                        # Mac / Linux
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"   # Windows
#    then close and reopen your terminal

# 2. Download the project
git clone https://github.com/YazidYaakub/csc649-groupNN-rag-chatbot.git
cd csc649-groupNN-rag-chatbot

# 3. Add your Gemini API key
cp .env.example .env             # Windows: copy .env.example .env
#    then open .env and paste your key from https://ai.google.dev
```

### Every time

```bash
uv sync            # install / update libraries (the first run takes a few minutes)
uv run app/app.py  # start the chatbot
```

Open the link it prints (usually http://127.0.0.1:7860). For now it gives placeholder answers. That's expected.

### Adding a new library

```bash
uv add <library-name>     # e.g. uv add numpy
uv export --no-hashes --no-header --no-emit-project -o requirements.txt
```
Commit `pyproject.toml`, `uv.lock` **and** `requirements.txt` together.

> `requirements.txt` is **generated** by uv for anyone not using uv (`pip install -r requirements.txt`). Don't edit it by hand.
