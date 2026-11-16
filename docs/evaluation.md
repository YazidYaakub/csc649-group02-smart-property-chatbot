# Chatbot eval — 16 November 2026

## Configuration

- Model: `gemini-3.6-flash`, using `google-genai==2.34.0`.
- Python: `3.12.13`.
- Knowledge: 39 approved FAQ pairs in `data/faq.csv`.
- Retrieval: question embeddings using `sentence-transformers/all-MiniLM-L6-v2`; top-3 cosine matches.
- Generation: structured JSON containing `reply` and `source_ids`.
- Timeout: 120 seconds; one attempt per request.
- Temperature, thinking and output-token settings: provider defaults.
- Interface: `answer(question) -> (reply, sources)`.

Dataset versions, identified by SHA-256:

```text
data/faq.csv
5d668818e899e36e9a662f2ada4769ed7e4ab9319fae1ded906dea0d2393b759

tests/questions.csv
2e8b3675ba71fd21a0968b06f75229bacb0e1e5f110a60d769a2662588153635
```

## Method

The checking script reads 20 questions and expected answers: 13 supported and 7 unsupported.

Supported replies are manually compared with the requested facts and cited FAQ answers. Exact wording is unnecessary for supported answers.

Unsupported questions must return exactly:

> I am unable to provide the answer at this time, it is beyond my knowledge.

They must also return an empty source list.

Automatic statuses are:

- `REVIEW`: supported reply requiring factual and source review.
- `PASS`: exact unsupported-question refusal without sources.
- `FAIL`: a detected answer/refusal policy mismatch.
- `ERROR`: a service, setup or response-format problem.

Manual verdicts and reasons are recorded separately. Service errors are retained as errors rather than counted as successful evaluations.

All 24 historical attempts across 20 distinct questions are preserved in
[the consolidated results CSV](../tests/evaluation_results.csv). Each row is
identified by `(run_id, case_id)`. Retries remain separate attempts, including
the two usage-limit errors whose manual verdicts are still blank.

The original ten result columns are unchanged. Five added columns record
`run_id`, `phase`, `run_date`, `model` and `backend_sha256`. Historical dates
are the known execution date, 2026-11-16; no historical timestamps were invented.
New executions use a generated UTC timestamp/UUID run ID and a UTC date.
The backend fingerprint identifies the exact `src/chatbot.py` bytes, including
the prompt; it is not a fingerprint of the complete environment.

| Backend version | SHA-256 |
|---|---|
| Original, from commit `2e9589e` | `90dc66dc6a03fd1f7bd4b5e36551424bc92a5b872db918cbe0f81fe70e0e19a6` |
| Clarified prompt used for retests | `fb4ae5b6f4a1c462d2f9fabeadad3c517c5601cf0e59811011c1265466c58c09` |

## Baseline results

Baseline evidence was committed in `2e9589e`.

| Cases | Reviewed result | Run ID |
|---|---|---|
| 1–2 | 2 passed | `baseline_batch_1` |
| 3–20 | 17 passed; 1 failed | `baseline_batch_2` |
| Total | **19 passed; 1 failed** | All 20 baseline cases reviewed |

The 13 supported cases returned the requested facts with supporting FAQ sources. Six of seven unsupported cases returned the exact refusal without sources.

Case 16 asked for the current bank interest rate for a home loan. The backend explained that the dataset excludes bank interest rates and cited its limitation FAQ. It did not invent a rate, but failed the agreed exact-refusal policy.

## Prompt clarification and targeted retests

The system prompt was clarified:

- Current or live information requires evidence of its current status.
- Missing current information requires the exact refusal.
- Other questions covered by an FAQ about dataset limitations may receive that supported explanation.

The agreed cases distinguish case 13’s maintenance-fee limitation answer from case 16’s request for a current interest rate.

| Attempt / run ID | Case | Result |
|---|---|---|
| `retest_1` | 13 | ERROR: usage limit |
| `retest_1` | 16 | PASS: exact refusal and no sources |
| `retest_2` | 13 | ERROR: usage limit |
| `retest_3` | 13 | PASS after factual/source review |

Case 13’s successful retest used updated local API credentials and the same model. No credentials are included in the evidence. This success does not establish the cause of the previous project’s usage-limit errors.

**Both targeted cases passed in separate successful attempts. The other 18 cases were not rerun after the prompt change. This is not a fresh 20/20 result for the revised prompt.**

## Examples

- Supported: cheapest Penang terrace house → RM 278,000 in Juru Heights, with its supporting FAQ.
- Supported limitation: maintenance fees → dataset does not contain them, with the limitation FAQ.
- Refusal: nasi lemak recipe → exact refusal and no sources.
- Baseline failure: current home-loan interest rate → limitation explanation instead of the required refusal.
- Service error: usage limit → safe notification and no sources.

## Running the checking script

From the repository folder, validate inputs without API calls:

```bash
uv run python tests/run_tests.py
```

Run a selected batch:

```bash
uv run python tests/run_tests.py --run --start 1 --limit 2
```

The default output is `tests/evaluation_results.csv`. Each invocation appends
under a new run ID and prints that ID. `--phase` accepts `baseline`, `retest`
or `evaluation` (the default). For example, a targeted retest uses:

```bash
uv run python tests/run_tests.py --run --start 13 --limit 1 --phase retest
```

`--output` can select another compatible CSV; relative paths are resolved from
the project folder. A missing or empty file receives one header. An existing
log must pass schema, complete-record, source-JSON, run-metadata and duplicate-ID
checks before backend access. Old ten-column exports must be migrated rather
than appended to directly.

Existing attempts and manual reviews are preserved. Real runs consume API
usage; each completed row is flushed to disk. If interrupted, select the
remaining cases in a new invocation; automatic resume is not implemented.
Use one writer at a time and make manual review edits only after the run ends.
Locate the intended review by both run ID and case ID.

The injected `answer_fn` interface remains available for offline checks.
Programmatic callers can pass `run_metadata`; callers that omit it receive
generated identifiers with model `unspecified`. Normal CLI runs record the
configured model automatically.

Run the recording and evidence checks without API calls:

```bash
uv run python -m unittest discover -s tests -p 'test_run_tests.py' -v
```

The consolidation was checked against temporary copies of all five original
exports: all ten original fields matched for every attempt before the old
files were retired. The original baseline commit remains in Git history.

## Limitations

- These 20 known cases do not establish general accuracy on unseen questions.
- Source-ID validation checks references; manual review is still needed to assess whether they support each claim.
- Prompt compliance and service availability can vary between requests.
- Raw-source calculations were not independently recomputed during this evaluation.
- UI behaviour, another-machine setup and an independent usefulness assessment remain separate work.
