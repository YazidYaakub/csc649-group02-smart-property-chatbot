"""Read and validate chatbot's evaluation questions.csv test dataset."""

import csv
from pathlib import Path
import json
import time
from collections.abc import Callable
import argparse
import sys

# locate test data independently of cd
PROJECT_ROOT = Path(__file__).resolve().parent.parent
QUESTIONS_PATH = PROJECT_ROOT / "tests" / "questions.csv"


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

def run_cases(
    cases: list[dict[str, str]],
    output_path: Path,
    answer_fn: Callable[[str], tuple[str, list[str]]],
    refusal: str,
    pause_seconds: float = 15.0,
) -> int:
    # record automatic checks separately from later manual review
    fields = [
        "case_id",
        "question",
        "expected_answer",
        "in_scope",
        "reply",
        "sources",
        "auto_status",
        "reason",
        "manual_result",
        "manual_notes",
    ]
    recorded = 0

    # create a new file without overwriting previous evidence
    with output_path.open("x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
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
        help="Results CSV path; relative paths start at the project folder.",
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

    # name each batch by actual case no.
    output = args.output or Path(
        f"tests/results_{selected[0]['case_id']}_"
        f"{selected[-1]['case_id']}.csv"
    )
    if not output.is_absolute():
        output = PROJECT_ROOT / output

    if output.exists():
        parser.error("Results file already exists; choose another --output.")
    if not output.parent.is_dir():
        parser.error("The output folder does not exist.")

    # allow direct execution to import the project's backend
    sys.path.insert(0, str(PROJECT_ROOT))
    from src.chatbot import GEMINI_MODEL, REFUSAL, answer

    print(f"Model: {GEMINI_MODEL}")
    print(
        f"Running cases {selected[0]['case_id']} "
        f"to {selected[-1]['case_id']}."
    )

    recorded = run_cases(selected, output, answer, REFUSAL)

    print(f"Recorded: {recorded}")
    print(f"Results saved: {output}")
    print("Review supported answers against the expected facts and sources.")


if __name__ == "__main__":
    main()