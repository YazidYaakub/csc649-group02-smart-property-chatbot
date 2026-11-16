"""Validate evaluation questions and append identified chatbot test attempts."""

import argparse
import csv
import hashlib
import json
import sys
import time
import uuid
from collections.abc import Callable
from datetime import date, datetime, timezone
from pathlib import Path

# locate test data independently of cd
PROJECT_ROOT = Path(__file__).resolve().parent.parent
QUESTIONS_PATH = PROJECT_ROOT / "tests" / "questions.csv"
RESULTS_PATH = PROJECT_ROOT / "tests" / "evaluation_results.csv"
PHASES = ("baseline", "retest", "evaluation")
METADATA_FIELDS = ["run_id", "phase", "run_date", "model", "backend_sha256"]
CASE_FIELDS = ["case_id", "question", "expected_answer", "in_scope"]
ORIGINAL_FIELDS = CASE_FIELDS + [
    "reply", "sources", "auto_status", "reason", "manual_result", "manual_notes",
]
RESULT_FIELDS = METADATA_FIELDS + ORIGINAL_FIELDS


def load_cases() -> list[dict[str, str]]:
    # require agreed test-data columns
    required = {"question", "expected_answer", "in_scope"}
    cases = []

    with QUESTIONS_PATH.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = required - set(reader.fieldnames or [])

        if missing:
            raise ValueError(
                f"Missing test columns: {', '.join(sorted(missing))}"
            )

        for case_id, row in enumerate(reader, start=1):
            # reject extra CSV fields in case of typo
            if None in row:
                raise ValueError(f"Test case {case_id} has extra CSV fields.")

            question = (row.get("question") or "").strip()
            expected = (row.get("expected_answer") or "").strip()
            in_scope = (row.get("in_scope") or "").strip().lower()

            if not question or not expected:
                raise ValueError(
                    f"Test case {case_id} has a missing question or answer."
                )

            if in_scope not in {"yes", "no"}:
                raise ValueError(
                    f"Test case {case_id}: in_scope must be yes or no."
                )

            cases.append({
                "case_id": str(case_id),
                "question": question,
                "expected_answer": expected,
                "in_scope": in_scope,
            })

    if not cases:
        raise ValueError("The test dataset contains no questions.")

    return cases


def classify_result(
    in_scope: str,
    reply: str,
    sources: list[str],
    refusal: str,
) -> tuple[str, str]:
    # check the backend returned usable reply & source type
    if (
        not isinstance(reply, str)
        or not reply.strip()
        or not isinstance(sources, list)
        or any(not isinstance(source, str) for source in sources)
    ):
        return "ERROR", "Invalid backend response format."

    reply = reply.strip()

    # check refusal wording & source behaviour
    if reply == refusal:
        if sources:
            return "FAIL", "Refusal incorrectly includes sources."
        if in_scope == "no":
            return "PASS", "Exact refusal returned without sources."
        return "FAIL", "Supported question was refused."

    # current backend returns no sources for service/setup failures
    if not sources:
        return "ERROR", "Non-refusal reply without sources; inspect service or setup."

    if in_scope == "no":
        return "FAIL", "Unsupported question was answered."

    # supported answers require comparison with the expected facts
    return "REVIEW", "Check expected facts and supporting FAQ sources."


def make_run_metadata(
    model: str = "unspecified", phase: str = "evaluation",
) -> dict[str, str]:
    # identify the invocation without importing the AI backend
    now = datetime.now(timezone.utc)
    return {
        "run_id": f"run_{now:%Y%m%dT%H%M%S%fZ}_{uuid.uuid4().hex[:8]}",
        "phase": phase,
        "run_date": now.date().isoformat(),
        "model": model,
        "backend_sha256": hashlib.sha256(
            (PROJECT_ROOT / "src" / "chatbot.py").read_bytes()
        ).hexdigest(),
    }


