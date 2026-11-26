"""Offline checks for evaluation evidence and append-only recording."""

import builtins
import csv
import importlib.util
import io
import json
import sys
import tempfile
import types
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch


SCRIPT_PATH = Path(__file__).resolve().with_name("run_tests.py")
spec = importlib.util.spec_from_file_location("evaluation_runner", SCRIPT_PATH)
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)
REFUSAL = "TEST REFUSAL"


def case(case_id="1", in_scope="yes"):
    return {
        "case_id": case_id,
        "question": "Where, exactly?",
        "expected_answer": "Expected fact",
        "in_scope": in_scope,
    }


def metadata(run_id="test_run"):
    return {
        "run_id": run_id,
        "phase": "evaluation",
        "run_date": "2026-11-16",
        "model": "fake-model",
        "backend_sha256": "a" * 64,
    }


class RecordingTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.output = Path(self.folder.name) / "results.csv"
        self.console = io.StringIO()

    def record(self, cases=None, answer_fn=None, run_id="test_run"):
        if cases is None:
            cases = [case()]
        if answer_fn is None:
            answer_fn = Mock(return_value=("Expected fact", ["Supporting FAQ"]))
        with redirect_stdout(self.console):
            return runner.run_cases(
                cases, self.output, answer_fn, REFUSAL, pause_seconds=0,
                run_metadata=metadata(run_id),
            )

    def write_rows(self, rows):
        with self.output.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(
                handle, fieldnames=runner.RESULT_FIELDS, lineterminator="\n",
            )
            writer.writeheader()
            writer.writerows(rows)

    def test_append_preserves_manual_review_and_quotes(self):
        reply = 'Expected fact, with "quotes"\nand a second line.'
        sources = ['Supporting FAQ, with "quotes"\nand a second line.']
        self.assertEqual(self.record(answer_fn=Mock(return_value=(reply, sources))), 1)
        rows = runner.read_results(self.output)
        rows[0]["manual_result"] = "PASS"
        rows[0]["manual_notes"] = "Checked facts, units and source."
        self.write_rows(rows)
        before = self.output.read_bytes()

        self.record(
            cases=[case(in_scope="no")],
            answer_fn=Mock(return_value=(REFUSAL, [])), run_id="second_run",
        )
        after = runner.read_results(self.output)
        self.assertEqual(after[0], rows[0])
        self.assertEqual(after[0]["reply"], reply)
        self.assertEqual(json.loads(after[0]["sources"]), sources)
        self.assertEqual(after[1]["auto_status"], "PASS")
        self.assertEqual(after[1]["manual_result"], "")
        self.assertTrue(self.output.read_bytes().startswith(before))
        self.assertEqual(
            self.output.read_text().count(",".join(runner.RESULT_FIELDS)), 1,
        )
        self.assertNotIn(b"\r\n", self.output.read_bytes())

    def test_empty_file_gets_one_header(self):
        self.output.touch()
        self.record()
        self.assertEqual(len(runner.read_results(self.output)), 1)

    def test_append_handles_missing_final_newline(self):
        self.record()
        original = runner.read_results(self.output)[0]
        self.output.write_bytes(self.output.read_bytes().removesuffix(b"\n"))
        self.record(run_id="second_run")
        rows = runner.read_results(self.output)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0], original)

    def test_reused_run_id_rejected_before_backend_call(self):
        self.record()
        before = self.output.read_bytes()
        backend = Mock()
        with self.assertRaises(ValueError):
            self.record(answer_fn=backend)
        backend.assert_not_called()
        self.assertEqual(self.output.read_bytes(), before)

    def test_duplicate_batch_ids_rejected_before_backend_call(self):
        backend = Mock()
        with self.assertRaises(ValueError):
            self.record(cases=[case("1"), case("01")], answer_fn=backend)
        backend.assert_not_called()
        self.assertFalse(self.output.exists())

    def test_malformed_logs_rejected_without_changes_or_calls(self):
        self.record()
        valid = runner.read_results(self.output)[0]
        broken_sources = dict(valid, sources='{"not": "a list"}')
        wrong_source_type = dict(valid, sources='[123]')
        invalid_json = dict(valid, sources='not JSON')
        bad_status = dict(valid, auto_status="UNKNOWN")
        conflicting_metadata = dict(valid, case_id="2", model="another-model")
        for label, rows in [
            ("sources object", [broken_sources]),
            ("source type", [wrong_source_type]),
            ("invalid JSON", [invalid_json]),
            ("invalid status", [bad_status]),
            ("duplicate attempt", [valid, valid]),
            ("conflicting metadata", [valid, conflicting_metadata]),
        ]:
            with self.subTest(label=label):
                self.write_rows(rows)
                before = self.output.read_bytes()
                backend = Mock()
                with self.assertRaises(ValueError):
                    self.record(answer_fn=backend, run_id="new_run")
                backend.assert_not_called()
                self.assertEqual(self.output.read_bytes(), before)

        header = ",".join(runner.RESULT_FIELDS) + "\n"
        for content in [
            b"case_id,question\n1,old schema\n",
            (header + "only,three,fields\n").encode(),
            (header + '"unterminated quote').encode(),
            header.encode() + b"\xff\n",
        ]:
            with self.subTest(content=content):
                self.output.write_bytes(content)
                backend = Mock()
                with self.assertRaises(ValueError):
                    self.record(answer_fn=backend, run_id="new_run")
                backend.assert_not_called()
                self.assertEqual(self.output.read_bytes(), content)

    def test_backend_error_is_recorded_without_private_details(self):
        backend = Mock(side_effect=[
            RuntimeError("PRIVATE INTERNAL DETAIL"), ("Expected fact", ["FAQ"]),
        ])
        self.assertEqual(self.record([case("1"), case("2")], backend), 2)
        rows = runner.read_results(self.output)
        self.assertEqual([row["auto_status"] for row in rows], ["ERROR", "REVIEW"])
        self.assertEqual(rows[0]["sources"], "[]")
        self.assertNotIn("PRIVATE INTERNAL DETAIL", self.output.read_text())

    def test_interruption_preserves_completed_attempts(self):
        backend = Mock(side_effect=[("Expected fact", ["FAQ"]), KeyboardInterrupt()])
        with self.assertRaises(KeyboardInterrupt):
            self.record([case("1"), case("2")], backend)
        completed = runner.read_results(self.output)
        self.assertEqual(len(completed), 1)
        self.record([case("2")], run_id="after_interruption")
        self.assertEqual(runner.read_results(self.output)[0], completed[0])
        self.assertEqual(len(runner.read_results(self.output)), 2)

    def test_existing_classification_rules(self):
        for scope, reply, sources, expected in [
            ("no", REFUSAL, [], "PASS"),
            ("yes", REFUSAL, [], "FAIL"),
            ("no", "Answer", ["FAQ"], "FAIL"),
            ("yes", "Answer", ["FAQ"], "REVIEW"),
            ("yes", "Service unavailable", [], "ERROR"),
            ("yes", "", [], "ERROR"),
            ("no", REFUSAL, ["FAQ"], "FAIL"),
        ]:
            with self.subTest(scope=scope, reply=reply, sources=sources):
                self.assertEqual(
                    runner.classify_result(scope, reply, sources, REFUSAL)[0], expected,
                )

    def test_validation_only_does_not_import_backend_or_write_results(self):
        original_import = builtins.__import__

        def guarded_import(name, *args, **kwargs):
            if name in {"src.chatbot", "src.openrouter_api"}:
                raise AssertionError("Validation imported the AI backend.")
            return original_import(name, *args, **kwargs)

        with patch.object(sys, "argv", ["run_tests.py", "--output", str(self.output)]):
            with patch("builtins.__import__", side_effect=guarded_import):
                with redirect_stdout(self.console):
                    runner.main()
        self.assertIn(f"Test cases: {len(runner.load_cases())}", self.console.getvalue())
        self.assertFalse(self.output.exists())

    def test_cli_rejects_bad_log_before_importing_backend(self):
        self.output.write_text("old,header\n", encoding="utf-8")
        original_import = builtins.__import__

        def guarded_import(name, *args, **kwargs):
            if name == "src.chatbot":
                raise AssertionError("Bad log reached the AI backend.")
            return original_import(name, *args, **kwargs)

        with patch.object(sys, "argv", ["run_tests.py", "--run", "--output", str(self.output)]):
            with patch("builtins.__import__", side_effect=guarded_import):
                with redirect_stdout(self.console), patch("sys.stderr", new=io.StringIO()):
                    with self.assertRaises(SystemExit) as error:
                        runner.main()
        self.assertEqual(error.exception.code, 2)
        self.assertEqual(self.output.read_text(), "old,header\n")

    def test_cli_batch_and_phase_with_fake_backend(self):
        backend = types.ModuleType("src.chatbot")
        backend.MODEL = "fake-model"
        backend.REFUSAL = REFUSAL
        backend.answer = Mock(return_value=("Expected fact", ["FAQ"]))
        argv = [
            "run_tests.py", "--run", "--start", "3", "--limit", "1",
            "--phase", "retest", "--output", str(self.output),
        ]
        with patch.dict(sys.modules, {"src.chatbot": backend}):
            with patch.object(sys, "argv", argv), redirect_stdout(self.console):
                runner.main()
        row = runner.read_results(self.output)[0]
        self.assertEqual(row["case_id"], "3")
        self.assertEqual(row["phase"], "retest")
        self.assertEqual(row["model"], "fake-model")
        backend.answer.assert_called_once_with(runner.load_cases()[2]["question"])

    def test_generated_run_ids_are_distinct(self):
        first = runner.make_run_metadata("fake-model")
        second = runner.make_run_metadata("fake-model")
        runner.validate_metadata(first)
        runner.validate_metadata(second)
        self.assertNotEqual(first["run_id"], second["run_id"])

    def test_cli_defaults_to_openrouter_log(self):
        backend = types.ModuleType("src.chatbot")
        backend.MODEL = "fake-model"
        backend.REFUSAL = REFUSAL
        backend.answer = Mock()
        argv = ["run_tests.py", "--run", "--limit", "1"]
        with (
            patch.dict(sys.modules, {"src.chatbot": backend}),
            patch.object(sys, "argv", argv),
            patch.object(runner, "run_cases", return_value=1) as run_cases,
            redirect_stdout(self.console),
        ):
            runner.main()

        self.assertEqual(
            run_cases.call_args.args[1], SCRIPT_PATH.with_name("evaluation_openrouter.csv")
        )
        backend.answer.assert_not_called()

    def test_historical_evidence_is_retained(self):
        historical = {
            "baseline_batch_1": 2, "baseline_batch_2": 18,
            "retest_1": 2, "retest_2": 1, "retest_3": 1,
        }
        rows = [
            row for row in runner.read_results(SCRIPT_PATH.with_name("evaluation_results.csv"))
            if row["run_id"] in historical
        ]
        self.assertEqual(len(rows), 24)
        self.assertEqual(len({row["case_id"] for row in rows}), 20)
        for run_id, count in historical.items():
            self.assertEqual(sum(row["run_id"] == run_id for row in rows), count)
        original_failure = next(
            row for row in rows
            if row["run_id"] == "baseline_batch_2" and row["case_id"] == "16"
        )
        self.assertEqual(original_failure["manual_result"], "FAIL")
        self.assertEqual(sum(row["auto_status"] == "ERROR" for row in rows), 2)


if __name__ == "__main__":
    unittest.main()
