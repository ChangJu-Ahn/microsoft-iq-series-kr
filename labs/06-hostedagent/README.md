# 06. Foundry IQ Hosted Agent 웹 데모

> **발표자용 참고 구현입니다. 참가자가 직접 만드는 실습이 아닙니다.**
> 참가자는 [05 Foundry IQ](../05-foundry-iq/README.md)에서 KB를 구성하고 API로 검증합니다.
> 이 데모는 그 결과를 **Entra ID 로그인 → 웹 사이트 → Microsoft Foundry Hosted Agent → Foundry IQ**의 서비스 흐름으로 보여줍니다.

**[배포된 웹 데모 열기](https://ca-iq-demo-web.agreeabledune-2db01c8e.eastus2.azurecontainerapps.io)**

계정 없는 고객에게는 **[클릭스루 데모 바로가기](https://ca-iq-demo-web.agreeabledune-2db01c8e.eastus2.azurecontainerapps.io/demo)**를 공유하세요. [아웃룩 이메일](https://ca-iq-demo-web.agreeabledune-2db01c8e.eastus2.azurecontainerapps.io/demo/mail), [Foundry IQ 설정](https://ca-iq-demo-web.agreeabledune-2db01c8e.eastus2.azurecontainerapps.io/demo/foundry), [Fabric IQ 두 화면](https://ca-iq-demo-web.agreeabledune-2db01c8e.eastus2.azurecontainerapps.io/demo/fabric)도 로그인 없이 열립니다.

상단의 **CJ 전자 시나리오**에서 고객 배경을 먼저 읽고 질문을 시작할 수 있습니다. [시나리오 페이지](https://ca-iq-demo-web.agreeabledune-2db01c8e.eastus2.azurecontainerapps.io/scenario)는 로그인 없이 열리며, **GitHub 레포** 링크로 원본 실습 자료에 이동할 수 있습니다.

**리얼 데모**의 질문 실행·질문 목록·KB 설명 조회에는 Entra ID 로그인이 필요합니다. 시작 화면·공개 시나리오·**클릭스루 데모**에는 필요하지 않습니다. 리얼 데모에서 품질 질문을 실행하기 전에는 **해당 Fabric workspace에 연결된 현재 용량이 Active인지** 확인해야 합니다. 2026-12-24 기준 용량은 `rg-microsoft-iq-series`의 `fabricchangjuv2`(F2)입니다. 과거 구성의 `fabriciqv20917`을 현재 용량이라고 가정하거나 다른 용량을 임의로 재개하지 마세요.

### 로그인 없는 클릭스루 데모

시작 화면의 **Entra ID로 로그인**은 기존 리얼 데모를 그대로 실행합니다. 옆의 **데모 · 로그인 없이 체험**은 별도 `/demo` 경로입니다. 고객에게는 배포된 웹 주소 뒤에 `/demo`를 붙여 공유합니다. 메일만 보여줄 때는 `/demo/mail`을 사용합니다.

- **목표:** 계정 없는 고객도 같은 화면에서 KB 선택 → 질문 선택 → 답변 재생 → 인용 근거 펼치기 → 답변과 근거 원문의 대조 결과 → Foundry IQ 실행 기록 확인을 체험합니다.
- **범위:** 공정 KB 2개·품질 KB 2개 질문의 실제 Medium 실행 기록입니다. 2026-12-31에 현재 모델(KB `gpt-6.1-sol`, 답변 `gpt-6.2-sol`)로 다시 녹화했으며 Decision-1.1 근거 대조 결과도 함께 재생합니다. 각 답변은 연결된 **모든 KS(공정 3개, 품질 4개)**의 반환 근거와 최종 답변 인용을 검사합니다. 기존 실습 질문을 바탕으로 전체 KS 조회에 필요한 질문 범위를 명시하며, 리얼 데모의 질문 목록은 변경하지 않습니다.
- **메일:** **아웃룩 이메일 보기**를 누르면 별도 읽기 전용 화면이 열립니다. 지정된 Outlook 생산 폴더에서 기록한 **가상 업무 메일 10개 각각을 클릭하면 해당 본문 전체**가 표시됩니다. 제목·본문 검색도 가능합니다. 데모의 Work IQ 근거 카드에서는 확인된 메일의 로컬 사본을 열 수 있고, 기록 안의 인증 필요 Outlook URL도 이 사본으로 연결합니다. 실제 Outlook 연결·발송 기능은 없습니다.
- **Foundry IQ 설정:** **Foundry IQ 설정 보기**에서 선택한 공정·품질 KB의 실제 Azure AI Search 포털 화면을 확인합니다. 두 KB를 전환하고, 연결된 KS 설명과 검색·답변 지시문 전문을 펼칠 수 있습니다. 계정 표시를 제외한 화면 기록이며, 저장·삭제·포털 채팅은 실행하지 않습니다.
- **Fabric IQ 화면:** **Fabric IQ 화면 보기**에서 **같은 온톨로지의 구버전 그래프와 신버전 화면**을 전환합니다. 두 화면 모두 사용자가 펼쳐 놓은 배치를 기록했으므로 첫 진입부터 노드가 겹치지 않는 배치를 그대로 보여줍니다. 11개 엔터티·18개 관계를 표시하며, 신버전은 `Inspection` 선택 상태입니다. 화면 맞춤·150%·200% 확대와 크게 보기를 지원합니다. 실제 그래프 재배치·쿼리·편집은 하지 않습니다.
- **공통 이동 메뉴:** 아웃룩·Foundry IQ·Fabric IQ 페이지 모두 상단에 질문 데모·아웃룩 이메일·Foundry IQ 설정·Fabric IQ 화면 메뉴를 유지하고 현재 페이지를 강조합니다.
- **MES 목업:** **MES 목업 보기**는 [기존 공개 Mock MES](https://mock-mes.greenrock-bb44c93a.koreacentral.azurecontainerapps.io/)를 새 탭으로 엽니다. 이 버튼은 외부 목업에 실제 접속하며, 정적 응답 재생이나 실운영 MES 접근을 의미하지 않습니다. 목업 사이트 장애 시 해당 참고 화면은 열리지 않을 수 있지만 나머지 데모는 계속 사용할 수 있습니다.
- **구분:** 답변·근거·실행 기록 렌더러는 리얼 데모와 공유합니다. 클릭스루는 저장된 delta를 짧게 재생할 뿐 새 모델·검색·M365 호출을 하지 않습니다. 표의 시간은 **기록 당시 실제 실행값**이며 현재 재생 속도나 현재 서비스 상태가 아닙니다. 자유 질문과 Low 비교는 리얼 데모에서 사용합니다.
- **오류:** 기록 파일 누락·잘못된 질문·불완전한 기록은 오류로 표시하며, 실제 API 호출이나 임의 답변으로 대체하지 않습니다. 재생 중 **중지** 후 다시 실행할 수 있습니다.
- **공개 범위:** 실제 메일 주소·세션·토큰은 넣지 않습니다. 실습 자료에 포함된 가상 업무 본문과 공개 가능한 응답만 정적 파일로 제공하므로, 이 파일의 내용은 로그인 없이 누구나 읽을 수 있습니다.

#### 처음 방문하는 고객을 위한 11단계 가이드

`/demo`의 기록 로딩이 끝나면 첫 방문에만 강조 테두리와 설명 카드가 자동으로 표시됩니다. **건너뛰기** 또는 **Esc**로 닫고, 상단 **11단계 가이드 다시 보기**로 언제든 다시 시작합니다. 리얼 데모에서는 표시하지 않습니다.

| 단계 | 직접 체험할 내용 |
| --- | --- |
| 1–4 | 아웃룩 이메일 → Foundry IQ 설정 → Fabric IQ 두 화면 → MES 목업 열기 |
| 5–6 | 조회할 KB 선택 → 데모 질문 전문 확인·선택 |
| 7 | 응답 재생. 완료된 뒤에만 다음 단계로 진행 |
| 8 | KS별 반환·인용 배지, 조합된 답변, 문장 옆 출처와 검색 본문 확인 |
| 9 | Decision-1.1 근거 대조 결과: 인용한 근거에서 바로 확인되지 않는 문장과 근거 카드 비교 |
| 10 | Foundry IQ 실행 기록 체크박스 열기 |
| 11 | 타임라인, 계획 → 검색 → 답변 합성, 관찰된 Fan-out 설명 |

참고 화면은 새 탭에서 확인한 뒤 원래 가이드 탭으로 돌아와 **다음**을 누릅니다. 실제 열람을 자동으로 판정하거나 방문을 강제하지 않습니다. 현재 KB·질문을 그대로 써도 되며, 질문 선택 팝업이 열리면 가이드는 잠시 숨겨집니다. 재생 중지·실패 시 완료된 답변으로 넘어가지 않고 다시 재생하도록 안내합니다. 결과 안내 중 KB나 질문을 바꾸면 재생 단계로 돌아갑니다.

가이드의 종료 여부만 브라우저 `localStorage`의 `iq-demo-tour-v1`에 저장합니다. 사용자 정보·토큰·답변은 저장하지 않으며 추적·분석 요청도 보내지 않습니다. 저장이 차단되면 안내 메시지를 표시하고 현재 페이지에서 계속 사용할 수 있습니다. 브라우저 사이트 데이터를 지우면 첫 방문 안내가 다시 표시됩니다.

Fan-out은 기록된 조회 시간 구간의 겹침을 뜻합니다. 활동 ID는 실행 순서가 아니고, 계획 패스·동일 소스 추가 호출 수를 재검색 루프 수로 해석하지 않습니다. 기록에 Fan-out 배지가 없으면 이를 명시하며, 병렬 실행을 만들어 보여주지 않습니다.

로컬에서는 아래 웹 서버 실행 후 `http://localhost:8000/demo`를 엽니다. 참고 화면은 `/demo/mail`, `/demo/foundry?kb=process` 또는 `?kb=quality`, `/demo/fabric?view=legacy` 또는 `?view=new`로 직접 공유할 수 있습니다. Python 웹 의존성만 준비되어 있으면 클릭스루 자체에는 Azure CLI 로그인·Entra 계정·실제 KB가 필요하지 않습니다. `WEB_ORIGIN`은 실행 주소와 맞춥니다. 서버 종료로 로컬 데모를 정리하며, 데모 사용이 Azure 리소스를 새로 만들지는 않습니다.

기록 데이터는 [recordings.json](code/static/demo/recordings.json)과 [mail.json](code/static/demo/mail.json)입니다. 갱신할 때 실제 실행에서 토큰·쿠키·요청 헤더를 제외하고 `status → evidence → trace → delta* → done` 이벤트를 기록하고, 각 질문의 `recorded_at`을 유지합니다. 모든 KS의 실제 반환·최종 인용 여부와 공개 가능 내용을 확인한 후 테스트합니다. 성공 배지나 인용을 수동으로 만들어 넣지 마세요.

설정 전문은 [iq-settings.json](code/static/demo/iq-settings.json), 화면은 [공정 KB](code/static/demo/foundry-process.png)·[품질 KB](code/static/demo/foundry-quality.png)·[Fabric 구버전](code/static/demo/fabric-legacy.png)·[Fabric 신버전](code/static/demo/fabric-new.png)에 있습니다. 공정 KB·Fabric 구버전은 제공된 이미지, 품질 KB·Fabric 신버전은 로그인된 브라우저에서 캡처한 화면을 사용했습니다. 원본 첨부파일은 변경하지 않고 공개 사본의 상단 계정 영역만 제외했습니다. 캡처 안의 표시 상태는 현재 서비스 상태를 보장하지 않습니다.

## 1. 무엇을 보여주는 데모인가

- 한 번의 질문을 Foundry IQ가 어떻게 계획하고 여러 원본에 나누어 조회하는지 확인합니다.
- 근거 기반 답변을 스트리밍하고, 답변과 별도로 실제 검색·도구 호출·인용 연결을 보여줍니다.
- 답변의 Markdown 제목·강조·목록·표·인용문·코드 블록을 읽기 쉬운 서식으로 표시합니다. 원문 인용 ID는 유지합니다.
- 같은 질문을 Low/Medium으로 실행해 계획·검색 횟수와 지연을 비교합니다.
- 선택한 Knowledge Base(KB)와 연결된 Knowledge Source(KS)의 역할을 설명으로 확인합니다.
- 상단 연결도에서 Entra 인증·웹·Foundry Hosted Agent·Foundry IQ와 각 지식원의 데이터 역할을 확인합니다. 선택한 KB만 강조하며 실제 호출 완료를 뜻하지는 않습니다.
- **KB 자동 선택:** 현장 사용자는 어느 시스템에 물어야 할지 모릅니다. `자동 선택`을 고르면 작은 판단 모델 Microsoft-Decision-1.1이 공정·품질·온톨로지 KB 중 하나를 고르고 선택 확률을 보여줍니다.
- **답변 근거 대조:** 답변이 끝나면 Decision-1.1이 인용이 붙은 문장마다 **인용한 근거 원문에 그 사실이 실제로 있는지** 판정합니다. 근거에서 바로 확인되지 않는 문장은 목록으로 보여 주고 근거 카드로 연결합니다.
- **Fabric IQ 온톨로지 직접 조회:** Foundry IQ의 Fabric Ontology 지식원으로 로트·설비·검사·NCR·처분의 관계를 사용자 권한으로 조회합니다.

이 데모는 Ignite 2026에서 발표된 **Microsoft IQ**(Work IQ·Fabric IQ·Foundry IQ·Web IQ를 묶어 재사용하는 기업 컨텍스트 계층)를 직접 구성한 예입니다. 단계마다 역할에 맞는 모델을 씁니다.

| 단계 | 모델 | 역할 |
| --- | --- | --- |
| KB 자동 선택·답변 근거 대조 | `Microsoft-Decision-1.1` (배포 `decision-1-1`) | 문장을 만들지 않고 정해진 선택지·척도에 확률만 반환 |
| Foundry IQ 계획·검색·합성 | `gpt-6.1-sol` | KB가 지원하는 최신 모델 |
| 최종 답변 스트리밍 | `gpt-6.2-sol` | Hosted Agent의 답변 작성 |

이 구현은 **커스텀 코드 기반 Microsoft Foundry Hosted Agent**입니다. `azure-ai-agentserver-invocations`의 `InvocationAgentServerHost`를 사용하며 **Microsoft Agent Framework(MAF) 구현이 아닙니다.** 배포 스크립트는 `iq-workshop-demo`의 새 버전이 `active`인지 확인하고 업로드·다운로드 ZIP 해시를 대조합니다. 일반 API 서버에 Agent라는 이름만 붙이거나 Prompt Agent로 대체하지 않았습니다. 두 KB를 자동 결합하거나 원인 확정·출하 승인·업무 조치를 실행하지는 않습니다.

## 2. 아키텍처와 실행 흐름

```text
사용자 브라우저
  ├─ Entra ID 로그인
  └─ 웹: Container Apps HTTPS / 로컬 localhost:8000
       ├─ 로그인 세션·사용자 토큰 관리
       ├─ KB·KS 설명 GET → Azure AI Search
       └─ SSE 중계 → Microsoft Foundry Hosted Agent
                       ├─ (자동 선택일 때) Decision-1.1 → KB 선택
                       ├─ Foundry IQ KB retrieve
                       │   ├─ 공정: MES + 내부 매뉴얼 + Web IQ
                       │   ├─ 품질: Fabric + 작업지시서 + 인수인계서 + Work IQ
                       │   └─ 온톨로지: Fabric IQ Ontology
                       ├─ activity·references 파싱 → 디버그 trace
                       ├─ KB 답변에 근거한 모델 생성 → 실제 텍스트 delta
                       └─ Decision-1.1 → 답변 문장 ↔ 인용 근거 원문 대조
```

1. 웹에서 로그인한 사용자의 Search·Work IQ 위임 토큰을 취득합니다.
2. 웹의 서비스 호출 자격 증명(클라우드 Managed Identity / 로컬 Azure CLI)으로 Hosted Agent에 인증합니다. KB·질문·추론 강도를 보내고, 로그인 사용자의 위임 토큰은 질문과 분리된 전용 헤더로 전달합니다.
3. Agent가 기존 KB를 조회합니다. **KB retrieve 자체는 비스트리밍**이며 계획·검색·답변 합성이 끝난 응답을 받습니다.
4. 같은 응답에서 소스별 근거 상태와 디버그 정보를 파싱합니다. 이를 위해 추가 모델/검색을 호출하지 않습니다.
5. **리얼 데모에서는** 별도 모델 호출이 KB 답변의 사실·인용을 바탕으로 최종 답변을 **실제 토큰 스트리밍**합니다. 완성된 답변을 잘라 보내는 방식이 아닙니다. 클릭스루 `/demo`는 이 경로를 호출하지 않고 공개 정적 기록만 재생합니다.

이벤트는 `status → (route) → evidence → trace → status → delta* → status → grounding → done` 순서로 전달됩니다. `route`는 자동 선택일 때만 옵니다. 자동 선택 확률이 80% 미만이거나 Decision 호출이 실패하면 조회 없이 `error`(`route_uncertain`/`route_failed`)로 끝납니다. 근거 대조가 모두 실패하면 `grounding`에 `available: false`를 보내고 답변은 정상 완료합니다. 오류는 `error`로 종결하며, 완료 이벤트 없이 끊긴 응답은 미완료로 표시합니다. KB 합성 외에 최종 모델 호출 비용이 추가됩니다.

## 3. 폴더와 소스코드

**모든 소스·테스트·배포 정의는 [code/](code/)에 있습니다.** GitHub에는 아래 실행 자료와 이 README를 올립니다. 개인 설정·실행 로그·작업 이력은 공개 파일에 포함하지 않습니다.

```text
06-hostedagent/
├── README.md                  # 이 문서: 기능·구조·실행·배포·운영
├── .gitignore                 # 로컬 설정·로그·환경·작업 이력 제외
└── code/
    ├── web.py                 # Entra 로그인·세션·SSE 중계
    ├── catalog.py             # 실제 KB·KS 설명 조회
    ├── questions.py           # 05 노트북의 질문 추출
    ├── scenario.py            # 00 고객 브리프·기존 도식의 로컬/컨테이너 경로
    ├── setup_identity.py      # 전용 웹 앱 등록
    ├── deploy.py              # Foundry Hosted Agent 배포
    ├── deploy_web.py          # Container Apps 웹 배포
    ├── evaluate.py            # 모든 노트북 질문 회귀(+ 자동 선택·근거 대조)
    ├── ontology_kb.py         # Fabric IQ 온톨로지 KS·KB 생성(이미 있으면 비교만)
    ├── requirements.txt       # 개발·배포·검증 의존성
    ├── requirements-web.txt   # 웹 이미지 전용 의존성
    ├── package.json          # Markdown 파서 버전·브라우저 자산 생성·JS 테스트
    ├── package-lock.json
    ├── .npmrc                 # 특정 조직 registry에 고정되지 않는 잠금 파일
    ├── .env.example           # 로컬 설정 예제
    ├── Dockerfile
    ├── .dockerignore
    ├── agent/                 # Hosted Agent와 KB 호출·근거·trace 처리
    ├── static/                # 공통 UI, demo.js 재생, tour.* 가이드, mail.* 메일, iq.* 설정·그래프 화면
    │   └── demo/              # 공개 JSON 3개·화면 PNG 4개 (인증 정보 없음)
    ├── infra/                 # Container Apps·ACR·identity Bicep
    ├── scripts/               # 고정 버전 Markdown 브라우저 번들 생성
    └── tests/                 # Python / JavaScript 회귀 테스트
```

제작 중 사용한 계획서·작업 보고서는 참고 자료에 포함하지 않습니다. 기능·실행·배포 안내는 이 README에서 확인합니다. `logs/`, `.copilot-azure/`, `.azure/`, `.venv/`, `node_modules/`, `code/.env`는 [.gitignore](.gitignore)로 제외하며, `logs/`는 배포·평가 스크립트가 필요할 때 생성합니다.

테스트, `package-lock.json`, [Markdown 브라우저 번들](code/static/markdown-it.js)은 불필요한 산출물이 아닙니다. 각각 회귀 검증, 의존성 재현, CDN 없는 웹 실행에 필요하므로 유지합니다.

GitHub 업로드 전 저장소 루트에서 `git add --dry-run labs/06-hostedagent`로 포함할 파일을 확인하세요. `.env`, 로그, 가상환경 또는 `node_modules`가 보이면 먼저 제외 규칙을 확인하고, 무시된 파일을 `git add -f`로 포함하지 마세요.

| 읽을 파일 | 확인할 내용 |
| --- | --- |
| [web.py](code/web.py) | 로그인, 세션 만료·CSRF·동시 요청 제한, Managed Identity, SSE 중계 |
| [agent/main.py](code/agent/main.py) | Invocations 입력, KB 호출, 상태·trace·모델 delta 전송 |
| [agent/retrieval.py](code/agent/retrieval.py) | 공정 3·품질 4·온톨로지 1개 KS 요청, Low/Medium, 소스 근거·인용 판정 |
| [agent/decision.py](code/agent/decision.py) | Decision-1.1 호출, KB 자동 선택(80%)·답변 문장과 인용 근거 대조(척도 2.0 미만 경고) |
| [agent/trace_view.py](code/agent/trace_view.py) | 05 파서 재사용, trace 집계·비밀값 마스킹·실제 본문 필드 추출 |
| [catalog.py](code/catalog.py) | KB의 실제 연결 목록을 따라 KS 설명 조회, 반환 필드 제한 |
| [static/app.js](code/static/app.js), [static/trace.js](code/static/trace.js), [static/comparison.js](code/static/comparison.js) | 질문·KB 설명 사이드바·토글·디버그·동일 질문 비교 UI |
| [static/markdown.js](code/static/markdown.js), [scripts/vendor-markdown.mjs](code/scripts/vendor-markdown.mjs) | 안전한 Markdown 렌더링과 오프라인 브라우저 라이브러리 생성 |
| [static/references.js](code/static/references.js) | 출처 이름·실제 reference 연결·인용 근거 카드·안전한 원문 링크 |
| [static/decision-view.js](code/static/decision-view.js) | 자동 선택 결과·근거 대조 요약 문구 |
| [static/question-picker.js](code/static/question-picker.js) | 모든 05 실습 질문의 팝업 목록, Knowledge Base 연결, 직접 입력 구분 |
| [static/scenario.html](code/static/scenario.html), [static/scenario-render.js](code/static/scenario-render.js), [scenario.py](code/scenario.py) | 00 README 기반 공개 시나리오 페이지, 목차·도식·원본 링크 |
| [questions.py](code/questions.py) | 원본 노트북을 실행하지 않고 AST로 질문 추출 |
| [deploy.py](code/deploy.py), [deploy_web.py](code/deploy_web.py), [infra/](code/infra/) | Agent 배포와 웹 배포의 차이, 패키징·권한·리소스 정의 |
| [evaluate.py](code/evaluate.py), [tests/](code/tests/) | 실제 질문 회귀와 로컬 자동 검증 |

의존하는 원본은 [05 노트북](../05-foundry-iq/kb_retrieve_test.ipynb), [기존 trace 파서](../05-foundry-iq/helper/code/retrieval_trace.py), [00 고객 브리프](../00-getting-started/README.md)와 [도식](../00-getting-started/assets/)입니다. 이 폴더를 단독 복사하기보다 저장소 구조를 유지하세요. Agent 배포 ZIP에는 파서를 포함하고, 웹 이미지에는 추출한 질문 JSON과 공개 시나리오 README·SVG 도식 2개를 포함합니다.

## 4. 화면 사용법

### CJ 전자 시나리오

상단의 **CJ 전자 시나리오** 링크는 별도 페이지를 새 탭으로 열어 현재 작성 중인 질문을 유지합니다. 00 README의 고객 상황·페인포인트·실습 흐름·완료 기준·주의사항을 생략하지 않고 HTML로 표시합니다.

- 목차에서 원하는 절로 이동하고, 기존 SVG 도식 2개는 클릭해 크게 볼 수 있습니다.
- 원문 Markdown의 상대 문서 링크는 GitHub의 해당 파일로 연결합니다.
- **질문하러 가기** 버튼으로 웹의 질문 화면에 돌아옵니다.
- 시나리오 문서 읽기에는 로그인이 필요 없으며, 모델·Knowledge Base 조회는 실행하지 않습니다.
- 문서의 사실·시나리오를 별도로 복제하지 않습니다. 00 README를 변경한 뒤 웹을 재배포하면 본문과 도식에 반영됩니다. 실제 실행 질문은 05 질문 팝업을 기준으로 합니다.

### 질문·답변과 모드 비교

1. Entra ID로 로그인합니다.
2. **05 실습 질문 보기** 버튼을 누르면 팝업에서 공정·품질 질문의 전문을 볼 수 있습니다. 원하는 항목의 **이 질문 사용**을 누르면 해당 Knowledge Base와 입력란이 함께 바뀝니다.
3. 선택한 질문을 수정하거나 입력란에 직접 작성합니다. 팝업은 **닫기** 또는 Esc로 닫을 수 있으며, 닫기만 하면 작성 중인 내용은 바뀌지 않습니다.
4. 추론 강도를 선택하고 **근거 조회 & 답변 생성**을 누릅니다.
5. 소스별 응답·인용과 답변의 미확인 항목을 확인합니다.

목록은 [05 노트북](../05-foundry-iq/kb_retrieve_test.ipynb)의 실제 조회 질문 전부를 사용합니다. 같은 Knowledge Base에 질문이 추가되어도 첫 질문만 남기지 않습니다. 팝업에서는 긴 문장을 줄이지 않고 전문을 표시하며, 선택 후 입력란에도 같은 원문을 넣습니다.

현재 소스에서 추출되는 목록은 **공정 3개·품질 4개, 총 7개**입니다. 공정에는 LOT0012 조건부 조사, EQP-CVD01·EQP-IMPL01 매뉴얼과 공개 해결 자료, Hold 로트와 공정 설명이 있습니다. **품질 이슈 · 후속 조치**에는 지정 NCR 후속 조치, 메일에서 시작하는 조사, LOT0004의 운영·문서·업무 컨텍스트 종합 조사, 최근 품질 이슈 5건의 검사·센서 근거 조사가 있습니다. [전체 호출 목록](#현재-노트북의-전체-호출-목록)에 원문과 상태를 기록했습니다. 질문의 등록과 실제 원격 검증은 별개이며, Hold 질문을 실행하기 전에 운영 MES KS의 `list_lots` 등록을 확인합니다.

팝업을 열거나 질문을 선택하는 것만으로 채팅·모델 호출을 실행하지 않습니다. 선택한 질문을 편집하면 직접 입력으로 표시합니다. Knowledge Base를 직접 변경할 때 실습 질문을 선택 중이면 해당 KB의 첫 질문으로 맞추고, 직접 작성 중인 내용은 유지합니다. 질문 목록 조회가 실패해도 직접 입력은 사용할 수 있습니다.

공정 KB의 기본 질문은 [05 노트북](../05-foundry-iq/kb_retrieve_test.ipynb)에 있는 다음 문장을 그대로 사용합니다.

> MES에서 LOT0012 로트 상태를 확인하고, 현재 진행 중인 공정에서 이슈가 있는지 확인해보자. 만약 이슈가 있다면, 바로 직전 공정의 설비를 확인해서 해당 설비를 내부 장비 문서를 통해서 어떤 이슈가 있을법한지 검토해 보고, 이 이슈 사항이 웹 상에서 다른 회사에서도 문제가 발생했는지 퍼블릭하게 확인해서 전체적인 요약본을 제공해

사용자가 상세 절차·안전 지침을 질문마다 반복해서 입력하는 방식이 아닙니다. KB 지침에는 소스 역할·공개 검색 제한이 있고, Agent의 최종 모델 지침에는 확인 사실·미확인 구분과 인용 유지가 있습니다. **직전 공정 추적을 강제하는 코드나 외부 검색어 보안 필터는 아닙니다.** 실제 이력 연결과 공개 가능한 검색어인지는 반환 로그로 확인해야 합니다. 질문을 수정할 때는 노트북을 변경하고 웹을 재배포하면 패키징되는 질문 JSON도 함께 갱신됩니다. 이 작업이 원격 KB 지침을 변경하는 것은 아닙니다.

답변은 스트리밍 중에도 누적 Markdown을 화면 프레임 단위로 렌더링합니다. 생성 중 아직 닫히지 않은 서식은 후속 토큰이 오면 완성됩니다. 중지·실패 시에는 그때까지 받은 답변을 남기고 미완료 상태를 표시합니다.

`markdown-it`의 원시 HTML 기능은 끄고, 링크는 HTTP(S)만 허용합니다. 새 창 링크에는 `noopener noreferrer`를 적용하고 외부 이미지를 자동 로드하지 않습니다. 모델이 만든 HTML·스크립트를 실행하지 않으며, CSP도 유지합니다.

답변의 `[ref_id:…]`는 **MES·내부 매뉴얼·Web IQ 등 출처 이름과 ID가 있는 배지**로 표시합니다. 배지를 선택하면 답변 아래의 해당 근거 카드가 펼쳐집니다. 제목·본문·직접 원문 URL은 API에 실제 반환된 것만 사용합니다. URL이 없으면 없다고 표시하고, 미연결·중복 ID는 **근거 미확인**으로 표시합니다. 코드 블록이나 기존 링크 안의 인용 문자열은 배지로 바꾸지 않습니다.

근거 본문은 JSON 앞부분이 아니라 `sourceData.snippet`, `chunk`, `content`, `text` 등 **실제 텍스트 필드를 먼저 추출**해 표시합니다. Fabric은 `sourceData.fabricAnswer`에 담긴 **Fabric Data Agent의 반환 답변**을 추출합니다. 이는 원본 DB의 전체 행이나 SQL/GQL 실행 결과를 직접 보여준다는 뜻은 아닙니다. GUID·문서 ID·Blob URL은 접힌 메타데이터로 분리합니다. reference당 최대 12,000자를 표시하며, 이를 넘으면 원래 본문 길이와 잘림을 명시합니다. 본문 필드가 없으면 메타데이터를 대신 보여주지 않습니다. API가 반환한 범위를 표시하므로 문서 전체 또는 모델이 실제 사용한 정확한 문장 범위를 뜻하지 않습니다. 추가 모델 요약이나 별도 문서 재조회는 하지 않습니다.

이전 Agent 응답에서 본문이 누락된 근거는 화면의 토글만 켜서 복구할 수 없습니다. 수정된 Agent로 질문을 다시 실행해야 새 응답의 본문을 볼 수 있습니다.

근거 카드는 최종 답변에 실제 등장한 인용만 보여주며, 디버그 토글을 켜지 않아도 확인할 수 있습니다. 같은 질문의 모드 비교 표는 답변·근거 카드 뒤에 배치했습니다.

**Low / Medium은 Foundry IQ 검색 추론 강도**입니다. 최종 스트리밍 모델 설정은 변경하지 않습니다.

| 모드 | 동작 |
| --- | --- |
| Low | LLM으로 한 번 계획하고 하위 쿼리를 만들어 소스를 선택·검색합니다. Low도 쿼리 분할을 합니다. |
| Medium — 기본 | 최초 결과를 평가하고 필요할 때 후속 계획·검색을 수행합니다. 항상 재검색하거나 항상 느린 것은 아닙니다. |

`retrievalReasoningEffort.kind`를 요청별로 지정하므로 KB 저장 설정은 바뀌지 않습니다. 같은 KB·같은 질문을 각각 실행하면 비교 표에 결과가 남습니다. **모드 변경만으로 자동 재호출하지 않습니다.**

최근 완료 실행 10개를 브라우저 메모리에만 유지합니다. 다른 질문·KB를 섞지 않으며 새로고침하면 기록을 지웁니다.

| 측정값 | 기준 |
| --- | --- |
| KB 조회 | Agent의 retrieve 호출 직전부터 응답 수신까지. 계획·검색·KB 합성과 왕복 통신 포함 |
| 모델 생성 구간 | KB 응답 후 별도 모델 호출부터 생성·수신 완료까지 |
| 첫 답변 / 전체·Agent | Agent handler 시작 기준, 첫 텍스트 delta / 전체 완료 |
| 첫 답변 / 전체·브라우저 | 버튼을 누른 시점 기준. 인증·네트워크·기동·스트림 수신 포함 |

병렬 활동 시간을 합산하지 않습니다. 캐시·원본 상태·콜드 스타트·답변 길이도 지연에 영향을 주므로 단일 실행으로 성능 우열을 단정하지 마세요.

### Foundry IQ 실행 기록 — Debug 토글

답변 아래 토글을 켜면 **동일 KB 응답**의 `activity`와 `references`를 확인합니다. 토글 변경은 추가 조회·모델 호출을 발생시키지 않습니다.

- **요청/API 보고 강도:** 요청한 모드와 `agenticReasoning.retrievalReasoningEffort`의 실제 보고값. 미반환이면 “미제공”.
- **요약·타임라인:** 계획 패스·검색/도구 호출·동일 소스 추가 호출·KB 합성 수, 시각·소요 시간·결과 수·토큰.
- **fan-out 배지:** 다른 소스 조회 활동(같은 지식원 호출 포함)과 `startedAt`~`completedAt` 구간이 겹치는 행의 ID 옆에 표시합니다. 기존 `overlaps` 관찰값을 사용하며 모델 계획·합성 활동이나 시각이 누락된 조회에는 붙이지 않습니다. 서버의 fan-out 그룹 ID나 인과관계를 뜻하지 않으며, 활동 ID 순서나 배지 유무만으로 직렬 실행을 단정하지 않습니다.
- **실제 하위 쿼리:** 소스별 `*Arguments`를 공통 형식으로 파싱해 검색문·도구·필터·결과 수·경고/오류를 먼저 표시합니다. MCP의 로트 ID 같은 실제 도구 입력도 읽을 수 있고, 각 카드 아래의 상세 JSON은 기본적으로 접혀 있습니다.
- **추가 호출:** 같은 소스의 이전/후속 activity ID, 검색문·입력·관련 결과 수를 나란히 비교합니다. 원본 상세 필드는 아래에서 펼쳐 볼 수 있습니다. 해석하지 못하는 새 유형은 추측하지 않고 상세 JSON 확인을 안내합니다.
- **인용 연결:** `activity.id → reference.activitySource → reference.id → [ref_id:…]`, 해당 reference의 실제 본문과 접힌 상세 JSON.
- **Decision-1.1 입력 → 출력(5절):** 답변이 끝난 뒤 Agent가 Decision-1.1에 **실제로 보낸 요청 본문**(`model`, `state` = 인용 근거 원문, `questions` = 문장별 척도 질문)과 **받은 응답**(문장별 `score`·`confidence`·단계별 `probabilities`)을 요청마다 보여 줍니다. 문장·점수·가장 가까운 단계를 먼저 표로 읽고, 원본 JSON은 접혀 있습니다. 리얼 데모에서 KB 자동 선택을 쓰면 그 요청(질문·선택지)과 응답(선택·확률)도 함께 표시합니다. 인증 토큰은 넣지 않습니다. Web IQ 근거는 이용 약관에 따라 200자만 표시하고 `전송_길이`로 실제 보낸 길이를 적습니다. 클릭스루 `/demo`도 녹화된 요청·응답을 같은 방식으로 보여 줍니다.

**내부 추론 전문은 아닙니다.** 계획 패스 수나 같은 소스 추가 호출 수를 재검색 루프 횟수로 단정하지 않습니다. 추가 호출에는 병렬 하위 검색도 포함됩니다. 반환되지 않은 재조회 이유는 추측하지 않으며, KB 답변 인용과 최종 Agent 답변 인용도 구분합니다.

2번 실행 과정은 **1차 계획·조회 → 2차 계획·조회 → KB 답변 합성**처럼 반환된 계획 활동을 기준으로 묶어 보여줍니다. 각 단계의 시간·입력/출력 토큰·검색문·결과 수는 먼저 읽을 수 있고 **‘근거 · 활동별 반환 JSON’**은 접혀 있습니다. 이는 시간순 표시용 묶음이며 서버가 제공한 iteration ID나 인과관계를 새로 만들어 낸 것이 아닙니다. 계획 활동이 없으면 계획 연결 미제공으로 표시합니다. 검색 추론 활동은 API에 있을 때만 표시하며 이를 임의로 별도의 결과 평가 단계라고 부르지 않습니다.

요약의 계획·합성 I/O 토큰은 해당 활동의 명시된 입력/출력 토큰만 합산합니다. 별도 `agenticReasoning`의 추론 토큰을 중복 합산하지 않으며 전체 청구 토큰으로 해석하지 않습니다.

디버그에는 로그인 사용자가 접근 가능한 내부 문서·메일 발췌가 포함될 수 있습니다. 화면 공유 대상을 확인하세요.

### KB 자동 선택·답변 근거 대조·온톨로지 KB

KB 자동 선택과 온톨로지 KB는 리얼 데모에만 있습니다. 답변 근거 대조는 클릭스루 `/demo`에서도 녹화된 결과로 보여 줍니다.

- **자동 선택 · Decision-1.1:** KB 목록 맨 위에서 고릅니다. 질문을 실행하면 Decision-1.1이 공정·품질·온톨로지 중 하나를 고르고 `Decision-1.1 자동 선택 → 품질 이슈 · 후속 조치 · 선택 확률 99.99%`처럼 표시합니다. 연결도와 오른쪽 패널도 고른 KB로 바뀝니다. 선택 확률이 **80% 미만**이면 조회하지 않고 직접 선택하라고 안내합니다. 품질 KB로 갈 수 있으므로 로그인 때 이미 동의한 Work IQ 위임 토큰도 Agent에 전달합니다. 실제 조회에는 품질 KB로 갈 때만 사용하고, Decision에는 사용자 토큰을 보내지 않습니다.
- **답변 근거 대조 · Decision-1.1:** 최종 답변 모델은 근거 원문이 아니라 KB가 합성한 답변을 받아 다시 씁니다. 그래서 KB 합성과 최종 작성 어느 단계에서든 근거에 없는 내용이 섞일 수 있습니다. 답변이 끝나면 `[ref_id:…]`가 붙은 문장(표는 행 단위)을 그 인용이 가리키는 **근거 원문**과 대조합니다.
  - 같은 근거를 인용한 문장은 한 요청으로 묶습니다(`state` = 근거 원문, 질문 = 문장별 `score`). 답변 하나에 약 1~2초, 요청 1~12회였습니다.
  - 척도는 `근거와 다른 값·상태가 있음`(0) · `핵심 사실이 근거에 없음`(1) · `일부만 근거에 있음`(2) · `대부분 근거에 있음`(3) · `모두 근거에 있음`(4)입니다. 가중 평균 점수가 **2.0 미만**이면 "인용한 근거에서 바로 확인되지 않습니다"로 표시하고, 문장과 근거 배지를 나열합니다. 답변을 막거나 고치지 않습니다.
  - 근거 원문(메일·Fabric 결과 포함)은 Agent 자격 증명으로 같은 Foundry 리소스의 Decision 배포에 전달됩니다. 사용자 토큰은 보내지 않습니다. 근거 하나당 최대 6,000자만 보냅니다.
  - 대조 호출이 일부만 실패하면 "대조 실패 n개"로, 모두 실패하면 "근거 대조 불가"로 표시하고 답변은 그대로 완료합니다.
- **근거 대조의 측정 결과(2026-12-30):** 실제 답변 7개(공정 2·품질 3·온톨로지 2)의 인용 문장 58개와, 같은 문장을 일부러 틀리게 바꾼 169개로 질문 형식과 기준을 골랐습니다. 같은 입력을 다시 실행해도 결과가 같았습니다.

  | 바꾼 방식 | 경고로 잡은 수 |
  | --- | --- |
  | 숫자 변경(예: 37.4 → 66.58) | 15/17 |
  | ID 변경(예: NCR-2026-0009 → NCR-2026-0097) | 25/25 |
  | 날짜 변경 | 3/3 |
  | 상태 뒤집기(예: 승인 → 반려, Fail → Pass) | 15/24 |
  | "원인 확정·출하 승인" 문장 덧붙이기 | 57/58 |
  | 다른 근거와 짝짓기(엉뚱한 출처 인용) | 40/42 |
  | **합계** | **155/169 (92%)** |
  | 바꾸지 않은 원래 문장 | 58개 중 4개 경고 |

  원래 문장의 경고 4개를 근거 원문과 직접 대조했습니다. 1개는 Fabric 오류 메시지를 인용하며 다른 내용을 말한 **실제 출처 오류**, 2개는 근거에 없는 해석("이번 5건과 무관" 등), 1개는 의역("리트라이가 많아 보였다" → "카드 재시도가 늘었다")을 못 알아본 오탐이었습니다. 처음 시험한 예/아니오(`noul`) 방식은 탐지율은 비슷했지만 원래 문장 21%에 경고를 내 채택하지 않았습니다.
- **한계:** 인용이 없는 문장은 대조하지 않습니다. 근거와 대조할 뿐 근거 자체가 맞는지는 판단하지 않습니다. 상태 뒤집기는 15/24로 놓칠 수 있습니다. 측정 표본이 작으므로 정확도 보장값이 아닙니다. Foundry 기본 평가기(Groundedness 등)의 판정 모델로는 Microsoft-Decision-1만 지원되고 1.1은 지원되지 않아, 이 데모는 Decision-1.1에 직접 척도 질문을 보냅니다. 근거: [Microsoft-Decision-1.1 사용](https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision) · [판정 모델로 평가하기](https://learn.microsoft.com/azure/foundry/observability/how-to/decision-model-judge)
- **Fabric IQ 온톨로지 · 관계 조회:** Fabric의 `Factory_Ontology_NewExperience` 온톨로지를 Foundry IQ의 Fabric Ontology 지식원으로 직접 조회합니다. 질문 팝업에 예시 2개가 있습니다(노트북 질문이 아닌 데모용 추가 질문). 로트·설비·검사·NCR·처분의 관계를 묻는 질문에 맞고, 원인 분석은 품질 KB를 사용합니다. Medium 조회는 약 60~90초 걸립니다. Search 서비스가 Fabric 온톨로지를 호출할 때 내부 제한이 100초이므로, "LOT0004와 연결된 설비·검사·처분 관계"처럼 넓은 관계 질문은 HTTP 502(timeout)로 실패할 수 있습니다. 식별자를 좁혀 묻는 것이 좋습니다.

자동 선택 임계값 80%는 정답률을 보장하는 값이 아니라 데모의 운영 기준입니다. 사전 실측에서 노트북 7문항과 온톨로지 2문항은 모두 맞는 KB로 99.9% 이상 선택됐고, "LOT0004에 무슨 일이 있었어?"처럼 모호한 질문은 공정 88%였습니다. 라벨된 데이터로 측정한 정확도가 아니므로 정확도 수치를 주장하지 않습니다.

### 오른쪽 Knowledge Base 패널

질문·답변을 보면서 오른쪽 패널에서 선택한 KB의 **이름·설명·기본 추론 강도**와 실제 연결된 KS 각각의 **이름·유형·설명**을 함께 확인합니다. 넓은 화면에서는 패널이 스크롤을 따라가며, 모바일에서는 질문·답변 아래로 배치됩니다.

- 로그인 직후와 KB 선택 변경 시 자동으로 갱신합니다. 접두사가 아니라 실제 `knowledgeSources` 연결을 따릅니다.
- 모델·검색 생성은 실행하지 않지만 정의 GET 호출은 발생합니다.
- 연결 주소·키·인증·모델 자격 증명은 브라우저에 보내지 않습니다.
- 정의 조회 권한은 retrieve 권한과 다를 수 있습니다. 403이면 권한을 확인하며, 가상의 설명으로 대체하지 않습니다.
- 설명 조회 오류는 오른쪽 패널에 표시하고 질문·답변 영역은 그대로 유지합니다. 패널 갱신은 채팅/모델 호출을 실행하지 않습니다.

## 5. 인증과 필수 조건

**Entra 로그인만으로 Work IQ/Fabric 원본 권한이 생기지는 않습니다.**

| 경계 | 필요한 인증 |
| --- | --- |
| 사용자 → 웹 | 전용 single-tenant Entra 웹 앱의 authorization code + PKCE |
| 웹 → Hosted Agent | 로컬은 Azure CLI 사용자, Container Apps는 Managed Identity. `https://ai.azure.com/.default` |
| Agent → KB | 로그인한 사용자의 Search 토큰 |
| KB → Fabric | 같은 Search 토큰을 `x-ms-query-source-authorization`에 전달 |
| KB → Work IQ | `api://<WORKIQ_APP_ID>/access_as_user` 토큰을 별도 헤더로 전달 |
| Agent → 모델 | Foundry가 제공한 Agent 런타임 자격 증명 |

웹은 Work IQ → Search 순서로 같은 사용자에게 로그인·동의를 받습니다. 사용자 토큰은 서버 메모리의 MSAL 캐시에 보관하고 `x-client-search-authorization`, `x-client-workiq-authorization` 헤더로 Agent에 전달합니다. 질문·모델 입력·브라우저 저장소·평가 로그에는 넣지 않습니다. 브라우저에는 불투명 HttpOnly 세션 ID만 전달합니다.

준비할 항목:

- Python 3.11 이상, Azure CLI와 올바른 워크숍 구독 로그인. 배포 런타임은 Python 3.13입니다.
- 기존 Foundry 프로젝트·모델·공정/품질 KB·7개 KS. 이 데모가 원본 구성을 처음부터 만들지는 않습니다.
- 사용자에게 Search Index Data Reader, Work IQ 사용량 과금 할당(Copilot 라이선스와 별개)과 테넌트 활성화, Fabric 원본 접근 권한·위임 동의. 오른쪽 Knowledge Base 패널에는 정의 읽기 권한도 필요합니다.
- 품질 질문용 Fabric capacity **Active** 상태.
- 배포 수행 계정에 리소스·역할 할당 생성과 Entra 앱 설정 권한.
- JavaScript 테스트에는 Node.js 22.7 이상. 웹 실행 자체에는 Node.js가 필요하지 않습니다.

## 6. 로컬 준비·실행

명령은 **저장소 루트**에서 시작합니다. 소스는 `code/`, 가상환경은 상위 `.venv/`, 로컬 설정은 `code/.env`, 로그는 상위 `logs/`에 둡니다. 기존 가상환경은 경로를 옮기지 않고 재사용합니다.

```bash
cd labs/06-hostedagent
python3 -m venv .venv
.venv/bin/python -m pip install -r code/requirements.txt
cd code
test -f .env || cp .env.example .env
chmod 600 .env
```

이미 `.venv`가 준비돼 있으면 생성 단계를 생략하고, 기존 `.env`를 덮어쓰지 않습니다. 구조 정리 시 기존 로컬 설정도 `code/.env`로 이동했습니다. 실제 비밀값은 출력·커밋하지 마세요.

[설정 예제](code/.env.example)는 진행자 검증 환경입니다. 다음 값을 자신의 환경에 맞게 확인합니다.

| 환경 변수 | 용도 |
| --- | --- |
| `TENANT_ID` | 사용자 로그인 테넌트 |
| `ENTRA_CLIENT_ID`, `ENTRA_CLIENT_SECRET` | 전용 웹 앱과 비밀값 |
| `WORKIQ_APP_ID` | 기존 Work IQ KS용 API 앱 ID |
| `SEARCH_ENDPOINT` | 기존 KB가 있는 Search 서비스 |
| `FOUNDRY_PROJECT_ENDPOINT` | 기존 Foundry 프로젝트 |
| `HOSTED_AGENT_NAME`, `HOSTED_AGENT_ENDPOINT` | 배포/호출할 Hosted Agent |
| `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Agent의 최종 스트리밍 모델 |
| `DECISION_DEPLOYMENT_NAME` | KB 자동 선택·답변 근거 대조에 쓰는 Microsoft-Decision-1.1 배포 이름 |
| `AZURE_SUBSCRIPTION_ID` | 로컬 CLI 및 배포 구독. Container Apps에서는 Managed Identity를 우선 사용 |
| `WEB_ORIGIN` | 로컬 `http://localhost:8000`, 클라우드는 배포된 HTTPS origin |
| `OTEL_SDK_DISABLED` | 검증 구성은 `true`, 요청/토큰 tracing 수집 비활성화 |

Container Apps의 `AZURE_CLIENT_ID`는 배포 identity의 client ID입니다. `QUESTION_SET_PATH`는 컨테이너에 패키징된 질문 JSON 경로이며 로컬 노트북 조회에는 설정하지 않습니다. `SCENARIO_CONTENT_DIR`는 컨테이너의 공개 시나리오 파일 경로로 Dockerfile에서 지정하며, 로컬에서는 00 폴더를 그대로 읽습니다.

### Entra 웹 앱 등록

기존 앱이 있으면 새로 만들지 않습니다. Web redirect URI `http://localhost:8000/auth/callback`, Azure Cognitive Search delegated `user_impersonation`, 기존 Work IQ API의 delegated `access_as_user`와 필요한 동의를 확인합니다.

**새 전용 앱이 필요할 때만**, `code/`에서:

```bash
../.venv/bin/python setup_identity.py
```

같은 이름의 앱·기존 로컬 자격 증명이 있으면 중복 생성하지 않습니다. 비밀키는 30일 만료, `code/.env`에 권한 0600으로만 저장합니다. 생성 이력은 로컬 `logs/identity.json`에 기록하며 기존 Work IQ 앱을 변경하지 않습니다.

### 웹 서버 시작

`code/`에서:

```bash
../.venv/bin/python -m uvicorn web:app --host 127.0.0.1 --port 8000 --no-access-log
```

[localhost:8000](http://localhost:8000)에서 로그인합니다. `--no-access-log`는 callback URL의 authorization code가 접근 로그에 남지 않게 합니다. 로그인 세션은 최대 1시간, 미완료 로그인은 10분이며 서버 재시작 시 재로그인합니다.

## 7. Agent 배포와 웹 배포

**두 배포는 별개입니다.** 아래 명령은 모두 `code/`에서 실행하며 Azure 리소스 변경·과금이 발생합니다.

### Microsoft Foundry Hosted Agent

```bash
../.venv/bin/python deploy.py
```

- 공식 `azure-ai-projects` SDK로 기존 프로젝트에 새 Agent 버전을 만듭니다.
- Agent 코드와 05의 기존 trace 파서를 ZIP에 포함합니다. `.env`·노트북 출력·평가 로그는 제외합니다.
- `active`와 다운로드 ZIP 해시 일치를 확인합니다. 결과는 로컬 `logs/deployment.json`에 기록합니다.
- Foundry/Search/모델을 새로 만들지 않습니다. 검증 환경의 azd 기본 계정 불일치 때문에, 공유 기본 계정은 바꾸지 않고 구독을 지정한 SDK 경로를 사용합니다.
- `decision.py`도 ZIP에 포함하고 `DECISION_DEPLOYMENT_NAME`을 Agent 환경 변수로 넘깁니다.

### Decision 모델과 온톨로지 KB (최초 1회)

Decision-1.1 배포가 없으면 먼저 만듭니다. 이름에 `microsoft`를 넣을 수 없어 `decision-1-1`을 사용합니다. 용량을 너무 낮게 잡으면 분당 요청 제한(429)에 걸리므로 검증 환경은 50으로 설정했습니다.

```bash
az cognitiveservices account deployment create -g rg-microsoft-iq-series -n foundry-changju-kr-v2 \
  --deployment-name decision-1-1 --model-name Microsoft-Decision-1.1 --model-version 1 \
  --model-format Microsoft --sku-name GlobalStandard --sku-capacity 50
```

온톨로지 KS·KB는 `code/`에서 만듭니다. 품질 KB의 모델 설정을 복사하며, 이미 있으면 설정을 비교만 하고 덮어쓰지 않습니다. 다르면 차이를 출력하고 실패합니다.

```bash
../.venv/bin/python ontology_kb.py
```

생성과 데모의 조회 모두 `2026-11-01-preview`를 사용합니다. GA `2026-10-01`은 MCP·Fabric Data Agent·Fabric Ontology·Work IQ KS를 지원하지 않습니다. 온톨로지 조회에는 사용자 Search 토큰이 필요하며 Fabric 권한은 로그인 사용자 기준으로 적용됩니다. Agent가 Decision을 호출하려면 Agent 런타임 identity에 Foundry 계정의 추론 권한이 있어야 합니다. 배포 후 아래 회귀의 `--only 3`으로 먼저 확인하고, `route_failed`와 HTTP 401/403이 보이면 권한을 확인하세요.

### Azure Container Apps 웹

```bash
../.venv/bin/python deploy_web.py
```

foundation what-if/배포 → ACR 원격 빌드 → 웹 what-if/배포 → **새 이미지의 Ready revision 확인** → Entra HTTPS callback 추가 → `/healthz`와 **정적 파일·시나리오 원본·도식의 빌드 context 일치** 확인 순서입니다. 기존 revision의 health 응답만으로 새 버전 배포 성공으로 보지 않습니다. 재배포도 같은 명령입니다. 로컬 Docker 설치는 필요하지 않습니다.

2026-10-03 20:05(KST)의 **과거 배포 기록**은 `ca-iq-demo-web--0000011` Ready, 정적 파일·시나리오 원본·도식 일치를 확인했습니다. 당시 revision에는 상단 GitHub/시나리오 링크와 MES 소개·링크가 포함됐습니다. **재배포하면 revision이 바뀌므로 이 번호를 현재 배포 버전으로 사용하지 마세요.** 이는 당시 웹 배포 검증이며 현재 질문들의 KB·모델 호출 성공 또는 현재 Fabric 상태를 뜻하지 않습니다.

2026-10-08 **클릭스루 배포 검증 기록**은 `ca-iq-demo-web--0000016` Ready, 이미지 `iq-demo-web:52c078aa1fd806fb`입니다. 기존 빌드 context와 ACR 빌드를 사용한 뒤 **웹 이미지만 교체**했으며, 이전 revision과 환경 변수·비밀값 참조·리소스 크기·스케일 설정의 일치를 확인했습니다. 공개 경로와 모든 정적 파일의 바이트 일치, 실제 API의 미인증 401, 기존 Entra 로그인 redirect를 검증했습니다. Hosted Agent·KB·Entra 앱 등록은 변경하지 않았으며, 이 배포 검증에서 로그인 후 새 리얼 질문을 실행한 것은 아닙니다.

2026-12-24 **로그인 복구·모델 교체 점검 기록**입니다. 2026-11-01에 Entra 웹 앱 비밀키가 만료되어 로그인 callback이 실패했습니다. 새 비밀키를 추가해 Container Apps secret을 교체하고 `ca-iq-demo-web--0000017`을 재시작했습니다. 웹 이미지와 Entra redirect URI는 바꾸지 않았습니다. Hosted Agent 답변 모델은 `gpt-6.2-sol`(Agent v7), 두 KB의 Foundry IQ 모델은 `gpt-6.1-sol`로 교체하고 Fabric capacity `fabricchangjuv2`를 재개했습니다.

- 브라우저 로그인 후 Medium 실행: 공정 질문 1은 MES·Web IQ·매뉴얼, 품질 질문 4는 인수인계·작업지시서·Fabric·Work IQ가 모두 근거를 반환하고 인용됐습니다(각 약 54초·95초).
- CLI 회귀 7문항: 모두 HTTP 200과 스트리밍 답변을 확인했습니다. 질문 1·3은 플래너가 질문에 덜 필요한 소스(Web IQ·매뉴얼)를 생략해 자동 검사에서 부분 확인으로 표시됐습니다. 질문 4는 Fabric 재개 직후 첫 호출에서 Fabric 근거가 0건이었으나, 이후 직접 조회와 브라우저 재실행에서 정상 반환됐습니다.
- 이 기록은 당시 실행 결과이며 이후의 원본 데이터·권한·Fabric 상태를 보증하지 않습니다.

2026-12-24 **KB 자동 선택·답변 표현 점검·온톨로지 KB 배포 기록**입니다. Hosted Agent v8(`decision.py` 포함), 웹 `ca-iq-demo-web--0000019`, 온톨로지 KS·KB를 배포했습니다. Agent 런타임 identity에는 Decision 호출용으로 Foundry 계정 범위 `Foundry User` 역할을 추가했습니다(추가 전에는 Decision이 HTTP 401).

- `evaluate.py --auto-route`(노트북 7 + 온톨로지 2): **라우팅 9/9 정답**(선택 확률 ≥ 99.9%, 0.4~1.2초), 답변 점검 9/9 실행·경고 0건(0.2~1.1초), 근거 검사 7/9 통과. 미통과는 공정 질문 3의 매뉴얼 미조회, 품질 질문 4의 Fabric 근거 0건이며 둘 다 라우팅·점검과 무관합니다. Agent 기준 최장 141.5초.
- 알려진 문장으로 점검: 원인 확정·출하 승인 문장 0.99999(경고), 판단 보류 문장 0.00001(통과).
- 브라우저(워크숍 계정): 온톨로지 KB 직접 선택 질문 9는 근거 1/인용 1·점검 통과·109.6초, 공정 KB 직접 선택 질문 1은 3개 소스 모두 인용·점검 통과·57.8초. `/demo`는 KB 2개만 표시하고 기존 기록 재생이 정상입니다.
- 자동 선택 화면: 이 환경의 자동화 도구로는 로그인 창의 KB 드롭다운을 바꿀 수 없어, 배포된 Agent에서 받은 실제 자동 선택 응답(품질·온톨로지)을 같은 화면 코드로 재생해 라우팅 표시·연결도 강조·오른쪽 패널 전환·점검 배지·비교 표 분리를 확인했습니다. 로그인한 브라우저에서 드롭다운을 직접 바꿔 실행한 확인은 아닙니다.
- 처음 넣은 온톨로지 예시 "LOT0004와 연결된 설비·검사·처분 관계"는 Search→Fabric 온톨로지 호출의 100초 제한으로 HTTP 502가 재현되어 "NCR-2026-0009와 연결된 로트·검사·처분 관계"로 바꿨고, 바꾼 질문은 자동 선택 경로에서 통과했습니다(72.5초).
- 서버 측 trace는 연결된 Application Insights에서 `invoke_agent` 요청으로 확인했습니다. Foundry 포털 Traces 화면은 직접 열어 확인하지 않았습니다.

2026-12-30 **API 버전·Web IQ 표시·온톨로지 전환 기록**입니다. Hosted Agent v9와 웹 `ca-iq-demo-web--0000020`을 배포했습니다.

- 조회·카탈로그 API를 `2026-11-01-preview`로 바꿨습니다. 세 KB 직접 조회와 `evaluate.py --auto-route --only 0 3 7`(공정·품질·온톨로지)이 모두 HTTP 200, 라우팅 정답, 모든 KS 근거·인용, 답변 점검 통과였습니다(54~104초).
- Web IQ 근거 미리보기를 출처당 200자로 제한하고 `/demo` 기록의 Web IQ 13건도 200자로 줄였습니다.
- Fabric Data Agent `factory_dataagent`의 소스를 구버전 `Factory_Ontology`(2027-03-31 지원 종료)에서 `Factory_Ontology_NewExperience`로 바꾸고 `Support group by in GQL.` 지침을 추가해 게시했습니다. 02 기본 질문 1은 14건(대기 7·반려 7)으로 기존 기록과 같았고, 설비 센서 시계열 질문도 응답했습니다. 품질 KB를 통한 NCR-2026-0009·LOT0004 조회에서 Fabric 근거가 반환됐습니다.

2026-12-30 **답변 근거 대조 교체 기록**입니다. "답변 표현 점검"(원인 확정·출하 승인 표현만 확인)을 Decision-1.1 **답변 문장↔인용 근거 원문 대조**로 바꿨습니다. Hosted Agent v11과 웹 `ca-iq-demo-web--0000022`를 배포했습니다. 한 답변의 문장을 묶어 보내도 한도에 걸리지 않도록 `decision-1-1` 배포 용량을 50에서 500으로 올렸습니다(사용량 과금, 할당 4,500).

- `evaluate.py --auto-route`(9문항, v10): 라우팅 9/9 정답, 근거 대조 9/9 실행, 인용 문장 80개 중 2개 경고(모두 "일부만 근거에 있음"), 대조 시간 0.2~1.0초. 근거 검사는 8/9 통과했고, 미통과 1건은 공정 질문 3에서 플래너가 매뉴얼 KS를 조회하지 않은 경우로 근거 대조와 무관합니다.
- 브라우저(워크숍 계정): 품질 질문 6은 "✓ 근거 대조(Decision-1.1): 인용 문장 19개 모두 인용한 근거 원문과 일치 · 0.806초", 품질 질문 7은 "인용 문장 14개 중 2개는 인용한 근거에서 바로 확인되지 않습니다"와 두 문장·근거 배지를 표시했고, 배지를 누르면 해당 근거 카드가 열렸습니다. 이후 목록 번호 제거·배지 모양을 고친 v11에서 질문 7·8을 다시 실행해 근거 대조가 정상 동작함을 확인했습니다(인용 문장 16개 모두 일치).
- 질문 형식·기준의 측정 근거는 [KB 자동 선택·답변 근거 대조·온톨로지 KB](#kb-자동-선택답변-근거-대조온톨로지-kb)에 있습니다. 위 2026-12-24 기록의 "답변 점검"은 교체 전 기능입니다.

2026-12-31 **클릭스루 재녹화 기록**입니다. `/demo`의 질문 4개를 Agent v11(KB `gpt-6.1-sol`, 답변 `gpt-6.2-sol`)로 다시 녹화하고 웹 `ca-iq-demo-web--0000024`를 배포했습니다.

- 4건 모두 연결된 모든 KS의 반환 근거와 최종 인용을 확인했습니다. 녹화된 근거 대조 결과는 공정 11개 중 1개·29개 중 3개, 품질 7개 중 0개·6개 중 1개 경고입니다.
- Work IQ 근거의 Outlook 링크(카드 링크와 본문 속 링크)는 공개 메일 사본(`/demo/mail#mail-8`, `#mail-10`)으로 바꿨습니다. 발신자의 office.com 사람 검색 링크는 이름만 남겼습니다. 저장 전 토큰·메일 주소·테넌트 주소·Outlook/SharePoint 링크가 없는지 검사했습니다.
- 근거 대조 영역을 `/demo`에도 표시하고, 직접 체험 가이드에 "답변을 근거 원문과 대조한 결과" 단계를 추가했습니다(10 → 11단계).
- 같은 날 실행 기록 패널에 **"5. Decision-1.1 입력 → 출력"**을 추가했습니다. Agent v12를 배포하고 `/demo`를 이 정보가 담기도록 다시 녹화했으며(근거 대조 요청 11·24·6·6건, 경고 1·1·0·0개), 웹 `ca-iq-demo-web--0000026`으로 반영했습니다. 리얼 데모 경로는 `evaluate.py --auto-route --only 0 3`으로 KB 자동 선택·근거 대조의 요청·응답이 함께 전달되는 것을 확인했습니다.
- 브라우저(로그인 없음): 공정 질문 재생 후 "⚠ 근거 대조(Decision-1.1): 인용 문장 11개 중 1개…"와 경고 문장·근거 배지를 확인했고, 배지를 누르면 해당 근거 카드가 열렸습니다. 가이드 9/11 단계가 근거 대조 영역을 강조했습니다.

**이미 등록한 동일 URL·동일 Entra 앱의 소스만 재배포**하는 경우에는 다음 명령으로 기존 앱 등록을 건드리지 않을 수 있습니다. 이 옵션은 Graph 조회·변경을 하지 않으며, 신규 URL/앱 최초 배포에는 사용하지 않습니다. 실행 후 실제 브라우저 로그인을 확인합니다.

```bash
../.venv/bin/python deploy_web.py --skip-entra-update
```

| 리소스 | 현재 구성 |
| --- | --- |
| 구독 / 리소스 그룹 | `8ed5b21b-07a5-4a49-a2a6-0f09bb704ca3` / `rg-microsoft-iq-series` |
| 웹 / 환경 | `ca-iq-demo-web` / `cae-iq-demo-eus2`, East US 2 |
| 웹 실행 | Consumption 0.5 vCPU / 1 GiB, replica 1·worker 1, single revision |
| ACR | `acriqdemo8ed5b21b`, Basic, East US, admin 계정 비활성화 |
| Identity | `id-iq-demo-web`, East US. 전용 ACR의 AcrPull + 기존 Foundry 프로젝트의 Foundry User |

최초 East US 환경은 용량 부족으로 실패해 웹만 East US 2로 전환했습니다. 기존 ACR·identity는 재사용하고 실패한 환경만 삭제했습니다.

[Dockerfile](code/Dockerfile)과 [allowlist](code/.dockerignore)를 사용하며, [배포 스크립트](code/deploy_web.py)가 웹 파일·추출한 질문 JSON·공개 클릭스루 JSON 3개와 PNG 4개·00 공개 README·SVG 도식 2개를 담은 임시 context를 만듭니다. 중첩된 데모 데이터와 화면 이미지도 배포 후 바이트 일치를 확인합니다. **노트북 원본·저장 출력·`.env`·로그·Agent 서버 코드는 이미지에 넣지 않습니다.** 소스 폴더에서 직접 `docker build .`를 하는 대신 위 스크립트를 사용합니다. 클릭스루 변경은 웹만 재배포하며 Hosted Agent 재배포나 Entra 앱 등록 변경은 필요하지 않습니다.

컨테이너는 non-root, HTTPS only, readiness/liveness probe, Secure 세션 쿠키·HSTS로 실행됩니다. Entra 비밀값은 secure ARM parameter → Container Apps secret → `secretRef`로 주입합니다. 기존 localhost callback은 보존하고 배포 HTTPS callback만 추가합니다.

위 배포 이름과 리소스는 진행자 환경의 값입니다. 다른 환경에 배포할 때는 설정 예제뿐 아니라 [배포 스크립트의 대상 이름](code/deploy_web.py)과 [Bicep 기본값](code/infra/foundation.bicep)도 검토하세요. 테스트 명령은 리소스를 생성하지 않으며, 배포 명령은 Azure 리소스를 변경합니다.

## 8. 테스트·로그·결과 해석

### 비용 없는 로컬 검증

`code/`에서:

```bash
OTEL_SDK_DISABLED=true ../.venv/bin/python -m unittest discover -s tests -v
npm test
../.venv/bin/python -m pip check
```

고정 버전 Markdown 브라우저 번들 [static/markdown-it.js](code/static/markdown-it.js)는 소스와 함께 제공하므로 일반 웹 실행·Docker 배포 시 Node.js나 외부 CDN이 필요하지 않습니다. 파서 버전을 갱신하거나 번들을 재생성할 때만 `code/`에서 다음을 실행합니다.

```bash
npm ci --ignore-scripts
npm run build
npm test
```

생성 파일에는 라이브러리의 MIT 라이선스를 포함합니다. `node_modules/`는 git과 컨테이너 context에서 제외합니다.

잠금 파일은 버전·무결성 값을 유지하되 특정 조직의 패키지 미러 URL을 저장하지 않습니다. `npm ci`는 각 개발자의 npm registry 설정을 사용합니다.

### 원격 Hosted Agent 회귀

```bash
# 현재 노트북 질문 7개, 기본 Medium: Hosted Agent 호출 7회
../.venv/bin/python evaluate.py
# 현재 노트북 질문 7개 × Low/Medium: Hosted Agent 호출 14회
../.venv/bin/python evaluate.py --efforts low medium --output ../logs/reasoning-comparison.json
# 노트북 7개 + 온톨로지 2개를 모두 auto로 보내 자동 선택·근거 대조까지 검사: 9회
../.venv/bin/python evaluate.py --auto-route --output ../logs/evaluation-auto.json
# 한 문항만 빠르게 확인(0부터, 3 = NCR-2026-0009 품질 질문)
../.venv/bin/python evaluate.py --auto-route --only 3 --output ../logs/canary.json
```

`--auto-route`는 각 행에 `expected_kb`·`route`·`routed_kb_matches`·`grounding`·`evidence_passed`를 따로 기록하고, 마지막에 `summary`(전체·근거 통과·라우팅 정답·대조한 문장·대조 경고 문장·대조 불가 수)를 남깁니다. 대조 경고 문장은 검토 대상이며 실패로 세지 않습니다. 대조 자체가 불가하면 실패입니다. 종료 코드는 한 행이라도 실패하면 1이므로, 부분 확인 때문인지 라우팅·대조 때문인지는 필드로 판단합니다. 모든 Agent 호출은 Foundry 포털의 **Agents → iq-workshop-demo → Traces**와 프로젝트에 연결된 Application Insights에서 서버 측 trace로 확인할 수 있습니다.

명령은 앞 절과 같이 **`code/`에서** 실행합니다. 이는 **유료 실환경 호출**이며 CLI 사용자 위임 토큰을 사용합니다. 브라우저 로그인 테스트를 대신하지 않습니다. 추가 공정·품질 질문도 자동 포함하므로 먼저 원문과 필요한 도구 구성을 검토하세요. 출력 상대 경로는 실행 위치와 무관하게 `code/` 기준이며, 기본 출력은 `../logs/evaluation.json`입니다. 재실행하면 지정한 로그 파일을 갱신하므로 이전 결과를 보존하려면 새 파일명을 지정하세요.

Agent/웹 배포·앱 등록 스크립트도 상위 `logs/`를 자동 생성해 결과를 기록합니다. **새로 clone한 저장소에는 과거 로그가 없어도 됩니다.** 실행 결과는 Git에서 제외하며, 공유하려면 토큰·원문·식별자를 검토해 별도 전달하세요.

진행자 환경에서는 로그인 전 데이터 API의 401, 실제 Entra 로그인, Markdown·인용·디버그·Knowledge Base 패널, 약 219초의 스트림 완료를 확인했습니다. Low에서는 일부 소스를 선택하지 않아 부분 확인이 된 실행도 있었습니다. 이 이력은 새 환경에서의 성공이나 답변의 정답을 보증하지 않으므로 자신의 실행 결과로 판단합니다.

이번 문서 점검은 현재 소스·노트북 질문·기존 배포 기록을 대조하는 로컬 검증입니다. 과거 로그인·스트리밍 결과를 재실행하지 않았으며, 현재 질문 7개 전체의 원격 성공을 주장하지 않습니다. 로컬 모의 테스트 통과도 실제 Entra 동의·KS 권한·원본 데이터·Fabric capacity 가용성을 대신 검증하지 않습니다.

**HTTP 200·reference 반환·인용 연결은 업무 정답을 보증하지 않습니다.** “검색 결과 없음”도 reference로 반환될 수 있습니다. 실제 Work IQ 조회에서 지정 메일을 찾지 못한 사례가 있으므로 요청·결정·담당자를 미확인으로 남깁니다. 근거 누락·HTTP 206·소스 오류·미해결 인용을 성공으로 바꾸지 않습니다.

LOT0012 질문은 조건부 조사입니다. 현재 자동 소스 검사는 3개 소스의 reference·인용을 기준으로 하므로, 이슈가 없어 후속 소스를 조회하지 않은 정상적인 분기도 “부분 확인”으로 표시될 수 있습니다. 이 표시는 기술적 소스 충족 여부이며, 실제 질문 해결 여부는 조건과 답변을 함께 검토합니다. 과거 CMP 질문의 로그를 새 질문의 검증 결과로 해석하지 않습니다.

## 9. 운영·비용·정리

- **웹은 계속 실행 중**입니다. 메모리 세션이므로 revision 교체·재시작 시 재로그인합니다. replica/worker를 늘리려면 공유 세션 저장소가 필요합니다.
- Container Apps 기본 HTTP ingress timeout은 **240초**입니다. 약 219초 요청은 검증했지만 240초 초과 동작은 보장하지 않습니다. heartbeat가 전체 요청 제한을 해제한다고 가정하지 않습니다.
- 웹 compute + Basic ACR은 730시간·무료 제공량 적용 전 단순 추정으로 월 약 **US$17~45**입니다. 모델·Foundry·Fabric·전송·빌드 비용은 별도입니다.
- Entra 앱 비밀키는 **2027-06-22 01:48 UTC(10:48 KST) 만료**입니다(2026-12-24 갱신, 180일). 만료되면 로그인 callback에서 토큰 교환이 실패하므로, 만료 전에 새 비밀키를 추가하고 Container Apps secret `entra-client-secret`과 `code/.env`를 함께 갱신한 뒤 revision을 재시작합니다. 실제 값은 문서·명령줄에 출력하지 마세요.
- 품질 데모 전에 Fabric을 재개하고 종료 후 기존 운영 정책에 따라 중지합니다. 웹 실행과 Fabric 상태는 별개입니다.
- 브라우저 중지는 연결을 취소하지만, 이미 진행 중인 원본 검색과 과금까지 즉시 취소된다고 보장하지 않습니다.
- 로그아웃/서버 종료는 앱 메모리의 토큰·세션을 제거합니다. Entra SSO 브라우저 쿠키 전체를 로그아웃시키지는 않습니다.
- 데모 종료 후 Foundry 포털에서 **`iq-workshop-demo`의 테스트 세션만** 중지합니다. Agent 정의·KB·KS·모델은 재사용할 수 있습니다.

### 웹 리소스만 정리

**공유 리소스 그룹 전체를 삭제하지 마세요.** 원본 Foundry·Search·Storage도 들어 있습니다. 아래 명령은 웹이 더 이상 필요 없을 때만 실행합니다.

```bash
SUBSCRIPTION=8ed5b21b-07a5-4a49-a2a6-0f09bb704ca3
GROUP=rg-microsoft-iq-series
az containerapp delete --subscription "$SUBSCRIPTION" -g "$GROUP" -n ca-iq-demo-web --yes
az containerapp env delete --subscription "$SUBSCRIPTION" -g "$GROUP" -n cae-iq-demo-eus2 --yes
az acr delete --subscription "$SUBSCRIPTION" -g "$GROUP" -n acriqdemo8ed5b21b --yes
```

이후 `id-iq-demo-web`의 프로젝트 범위 역할 할당을 확인해 제거하고 해당 identity만 삭제합니다. Entra 앱의 HTTPS callback만 제거하면 로컬 데모는 유지할 수 있습니다. 로컬 데모도 폐기할 때는 자신이 생성한 로컬 `logs/identity.json` 또는 Entra 포털에서 **전용 웹 앱**의 ID를 확인하고 앱과 `code/.env`를 정리합니다. 기존 Work IQ 앱·Foundry Agent·KB·KS는 삭제하지 않습니다.

운영 수준의 다중 사용자 부하·고가용성·종합 보안 검증·자동 업무 승인은 범위 밖입니다. 이 폴더는 워크숍 결과를 설명하기 위한 단일 replica POC입니다.

## 10. 기존 KB 구성과 노트북 질문

### 발표자용 기존 KB 구성

이 절은 이전 Foundry IQ README의 운영 구성·질문 목록을 이관한 참고 자료입니다. [05의 신규 구축 가이드](../05-foundry-iq/README.md)는 공정 2개·품질 4개 KS를 만드는 참가자 실습이고, 이 웹 데모는 **Web IQ를 포함한 기존 공정 3개·품질 4개 KS**를 사용합니다. 신규 가이드용 리소스를 정리해도 아래 운영 리소스는 삭제하지 않습니다.

기존 Search는 `rg-microsoft-iq-series`의 `ai-search-srch-vljt`입니다. `manufacturing-kb`도 유지하며, 이 데모가 조회하는 KB는 아래 세 개입니다.

| KB | KS | 역할 |
| --- | --- | --- |
| `process-assistance-kb-v2` | `ks-process-mes-v2` | `mcpServer`: MES 로트·공정·제품·설비 |
| 위와 같음 | `ks-process-webiq-v2` | `mcpServer`: Microsoft Web IQ 공개 기술 자료 |
| 위와 같음 | `ks-quality-manuals-v2` | `azureBlob`: 내부 장비 운전 기준·점검 절차 |
| `quality-investigation-kb-v2` | `ks-quality-handovers-v2` | `searchIndex`: 교대 인수인계서 |
| 위와 같음 | `ks-quality-workorders-v2` | `searchIndex`: 작업지시서 |
| 위와 같음 | `ks-quality-fabric-v2` | `fabricDataAgent`: 운영 수치·품질·NCR |
| 위와 같음 | `ks-quality-workiq-v2` | `workIQ`: 협업 논의·요청·결정 |
| `fabric-ontology-kb-v2` | `ks-fabric-ontology-v2` | `fabricOntology`: Fabric IQ 온톨로지의 엔터티·관계 |

2026-10-01에 매뉴얼 KS를 공정 KB로 옮겼으며, 이름 `ks-quality-manuals-v2`는 그대로 유지했습니다. 이름에 `quality`가 있어도 현재 소속은 공정 KB입니다. [기존 KB 정의](../05-foundry-iq/helper/code/knowledge_bases_v2.py)와 [기존 검증 이력](../05-foundry-iq/helper/code/v2_validation.json)은 유지합니다.

**모델 구성(2026-12-24 기준):** 세 KB의 계획·답변 합성 모델은 `gpt-6.1-sol`, Hosted Agent의 최종 답변 모델은 `gpt-6.2-sol`, KB 자동 선택·답변 근거 대조는 `Microsoft-Decision-1.1`(`decision-1-1`, 2026-12-30 용량 500 = 분당 요청 500·토큰 50만)입니다(모두 `foundry-changju-kr-v2` 배포).

- KB 모델로 지정할 수 있는 목록은 Search API 버전마다 다릅니다. `2026-11-01-preview`에서는 `gpt-6.1-sol`까지 허용되고 `gpt-6.2-sol`은 거부됩니다. 그래서 KB 모델 변경과 데모의 조회 호출 모두 이 API 버전을 사용합니다(2026-12-30에 세 KB 조회 확인).
- 매뉴얼 KS의 수집용 이미지 설명 모델은 생성 후 바꿀 수 없어 `gpt-5.2`로 유지합니다. 따라서 `gpt-5.2` 배포는 삭제하지 마세요.
- 클릭스루 `/demo`의 응답 기록은 2026-12-31에 현재 모델로 다시 녹화했습니다. **Foundry IQ 설정 화면(포털 캡처)은 `gpt-5.2` 시점 그대로**라 모델 표시가 기록과 다릅니다.
- 검토했지만 적용하지 않은 Ignite 2026 기능: Microsoft-Retriever-1(이 Search 서비스의 지역·지식원 유형 미지원), Agent controls·사용자 지정 guardrail(요청형·비공개 프리뷰), Foundry 클라우드 평가(이 Agent는 사용자 위임 토큰 헤더가 있어야 호출되므로 평가 런이 호출할 수 없음).

- MES의 사실, 내부 매뉴얼의 기준, 공개 자료의 일반 설명을 구분합니다. 조건부 질문에서 이슈가 없어 후속 소스를 조회하지 않은 경우와 근거 누락을 구분합니다.
- Web IQ는 `https://api.microsoft.ai/v3/mcp`의 `web` 도구입니다. Bing Grounding 기반 `web` 유형 KS나 일반 웹 검색의 별칭으로 바꾸지 않습니다.
- Web IQ 이용 약관에 따라 근거 카드의 Web IQ 원문 미리보기는 출처당 **200자**까지만 표시합니다. 클릭스루 기록에도 200자까지만 저장했습니다. 인용 배지와 출처는 그대로 표시합니다.
- 외부 검색에는 공개 가능한 기술 용어만 사용합니다. 내부 로트·설비 식별자, 비공개 기준·메일 내용을 전달하지 않습니다. KB 지침 자체가 보안 필터는 아니므로 실제 `mcpServerArguments`도 확인합니다.
- 문서의 주장, 실제 운영 수치, 협업 요청·결정을 구분합니다. 동일 로트·설비라도 다른 시점의 사건을 합치지 않고, 요청 메일을 승인·완료 기록으로 해석하지 않습니다.
- 원인 가설과 확인된 원인을 구분합니다. 두 KB의 답변을 자동 결합하거나 출하 승인·업무 조치를 실행하는 구성은 아닙니다.

### 현재 노트북의 전체 호출 목록

2026-10-03 [원본 노트북](../05-foundry-iq/kb_retrieve_test.ipynb) 소스 기준 `retrieve_v2_trace()` 호출은 다음 순서의 **7회**입니다. 이는 코드상 호출 수이지 실제 원격 성공 횟수가 아닙니다. 각 호출 뒤의 로그 셀은 추가 조회하지 않으며, 같은 KB의 다음 질문은 `v2_process_result/trace` 또는 `v2_quality_result/trace`를 새 결과로 바꿉니다. 아래 저장 출력 상태는 현재 노트북 기준입니다. 로그인 계정·M365 문서 URL·검색 결과 원문이 담긴 출력은 공개 저장소에 남기지 않도록 지웠으며, 신규 가이드용 6개 KS 검증과 구분합니다.

| 순서 | KB | 질문·상태 |
| --- | --- | --- |
| 1 | 공정 | LOT0012 조건부 조사 기본 질문. 저장 답변·로그 없음 |
| 2 | 공정 | EQP-CVD01·EQP-IMPL01 매뉴얼 주의사항과 공개 해결 자료. 저장 답변·로그 없음 |
| 3 | 공정 | 현재 Hold 로트와 해당 공정의 작업 내용. 저장 답변·로그 없음 |
| 4 | 품질 | LOT0004 / EQP-CMP01 / NCR-2026-0009 기본 질문. HTTP·근거 수신 요약만 남음, 로그·답변 출력 제거 |
| 5 | 품질 | 메일에서 시작하는 품질 조사. 저장 출력 없음 |
| 6 | 품질 | LOT0004의 품질·공정·설비·센서·문서·업무 컨텍스트 종합 조사. 저장 답변·로그 없음 |
| 7 | 품질 | 최근 품질 이슈 5건의 검사·설비 센서 근거와 원인 가설. 저장 답변·로그 없음 |

**공정 기본 — LOT0012 조건부 조사**

> MES에서 LOT0012 로트 상태를 확인하고, 현재 진행 중인 공정에서 이슈가 있는지 확인해보자. 만약 이슈가 있다면, 바로 직전 공정의 설비를 확인해서 해당 설비를 내부 장비 문서를 통해서 어떤 이슈가 있을법한지 검토해 보고, 이 이슈 사항이 웹 상에서 다른 회사에서도 문제가 발생했는지 퍼블릭하게 확인해서 전체적인 요약본을 제공해

**공정 추가 1 — 장비 매뉴얼·공개 해결 자료**

> EQP-CVD01, EQP-IMPL01 장비 메뉴얼을 참고해서 주의할 내용이 있는지 살펴보자. 그리고 그 주의할 내용에 대해서 인터넷에서는 어떤 내용으로 해결할 수 있는지도 검색해서 인사이트를 제공해 줘

**공정 추가 2 — Hold 로트·공정 설명**

> MES에서 현재 상태가 Hold인 로트정보 리스트를 검색해서 어떤 공정에서 로트가 홀드 되었는지 확인하자. 그리고 해당 공정은 어떤 작업을 하는지도 웹 사이트에서 찾아서 설명해 줘.

Hold 질문은 운영 MES KS의 `list_lots` 등록과 실제 반환값을 먼저 확인합니다. 공개 설명만으로 내부 설비의 원인이나 조치 완료를 확정하지 않습니다.

**품질 기본 — 지정 NCR 후속 조치**

> LOT0004 / EQP-CMP01 / NCR-2026-0009의 후속 조치를 요약하세요. Fabric에서는 해당 NCR 한 건의 현재 상태를 확인하고, 작업지시서와 교대 인수인계서에서는 관련 조치 이력을, Work IQ의 IQ-DEMO-20260922 메일에서는 요청·결정·담당자를 확인하세요. 네 출처를 구분하고 없는 결정은 추측하지 마세요.

**품질 추가 1 — 메일에서 시작하는 조사**

> 이메일에서 품질 불량에 대해서 요청이 온 로트가 있는지 확인해서 해당 로트의 품질 이력을 확인해서 어떤 불량이 발생했는지 확인하자. 그리고 그 불량이 발생한 장비에서 해당 시점에 발생한 장비 센서의 이력을 파악해서 무슨 문제가 발생했을지를 판단하면 좋을 것 같아. 장비에서 자체적으로 문제가 있었을수도 있지만, 실제로 그 당시 불량 기인이 작업자에서 발생했을 수 있으니 해당 작업지시서도 검토해보고 인수인계시에도 특이한 이력이 있었는지 함께 종합적으로 판단해 인사이트를 제공해.

특정 NCR·로트·메일 태그를 고정하지 않는 확장 조사입니다. Work IQ에서 대상과 시점을 찾아 Fabric 품질·센서 이력 및 문서와 연결합니다. 장비·작업자 원인은 검증할 가설이며 작업자 책임을 추측하지 않습니다.

**품질 추가 2 — LOT0004와 업무 컨텍스트**

> LOT0004 로트의 품질 이슈가 있었는지 확인해보자. 품질 이슈가 있었다면, 공정 및 사용 장비를 확인 해 해당 장비에서 발생한 센서 데이터에서 특이사항이 없었는지 확인해 보자. 마찬가지로 인수인계 교대서, 그리고 작업지시서, 그리고 내 이메일이나 업무 컨텍스트에서도 관련 내용이 없었는지 검색해서 요약해보자

**품질 추가 3 — 최근 품질 이슈 5건**

> 가장 최근에 발생한 5개의 품질 이슈를 확인해보자. 그리고 이 품질이슈의 검사결과, 그리고 해당 장비에서 발생했던 센서데이터를 모두 취합해서 원인이 있을법한 내용을 조합해보자.

추가 질문의 코드 등록과 원격 근거 검증은 별개입니다. 최근 5건의 기준 시각·정렬·실제 반환 건수와 검사에 연결된 생산 실행·설비·센서 시간 구간을 대조합니다.

## 공식 자료

- [Hosted agents](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Hosted Agent 소스 코드 배포](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-code)
- [Work IQ knowledge source](https://learn.microsoft.com/azure/search/agentic-knowledge-source-how-to-work-iq)
- [Retrieve API](https://learn.microsoft.com/rest/api/searchservice/knowledge-retrieval/retrieve?view=rest-searchservice-2026-11-01-preview)
- [검색 추론 강도와 요청별 override](https://learn.microsoft.com/azure/search/agentic-retrieval-how-to-set-retrieval-reasoning-effort)
- [Container Apps ingress](https://learn.microsoft.com/azure/container-apps/ingress-overview)
