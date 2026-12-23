# 구현 코드 위치와 경계

**정형 사건 기반 최소 애플리케이션, 가짜 모델 보고 어댑터와 OpenAI Responses 공급자 어댑터가 `src/shipyard/`에 구현되어 있다.** Python 3.13.18에서 CP-SAT·Pydantic을 런타임 의존성으로, pytest를 개발 의존성으로 사용한다. SQLite·heapq·argparse는 표준 라이브러리다. `pyproject.toml`, `uv.lock`, `.python-version`으로 실행 환경을 고정한다. OpenAI SDK 3.46.0은 선택적 `llm` extra로 설치·고정했으며 정형/fake 실행에서는 필요하지 않다. 보드 업로드용 google-auth-oauthlib 1.5.0은 선택적 `drive` extra다. **2026-11-20 런타임 변경 없이 실제 Luna 합성 D01 1회를 실행해 보고 3건·작업 5개 무개입 완결과 독립 평가 통과를 확인했다.** [실행 증거](../tests/evidence/2026-11-20-live-D01.json)에 기록하며 일반 언어 품질로 확대하지 않는다. 2026-11-23부터 선급 조항과 앞선 실행 결과를 찾아 보고 해석에 붙이는 [리포트 RAG](../docs/report-rag.md)도 구현한다.

실제 모듈 API·입출력·권한과 파일 배치는 [아키텍처](../docs/architecture.md)에, 필드·상태 전이·실패 처리는 [데이터 계약](../docs/data-contracts.md)에 모았다. 이 파일에서 같은 명세를 중복 정의하지 않는다.

- `contracts`, `events.apply_deliveries`, `constraints.build_constraints`: 엄격한 공개 DTO, 근거 검사와 제한 변경 제안, 필수/보류 작업의 고정 제약 변환.
- `reports.interpret_report`, `ReportModel`, `FakeReportModel`: 도착한 보고를 읽기 전용 근거 조회와 사건 제안으로 변환한다. 모델은 호스트 메타데이터를 바꾸거나 기준 상태를 쓰지 못하며 반환된 제안도 기존 `events` 검사를 거친다. 현재 fake 응답은 고정 대본이므로 자연어 이해 성능을 측정하지 않는다.
- `responses.LLMPolicy`, `ResponsesReportModel`, `preflight`: SDK를 필요할 때 import하여 입력 토큰 count와 strict function calling을 연결한다. 조회 결과는 native `function_call_output`과 같은 `call_id`로 전달하며, 공급자 응답·거절·오류를 공통 보고 결과/`ModelCallFailure`로 바꾼다. 기준 상태를 직접 수정하지 않는다.
- `openai_settings.read_openai_settings`는 루트 `.env`에서 프로젝트 ID와 API 키를 읽는다. 환경 변수에 설정된 값이 우선한다.
- `history`는 실행이 끝난 뒤 리포트별 결과를 공용 결과 DB에 쌓고, 이후 실행에 앞선 결과만 임베딩으로 검색해 준다.
- `report_retrieval`은 OpenAI 임베딩 클라이언트와 GPT 단독 분석을 담당한다.
- `rule_knowledge`는 선급 추출본을 검색한다. FTS5 키워드 순위에 임베딩 순위를 RRF로 합치며(임베딩이 없으면 키워드만), 보고 분류별 검색어와 장·절 범위는 `config/rule-topics.json`에서 읽는다. 적용 후보 조항을 원본 페이지와 함께 반환한다.

