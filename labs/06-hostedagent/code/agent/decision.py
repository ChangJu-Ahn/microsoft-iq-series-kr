"""Microsoft-Decision-1.1로 KB를 고르고 답변 문장을 인용 근거와 대조합니다. 사용자 위임 토큰은 보내지 않습니다."""

import asyncio
import json
import os
import re
import time
from urllib.parse import urlparse

from azure.identity.aio import DefaultAzureCredential, get_bearer_token_provider
import httpx

from trace_view import WEB_IQ_PREVIEW_LIMIT, source_content

ROUTE_THRESHOLD = 0.8
ROUTE_OPTIONS = {
    "process": "공정 이해·현장 조회: MES의 로트 진행 상태·공정 이력·사용 설비, 장비 매뉴얼의 운전 기준·알람·점검 절차, "
               "공개 웹 기술 자료가 필요한 질문",
    "quality": "품질 이슈 조사·후속 조치: NCR·검사 결과·센서(FDC) 수치 분석, 작업지시서·교대 인수인계 기록, "
               "이메일·협업 요청 확인이 필요한 질문",
    "ontology": "Fabric IQ 온톨로지 관계 조회: 로트·설비·검사·NCR·처분 같은 엔터티가 서로 어떻게 연결되는지 묻는 질문"
                "(어느 설비가 어느 로트를 처리했는지, 로트와 연결된 NCR·검사·처분 건). 원인 분석·조치 이력·매뉴얼 기준·이메일은 제외",
}
# 실제 답변 7개의 인용 문장 58개와 일부러 틀리게 바꾼 문장 169개로 정한 질문·임계값입니다(README 참고).
GROUNDING_THRESHOLD = 2.0
GROUNDING_LEVELS = ["근거와 다른 값·상태가 있음", "핵심 사실이 근거에 없음", "일부만 근거에 있음",
                    "대부분 근거에 있음", "모두 근거에 있음"]
GROUNDING_INSTRUCTIONS = ("근거 자료만 보고, 아래 답변 문장의 사실(수치·ID·날짜·상태·이름·관계)이 근거로 얼마나 "
                          "뒷받침되는지 고르세요. 반올림·번역·요약·표현 차이와 권고·주의 문구는 문제 삼지 않습니다.\n"
                          "답변 문장: ")
EVIDENCE_CHARS = 6000
SOURCE_LABELS = {
    "ks-process-mes-v2": "MES", "ks-process-webiq-v2": "Web IQ 공개 웹 자료",
    "ks-quality-manuals-v2": "내부 장비 매뉴얼", "ks-quality-handovers-v2": "교대 인수인계서",
    "ks-quality-workorders-v2": "작업지시서", "ks-quality-fabric-v2": "Fabric 운영 데이터",
    "ks-quality-workiq-v2": "Work IQ 협업 기록(메일·Teams)", "ks-fabric-ontology-v2": "Fabric IQ 온톨로지",
}
CITATION = re.compile(r"\[ref_id:([^\]]+)\]")


class DecisionError(Exception):
    def __init__(self, message: str, http_status: int | None = None):
        super().__init__(message)
        self.http_status = http_status


def decision_url() -> str:
    parsed = urlparse(os.environ.get("FOUNDRY_PROJECT_ENDPOINT", ""))
    if parsed.scheme != "https" or not parsed.hostname:
        raise DecisionError("FOUNDRY_PROJECT_ENDPOINT가 HTTPS 주소가 아닙니다.")
    return f"https://{parsed.hostname}/providers/microsoft/v1/systemone"


def deployment_name() -> str:
    return os.environ.get("DECISION_DEPLOYMENT_NAME", "decision-1-1")


async def ask(state: str, questions: dict, *, token_provider=None, transport=None) -> dict:
    if token_provider is None:
        async with DefaultAzureCredential() as credential:
            provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
            return await ask(state, questions, token_provider=provider, transport=transport)
    body = {"model": deployment_name(), "state": state, "questions": questions}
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
    questions = {"kb": {
        "type": "choice", "instructions": "이 제조 현장 질문에 답하려면 어느 Knowledge Base를 조회해야 하나요?",
        "criteria": ROUTE_OPTIONS,
    }}
    answers = await ask(question, questions, **kwargs)
    answer = answers.get("kb")
    choice = answer.get("choice") if isinstance(answer, dict) else None
    probabilities = answer.get("probabilities") if isinstance(answer, dict) else None
    if not isinstance(choice, str) or choice not in ROUTE_OPTIONS or not isinstance(probabilities, dict):
        raise DecisionError("Decision이 허용된 KB를 고르지 않았습니다.")
    return {
        "kb": choice, "probability": probability(probabilities.get(choice)),
        "probabilities": {name: probability(probabilities[name]) for name in ROUTE_OPTIONS if name in probabilities},
        "seconds": round(time.monotonic() - started, 3), "threshold": ROUTE_THRESHOLD,
        "call": {"request": {"model": deployment_name(), "state": question, "questions": questions}, "response": answers},
    }


def plain(text: str) -> str:
    text = re.sub(r"[*`#>]", "", CITATION.sub("", text)).replace("|", " / ")
    text = re.sub(r"^\s*\d+[.)]\s+", "", text)
    return re.sub(r"\s+", " ", text).strip(" /-")


