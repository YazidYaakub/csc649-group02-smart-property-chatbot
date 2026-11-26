"""Offline regression tests for chatbot backend"""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx
import pandas as pd

from src.chatbot import REFUSAL, answer, parse_response
from src.data_loader import load_faq


class SourceParserTests(unittest.TestCase):
    def setUp(self):
        # retain original FAQ indexes for fake retrieved rows
        self.rows = pd.DataFrame(
            {
                "Question": [
                    "What is the asking price in Taman Sutera?",
                    "What is the cheapest terrace house in Penang?",
                ],
                "Answer": [
                    "RM 540,000 to RM 1,000,000.",
                    "RM 278,000 in Juru Heights.",
                ],
            },
            index=[2, 24],
        )

    def test_only_selected_source_returned_without_duplicates(self):
        # FAQ labels use the original index +1
        response = json.dumps({
            "reply": "RM 278,000 in Juru Heights.",
            "source_ids": [25, 25],
        })

        reply, sources = parse_response(response, self.rows)

        self.assertEqual(reply, "RM 278,000 in Juru Heights.")
        self.assertEqual(
            sources,
            ["What is the cheapest terrace house in Penang?"],
        )

    def test_refusal_returns_no_sources(self):
        # refusals discard sources even if the model supplied one
        for source_ids in ([], [25]):
            with self.subTest(source_ids=source_ids):
                response = json.dumps({
                    "reply": REFUSAL,
                    "source_ids": source_ids,
                })

                reply, sources = parse_response(response, self.rows)

                self.assertEqual(reply, REFUSAL)
                self.assertEqual(sources, [])

    def test_invalid_source_ids_are_rejected(self):
        # reject invented IDs and incorrect source formats
        invalid_sources = (
            [999],
            [25, 999],
            ["25"],
            [True],
            [],
            None,
            "25",
        )

        for source_ids in invalid_sources:
            with self.subTest(source_ids=source_ids):
                response = json.dumps({
                    "reply": "RM 278,000 in Juru Heights.",
                    "source_ids": source_ids,
                })

                with self.assertRaises(ValueError):
                    parse_response(response, self.rows)

    def test_malformed_or_incomplete_responses_are_rejected(self):
        # reject unusable JSON and missing or invalid answer fields
        invalid_responses = (
            "",
            "not JSON",
            "[]",
            "null",
            json.dumps({"source_ids": [25]}),
            json.dumps({"reply": "", "source_ids": [25]}),
            json.dumps({"reply": "   ", "source_ids": [25]}),
            json.dumps({"reply": 123, "source_ids": [25]}),
            json.dumps({"reply": "An answer without source IDs"}),
        )

        for response in invalid_responses:
            with self.subTest(response=response):
                with self.assertRaises(ValueError):
                    parse_response(response, self.rows)


class AnswerGuardTests(unittest.TestCase):
    def test_empty_or_invalid_input_skips_configuration_and_api(self):
        # replace dependencies so the test cannot access live services
        with (
            patch("src.chatbot.load_dotenv") as load_env,
            patch("src.chatbot.os.getenv", return_value="test-key") as get_key,
            patch("src.chatbot.retrieve") as retrieve,
            patch("src.openrouter_api.httpx.post") as client,
        ):
            for question in ("", "   ", None, 123, False):
                with self.subTest(question=question):
                    reply, sources = answer(question)

                    self.assertIn("Please type a property question", reply)
                    self.assertEqual(sources, [])

            # invalid input must stop before these dependencies
            load_env.assert_not_called()
            get_key.assert_not_called()
            retrieve.assert_not_called()
            client.assert_not_called()

    def test_missing_api_key_skips_retrieval_and_api(self):
        # simulate missing configuration without reading the real .env
        with (
            patch("src.chatbot.load_dotenv"),
            patch("src.chatbot.os.getenv", return_value=None),
            patch("src.chatbot.retrieve") as retrieve,
            patch("src.openrouter_api.httpx.post") as client,
        ):
            reply, sources = answer(
                "What is the cheapest terrace house in Penang?"
            )

            self.assertIn("not configured", reply)
            self.assertEqual(sources, [])

            # missing configuration must stop before retrieval or API access
            retrieve.assert_not_called()
            client.assert_not_called()

    def test_knowledge_preparation_failures_skip_api(self):
        # simulate preparation failures without loading FAQ embeddings
        failures = (
            ValueError("PRIVATE INTERNAL DETAIL"),
            OSError("PRIVATE INTERNAL DETAIL"),
            RuntimeError("PRIVATE INTERNAL DETAIL"),
            httpx.ConnectError("PRIVATE INTERNAL DETAIL"),
        )

        for failure in failures:
            with self.subTest(error_type=type(failure).__name__):
                with (
                    patch("src.chatbot.load_dotenv"),
                    patch("src.chatbot.os.getenv", return_value="test-key"),
                    patch("src.chatbot.retrieve", side_effect=failure),
                    patch("src.openrouter_api.httpx.post") as client,
                ):
                    reply, sources = answer(
                        "What is the cheapest terrace house in Penang?"
                    )

                    self.assertIn(
                        "could not prepare its property information",
                        reply,
                    )
                    self.assertNotIn("PRIVATE INTERNAL DETAIL", reply)
                    self.assertNotEqual(reply, REFUSAL)
                    self.assertEqual(sources, [])
                    client.assert_not_called()


