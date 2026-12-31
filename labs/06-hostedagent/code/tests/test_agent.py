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


async def passing_ground(answer, result):
    return {"available": True, "checked": 1, "supported": 1, "flagged": [], "unchecked": 0,
            "requests": 1, "seconds": 0.1, "threshold": 2.0}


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


ANSWER = ("LOT0004는 Hold 상태입니다.[ref_id:0] 처분은 선별입니다.[ref_id:0]\n\n"
          "| 출처 | 내용 |\n|---|---|\n| **Fabric** | NCR-2026-0009 상태 접수 [ref_id:1][ref_id:0] |\n"
          "요약 문장은 인용이 없습니다.\n알 수 없는 인용입니다.[ref_id:9]")
RESULT = {"activity": [{"id": 1, "knowledgeSourceName": "ks-process-mes-v2"},
                       {"id": 2, "knowledgeSourceName": "ks-quality-fabric-v2"}],
          "references": [{"id": "0", "activitySource": 1, "sourceData": {"content": "LOT0004 Hold, 처분 선별"}},
                         {"id": "1", "activitySource": 2, "sourceData": {"fabricAnswer": "NCR-2026-0009 접수"}}]}


def grounding_transport(score_for, fail_when=None):
    calls = []

    def handler(request):
        calls.append(request)
        body = json.loads(request.content)
        if fail_when and fail_when(body):
            return httpx.Response(429, json={}, headers={"retry-after": "0"})
        answers = {}
        for name, question in body["questions"].items():
            claim = question["instructions"].split("답변 문장: ", 1)[1]
            value = score_for(claim)
            answers[name] = {"type": "score", "score": value} if value is not None else {"type": "score"}
        return httpx.Response(200, json={"answers": answers})
    return httpx.MockTransport(handler), calls