- `llm_budget.BudgetLedger`: 운영 DB와 별도인 `artifacts/llm-budget.sqlite3`(`--llm-ledger`로 바꿀 수 있다)에 생성 비용을 사전 예약하고 SDK usage 기반 추정액으로 정산한다. 보고·실행·프로젝트 누적 상한을 확인하며 결과 미확정 예약은 남긴다. 실제 청구서나 계정 전체 비용 한도를 대체하지 않는다.
- `scheduler`, `checker`: CP-SAT 후보 계산과 별도 실행 검사. 검사기는 솔버 모델 생성 로직을 재사용하지 않는다.
- `Repository`, `Controller`: repository가 SQLite 쓰기·최신 버전 확인·지시 교체·로그의 원자적 저장을 구현하고 controller가 업무 호출 순서를 조율한다. `handle_report_batch`는 보고 해석 후 공통 처리 경로에 합류하며 보고 결과·사건·상태를 같은 트랜잭션으로 저장한다. 현재 상태는 `runs.snapshot_json`, 사건·근거·계획·검사·지시·관측·감사는 ID와 JSON payload를 가진 관계형 이력 테이블에 저장한다. 보고 수신 결과는 기존 감사 기록의 `REPORT_RESULT`에서 조회한다.
- `Simulator`, `reporting`, `cli`: simulator는 미래 외부 사건과 승인된 phase의 완료 큐를 소유한다. **시간 진행과 지시 시작 요청을 조율하는 드라이버는 `cli.run_case`**다. reporting은 DB에서 추적·실행 CSV·요약을 내보내며 `inspect`는 저장된 요약을 표시한다.
- `case_files`: 사례 ID 형식 검사와 해시 승인 대상인 사례별 입력 파일 경로. cli와 responses가 함께 쓴다.
- `drive`: 실행이 끝난 뒤 CLI(`experiment`, `upload-drive`, `board-sync`)만 부른다. 허용 필드만 추린 실행 요약을 팀 드라이브 `runs/`에 올리고 보드 행을 반영한다. controller·simulator·모델 도구는 쓰지 않는다.

