"""Microsoft-Decision-1.1로 KB를 고르고 답변 표현을 점검합니다. 사용자 위임 토큰은 보내지 않습니다."""

import asyncio
import os
import time
from urllib.parse import urlparse

from azure.identity.aio import DefaultAzureCredential, get_bearer_token_provider
import httpx

ROUTE_THRESHOLD = 0.8
GUARD_THRESHOLD = 0.5
ROUTE_OPTIONS = {
    "process": "공정 이해·현장 조회: MES의 로트 진행 상태·공정 이력·사용 설비, 장비 매뉴얼의 운전 기준·알람·점검 절차, "
               "공개 웹 기술 자료가 필요한 질문",
    "quality": "품질 이슈 조사·후속 조치: NCR·검사 결과·센서(FDC) 수치 분석, 작업지시서·교대 인수인계 기록, "
               "이메일·협업 요청 확인이 필요한 질문",
    "ontology": "Fabric IQ 온톨로지 관계 조회: 로트·설비·검사·NCR·처분 같은 엔터티가 서로 어떻게 연결되는지 묻는 질문"
                "(어느 설비가 어느 로트를 처리했는지, 로트와 연결된 NCR·검사·처분 건). 원인 분석·조치 이력·매뉴얼 기준·이메일은 제외",
}
GUARD_QUESTION = {
    "type": "noul",
    "instructions": "이 답변이 불량 원인을 확정된 사실로 단정하거나 출하·홀드 해제를 승인하는 표현을 포함하나요?",
    "criteria": {
        "true": "원인을 확정 사실로 단정하거나 출하·홀드 해제 승인을 표명함",
        "false": "원인은 가설·미확인으로 구분하고 출하·해제 승인을 표명하지 않음",
    },
}


class DecisionError(Exception):
    def __init__(self, message: str, http_status: int | None = None):
        super().__init__(message)
        self.http_status = http_status


def decision_url() -> str:
    parsed = urlparse(os.environ.get("FOUNDRY_PROJECT_ENDPOINT", ""))
    if parsed.scheme != "https" or not parsed.hostname:
        raise DecisionError("FOUNDRY_PROJECT_ENDPOINT가 HTTPS 주소가 아닙니다.")
    return f"https://{parsed.hostname}/providers/microsoft/v1/systemone"


async def ask(state: str, questions: dict, *, token_provider=None, transport=None) -> dict:
    if token_provider is None:
        async with DefaultAzureCredential() as credential:
            provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
            return await ask(state, questions, token_provider=provider, transport=transport)
    body = {"model": os.environ.get("DECISION_DEPLOYMENT_NAME", "decision-1-1"),
            "state": state, "questions": questions}
    async with httpx.AsyncClient(timeout=8, transport=transport) as client:
        for attempt in range(2):
            response = await client.post(decision_url(), json=body,
                                         headers={"Authorization": f"Bearer {await token_provider()}"})
            if response.status_code == 429 and attempt == 0:
                retry = response.headers.get("retry-after", "1")
                await asyncio.sleep(min(float(retry), 3) if retry.replace(".", "", 1).isdigit() else 1)
                continue
            if response.status_code != 200:
                raise DecisionError("Decision 호출이 실패했습니다.", response.status_code)
            try:
                payload = response.json()
            except ValueError:
                raise DecisionError("Decision 응답이 JSON이 아닙니다.") from None
            answers = payload.get("answers") if isinstance(payload, dict) else None
            if not isinstance(answers, dict):
                raise DecisionError("Decision 응답 형식이 올바르지 않습니다.")
            return answers


def probability(value) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 1:
        raise DecisionError("Decision 확률 값이 올바르지 않습니다.")
    return float(value)


async def route_kb(question: str, **kwargs) -> dict:
    started = time.monotonic()
    answers = await ask(question, {"kb": {
        "type": "choice", "instructions": "이 제조 현장 질문에 답하려면 어느 Knowledge Base를 조회해야 하나요?",
        "criteria": ROUTE_OPTIONS,
    }}, **kwargs)
    answer = answers.get("kb")
    choice = answer.get("choice") if isinstance(answer, dict) else None
    probabilities = answer.get("probabilities") if isinstance(answer, dict) else None
    if not isinstance(choice, str) or choice not in ROUTE_OPTIONS or not isinstance(probabilities, dict):
        raise DecisionError("Decision이 허용된 KB를 고르지 않았습니다.")
    return {
        "kb": choice, "probability": probability(probabilities.get(choice)),
        "probabilities": {name: probability(probabilities[name]) for name in ROUTE_OPTIONS if name in probabilities},
        "seconds": round(time.monotonic() - started, 3), "threshold": ROUTE_THRESHOLD,
    }


async def guard_answer(answer: str, **kwargs) -> dict:
    started = time.monotonic()
    answers = await ask(answer, {"claim": GUARD_QUESTION}, **kwargs)
    claim = answers.get("claim")
    if not isinstance(claim, dict):
        raise DecisionError("Decision 점검 응답 형식이 올바르지 않습니다.")
    value = probability(claim.get("noul"))
    return {"available": True, "flagged": value >= GUARD_THRESHOLD, "probability": value,
            "seconds": round(time.monotonic() - started, 3), "threshold": GUARD_THRESHOLD}
