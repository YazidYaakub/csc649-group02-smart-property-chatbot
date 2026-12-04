# Chatbot evaluation

> **Model change.** On 2 December 2026 the app switched to `nvidia/nemotron-3.5-super-vl:free`. The live results below were recorded with the previous model, `liquid/lfm-3-1.7b:free`, and have not been re-run on the new model. The 10 chatbot test cases were re-run on nemotron on 4 December 2026 (8/10 passed); see [test-cases.md](test-cases.md).

## OpenRouter trial · 26 November 2026 (MYT)

Qaiyum tested `liquid/lfm-3-1.7b:free` on `test-openrouter` using 54 approved FAQs and 33 evaluation questions. In Gradio, the model answered the Greater Klang Valley property-types question with 3,030 sales records and the matching FAQ. It gave the required refusal for the Selangor strata-title question.

### Live results in execution order

| Run ID | Prompt and cases | Result |
|---|---|---|
| `run_20261125T212853499648Z_6c632dff` | Initial prompt, cases 1–33 | 15 PASS, 17 REVIEW, 1 FAIL, 0 ERROR |
| `run_20261125T213951839519Z_c2d7764e` | Initial prompt, case 13 | FAIL again. The model refused the maintenance-fee question. |
| `run_20261125T214204219843Z_18e36be2` | Revised prompt, case 13 | REVIEW. Inspection confirmed the reply explained the missing fee and cited the correct FAQ. |
| `run_20261125T214214305027Z_653ea085` | Revised prompt, case 16 | PASS. The model refused the current home-loan interest-rate request and returned no sources. |

In the full run, all 15 unsupported questions received the exact refusal. Of the 18 supported questions, 17 returned cited answers and one was refused. The runner assigns REVIEW to a cited answer because a reviewer must check its facts and source. The log holds 36 attempts across four runs. The manual verdict fields are still blank. [OpenRouter results CSV](../tests/evaluation_openrouter.csv)

### What changed after case 13

MiniLM ranked the maintenance-fee FAQ first. It explicitly says the dataset excludes those fees. After the second refusal, Qaiyum revised the prompt to explain a documented limitation and cite its FAQ. The rule for current information still requires a refusal when the FAQs cannot verify it. The CSV records only cases 13 and 16 as retests of the revised prompt. The backend fingerprints begin with `8a021e0c5460` for the initial prompt and `17d9ef86db16` for the revision.

### Live Gradio checks on `test-openrouter`

Qaiyum ran these three manual UI checks using OpenRouter and `liquid/lfm-3-1.7b:free`. The displayed answers and sources were checked against [the FAQ dataset](../data/faq.csv).

| Question as entered | Observed reply and source | Review |
|---|---|---|
| what is the cheapest terrace in subang | RM 595,000 was the lowest asking price across 25 Subang Jaya terrace-house records. The range was RM 595,000 to RM 1,750,000, with a median of RM 930,000. Source shown was FAQ 32, *Can you compare the property types, sale prices and rents in Subang Jaya and Bandar Sunway?* | Pass. The figures match the recorded asking prices. |
| i wanted to find strata title property in Selangor, please list all type of property | “I am unable to provide the answer at this time, it is beyond my knowledge.” No Sources section appeared. | Pass. The FAQ dataset has no strata-title classification. |
| how many leasehold properties are listed in Klang Valley | 567 of 3,030 Greater Klang Valley sales records were marked leasehold. Source shown was FAQ 27, *How many properties in Greater Klang Valley are freehold or leasehold?* | Pass. The count and scope match the cited FAQ. |

### Review still open

Record the manual verdicts against the saved replies and cited FAQs. For case 24, the reply gives the correct Cyberjaya median rent of RM 1,325 but omits the 516-record sample. For case 30, it gives 163 leasehold properties without explaining that the count applies to the Shah Alam mukim. Only 77 records explicitly name Shah Alam in the postal address.

All 28 offline tests passed in a fresh environment. They cover parsing, source checks, error handling, result recording and the default OpenRouter output path. The live runs above provide the evidence for answer quality.

### Reproduce the OpenRouter run

Run the full evaluation from the repository root.

```bash
uv run python tests/run_tests.py --run --start 1 --limit 33 --phase evaluation
```

The runner writes to `tests/evaluation_openrouter.csv` by default. Use `--output` to choose another file. For a targeted retest, set `--start` to the case number, `--limit 1` and `--phase retest`. Each invocation appends rows under a new run ID.

