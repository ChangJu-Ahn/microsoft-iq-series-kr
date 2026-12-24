import json
from pathlib import Path
import sys
import unittest
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
QUALITY_KB = {"name": "quality-investigation-kb-v2", "models": [{"kind": "azureOpenAI", "azureOpenAIParameters": {
    "resourceUri": "https://r.openai.azure.com", "deploymentId": "gpt-6.1-sol",
    "modelName": "gpt-6.1-sol", "apiKey": "x", "authIdentity": None}}]}


class RetrievalTests(unittest.TestCase):
    def test_notebook_extraction_keeps_all_questions_for_the_same_kb(self):
        from questions import load_questions
        notebook = {"cells": [
            {"cell_type": "code", "source": [
                "first = '공정 질문 A'\n",
                "first_result = retrieve_v2_trace(PROCESS_KB_NAME, first)\n",
                "second = '공정 질문 B'\n",
                "second_result = retrieve_v2_trace(PROCESS_KB_NAME, second)\n",
                "third = '품질 질문'\n",
                "third_result = retrieve_v2_trace(QUALITY_KB_NAME, third)\n",
            ]}
        ]}
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "questions.ipynb"
            path.write_text(json.dumps(notebook))
            self.assertEqual([
                {"kb": "process", "question": "공정 질문 A"},
                {"kb": "process", "question": "공정 질문 B"},
                {"kb": "quality", "question": "품질 질문"},
            ], load_questions(path))

    def test_reasoning_effort_defaults_to_existing_medium_and_can_select_low(self):
        from agent.retrieval import make_request
        self.assertEqual({"kind": "medium"}, make_request("process", "q", "s", "")[1]["retrievalReasoningEffort"])
        for level in ("low", "medium"):
            with self.subTest(level=level):
                body = make_request("quality", "q", "s", "w", reasoning_effort=level)[1]
                self.assertEqual({"kind": level}, body["retrievalReasoningEffort"])
                self.assertEqual(4, len(body["knowledgeSourceParams"]))

    def test_invalid_reasoning_effort_is_rejected_not_silently_defaulted(self):
        from agent.retrieval import make_request
        for level in ("high", "minimal", "", "Low", None):
            with self.subTest(level=level), self.assertRaises(ValueError):
                make_request("process", "q", "s", "", reasoning_effort=level)

    def test_notebook_questions_are_extracted_without_execution(self):
        from questions import load_questions
        questions = load_questions()
        self.assertEqual({"process", "quality"}, {q["kb"] for q in questions})
        self.assertIn("MES에서 LOT0012 로트 상태를 확인하고", questions[0]["question"])
        self.assertIn("바로 직전 공정의 설비", questions[0]["question"])
        quality = next(q for q in questions if q["kb"] == "quality")
        self.assertIn("NCR-2026-0009", quality["question"])

    def test_process_catalog_replaces_warehouse_draft_with_requested_questions(self):
        from questions import load_questions
        questions = load_questions()
        self.assertEqual(["process"] * 3 + ["quality"] * 4, [q["kb"] for q in questions])
        self.assertEqual([
            "EQP-CVD01, EQP-IMPL01 장비 메뉴얼을 참고해서 주의할 내용이 있는지 살펴보자. "
            "그리고 그 주의할 내용에 대해서 인터넷에서는 어떤 내용으로 해결할 수 있는지도 "
            "검색해서 인사이트를 제공해 줘",
            "MES에서 현재 상태가 Hold인 로트정보 리스트를 검색해서 어떤 공정에서 로트가 "
            "홀드 되었는지 확인하자. 그리고 해당 공정은 어떤 작업을 하는지도 웹 사이트에서 "
            "찾아서 설명해 줘.",
        ], [q["question"] for q in questions if q["kb"] == "process"][1:])
        self.assertFalse(any("제품창고에서 대기 중인 로트를 3개" in q["question"] for q in questions))

    def test_quality_catalog_appends_requested_business_questions(self):
        from questions import load_questions
        questions = [q["question"] for q in load_questions() if q["kb"] == "quality"]
        self.assertEqual([
            "LOT0004 로트의 품질 이슈가 있었는지 확인해보자. 품질 이슈가 있었다면, 공정 및 "
            "사용 장비를 확인 해 해당 장비에서 발생한 센서 데이터에서 특이사항이 없었는지 "
            "확인해 보자. 마찬가지로 인수인계 교대서, 그리고 작업지시서, 그리고 내 이메일이나 "
            "업무 컨텍스트에서도 관련 내용이 없었는지 검색해서 요약해보자",
            "가장 최근에 발생한 5개의 품질 이슈를 확인해보자. 그리고 이 품질이슈의 검사결과, "
            "그리고 해당 장비에서 발생했던 센서데이터를 모두 취합해서 원인이 있을법한 내용을 "
            "조합해보자.",
        ], questions[2:])

    def test_quality_request_has_all_sources_and_delegated_headers(self):
        from agent.retrieval import make_request
        path, body, headers = make_request("quality", "질문", "search-token", "work-token")
        self.assertIn("quality-investigation-kb-v2", path)
        self.assertEqual(4, len(body["knowledgeSourceParams"]))
        self.assertEqual("search-token", headers["x-ms-query-source-authorization"])
        self.assertEqual("work-token", headers["x-ms-query-work-iq-source-authorization"])
        self.assertNotIn("token", json.dumps(body))

    def test_ontology_request_uses_search_token_as_source_authorization(self):
        from agent.retrieval import make_request
        path, body, headers = make_request("ontology", "질문", "search-token", "")
        self.assertIn("fabric-ontology-kb-v2", path)
        self.assertEqual([{"knowledgeSourceName": "ks-fabric-ontology-v2", "kind": "fabricOntology",
                           "includeReferences": True, "includeReferenceSourceData": True}],
                         body["knowledgeSourceParams"])
        self.assertEqual("search-token", headers["x-ms-query-source-authorization"])
        self.assertNotIn("x-ms-query-work-iq-source-authorization", headers)

    def test_ontology_definitions_copy_quality_model_without_keys(self):
        from ontology_kb import definitions
        ks, kb = definitions(QUALITY_KB)
        self.assertEqual("fabricOntology", ks["kind"])
        self.assertEqual("886f686b-1a26-421a-95fc-fd89ef0b0ba8", ks["fabricOntologyParameters"]["workspaceId"])
        self.assertEqual("56278809-a31a-48ab-9584-ba258861d97f", ks["fabricOntologyParameters"]["ontologyId"])
        self.assertEqual([{"name": "ks-fabric-ontology-v2"}], kb["knowledgeSources"])
        self.assertEqual("gpt-6.1-sol", kb["models"][0]["azureOpenAIParameters"]["modelName"])
        self.assertIsNone(kb["models"][0]["azureOpenAIParameters"]["apiKey"])
        self.assertEqual("x", QUALITY_KB["models"][0]["azureOpenAIParameters"]["apiKey"])
        self.assertEqual({"kind": "medium"}, kb["retrievalReasoningEffort"])
        self.assertEqual("answerSynthesis", kb["outputMode"])

    def test_ontology_drift_reports_mismatch_only(self):
        from ontology_kb import definitions, drift
        ks, kb = definitions(QUALITY_KB)
        self.assertEqual([], drift(ks, ks))
        self.assertEqual([], drift({**kb, "@odata.etag": "x", "description": "changed"}, kb))
        other = {**ks, "fabricOntologyParameters": {**ks["fabricOntologyParameters"], "ontologyId": "x"}}
        self.assertEqual(["fabricOntologyParameters.ontologyId"], drift(other, ks))
        self.assertEqual(["models.modelName"], drift({**kb, "models": [
            {"kind": "azureOpenAI", "azureOpenAIParameters": {"modelName": "gpt-5.2"}}]}, kb))

    def test_ontology_reference_is_attributed_and_previewed(self):
        sys.path.insert(0, str(ROOT / "agent"))
        sys.path.insert(0, str(ROOT.parents[1] / "05-foundry-iq/helper/code"))
        from agent.retrieval import assess
        from trace_view import debug_trace
        result = {
            "response": [{"content": [{"type": "text", "text": "연결된 NCR은 32건입니다. [ref_id:0]"}]}],
            "activity": [{"type": "modelQueryPlanning", "id": 0, "elapsedMs": 1944},
                         {"type": "fabricOntology", "id": 1, "knowledgeSourceName": "ks-fabric-ontology-v2",
                          "count": 1},
                         {"type": "agenticReasoning", "id": 3, "retrievalReasoningEffort": {"kind": "medium"}}],
            "references": [{"type": "fabricOntology", "id": "0", "activitySource": 1,
                            "sourceData": {"fabricAnswer": "EQP-CMP01 처리 로트에 연결된 NCR은 32건",
                                           "fabricRawData": "[]"}}],
        }
        report = assess("ontology", result, 200)
        self.assertTrue(report["passed"])
        self.assertEqual(1, report["sources"][0]["cited"])
        reference = debug_trace(result)["references"][0]
        self.assertEqual("available", reference["sourceContentStatus"])
        self.assertIn("32건", reference["sourcePreview"])

    def test_quality_requires_workiq_token(self):
        from agent.retrieval import make_request
        with self.assertRaises(ValueError):
            make_request("quality", "질문", "search-token", "")

    def test_unknown_kb_is_rejected(self):
        from agent.retrieval import make_request
        with self.assertRaises(ValueError):
            make_request("../arbitrary", "질문", "search-token", "")

    def test_partial_http_is_not_success_even_with_references(self):
        from agent.retrieval import assess
        result = {"response": [{"content": [{"type": "text", "text": "답변 [ref_id:0]"}]}],
                  "activity": [{"id": 1, "knowledgeSourceName": "ks-process-mes-v2", "count": 1}],
                  "references": [{"id": "0", "activitySource": 1}]}
        report = assess("process", result, 206)
        self.assertFalse(report["passed"])
        self.assertEqual(1, report["sources"][0]["references"])
        self.assertEqual(2, len(report["missing_sources"]))

    def test_error_and_unresolved_citations_fail(self):
        from agent.retrieval import assess
        report = assess("quality", {
            "activity": [{"id": 1, "error": {"code": "Forbidden"}}],
            "response": [{"content": [{"type": "text", "text": "답변 [ref_id:missing]"}]}],
        }, 200)
        self.assertFalse(report["passed"])
        self.assertEqual(["missing"], report["unresolved_citations"])
        self.assertEqual(["Forbidden"], report["error_codes"])


if __name__ == "__main__":
    unittest.main()
