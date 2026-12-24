import asyncio
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class FakeCredential:
    def __init__(self, **kwargs):
        pass

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    async def get_token(self, scope):
        return type("Token", (), {"token": f"token-for-{scope}"})()


def sse(name, data):
    return f"event: {name}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


class EvaluateTests(unittest.TestCase):
    def run_evaluate(self, events=None, **kwargs):
        import evaluate
        from questions import ONTOLOGY_QUESTIONS, load_questions
        expected = {item["question"]: item["kb"] for item in load_questions() + ONTOLOGY_QUESTIONS}
        requests = []

        def handler(request):
            requests.append(request)
            body = json.loads(request.content)
            kb = expected[body["question"]]
            evidence = {"passed": True, "sources": []}
            text = events(kb) if events else "".join([
                sse("route", {"kb": kb, "probability": 0.99, "probabilities": {kb: 0.99}, "seconds": 0.9,
                              "threshold": 0.8}),
                sse("evidence", evidence),
                sse("trace", {"metrics": {}, "available": True, "requested_reasoning_effort": "medium",
                              "observed_reasoning_efforts": ["medium"]}),
                sse("delta", {"text": "답변"}),
                sse("guard", {"available": True, "flagged": False, "probability": 0.01, "seconds": 0.8,
                              "threshold": 0.5}),
                sse("done", {"kb": kb, "evidence": evidence, "reasoning_effort": "medium",
                             "retrieval_seconds": 1.0, "guard": {"available": True, "flagged": False}}),
            ])
            return httpx.Response(200, text=text, headers={"content-type": "text/event-stream"})

        real_client = httpx.AsyncClient
        kwargs.setdefault("only", None)
        with tempfile.TemporaryDirectory() as temporary, \
                patch("evaluate.load_dotenv"), patch("evaluate.AzureCliCredential", FakeCredential), \
                patch("evaluate.httpx.AsyncClient",
                      lambda **options: real_client(transport=httpx.MockTransport(handler))), \
                patch.dict(os.environ, {"AZURE_SUBSCRIPTION_ID": "s", "WORKIQ_APP_ID": "w",
                                        "HOSTED_AGENT_ENDPOINT": "https://agent.example/invocations"}):
            output = Path(temporary) / "report.json"
            try:
                asyncio.run(evaluate.main(["medium"], output, **kwargs))
            except SystemExit:
                pass
            report = json.loads(output.read_text())
        return requests, report

    def test_auto_route_sends_both_headers_without_expected_kb(self):
        requests, report = self.run_evaluate(auto_route=True)
        self.assertEqual(9, len(requests))
        for request in requests:
            self.assertEqual({"kb", "question", "reasoning_effort"}, set(json.loads(request.content)))
            self.assertEqual("auto", json.loads(request.content)["kb"])
            self.assertTrue(request.headers["x-client-search-authorization"])
            self.assertTrue(request.headers["x-client-workiq-authorization"])
        self.assertEqual(["ontology", "ontology"], [row["expected_kb"] for row in report["results"][-2:]])
        self.assertTrue(all(row["routed_kb_matches"] for row in report["results"]))
        self.assertEqual({"total": 9, "evidence_passed": 9, "route_correct": 9, "guard_flagged": 0,
                          "guard_unavailable": 0}, report["summary"])

    def test_only_selects_single_question(self):
        requests, report = self.run_evaluate(auto_route=True, only=[3])
        self.assertEqual(1, len(requests))
        self.assertIn("NCR-2026-0009", json.loads(requests[0].content)["question"])

    def test_explicit_kb_sends_workiq_only_for_quality(self):
        requests, _ = self.run_evaluate()
        for request in requests:
            kb = json.loads(request.content)["kb"]
            self.assertEqual(kb == "quality", "x-client-workiq-authorization" in request.headers, kb)

    def test_uncertain_route_and_missing_guard_are_not_miscounted(self):
        def uncertain(kb):
            return sse("route", {"kb": kb, "probability": 0.6, "probabilities": {kb: 0.6}, "seconds": 1,
                                 "threshold": 0.8}) + sse("error", {"code": "route_uncertain", "message": "m"})
        _, report = self.run_evaluate(events=uncertain, auto_route=True, only=[3])
        row = report["results"][0]
        self.assertFalse(row["routed_kb_matches"])
        self.assertEqual("failed", row["status"])
        self.assertEqual({"total": 1, "evidence_passed": 0, "route_correct": 0, "guard_flagged": 0,
                          "guard_unavailable": 0}, report["summary"])

if __name__ == "__main__":
    unittest.main()
