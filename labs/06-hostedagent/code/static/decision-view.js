const kbLabels = {
  process: "공정 이해 · 현장 조회",
  quality: "품질 이슈 · 후속 조치",
  ontology: "Fabric IQ 온톨로지 · 관계 조회"
};

const percent = value => `${(value * 100).toFixed(2)}%`;

export function kbLabel(kb) {
  return kbLabels[kb] || kb;
}

export function routeSummary(route) {
  return `Decision-1.1 자동 선택 → ${kbLabel(route.kb)} · 선택 확률 ${percent(route.probability)} · ${route.seconds}초 (기준 ${Math.round(route.threshold * 100)}%)`;
}

export function guardSummary(guard) {
  if (!guard.available) {
    return {
      className: "guard-unavailable",
      text: `답변 표현 점검 불가(${guard.code}${guard.http_status ? ` · HTTP ${guard.http_status}` : ""}). 답변 자체는 완료됐습니다.`
    };
  }
  const detail = `해당 확률 ${percent(guard.probability)} · ${guard.seconds}초`;
  return guard.flagged
    ? {className: "guard-warning", text: `⚠ 답변 표현 점검(Decision-1.1): 원인 확정 또는 출하 승인으로 읽힐 수 있는 표현이 있습니다. 근거와 함께 검토하세요 · ${detail}`}
    : {className: "guard-ok", text: `✓ 답변 표현 점검(Decision-1.1): 원인 확정·출하 승인 표현 없음 · ${detail}`};
}