def validate_metadata(metadata: dict[str, str]) -> None:
    if set(metadata) != set(METADATA_FIELDS) or any(
        not isinstance(value, str) or not value.strip()
        for value in metadata.values()
    ):
        raise ValueError("Missing or invalid run metadata.")
    if metadata["phase"] not in PHASES:
        raise ValueError("Invalid evaluation phase.")
    if date.fromisoformat(metadata["run_date"]).isoformat() != metadata["run_date"]:
        raise ValueError("Run dates must use YYYY-MM-DD.")
    fingerprint = metadata["backend_sha256"]
    if len(fingerprint) != 64 or any(
        character not in "0123456789abcdef" for character in fingerprint
    ):
        raise ValueError("Invalid backend SHA-256 fingerprint.")


def read_results(output_path: Path) -> list[dict[str, str]]:
    # reject incompatible or incomplete logs before any new backend call
    if not output_path.exists() or output_path.stat().st_size == 0:
        return []

    rows = []
    seen = set()
    runs = {}
    try:
        with output_path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle, strict=True)
            if reader.fieldnames != RESULT_FIELDS:
                raise ValueError("Results CSV header does not match the evaluation schema.")

            for number, row in enumerate(reader, start=2):
                if None in row or any(value is None for value in row.values()):
                    raise ValueError(f"Incomplete results record near line {number}.")
                metadata = {field: row[field] for field in METADATA_FIELDS}
                validate_metadata(metadata)
                if row["run_id"] in runs and runs[row["run_id"]] != metadata:
                    raise ValueError("Conflicting metadata within one run.")
                runs[row["run_id"]] = metadata
                if not row["case_id"].isdigit() or int(row["case_id"]) < 1:
                    raise ValueError("Invalid result case ID.")
                key = (row["run_id"], int(row["case_id"]))
                if key in seen:
                    raise ValueError("Duplicate run ID and case ID in results.")
                seen.add(key)
                if row["in_scope"] not in {"yes", "no"}:
                    raise ValueError("Invalid result scope value.")
                if not all(row[field].strip() for field in (
                    "question", "expected_answer", "reason",
                )):
                    raise ValueError("Missing result question, expected answer or reason.")
                if row["auto_status"] not in {"PASS", "FAIL", "REVIEW", "ERROR"}:
                    raise ValueError("Invalid automatic result status.")
                if row["manual_result"] not in {"", "PASS", "FAIL", "ERROR"}:
                    raise ValueError("Invalid manual result status.")
                if row["auto_status"] != "ERROR" and not row["reply"].strip():
                    raise ValueError("Missing reply for a completed result.")
                sources = json.loads(row["sources"])
                if not isinstance(sources, list) or any(
                    not isinstance(source, str) for source in sources
                ):
                    raise ValueError("Result sources must be a JSON list of strings.")
                rows.append(row)
    except (csv.Error, UnicodeError) as error:
        raise ValueError("Results CSV contains malformed CSV or invalid UTF-8.") from error
    return rows


