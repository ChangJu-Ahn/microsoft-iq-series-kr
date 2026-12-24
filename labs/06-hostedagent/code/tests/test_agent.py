import asyncio
import json
from pathlib import Path
import sys
import os
import unittest
from unittest.mock import patch

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "agent"))
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "05-foundry-iq/helper/code"))


async def passing_guard(answer):
    return {"available": True, "flagged": False, "probability": 0.01, "seconds": 0.1, "threshold": 0.5}


def events(chunks):
    return [(c.splitlines()[0][7:], json.loads(c.splitlines()[1][6:])) for c in chunks if c.startswith("event:")]


async def token():
    return "agent-token"


def decision_transport(*responses):
    calls = []

    def handler(request):
        calls.append(request)
        status, payload, headers = responses[min(len(calls) - 1, len(responses) - 1)]
        return httpx.Response(status, json=payload, headers=headers)
    return httpx.MockTransport(handler), calls


def choice(kb, probability):
    rest = (1 - probability) / 2
    return {"answers": {"kb": {"type": "choice", "choice": kb, "confidence": probability,
                               "probabilities": {name: probability if name == kb else rest
                                                 for name in ("process", "quality", "ontology")}}}}


class AgentTests(unittest.TestCase):
    def test_invocation_validates_effort_and_defaults_to_medium(self):
        from main import Invocation
        from pydantic import ValidationError
        self.assertEqual("medium", Invocation(kb="process", question="q").reasoning_effort)
        self.assertEqual("low", Invocation(kb="process", question="q", reasoning_effort="low").reasoning_effort)
        with self.assertRaises(ValidationError):
            Invocation(kb="process", question="q", reasoning_effort="high")

    def test_effort_is_forwarded_and_latency_phases_are_separate(self):
        from main import stream_answer
        now = [100.0]
        received = []

        async def retrieve(*args, **kwargs):
            received.append((args, kwargs))
            now[0] += 3
            return {"response": [{"content": [{"type": "text", "text": "근거"}]}],
                    "activity": [{"type": "agenticReasoning", "retrievalReasoningEffort": {"kind": "low"}}]}, 200

        async def generate(*args):
            now[0] += 2
            yield "답"
            now[0] += 1
            yield "변"

        async def run():
            with patch("main.time.monotonic", side_effect=lambda: now[0]):
                return [chunk async for chunk in stream_answer(
                    "process", "q", "s", "", reasoning_effort="low", retrieve=retrieve, generate=generate,
                    guard=passing_guard)]

        chunks = asyncio.run(run())
        data = json.loads(chunks[-1].splitlines()[1][6:])
        self.assertEqual("low", received[0][1]["reasoning_effort"])
        self.assertEqual("low", data["reasoning_effort"])
        self.assertEqual(3, data["retrieval_seconds"])
        self.assertEqual(3, data["generation_seconds"])
        self.assertEqual(5, data["first_delta_seconds"])
        self.assertEqual(6, data["elapsed_seconds"])
        trace = next(json.loads(c.splitlines()[1][6:]) for c in chunks if c.startswith("event: trace"))
        self.assertEqual("low", trace["requested_reasoning_effort"])
        self.assertEqual(["low"], trace["observed_reasoning_efforts"])

    def test_quality_instructions_do_not_use_process_source_labels(self):
        from main import answer_instructions
        self.assertIn("공개 기술 설명", answer_instructions("process"))
        self.assertIn("내부 조치 이력", answer_instructions("quality"))
        self.assertNotIn("공개 기술 설명", answer_instructions("quality"))

    def test_missing_headers_rejected_before_stream(self):
        from main import validate_request
        with self.assertRaises(ValueError):
            validate_request({"kb": "quality", "question": "질문"}, {})

    def test_tokens_are_not_accepted_in_payload(self):
        from main import Invocation
        from pydantic import ValidationError
        with self.assertRaises(ValidationError):
            Invocation(kb="process", question="질문", search_token="secret")

    def test_sse_json_preserves_multiline_text(self):
        from main import event
        payload = event("delta", {"text": "첫째\n둘째"})
        self.assertEqual("event: delta", payload.splitlines()[0])
        self.assertEqual({"text": "첫째\n둘째"}, json.loads(payload.splitlines()[1][6:]))

    def test_stream_really_forwards_model_deltas(self):
        from main import stream_answer

        async def retrieve(*args, **kwargs):
            return {"response": [{"content": [{"type": "text", "text": "근거 [ref_id:0]"}]}]}, 200

        async def generate(*args):
            yield "첫"
            yield "답변"

        async def run():
            return [chunk async for chunk in stream_answer(
                "process", "질문", "s", "", retrieve=retrieve, generate=generate, guard=passing_guard)]

        chunks = asyncio.run(run())
        self.assertIn("event: status", chunks[0])
        self.assertEqual(2, sum("event: delta" in c for c in chunks))
        self.assertEqual(1, sum("event: trace" in c for c in chunks))
        self.assertIn("event: done", chunks[-1])

    def test_model_failure_is_terminal_error(self):
        from main import stream_answer
        import httpx

        async def retrieve(*args, **kwargs):
            raise httpx.ReadTimeout("must not leak private diagnostic")

        async def run():
            return [chunk async for chunk in stream_answer(
                "process", "질문", "s", "", retrieve=retrieve)]

        chunks = asyncio.run(run())
        self.assertIn("event: error", chunks[-1])
        self.assertNotIn("must not leak", "".join(chunks))
        self.assertNotIn("event: done", "".join(chunks))

    def test_auto_route_selects_kb_and_reports_probability(self):
        from main import stream_answer
        received = []

        async def route(question):
            return {"kb": "quality", "probability": 0.99, "probabilities": {"quality": 0.99},
                    "seconds": 0.9, "threshold": 0.8}

        async def retrieve(kb, *args, **kwargs):
            received.append(kb)
            return {"response": [{"content": [{"type": "text", "text": "근거 [ref_id:0]"}]}]}, 200

        async def generate(*args):
            yield "답변"

        async def run():
            return [c async for c in stream_answer("auto", "질문", "s", "w", retrieve=retrieve,
                                                    generate=generate, route=route, guard=passing_guard)]

        names = [name for name, _ in events(asyncio.run(run()))]
        self.assertEqual(["quality"], received)
        self.assertEqual(["status", "route", "status", "evidence", "trace", "status", "delta", "guard", "done"], names)
        done = events(asyncio.run(run()))[-1][1]
        self.assertEqual("quality", done["kb"])
        self.assertEqual("quality", done["route"]["kb"])
        self.assertFalse(done["guard"]["flagged"])

    def test_low_confidence_route_stops_before_retrieval(self):
        from main import stream_answer

        async def route(question):
            return {"kb": "quality", "probability": 0.6,
                    "probabilities": {"process": 0.3, "quality": 0.6, "ontology": 0.1}, "seconds": 1, "threshold": 0.8}

        async def retrieve(*args, **kwargs):
            raise AssertionError("retrieve must not run")

        async def run():
            return [c async for c in stream_answer("auto", "질문", "s", "w", retrieve=retrieve, route=route)]

        result = events(asyncio.run(run()))
        self.assertEqual("route", result[1][0])
        self.assertEqual("error", result[-1][0])
        self.assertEqual("route_uncertain", result[-1][1]["code"])
        self.assertIn("60.0%", result[-1][1]["message"])
        self.assertNotIn("done", [name for name, _ in result])

    def test_route_failure_is_terminal_without_retrieval(self):
        from decision import DecisionError
        from main import stream_answer

        async def route(question):
            raise DecisionError("secret detail", 403)

        async def run():
            return [c async for c in stream_answer("auto", "질문", "s", "w", route=route)]

        chunks = asyncio.run(run())
        name, data = events(chunks)[-1]
        self.assertEqual(("error", "route_failed", 403), (name, data["code"], data["http_status"]))
        self.assertNotIn("secret", "".join(chunks))

    def test_route_timeout_is_route_failed(self):
        from main import stream_answer

        async def route(question):
            await asyncio.sleep(1)

        async def run():
            with patch("main.DECISION_STAGE_SECONDS", 0.01):
                return [c async for c in stream_answer("auto", "질문", "s", "w", route=route)]

        self.assertEqual("route_failed", events(asyncio.run(run()))[-1][1]["code"])

    def test_guard_flag_is_reported_without_blocking_answer(self):
        from main import stream_answer

        async def retrieve(*args, **kwargs):
            return {"response": [{"content": [{"type": "text", "text": "근거 [ref_id:0]"}]}]}, 200

        async def generate(*args):
            yield "원인 확정"

        async def guard(answer):
            self.assertEqual("원인 확정", answer)
            return {"available": True, "flagged": True, "probability": 0.99, "seconds": 0.8, "threshold": 0.5}

        async def run():
            return [c async for c in stream_answer("process", "질문", "s", "", retrieve=retrieve,
                                                    generate=generate, guard=guard)]

        result = events(asyncio.run(run()))
        self.assertIn(("delta", {"text": "원인 확정"}), result)
        self.assertEqual("done", result[-1][0])
        self.assertTrue(result[-1][1]["guard"]["flagged"])
        self.assertIsNone(result[-1][1]["route"])

    def test_guard_failure_keeps_answer_done(self):
        from decision import DecisionError
        from main import stream_answer

        async def retrieve(*args, **kwargs):
            return {"response": [{"content": [{"type": "text", "text": "근거 [ref_id:0]"}]}]}, 200

        async def generate(*args):
            yield "답변"

        async def guard(answer):
            raise DecisionError("detail", 429)

        async def run():
            return [c async for c in stream_answer("process", "질문", "s", "", retrieve=retrieve,
                                                    generate=generate, guard=guard)]

        result = events(asyncio.run(run()))
        guard_event = next(data for name, data in result if name == "guard")
        self.assertEqual({"available": False, "code": "DecisionError", "http_status": 429}, guard_event)
        self.assertEqual("done", result[-1][0])

    def test_auto_requires_both_delegated_headers(self):
        from main import validate_request
        with self.assertRaises(ValueError):
            validate_request({"kb": "auto", "question": "질문"}, {"x-client-search-authorization": "s"})
        invocation, search, workiq = validate_request(
            {"kb": "auto", "question": "질문"},
            {"x-client-search-authorization": "s", "x-client-workiq-authorization": "w"})
        self.assertEqual(("auto", "s", "w"), (invocation.kb, search, workiq))

    def test_ontology_instructions_separate_relations_from_causes(self):
        from main import answer_instructions
        self.assertIn("온톨로지", answer_instructions("ontology"))

    def test_decision_url_uses_project_host(self):
        from decision import decision_url
        with patch.dict(os.environ, {"FOUNDRY_PROJECT_ENDPOINT": "https://a.services.ai.azure.com/api/projects/p"}):
            self.assertEqual("https://a.services.ai.azure.com/providers/microsoft/v1/systemone", decision_url())

    def test_route_reports_selected_option_probability(self):
        from decision import route_kb
        transport, calls = decision_transport((200, choice("ontology", 0.9), {}))
        with patch.dict(os.environ, {"FOUNDRY_PROJECT_ENDPOINT": "https://a.services.ai.azure.com/api/projects/p",
                                     "DECISION_DEPLOYMENT_NAME": "decision-1-1"}):
            report = asyncio.run(route_kb("질문", token_provider=token, transport=transport))
        self.assertEqual(("ontology", 0.9, 0.8), (report["kb"], report["probability"], report["threshold"]))
        body = json.loads(calls[0].content)
        self.assertEqual("decision-1-1", body["model"])
        self.assertEqual({"process", "quality", "ontology"}, set(body["questions"]["kb"]["criteria"]))
        self.assertEqual("Bearer agent-token", calls[0].headers["Authorization"])

    def test_route_rejects_choice_outside_options(self):
        from decision import DecisionError, route_kb
        transport, _ = decision_transport((200, choice("warehouse", 0.95), {}))
        with patch.dict(os.environ, {"FOUNDRY_PROJECT_ENDPOINT": "https://a.services.ai.azure.com/api/projects/p"}):
            with self.assertRaises(DecisionError):
                asyncio.run(route_kb("질문", token_provider=token, transport=transport))

    def test_ask_rejects_malformed_probabilities(self):
        from decision import DecisionError, route_kb
        transport, _ = decision_transport((200, {"answers": {"kb": {"type": "choice", "choice": "process"}}}, {}))
        with patch.dict(os.environ, {"FOUNDRY_PROJECT_ENDPOINT": "https://a.services.ai.azure.com/api/projects/p"}):
            with self.assertRaises(DecisionError):
                asyncio.run(route_kb("질문", token_provider=token, transport=transport))

    def test_route_rejects_wrongly_shaped_answers(self):
        from decision import DecisionError, route_kb
        for answers in ({"kb": "quality"}, {"kb": {"type": "choice", "choice": ["quality"],
                                                   "probabilities": {"quality": 1.0}}}):
            transport, _ = decision_transport((200, {"answers": answers}, {}))
            with patch.dict(os.environ, {"FOUNDRY_PROJECT_ENDPOINT": "https://a.services.ai.azure.com/api/projects/p"}):
                with self.assertRaises(DecisionError, msg=answers):
                    asyncio.run(route_kb("질문", token_provider=token, transport=transport))

    def test_guard_rejects_wrongly_shaped_answer(self):
        from decision import DecisionError, guard_answer
        transport, _ = decision_transport((200, {"answers": {"claim": "yes"}}, {}))
        with patch.dict(os.environ, {"FOUNDRY_PROJECT_ENDPOINT": "https://a.services.ai.azure.com/api/projects/p"}):
            with self.assertRaises(DecisionError):
                asyncio.run(guard_answer("답변", token_provider=token, transport=transport))

    def test_ask_rejects_non_json_body(self):
        from decision import DecisionError, guard_answer
        transport = httpx.MockTransport(lambda request: httpx.Response(200, text="<html>"))
        with patch.dict(os.environ, {"FOUNDRY_PROJECT_ENDPOINT": "https://a.services.ai.azure.com/api/projects/p"}):
            with self.assertRaises(DecisionError):
                asyncio.run(guard_answer("답변", token_provider=token, transport=transport))

    def test_ask_retries_once_on_429_then_succeeds(self):
        from decision import route_kb
        transport, calls = decision_transport((429, {}, {"retry-after": "0"}), (200, choice("process", 0.99), {}))
        with patch.dict(os.environ, {"FOUNDRY_PROJECT_ENDPOINT": "https://a.services.ai.azure.com/api/projects/p"}):
            self.assertEqual("process", asyncio.run(route_kb("질문", token_provider=token, transport=transport))["kb"])
        self.assertEqual(2, len(calls))

    def test_ask_raises_after_second_429_with_status(self):
        from decision import DecisionError, route_kb
        transport, calls = decision_transport((429, {}, {"retry-after": "0"}))
        with patch.dict(os.environ, {"FOUNDRY_PROJECT_ENDPOINT": "https://a.services.ai.azure.com/api/projects/p"}):
            with self.assertRaises(DecisionError) as raised:
                asyncio.run(route_kb("질문", token_provider=token, transport=transport))
        self.assertEqual(429, raised.exception.http_status)
        self.assertEqual(2, len(calls))

    def test_thresholds_are_inclusive(self):
        from decision import guard_answer
        from main import stream_answer
        retrieved = []

        async def retrieve(kb, *args, **kwargs):
            retrieved.append(kb)
            return {"response": [{"content": [{"type": "text", "text": "근거"}]}]}, 200

        async def generate(*args):
            yield "답"

        for probability, expected in ((0.8, "done"), (0.7999, "error")):
            async def route(question, probability=probability):
                return {"kb": "process", "probability": probability, "probabilities": {"process": probability},
                        "seconds": 1, "threshold": 0.8}

            async def run():
                return [c async for c in stream_answer("auto", "q", "s", "w", retrieve=retrieve,
                                                        generate=generate, route=route, guard=passing_guard)]
            self.assertEqual(expected, events(asyncio.run(run()))[-1][0])
        for probability, flagged in ((0.5, True), (0.4999, False)):
            transport, _ = decision_transport((200, {"answers": {"claim": {"type": "noul", "noul": probability}}}, {}))
            with patch.dict(os.environ, {"FOUNDRY_PROJECT_ENDPOINT": "https://a.services.ai.azure.com/api/projects/p"}):
                report = asyncio.run(guard_answer("답변", token_provider=token, transport=transport))
            self.assertEqual(flagged, report["flagged"])
            self.assertTrue(report["available"])


if __name__ == "__main__":
    unittest.main()