저장소 루트에서 `uv sync --locked` 후 `uv run --locked python -m shipyard run --case D01 --output outputs/D01`로 실행하고, `uv run --locked python -m shipyard inspect --run-dir outputs/D01`로 요약을 확인한다. 다른 사례도 같은 CLI를 사용한다. 실행·채점·보드 업로드를 한 번에 하는 `experiment`와 나머지 명령은 [루트 README의 저장소 지도](../README.md#코드-srcshipyard)에 있다. 기존 출력 디렉터리는 덮어쓰지 않는다. 독립 개발 채점은 `evaluation/score.py`의 별도 명령이다.

문장형 경로는 `uv run --locked python -m shipyard run --case D01 --output outputs/D01-fake --report-mode fake`로 실행한다. 기본 모드는 `structured`다. `simulation/reports/<사례>.jsonl`의 보고·응답 대본은 CLI 드라이버만 읽으며 도착한 보고의 응답만 fake 모델에 전달한다. 기본 단일 구조는 보고당 최대 모델 호출 2회·근거 조회 1회이며(아래 `--agent-arch`의 B3·C는 3회) 중복 수신, 오래된 해석 문맥, 거절·timeout·형식 오류는 별도로 기록한다. 세부 정책은 [DEC-07](../docs/decisions.md#dec-07-문장형-보고-어댑터와-이후-llm-연결)을 따른다.

선택적 연결 준비는 `uv sync --locked --extra llm` 후 `uv run --locked --extra llm python -m shipyard llm-preflight --llm-policy config/llm-policy.json`로 확인한다. 기본 preflight는 네트워크 없이 설정·SDK·키 존재 여부만 표시한다. `--check-access`를 명시하면 모델 metadata GET을 시도하지만 생성 권한·잔액·쿼터는 입증하지 않는다. 공용 정책은 `approved_for_paid_calls=false`, `project_id=null`로 유지하며 실제 D01은 별도 승인된 로컬 정책을 사용했다. 2026-11-23부터 API 키와 프로젝트 ID는 환경 변수 또는 루트 `.env`에서 읽는다.

승인 후의 `--report-mode responses` 실행에는 `--llm-policy <승인된 정책 파일>`과 `--allow-paid`가 모두 필요하다. 승인된 실행이 끝나도 추가 유료 실행을 자동으로 시작하지 않는다. 2026-11-20 실행은 합성 D01의 다섯 입력 파일 해시를 동결하고 최대 3개 보고로 제한했다. 2026-11-23부터는 `prepare-case-policy`가 사례별 정책에 선택한 사례의 입력, 선급 추출본·주제 설정의 해시와 과거 결과 전송 승인을 고정한다. 첫 모델 요청에 결과 DB의 앞선 실행 결과를, 조회 응답에 현재 관측과 선급 규칙을 담을 수 있다. `--history`를 주면 실행이 끝난 뒤 리포트별 결과를 그 DB에 쌓는다(fake 모드는 기록만 한다). [공통 실행 명령](../docs/report-rag.md#실행) 실제 공급자는 가짜 응답 대본을 받지 않으며 보고 본문·대상 힌트·현재 ID/tick·허용 사건과 실제 조회 결과만 전송한다. 생성 전 count도 외부 전송이며, 생성의 `store=false`·`background=false`·`stream=false` 설정이 count에도 적용되거나 count가 무료라고 가정하지 않는다. count의 별도 과금·보관 조건과 실제 청구액은 미확인이다. 구체 금액·시간·보관 조건과 남은 결정은 DEC-07을 따른다.

`--agent-arch single|split`은 fake·responses 모드에서 보고 해석 구조를 고른다. `single`(기본)은 모델 하나가 조회를 요청하고 제안한다. 정책의 보고당 호출 상한이 3이면 3회차에 자기 검토를 한다(X01의 B3). `split`은 해석 → 코드 조회 → 근거 검증 → 조율 역할을 한 번씩 부르고 상한 3이 필요하다(C). 두 구조 모두 `reports.py`의 같은 응답 검사·조회·사건 변환을 거친다. fake 모드의 `split`은 사례의 단일 대본을 `split_fake_script`로 역할별 3단계로 바꿔 재생하는데, 근거 검증을 항상 지지로 고정하므로 실제 모델의 검증 실패는 재현하지 않는다. `--llm-ledger`는 responses 모드의 예산 원장 경로다. 원장 한도는 처음 연 정책 값으로 고정되고 한도가 다른 정책은 거부되므로, X01은 기존 `artifacts/llm-budget.sqlite3` 대신 새 원장을 단계별로 썼다. 구조와 비교 규칙은 [X01 설계](../docs/x01-arms.md)에 있다.

프롬프트 버전은 `reports.py`의 상수이고 manifest `report_adapter`에 남는다. 지금 값은 단일 `report-v4`, 자기 검토 `review-v2`, 역할 분리 `split-interpret-v1`·`split-verify-v2`·`split-coordinate-v3`다(2026-12-09 X01 예비 1차 뒤 수정, 조율은 2026-12-15 예비 2차 뒤 수정). 기본 2호출 단일 경로도 지시문이 `report-v4`라서, 그 전 실행(`report-v1`–`v3`, 12-09 시연은 `report-v3`)과 같은 조건이 아니다.

정형 사건은 LLM 없이 처리한다. 미래 외부 큐는 드라이버/시뮬레이터에만 있고 controller에는 현재 도착 사건·보고만 전달한다. 어댑터는 공개 snapshot과 현재 도착 근거에서 필요한 값만 모델 요청으로 구성한다. 공개 로더·금지 의존관계·누출과 모델 출력 경계를 테스트하며 단일 프로세스가 OS 보안 격리를 제공한다고 주장하지 않는다. 진행 단계·실제 증거는 [다음 작업과 검증 기록](../docs/next-steps.md)에서 확인한다.

실제 LLM 실행은 합성 사례 8개(D01–D04, V1–V3, V6)에서 탐색 실행 25회(2026-11-20–12-09, 2호출 단일, [X03 8절](../docs/x03-eval-settings.md#8-기존-실제-실행의-위치))와 X01 예비실험 96회(2026-12-09, B3·C 각 48회, [예비 결과](../docs/x01-pilot.md)), X01 본 실험 480회(2026-12-15, B3·C 각 240회, [본 실험 결과](../docs/x01-main.md))가 전부다. 예비 결과는 결론에 쓰지 않는다. 일반 한국어 품질, API 서버·웹 UI·OCR·3D·클라우드·실제 로봇 제어는 수행하지 않았다. 공급자 모의 검사는 실제 서비스 동작이나 과금/요청 취소의 증거가 아니다. 후속 모델·에이전트도 `ReportModel.respond`와 현재의 공통 검증·처리 경로를 사용해야 한다. 선급 조항 검색은 2026-11-23·24 D04부터 실제 실행에 붙였고, 결과 DB 재사용은 2026-12-09 시연(D01 → V1)에서 실제 모델로 확인했다. [리포트 RAG 사용법](../docs/report-rag.md)