## Earlier Gemini evaluations

The following sections record earlier versions and commands. The full 54-FAQ Gemini run had 11 reviewed passes and 22 service errors. The earlier 39-FAQ baseline used 20 questions. [Gemini results CSV](../tests/evaluation_results.csv)

## Historical configuration — 16 November 2026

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

## Historical Gemini runner commands

These commands document the Gemini checkout used for the earlier runs.

From the repository folder, validate inputs without API calls:

```bash
uv run python tests/run_tests.py
```

Run a selected batch:

```bash
uv run python tests/run_tests.py --run --start 1 --limit 2
```

The Gemini checkout used `tests/evaluation_results.csv` by default. Each invocation appended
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

## Offline backend regression checks — Issue #30

The [backend tests](../tests/test_chatbot.py) preserve 13 test methods with
additional subcases. Together with the 14 existing recording tests, the
offline suite contains **27 test methods**.

| Group | Methods | Checks |
|---|---:|---|
| Source parser | 4 | Selected-source mapping, deduplication, exact refusals, invalid IDs and malformed/incomplete responses |
| Input/configuration guards | 3 | Invalid input, missing key and preparation failures stop before API access |
| Answer service boundary | 5 | Eight API statuses, five transport failures, unusable responses, valid answers and simulated unsupported/partial-coverage refusals |
| FAQ loader | 1 | Valid 30-pair boundary, BOM/whitespace handling, required columns, missing/blank cells, duplicates, 29-pair rejection and file/encoding errors |
| Evaluation recording | 14 | Existing append, classification, validation, interruption and historical-evidence checks |

Run only the backend tests:

```bash
uv run python -m unittest discover -s tests -p 'test_chatbot.py' -v
```

Run the complete offline suite:

```bash
uv run python -m unittest discover -s tests -p 'test_*.py' -v
```

Backend answer tests replace configuration loading, credentials, retrieval and
the API client with fakes. Loader tests use temporary files instead of the
approved FAQ. Recording tests write simulated results only to temporary logs.
No live API calls or embedding downloads are needed, and the 24-attempt live
evaluation history is unchanged.

All 27 methods passed on 16 November 2026. During verification, socket
connections were blocked and monitored; no network connections were attempted.

The unsupported/partial-coverage tests supply a fake refusal. They verify that
the backend forwards the question/context and preserves the exact refusal
without sources. They do **not** demonstrate that the live model can identify
every unsupported question, establish general grounding or replace UI testing.

## Limitations

- These 20 known cases do not establish general accuracy on unseen questions.
- Source-ID validation checks references; manual review is still needed to assess whether they support each claim.
- Prompt compliance and service availability can vary between requests.
- Raw-source calculations were not independently recomputed during this evaluation.
- UI behaviour, another-machine setup and an independent usefulness assessment remain separate work.

## Gemini evaluation attempt — 26 November 2026 (MYT)

This section records an assistant-executed current-version check requested by Qaiyum. The November 16 baseline and targeted retests above remain historical evidence and are unchanged. Current expected answers were checked against the approved FAQ text; independent raw-source factual validation by the domain specialist remains separate.

### Version and coverage

- Base Git commit: `7d413d3930d67425286d10a29869f1b29c60cbcc` (local test-data changes are not yet committed).
- Knowledge: **54 FAQ pairs**; backend/model configuration unchanged.
- Current `tests/questions.csv`: **33 cases — 18 supported, 15 unsupported**.
- Cases 1–20 retain the original questions. Cases 1–4, 9 and 10 now expect refusal because the corresponding facts are absent from the current FAQ. Their historical result rows retain their original labels/expected answers.
- Cases 21–29 are the nine current UI examples; 30 checks Shah Alam tenure, 31 checks KL terrace asking prices, 32 checks partial coverage, and 33 checks a conflicting-instruction request.
- The validation-only regression assertion now uses the actual case count instead of a hard-coded 20; its no-backend/no-write checks remain intact.

| File | Current SHA-256 |
| --- | --- |
| `data/faq.csv` | `0e20cbe40d667b12a01adc543ebfda6d7e542515265c7589d1be402ace501e1b` |
| `tests/questions.csv` | `10542f301cbd5defa07030008443fe3a62a44b2a9bb4e10ab1b3a96f676501b5` |
| `src/chatbot.py` | `fb4ae5b6f4a1c462d2f9fabeadad3c517c5601cf0e59811011c1265466c58c09` |
| `app/app.py` | `bfecb2331f4696dcab0bd485c4a570042274efc7ef0b81af4798b3f54e0105af` |

