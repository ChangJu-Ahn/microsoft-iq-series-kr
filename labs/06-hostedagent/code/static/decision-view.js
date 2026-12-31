const kbLabels = {
  process: "공정 이해 · 현장 조회",
  quality: "품질 이슈 · 후속 조치",
  ontology: "Fabric IQ 온톨로지 · 관계 조회"
};

const percent = value => `${(value * 100).toFixed(2)}%`;

export function kbLabel(kb) {
  return kbLabels[kb] || kb;
}

export function routeAccepted(route) {
  return route.probability >= route.threshold;
}

export function routeSummary(route) {
  const detail = `선택 확률 ${percent(route.probability)} · ${route.seconds}초 (기준 ${Math.round(route.threshold * 100)}%)`;
  return routeAccepted(route)
    ? `Decision-1.1 자동 선택 → ${kbLabel(route.kb)} · ${detail}`
    : `Decision-1.1 자동 선택 보류 → 가장 높은 후보 ${kbLabel(route.kb)} · ${detail} · 조회하지 않았습니다`;
}

export function groundingSummary(report) {
  if (!report.available) {
    return {
      className: "grounding-unavailable",
      text: `근거 대조 불가(${report.code}${report.http_status ? ` · HTTP ${report.http_status}` : ""}). 답변 자체는 완료됐습니다.`,
      items: []
    };
  }
  if (!report.checked) {
    return {className: "grounding-info", text: "근거 대조(Decision-1.1): 반환 근거를 인용한 문장이 없어 대조하지 않았습니다.", items: []};
  }
  const tail = `${report.unchecked ? ` · 대조 실패 ${report.unchecked}개` : ""} · ${report.seconds}초`;
  return report.flagged.length
    ? {className: "grounding-warning",
       text: `⚠ 근거 대조(Decision-1.1): 인용 문장 ${report.checked}개 중 ${report.flagged.length}개는 인용한 근거에서 바로 확인되지 않습니다. 아래 문장을 근거 카드와 비교하세요${tail}`,
       items: report.flagged}
    : {className: "grounding-ok", text: `✓ 근거 대조(Decision-1.1): 인용 문장 ${report.checked}개 모두 인용한 근거 원문과 일치${tail}`, items: []};
}

export function decisionCalls({route, grounding}) {
  const calls = [];
  if (route?.call) {
    calls.push({title: "KB 자동 선택 · 요청", meta: `입력: 사용자 질문 · 출력: ${kbLabel(route.kb)} (${percent(route.probability)})`,
      rows: [], request: route.call.request, response: route.call.response});
  }
  for (const [index, call] of (grounding?.calls || []).entries()) {
    const rows = Object.entries(call.request.questions).map(([name, question]) => {
      const raw = call.response?.[name]?.score;
      const score = Number.isFinite(raw) ? Math.round(raw * 100) / 100 : null;
      return {sentence: question.instructions.split("답변 문장: ").at(-1), score,
        level: score === null ? "응답 없음" : question.criteria[Math.round(raw)]};
    });
    const failure = call.error ? ` · 실패 ${call.error.code}${call.error.http_status ? ` · HTTP ${call.error.http_status}` : ""}` : "";
    calls.push({title: `근거 대조 · 요청 ${index + 1}`,
      meta: `인용 근거 ${call.refs.join("·")} · 문장 ${rows.length}개 · ${call.seconds}초${failure}`,
      rows, request: call.request, response: call.response});
  }
  return calls;
}
