import test from "node:test";
import assert from "node:assert/strict";
import {kbLabel, routeAccepted, routeSummary, guardSummary} from "../static/decision-view.js";

test("route summary names the chosen KB, its probability and the threshold", () => {
  assert.equal(kbLabel("ontology"), "Fabric IQ 온톨로지 · 관계 조회");
  assert.equal(routeSummary({kb: "quality", probability: 0.99994, seconds: 0.912, threshold: 0.8}),
    "Decision-1.1 자동 선택 → 품질 이슈 · 후속 조치 · 선택 확률 99.99% · 0.912초 (기준 80%)");
});

test("guard summary distinguishes pass, warning and unavailable", () => {
  assert.deepEqual(guardSummary({available: true, flagged: false, probability: 0.00001, seconds: 0.8}), {
    className: "guard-ok",
    text: "✓ 답변 표현 점검(Decision-1.1): 원인 확정·출하 승인 표현 없음 · 해당 확률 0.00% · 0.8초"
  });
  assert.deepEqual(guardSummary({available: true, flagged: true, probability: 0.97, seconds: 0.8}), {
    className: "guard-warning",
    text: "⚠ 답변 표현 점검(Decision-1.1): 원인 확정 또는 출하 승인으로 읽힐 수 있는 표현이 있습니다. 근거와 함께 검토하세요 · 해당 확률 97.00% · 0.8초"
  });
  assert.deepEqual(guardSummary({available: false, code: "DecisionError", http_status: 429}), {
    className: "guard-unavailable",
    text: "답변 표현 점검 불가(DecisionError · HTTP 429). 답변 자체는 완료됐습니다."
  });
});

test("a below-threshold route is reported as on hold, not as the selected KB", () => {
  const route = {kb: "quality", probability: 0.6, seconds: 1, threshold: 0.8};
  assert.equal(routeAccepted(route), false);
  assert.equal(routeAccepted({...route, probability: 0.8}), true);
  assert.equal(routeSummary(route),
    "Decision-1.1 자동 선택 보류 → 가장 높은 후보 품질 이슈 · 후속 조치 · 선택 확률 60.00% · 1초 (기준 80%) · 조회하지 않았습니다");
});