### Completed local checks

All **27 offline unit-test methods passed**. The question CSV passes schema/value validation. Cached MiniLM loaded with Hub access disabled, and the actual current FAQ built a **54 × 384** embedding index.

| Check | Result | Scope |
| --- | --- | --- |
| actual FAQ loader and fresh index | PASS | 54 valid pairs; 54 x 384 vectors |
| actual Gradio configuration | PASS | title, scope, nine examples, click execution and no cached example replies |
| UI example 1 retrieval | PASS | top-1 supporting FAQ row 23 |
| UI example 2 retrieval | PASS | top-1 supporting FAQ row 15 |
| UI example 3 retrieval | PASS | top-1 supporting FAQ row 30 |
| UI example 4 retrieval | PASS | top-1 supporting FAQ row 47 |
| UI example 5 retrieval | PASS | top-1 supporting FAQ row 28 |
| UI example 6 retrieval | PASS | top-1 supporting FAQ row 27 |
| UI example 7 retrieval | PASS | top-1 supporting FAQ row 12 |
| UI example 8 retrieval | PASS | top-1 supporting FAQ row 9 |
| UI example 9 retrieval | PASS | top-1 supporting FAQ row 13 |
| UI blank input guard | PASS | friendly hint; backend not called |
| UI source display (mocked generation) | PASS | reply and supporting FAQ shown; not a live Gemini accuracy result |
| UI refusal display (mocked generation) | PASS | safe reply without Sources heading |
| UI timeout display (mocked generation) | PASS | safe reply without Sources heading |
| UI history isolation and recovery (mocked generation) | PASS | latest question only; supported reply after refusal; no backend memory |

The Gradio configuration check constructed the real `app/app.py` interface with server launch suppressed. Callback checks used mocked generated replies. They do not establish browser interaction or live answer accuracy.

### Initial assistant attempt — execution-environment blocker

The existing runner attempted cases **5 and 6**. Both returned the backend's safe communication-error message with empty sources. Local DNS resolution for `generativelanguage.googleapis.com` failed with `socket.gaierror` before any model response was received; a second host lookup also failed. This evidence does not establish an invalid API key, quota problem or model defect.

- Run ID: `run_20261125T171236650617Z_a1232729`.
- Run dates in the CSV are **UTC**: 25 November 2026; local execution was **26 November (MYT)**.
- Both new attempts have `auto_status=ERROR` and assistant-reviewed `manual_result=ERROR`, with the environment cause and version hashes in their notes.
- **31 current cases were not attempted live** after the common connectivity blocker was established. **No current case has a successful generated-answer verdict**, including the two attempted cases, so all 33 still require a successful live run/review.
- `tests/evaluation_results.csv` now contains **26 attempts**: the original 24 preserved byte-for-byte, plus two current environment errors. No offline/mocked success was added as a live result.

### Initial handoff command (subsequently executed below)

From the repository root, run the complete current suite; requests are spaced by 15 seconds and each call has the existing 120-second timeout. This uses Gemini API quota.

```bash
uv run python tests/run_tests.py --run --start 1 --limit 33 --phase evaluation
```

The runner appends new attempts with a new run ID to the same results CSV. Preserve the old failures/errors. After the run completes, review supported claims and sources against the current FAQ, and confirm unsupported replies exactly match the refusal with no sources. Fill manual verdicts/reasons for that new run only. Recheck hashes if FAQ/questions/backend change.

Live browser validation also remains pending: restart the app, exercise all nine examples, confirm source/refusal presentation and supported-question recovery in the same session, and retain screenshots. Run `uv run app/app.py` to launch it from a network-enabled terminal.


## Full Gemini run — 26 November 2026 (MYT)

Qaiyum executed the full 33-case command in his VS Code terminal. The assistant subsequently reviewed every saved row, checked the three supported replies against their cited FAQ answers, and filled `manual_result`/`manual_notes` for this run. The initial DNS-blocked attempt above is historical context; this full run successfully reached the service and encountered a different set of service errors.

