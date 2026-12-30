import test from "node:test";
import assert from "node:assert/strict";
import {kbLabel, routeAccepted, routeSummary, groundingSummary} from "../static/decision-view.js";

test("route summary names the chosen KB, its probability and the threshold", () => {
  assert.equal(kbLabel("ontology"), "Fabric IQ 온톨로지 · 관계 조회");
  assert.equal(routeSummary({kb: "quality", probability: 0.99994, seconds: 0.912, threshold: 0.8}),
    "Decision-1.1 자동 선택 → 품질 이슈 · 후속 조치 · 선택 확률 99.99% · 0.912초 (기준 80%)");
});

test("grounding summary counts cited sentences and lists the ones to compare with evidence", () => {
  assert.deepEqual(groundingSummary({available: true, checked: 12, supported: 12, flagged: [], unchecked: 0, seconds: 1.2}), {
    className: "grounding-ok",
    text: "✓ 근거 대조(Decision-1.1): 인용 문장 12개 모두 인용한 근거 원문과 일치 · 1.2초",
    items: []
  });
  const flagged = [{text: "처분은 선별입니다.", refs: ["4"], score: 1.2, level: "핵심 사실이 근거에 없음"}];
  assert.deepEqual(groundingSummary({available: true, checked: 12, supported: 11, flagged, unchecked: 2, seconds: 1.5}), {
    className: "grounding-warning",
    text: "⚠ 근거 대조(Decision-1.1): 인용 문장 12개 중 1개는 인용한 근거에서 바로 확인되지 않습니다. 아래 문장을 근거 카드와 비교하세요 · 대조 실패 2개 · 1.5초",
    items: flagged
  });
});

test("grounding summary separates nothing-to-check from unavailable", () => {
  assert.deepEqual(groundingSummary({available: true, checked: 0, supported: 0, flagged: [], unchecked: 0, seconds: 0}), {
    className: "grounding-info",
    text: "근거 대조(Decision-1.1): 반환 근거를 인용한 문장이 없어 대조하지 않았습니다.",
    items: []
  });
  assert.deepEqual(groundingSummary({available: false, code: "DecisionError", http_status: 429}), {
    className: "grounding-unavailable",
    text: "근거 대조 불가(DecisionError · HTTP 429). 답변 자체는 완료됐습니다.",
    items: []
  });
});

test("a below-threshold route is reported as on hold, not as the selected KB", () => {
  const route = {kb: "quality", probability: 0.6, seconds: 1, threshold: 0.8};
  assert.equal(routeAccepted(route), false);
  assert.equal(routeAccepted({...route, probability: 0.8}), true);
  assert.equal(routeSummary(route),
    "Decision-1.1 자동 선택 보류 → 가장 높은 후보 품질 이슈 · 후속 조치 · 선택 확률 60.00% · 1초 (기준 80%) · 조회하지 않았습니다");
});