class AnswerServiceTests(unittest.TestCase):
    def setUp(self):
        # supply fake context without loading embeddings or real credentials
        self.rows = pd.DataFrame(
            {
                "Question": [
                    "What is the cheapest terrace house in Penang?"
                ],
                "Answer": ["RM 278,000 in Juru Heights."],
            },
            index=[24],
        )

        self.enterContext(patch("src.chatbot.load_dotenv"))
        self.enterContext(
            patch("src.chatbot.os.getenv", return_value="test-key")
        )
        self.enterContext(
            patch("src.chatbot.retrieve", return_value=self.rows)
        )

        self.generate = self.enterContext(patch("src.openrouter_api.httpx.post"))
        self.request = httpx.Request(
            "POST", "https://openrouter.ai/api/v1/chat/completions"
        )

    def response(self, text):
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": text}}]},
            request=self.request,
        )

    def test_api_errors_return_safe_messages_without_sources(self):
        expected_messages = {
            400: "could not accept this request",
            401: "could not accept this request",
            403: "could not accept this request",
            404: "configured AI model is unavailable",
            429: "usage limit",
            500: "could not complete your request",
            503: "temporarily unavailable",
            504: "too long to respond",
        }

        for status, expected in expected_messages.items():
            with self.subTest(status=status):
                self.generate.reset_mock()
                self.generate.return_value = httpx.Response(
                    status,
                    json={"error": {"message": "PRIVATE INTERNAL DETAIL"}},
                    request=self.request,
                )

                reply, sources = answer(
                    "What is the cheapest terrace house in Penang?"
                )

                self.assertIn(expected, reply)
                self.assertNotIn("PRIVATE INTERNAL DETAIL", reply)
                self.assertNotEqual(reply, REFUSAL)
                self.assertEqual(sources, [])
                self.generate.assert_called_once()

    def test_transport_errors_return_safe_messages_without_sources(self):
        # simulate network failures through the fake client
        failures = (
            (httpx.ConnectTimeout, "too long to respond"),
            (httpx.ReadTimeout, "too long to respond"),
            (httpx.ConnectError, "could not communicate"),
            (httpx.ReadError, "could not communicate"),
            (httpx.RemoteProtocolError, "could not communicate"),
        )

        for error_type, expected in failures:
            with self.subTest(error_type=error_type.__name__):
                self.generate.reset_mock()
                self.generate.side_effect = error_type(
                    "PRIVATE INTERNAL DETAIL"
                )

                reply, sources = answer(
                    "What is the cheapest terrace house in Penang?"
                )

                self.assertIn(expected, reply)
                self.assertNotIn("PRIVATE INTERNAL DETAIL", reply)
                self.assertNotEqual(reply, REFUSAL)
                self.assertEqual(sources, [])
                self.generate.assert_called_once()

    def test_unusable_responses_return_safe_message_without_sources(self):
        # provide fake responses that cannot pass answer validation
        invalid_responses = (
            None,
            "",
            "not JSON",
            "[]",
            json.dumps({"reply": "", "source_ids": [25]}),
            json.dumps({
                "reply": "PRIVATE INTERNAL DETAIL",
                "source_ids": [999],
            }),
            json.dumps({"reply": "An answer", "source_ids": ["25"]}),
            json.dumps({"reply": "An answer without source IDs"}),
        )

        for response_text in invalid_responses:
            with self.subTest(response_text=response_text):
                self.generate.reset_mock()
                self.generate.return_value = self.response(
                    text=response_text
                )

                reply, sources = answer(
                    "What is the cheapest terrace house in Penang?"
                )

                self.assertIn("returned an unusable response", reply)
                self.assertNotIn("PRIVATE INTERNAL DETAIL", reply)
                self.assertNotEqual(reply, REFUSAL)
                self.assertEqual(sources, [])
                self.generate.assert_called_once()

    def test_valid_answer_preserves_reply_and_selected_source(self):
        # pass a valid fake response through the complete answer path
        self.generate.return_value = self.response(
            text=json.dumps({
                "reply": "RM 278,000 in Juru Heights.",
                "source_ids": [25, 25],
            })
        )

        reply, sources = answer(
            "What is the cheapest terrace house in Penang?"
        )

        self.assertEqual(reply, "RM 278,000 in Juru Heights.")
        self.assertEqual(
            sources,
            ["What is the cheapest terrace house in Penang?"],
        )
        self.generate.assert_called_once()

    def test_unsupported_and_partial_coverage_refusals_are_preserved(self):
        # fake refusals check backend handling, not the model's judgement
        questions = (
            "What will property prices in Kuala Lumpur be in 2030?",
            "What year was the cheapest terrace house in Penang completed?",
            "What is the price of the cheapest terrace house in Penang, "
            "and what year was it completed?",
        )

        for question in questions:
            with self.subTest(question=question):
                self.generate.reset_mock()
                self.generate.return_value = self.response(
                    text=json.dumps({"reply": REFUSAL, "source_ids": []})
                )

                reply, sources = answer(question)

                self.assertEqual(reply, REFUSAL)
                self.assertEqual(sources, [])
                self.generate.assert_called_once()
                prompt = self.generate.call_args.kwargs["json"]["messages"][1]["content"]
                self.assertIn(question, prompt)
                self.assertIn("RM 278,000 in Juru Heights.", prompt)