def split_claims(answer: str) -> list[tuple[str, list[str]]]:
    """인용이 붙은 문장(인용 표시까지의 구간)과 인용이 있는 표의 행을 대조 단위로 나눕니다."""
    claims = []
    for line in answer.splitlines():
        if not CITATION.search(line):
            continue
        if line.lstrip().startswith("|"):
            claims.append((plain(line), sorted(set(CITATION.findall(line)))))
            continue
        for match in re.finditer(r"(.*?)((?:\s*\[ref_id:[^\]]+\])+)", line):
            text = plain(match.group(1))
            if len(text) >= 8:
                claims.append((text, sorted(set(CITATION.findall(match.group(2))))))
    return claims


def evidence_by_ref(result: dict) -> dict[str, dict]:
    sources = {str(row.get("id")): row.get("knowledgeSourceName") for row in result.get("activity") or []}
    evidence = {}
    for reference in result.get("references") or []:
        content = source_content(reference.get("sourceData"))
        if content:
            source = sources.get(str(reference.get("activitySource")))
            evidence[str(reference.get("id"))] = {"ref_id": str(reference.get("id")),
                                                  "출처": SOURCE_LABELS.get(source, source or "출처 미확인"),
                                                  "내용": content[0][:EVIDENCE_CHARS]}
    return evidence


def displayed_state(state: dict) -> dict:
    """화면에 보여 줄 요청 본문. Web IQ 근거는 이용 약관에 따라 200자만 표시합니다."""
    items = []
    for item in state["근거"]:
        if item["출처"] == SOURCE_LABELS["ks-process-webiq-v2"] and len(item["내용"]) > WEB_IQ_PREVIEW_LIMIT:
            item = {**item, "내용": item["내용"][:WEB_IQ_PREVIEW_LIMIT], "전송_길이": len(item["내용"])}
        items.append(item)
    return {"근거": items}


def grounding_score(answer) -> float:
    value = answer.get("score") if isinstance(answer, dict) else None
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= len(GROUNDING_LEVELS) - 1:
        raise DecisionError("Decision 근거 대조 응답 형식이 올바르지 않습니다.")
    return float(value)


async def check_grounding(answer: str, result: dict, *, token_provider=None, transport=None) -> dict:
    """같은 근거를 인용한 문장은 한 요청(state=근거 원문)에 질문 여러 개로 묶어 묻습니다."""
    if token_provider is None:
        async with DefaultAzureCredential() as credential:
            provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
            return await check_grounding(answer, result, token_provider=provider, transport=transport)
    started = time.monotonic()
    evidence = evidence_by_ref(result)
    groups: dict[tuple[str, ...], list[str]] = {}
    for text, refs in split_claims(answer):
        known = tuple(ref for ref in refs if ref in evidence)
        if known:
            groups.setdefault(known, []).append(text)
    gate = asyncio.Semaphore(8)
    calls = []

    async def score_group(refs, claims):
        state = {"근거": [evidence[ref] for ref in refs]}
        questions = {f"c{i}": {"type": "score", "instructions": GROUNDING_INSTRUCTIONS + claim,
                               "criteria": GROUNDING_LEVELS} for i, claim in enumerate(claims)}
        call = {"refs": list(refs), "response": None,
                "request": {"model": deployment_name(), "state": displayed_state(state), "questions": questions}}
        calls.append(call)
        call_started = time.monotonic()
        try:
            async with gate:
                call["response"] = await ask(json.dumps(state, ensure_ascii=False), questions,
                                             token_provider=token_provider, transport=transport)
            return [grounding_score(call["response"].get(f"c{i}")) for i in range(len(claims))]
        except (DecisionError, httpx.HTTPError) as exc:
            call["error"] = {"code": type(exc).__name__, "http_status": getattr(exc, "http_status", None)}
            raise
        finally:
            call["seconds"] = round(time.monotonic() - call_started, 3)

    results = await asyncio.gather(*(score_group(refs, claims) for refs, claims in groups.items()),
                                   return_exceptions=True)
    checked, unchecked, flagged, failure = 0, 0, [], None
    for (refs, claims), scores in zip(groups.items(), results):
        if isinstance(scores, (DecisionError, httpx.HTTPError)):
            unchecked += len(claims)
            failure = failure or scores
            continue
        if isinstance(scores, BaseException):
            raise scores
        checked += len(claims)
        flagged += [{"text": claim[:300], "refs": list(refs), "score": round(score, 2),
                     "level": GROUNDING_LEVELS[int(score + 0.5)]}
                    for claim, score in zip(claims, scores) if score < GROUNDING_THRESHOLD]
    if unchecked and not checked:
        return {"available": False, "code": type(failure).__name__,
                "http_status": getattr(failure, "http_status", None), "calls": calls}
    return {"available": True, "checked": checked, "supported": checked - len(flagged),
            "flagged": sorted(flagged, key=lambda item: item["score"]), "unchecked": unchecked,
            "requests": len(groups), "threshold": GROUNDING_THRESHOLD,
            "seconds": round(time.monotonic() - started, 3), "calls": calls}