def run_cases(
    cases: list[dict[str, str]],
    output_path: Path,
    answer_fn: Callable[[str], tuple[str, list[str]]],
    refusal: str,
    pause_seconds: float = 15.0,
    *,
    run_metadata: dict[str, str] | None = None,
) -> int:
    output_path = Path(output_path)
    if not output_path.parent.is_dir():
        raise ValueError("The output folder does not exist.")
    existing = read_results(output_path)
    metadata = dict(run_metadata) if run_metadata is not None else make_run_metadata()
    validate_metadata(metadata)
    if any(row["run_id"] == metadata["run_id"] for row in existing):
        raise ValueError("This run ID already exists; use a new invocation.")

    # check the whole batch before recording or calling the backend
    case_ids = set()
    for case in cases:
        if set(case) != set(CASE_FIELDS) or any(
            not isinstance(value, str) or not value.strip()
            for value in case.values()
        ):
            raise ValueError("Invalid evaluation case fields.")
        if not case["case_id"].isdigit() or int(case["case_id"]) < 1:
            raise ValueError("Invalid evaluation case ID.")
        case_id = int(case["case_id"])
        if case_id in case_ids or case["in_scope"] not in {"yes", "no"}:
            raise ValueError("Duplicate case ID or invalid scope in evaluation batch.")
        case_ids.add(case_id)

    recorded = 0
    if not cases:
        return recorded

    # allow one writer; preserve previous evidence and completed attempts
    needs_header = not output_path.exists() or output_path.stat().st_size == 0
    needs_newline = False
    if not needs_header:
        with output_path.open("rb") as handle:
            handle.seek(-1, 2)
            needs_newline = handle.read(1) != b"\n"

    with output_path.open("a", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=RESULT_FIELDS, lineterminator="\n")
        if needs_header:
            writer.writeheader()
        elif needs_newline:
            handle.write("\n")
        handle.flush()

        for position, case in enumerate(cases):
            # space requests when using the real backend
            if position and pause_seconds > 0:
                time.sleep(pause_seconds)

            try:
                reply, sources = answer_fn(case["question"])
                status, reason = classify_result(
                    case["in_scope"], reply, sources, refusal
                )
            except Exception:
                # keep unexpected errors from exposing internal details
                reply, sources = "", []
                status = "ERROR"
                reason = "Unexpected backend failure; inspect locally."

            # keep invalid backend values safe for CSV recording
            saved_reply = reply if isinstance(reply, str) else ""
            saved_sources = (
                sources
                if isinstance(sources, list)
                and all(isinstance(source, str) for source in sources)
                else []
            )

            writer.writerow({
                **metadata,
                **case,
                "reply": saved_reply,
                "sources": json.dumps(saved_sources, ensure_ascii=False),
                "auto_status": status,
                "reason": reason,
                "manual_result": "",
                "manual_notes": "",
            })

            # preserve completed results if later request interrupted
            handle.flush()
            recorded += 1
            print(f"Case {case['case_id']}: {status}")

    return recorded


def main() -> None:
    # validate inputs by default
    parser = argparse.ArgumentParser(
        description="Validate or run the chatbot evaluation questions."
    )
    parser.add_argument(
        "--run",
        action="store_true",
        help="Call the real chatbot and save results.",
    )
    parser.add_argument(
        "--start",
        type=int,
        default=1,
        help="First case number to run, starting from 1.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=2,
        help="Maximum number of cases to run.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=RESULTS_PATH,
        help="Append to this results CSV; defaults to tests/evaluation_results.csv.",
    )
    parser.add_argument(
        "--phase",
        choices=PHASES,
        default="evaluation",
        help="Label the new run; defaults to evaluation.",
    )
    args = parser.parse_args()

    cases = load_cases()
    supported = sum(case["in_scope"] == "yes" for case in cases)

    print(f"Test cases: {len(cases)}")
    print(f"In scope: {supported}")
    print(f"Out of scope: {len(cases) - supported}")
    print("PASS: Test CSV structure and required values are valid.")

    if not args.run:
        return

    # reject invalid batch settings before accessing backend
    if not 1 <= args.start <= len(cases):
        parser.error(f"--start must be between 1 and {len(cases)}.")
    if args.limit < 1:
        parser.error("--limit must be a positive integer.")

    selected = cases[args.start - 1:args.start - 1 + args.limit]

    output = args.output
    if not output.is_absolute():
        output = PROJECT_ROOT / output

    if not output.parent.is_dir():
        parser.error("The output folder does not exist.")
    try:
        read_results(output)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    # allow direct execution to import the project's backend
    sys.path.insert(0, str(PROJECT_ROOT))
    from src.chatbot import GEMINI_MODEL, REFUSAL, answer

    metadata = make_run_metadata(GEMINI_MODEL, args.phase)
    print(f"Model: {GEMINI_MODEL}")
    print(f"Run ID: {metadata['run_id']}")
    print(
        f"Running cases {selected[0]['case_id']} "
        f"to {selected[-1]['case_id']}."
    )

    recorded = run_cases(
        selected, output, answer, REFUSAL, run_metadata=metadata,
    )

    print(f"Recorded: {recorded}")
    print(f"Results saved: {output}")
    print("Review supported answers against the expected facts and sources.")


if __name__ == "__main__":
    main()