class FAQValidationTests(unittest.TestCase):
    def test_faq_validation_and_file_errors(self):
        # use temporary files so the approved dataset stays unchanged
        valid = pd.DataFrame({
            "Question": [f"Question {number}?" for number in range(30)],
            "Answer": [f"Answer {number}." for number in range(30)],
        })

        def with_first(column, value):
            # change one cell while keeping the remaining pairs valid
            rows = valid.copy()
            rows.loc[0, column] = value
            return rows

        invalid_tables = (
            ("missing question column", valid.drop(columns="Question"),
             "Missing required columns: Question"),
            ("missing answer column", valid.drop(columns="Answer"),
             "Missing required columns: Answer"),
            ("missing question", with_first("Question", None),
             "Question contains missing values"),
            ("missing answer", with_first("Answer", None),
             "Answer contains missing values"),
            ("blank question", with_first("Question", "   "),
             "Question contains blank values"),
            ("blank answer", with_first("Answer", "   "),
             "Answer contains blank values"),
            ("duplicate pair", pd.concat([valid, valid.iloc[[0]]]),
             "duplicate question-answer pairs"),
            ("too few pairs", valid.iloc[:-1], "at least 30 valid Q&A pairs"),
        )

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "faq.csv"
            with patch("src.data_loader.FAQ_PATH", path):
                # accept the minimum valid count, a BOM and trimmed text
                padded = valid.copy()
                padded.loc[0, "Question"] = "  Question 0?  "
                padded.loc[0, "Answer"] = "  Answer 0.  "
                padded.to_csv(path, index=False, encoding="utf-8-sig")
                loaded = load_faq()
                self.assertEqual(len(loaded), 30)
                self.assertEqual(list(loaded.columns), ["Question", "Answer"])
                self.assertEqual(loaded.loc[0, "Question"], "Question 0?")
                self.assertEqual(loaded.loc[0, "Answer"], "Answer 0.")

                for label, rows, expected in invalid_tables:
                    with self.subTest(case=label):
                        rows.to_csv(path, index=False, encoding="utf-8")
                        with self.assertRaisesRegex(ValueError, expected):
                            load_faq()

                # check file errors using fake local content
                for label, content, expected in (
                    ("empty file", b"", "empty or malformed"),
                    ("malformed CSV", b'Question,Answer\n"unterminated',
                     "empty or malformed"),
                    ("invalid encoding", b"\xff", "UTF-8"),
                ):
                    with self.subTest(case=label):
                        path.write_bytes(content)
                        with self.assertRaisesRegex(ValueError, expected):
                            load_faq()

                path.unlink()
                with self.subTest(case="missing file"):
                    with self.assertRaisesRegex(ValueError, "FAQ CSV not found"):
                        load_faq()


if __name__ == "__main__":
    unittest.main()