def check(answer, transport, result=RESULT):
    from decision import check_grounding
    with patch.dict(os.environ, {"FOUNDRY_PROJECT_ENDPOINT": "https://a.services.ai.azure.com/api/projects/p",
                                 "DECISION_DEPLOYMENT_NAME": "decision-1-1"}):
        return asyncio.run(check_grounding(answer, result, token_provider=token, transport=transport))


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
                    ground=passing_ground)]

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
                "process", "질문", "s", "", retrieve=retrieve, generate=generate, ground=passing_ground)]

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
                                                    generate=generate, route=route, ground=passing_ground)]

        names = [name for name, _ in events(asyncio.run(run()))]
        self.assertEqual(["quality"], received)
        self.assertEqual(["status", "route", "status", "evidence", "trace", "status", "delta", "status", "grounding", "done"], names)
        done = events(asyncio.run(run()))[-1][1]
        self.assertEqual("quality", done["kb"])
        self.assertEqual("quality", done["route"]["kb"])
        self.assertEqual([], done["grounding"]["flagged"])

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

    def test_grounding_report_is_sent_before_done_without_blocking_answer(self):
        from main import stream_answer
        retrieved = {"response": [{"content": [{"type": "text", "text": "근거 [ref_id:0]"}]}],
                     "references": [{"id": "0", "sourceData": {"content": "원문"}}]}
        flagged = [{"text": "원인 확정", "refs": ["0"], "score": 0.4, "level": "근거와 다른 값·상태가 있음"}]

        async def retrieve(*args, **kwargs):
            return retrieved, 200

        async def generate(*args):
            yield "원인 확정 [ref_id:0]"

        async def ground(answer, result):
            self.assertEqual("원인 확정 [ref_id:0]", answer)
            self.assertIs(retrieved, result)
            return {"available": True, "checked": 1, "supported": 0, "flagged": flagged, "unchecked": 0,
                    "requests": 1, "seconds": 0.5, "threshold": 2.0}

        async def run():
            return [c async for c in stream_answer("process", "질문", "s", "", retrieve=retrieve,
                                                    generate=generate, ground=ground)]

        result = events(asyncio.run(run()))
        self.assertEqual(["grounding", "done"], [name for name, _ in result[-2:]])
        self.assertEqual(flagged, result[-1][1]["grounding"]["flagged"])
        self.assertIsNone(result[-1][1]["route"])

    def test_grounding_failure_keeps_answer_done(self):
        from decision import DecisionError
        from main import stream_answer

        async def retrieve(*args, **kwargs):
            return {"response": [{"content": [{"type": "text", "text": "근거 [ref_id:0]"}]}]}, 200

        async def generate(*args):
            yield "답변"

        async def ground(answer, result):
            raise DecisionError("detail", 429)

        async def run():
            return [c async for c in stream_answer("process", "질문", "s", "", retrieve=retrieve,
                                                    generate=generate, ground=ground)]

        result = events(asyncio.run(run()))
        report = next(data for name, data in result if name == "grounding")
        self.assertEqual({"available": False, "code": "DecisionError", "http_status": 429}, report)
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

    def test_ask_rejects_non_json_body(self):
        from decision import DecisionError, route_kb
        transport = httpx.MockTransport(lambda request: httpx.Response(200, text="<html>"))
        with patch.dict(os.environ, {"FOUNDRY_PROJECT_ENDPOINT": "https://a.services.ai.azure.com/api/projects/p"}):
            with self.assertRaises(DecisionError):
                asyncio.run(route_kb("질문", token_provider=token, transport=transport))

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
                                                        generate=generate, route=route, ground=passing_ground)]
            self.assertEqual(expected, events(asyncio.run(run()))[-1][0])
        for score, flagged in ((2.0, []), (1.99, [1.99])):
            transport, _ = grounding_transport(lambda claim, score=score: score)
            report = check("LOT0004는 Hold 상태입니다.[ref_id:0]", transport)
            self.assertEqual(flagged, [item["score"] for item in report["flagged"]])

    def test_claims_are_cited_sentences_and_table_rows(self):
        from decision import split_claims
        self.assertEqual([("LOT0004는 Hold 상태입니다.", ["0"]), ("처분은 선별입니다.", ["0"]),
                          ("Fabric / NCR-2026-0009 상태 접수", ["0", "1"]), ("알 수 없는 인용입니다.", ["9"])],
                         split_claims(ANSWER))
        self.assertEqual([("번호 목록 문장입니다.", ["0"]), ("글머리 목록 문장입니다.", ["1"])],
                         split_claims("3. 번호 목록 문장입니다.[ref_id:0]\n- 글머리 목록 문장입니다.[ref_id:1]"))

    def test_grounding_asks_once_per_cited_evidence_set(self):
        from decision import GROUNDING_LEVELS
        transport, calls = grounding_transport(lambda claim: 1.2 if claim.startswith("처분") else 3.8)
        report = check(ANSWER, transport)
        self.assertEqual(2, len(calls))
        bodies = sorted((json.loads(call.content) for call in calls), key=lambda body: len(body["questions"]))
        self.assertEqual("decision-1-1", bodies[0]["model"])
        self.assertEqual([{"ref_id": "0", "출처": "MES", "내용": "LOT0004 Hold, 처분 선별"},
                          {"ref_id": "1", "출처": "Fabric 운영 데이터", "내용": "NCR-2026-0009 접수"}],
                         json.loads(bodies[0]["state"])["근거"])
        question = bodies[1]["questions"]["c1"]
        self.assertEqual(("score", GROUNDING_LEVELS), (question["type"], question["criteria"]))
        self.assertTrue(question["instructions"].endswith("답변 문장: 처분은 선별입니다."))
        self.assertEqual({"available": True, "checked": 3, "supported": 2, "unchecked": 0, "requests": 2,
                          "threshold": 2.0}, {key: report[key] for key in
                                              ("available", "checked", "supported", "unchecked", "requests", "threshold")})
        self.assertEqual([{"text": "처분은 선별입니다.", "refs": ["0"], "score": 1.2,
                           "level": "핵심 사실이 근거에 없음"}], report["flagged"])

    def test_grounding_caps_each_evidence_body(self):
        from decision import EVIDENCE_CHARS
        long_result = {**RESULT, "references": [{"id": "0", "activitySource": 1,
                                                 "sourceData": {"content": "가" * (EVIDENCE_CHARS + 500)}}]}
        transport, calls = grounding_transport(lambda claim: 4.0)
        check("근거 문장입니다.[ref_id:0]", transport, long_result)
        self.assertEqual(EVIDENCE_CHARS, len(json.loads(json.loads(calls[0].content)["state"])["근거"][0]["내용"]))

    def test_failed_or_malformed_group_is_unchecked_not_supported(self):
        transport, _ = grounding_transport(lambda claim: 4.0, fail_when=lambda body: "Fabric" in body["state"])
        report = check(ANSWER, transport)
        self.assertEqual((True, 2, 1, []), (report["available"], report["checked"], report["unchecked"], report["flagged"]))
        transport, _ = grounding_transport(lambda claim: None if claim.startswith("처분") else 4.0)
        report = check(ANSWER, transport)
        self.assertEqual((1, 2), (report["checked"], report["unchecked"]))
        transport, _ = grounding_transport(lambda claim: 7.0)
        self.assertFalse(check(ANSWER, transport)["available"])

    def test_grounding_unavailable_when_every_group_fails(self):
        transport, _ = grounding_transport(lambda claim: 4.0, fail_when=lambda body: True)
        report = check(ANSWER, transport)
        self.assertEqual({"available": False, "code": "DecisionError", "http_status": 429},
                         {key: report[key] for key in ("available", "code", "http_status")})

    def test_answer_without_known_citations_needs_no_request(self):
        transport, calls = grounding_transport(lambda claim: 4.0)
        report = check("인용 없는 답변입니다.\n모르는 인용입니다.[ref_id:9]", transport)
        self.assertEqual((True, 0, 0), (report["available"], report["checked"], len(calls)))

    def test_grounding_reports_each_decision_request_and_response(self):
        transport, calls = grounding_transport(lambda claim: 1.2 if claim.startswith("처분") else 3.8)
        report = check(ANSWER, transport)
        sent = {tuple(sorted(item["ref_id"] for item in json.loads(json.loads(call.content)["state"])["근거"])):
                json.loads(call.content) for call in calls}
        self.assertEqual(2, len(report["calls"]))
        for call in report["calls"]:
            body = sent[tuple(call["refs"])]
            self.assertEqual("decision-1-1", call["request"]["model"])
            self.assertEqual(json.loads(body["state"]), call["request"]["state"])
            self.assertEqual(body["questions"], call["request"]["questions"])
            self.assertEqual(set(body["questions"]), set(call["response"]))
            self.assertIsInstance(call["seconds"], float)
        single = next(call for call in report["calls"] if call["refs"] == ["0"])
        self.assertEqual({"type": "score", "score": 1.2}, single["response"]["c1"])

    def test_displayed_request_keeps_web_iq_evidence_to_200_characters(self):
        page = "웹 문서 본문 " * 100
        result = {"activity": [{"id": 6, "knowledgeSourceName": "ks-process-webiq-v2"}],
                  "references": [{"id": "2", "activitySource": 6, "sourceData": {"content": {"content": page}}}]}
        transport, calls = grounding_transport(lambda claim: 4.0)
        report = check("공개 자료에 따르면 그렇습니다.[ref_id:2]", transport, result)
        sent = json.loads(json.loads(calls[0].content)["state"])["근거"][0]["내용"]
        shown = report["calls"][0]["request"]["state"]["근거"][0]
        self.assertEqual(len(page), len(sent))
        self.assertEqual(page[:200], shown["내용"])
        self.assertEqual(len(page), shown["전송_길이"])

    def test_failed_request_is_reported_without_response(self):
        transport, _ = grounding_transport(lambda claim: 4.0, fail_when=lambda body: "Fabric" in body["state"])
        report = check(ANSWER, transport)
        failed = next(call for call in report["calls"] if call["refs"] == ["0", "1"])
        self.assertEqual(({"code": "DecisionError", "http_status": 429}, None), (failed["error"], failed["response"]))

    def test_route_report_includes_decision_request_and_response(self):
        from decision import route_kb
        answer = choice("quality", 0.95)
        transport, calls = decision_transport((200, answer, {}))
        with patch.dict(os.environ, {"FOUNDRY_PROJECT_ENDPOINT": "https://a.services.ai.azure.com/api/projects/p",
                                     "DECISION_DEPLOYMENT_NAME": "decision-1-1"}):
            report = asyncio.run(route_kb("질문", token_provider=token, transport=transport))
        body = json.loads(calls[0].content)
        self.assertEqual({"model": "decision-1-1", "state": "질문", "questions": body["questions"]}, report["call"]["request"])
        self.assertEqual(answer["answers"], report["call"]["response"])

    def test_done_keeps_grounding_summary_without_repeating_calls(self):
        from main import stream_answer

        async def retrieve(*args, **kwargs):
            return {"response": [{"content": [{"type": "text", "text": "근거 [ref_id:0]"}]}]}, 200

        async def generate(*args):
            yield "답변"

        async def ground(answer, result):
            return {**(await passing_ground(answer, result)), "calls": [{"refs": ["0"]}]}

        async def run():
            return [c async for c in stream_answer("process", "질문", "s", "", retrieve=retrieve,
                                                    generate=generate, ground=ground)]

        result = events(asyncio.run(run()))
        self.assertEqual([{"refs": ["0"]}], next(data for name, data in result if name == "grounding")["calls"])
        self.assertNotIn("calls", result[-1][1]["grounding"])
        self.assertEqual(1, result[-1][1]["grounding"]["checked"])


if __name__ == "__main__":
    unittest.main()