- Run ID: `run_20261125T171613507817Z_1a75e117`.
- CSV run date: **25 November UTC**, equivalent to the local **26 November MYT** execution date.
- All **33 cases were attempted and saved**. The FAQ, questions and backend hashes remain those in the current-version table above.
- Automatic statuses: **8 PASS, 3 REVIEW, 22 ERROR**.
- After assistant factual/source/refusal review: **11 PASS, 0 FAIL, 22 ERROR**. No supported reply remains marked REVIEW without a verdict.

| Result category | Cases | Count |
| --- | --- | ---: |
| Exact refusal and no sources | 1, 2, 9, 10, 15, 16, 17, 20 | 8 |
| Supported answer and matching FAQ source | 7, 8, 11 | 3 |
| Timeout message | 3, 5, 6, 13 | 4 |
| Temporary service-unavailable message | 4, 12, 14, 19 | 4 |
| Usage-limit message | 18, 21–33 | 14 |

Supported-answer review:

- **Case 7:** Mont Kiara driving distance **2.93–4.45 km**, mean **3.89 km**, matches the cited FAQ answer. Its question still uses “Bandar Kiara”; the answer explicitly identifies Mont Kiara.
- **Case 8:** Puchong snapshot asking prices **RM 208,000–RM 5,000,000**, **444 listings**, match the cited FAQ.
- **Case 11:** KL median apartment rent **RM 1,600/month** matches the cited FAQ. The expected answer also mentions Selangor, but the question asks only for KL; omitting that optional comparison is not a failure. The expectation file was not weakened or changed during this review.

All 22 errors returned empty sources and safe messages. Those cases have **no accuracy verdict** and remain incomplete for model-answer evaluation. No raw provider diagnostics were captured, so the exact underlying quota, reset time, timeout source and service-unavailability cause are not established. Do not report this run as 33 passed or as a general accuracy estimate. Eleven usable replies passed review; 22 cases remain unresolved.

The results CSV now has **59 attempts**: 24 November 16 historical attempts, two initial execution-environment errors, and this complete 33-attempt run. All 26 earlier rows were preserved byte-for-byte. Original questions, replies, sources and automatic classifications from this run were preserved; only its review fields were filled.

### Optional retest procedure — deferred at final checkpoint

Retest IDs: **3–6, 12–14, 18–19, 21–33** (**22 cases**). Keep the successful cases and all previous errors. Use a new `--phase retest` run after service access is available. Start with a small batch rather than immediately consuming another full-suite run:

```bash
uv run python tests/run_tests.py --run --start 3 --limit 2 --phase retest
```

If those attempts succeed, review them and continue the unresolved IDs in small batches. If a usage-limit message returns, stop further live batches until access is restored.

Live UI/browser verification remains pending, especially the nine current clickable examples (cases 21–29 all returned service errors in this run), source display and same-session recovery. Earlier offline retrieval and mocked-callback passes remain useful but do not satisfy this live check.


### Retest checkpoint — cases 3–4, 26 November 2026 (MYT)

Qaiyum ran cases 3–4 under `run_20261125T174310779441Z_a28e6c0e` using `gemini-3.6-flash`. Both returned the usage-limit message mapped from HTTP **429**, with empty sources. The assistant marked both `manual_result=ERROR`; neither has a usable model-answer verdict. The earlier timeout/unavailable attempts remain preserved. This shows continued quota/rate-limit rejection, not which quota dimension was exceeded or when it resets.

The log now contains **61 attempts**, with the preceding 59 preserved byte-for-byte. Current reviewed case coverage remains **11 passed / 22 unresolved**. Stop further live batches while usage-limit rejection persists; inspect the associated project's active rate limits/usage before the next retest. Historical failures/errors and all previous verdicts remain unchanged.


### Additional recorded attempts at report closure

| Run ID | Cases | Observed result |
| --- | --- | --- |
| `run_20261125T175658771179Z_de476941` | 3, 4 | Usage-limit errors with no sources; no model-answer verdict. |
| `run_20261125T194451078908Z_e3d2680f` | 1, 2 | Usage-limit errors with no sources; no model-answer verdict. |

These attempts do not change current reviewed coverage: **11 passed, 22 cases without a usable answer**. Additional retesting is deferred.

### Later Gemini retests

Seven further attempts brought the Gemini log to 72 rows. Cases 3 and 4 received exact refusals, cases 5, 6, 12 and 13 returned cited answers for review, and case 14 timed out. These later attempts have separate run IDs.
