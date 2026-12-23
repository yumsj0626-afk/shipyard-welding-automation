# 개발 검증

**현재 390개가 통과한다(2026-12-15, X01 예비 2차 뒤 수정에서 2개 추가. 2026-12-09 X01 구현 뒤에는 388개. 선급 추출본이 없으면 1개를 건너뛰고, `--extra llm` 없이는 SDK 의존 테스트를 건너뛴다).** 해결 사례 검색·접근성 인용 변경 뒤에는 341개, board-sync 병합 뒤에는 339개, 변형 사례 V1·V2·V3·V6 추가 뒤에는 328개, RAG 브랜치 병합 직후에는 324개였다. 2026-11-22에는 295개가 통과했다. 아래 291개 기록 이후 회귀 테스트 4개가 추가됐고 런타임 코드도 바뀌었다([실행 이후 수정](../docs/next-steps.md#실행-이후-수정--2026-11-20-2026-11-22)).

정형/fake 경로와 Responses 공급자·비용·승인 경계 검사를 구현했다. **2026-11-20 SDK extra 포함 전체 291개를 다시 실행해 통과**했으며, 기존 186개 테스트와 런타임 코드는 변경하지 않았다. 같은 날 승인된 실제 Luna 합성 D01 1회도 독립 평가를 통과했다. [이번 테스트·실행 증거](evidence/2026-11-20-live-D01.json)와 [검증 기록](../docs/next-steps.md)에 구분해 남긴다.

이전 기록은 당시 결과로 보존한다. Responses 구현 당시 291개 검증은 [2026-11-07 Responses 증거](evidence/2026-11-07-responses.json), 같은 날 문장 어댑터의 **186 passed(기존 117 + 추가 69), 실패·오류·skip 0**은 [문장 어댑터 증거](evidence/2026-11-07-reports.json)에 있다. 2026-11-06 새 uv 환경의 **117 passed, 실패 0, 오류 0, skip 0**과 환경·코드 해시는 [검증 증거 JSON](evidence/2026-11-06.json)에 있다.

실제 D01은 보고 3건 모두 `READY`, 생성 6회·사전 count 6회·근거 조회 3회로 작업 5개를 tick 15에 완료했다. 추가 사람 요청·실행 위반·평가 이슈는 0이다. 이 단일 합성 사례는 일반 언어 정확도나 본 실험 결과가 아니다. generation 추정 정산액 $0.000771과 실제 청구액을 구분하며 count 별도 과금·보관 조건은 미확인이다. 승인된 1회는 완료했으므로 추가 유료 실행을 자동 재시도하지 않는다.

2026-11-23 Windows에서 RAG·보고·정보 경계 관련 **63개 테스트가 통과**했다. 임시 `.env`를 읽는 경로, 유사 사례 조회, 선급 조항 인용, 조회되지 않은 조항 거부, D01 승인 해시를 확인했다. D01의 실행 범위는 [검증 기록](../docs/next-steps.md#2026-11-23-rag-검증)에 있다.

2026-11-24 Windows에서 **255개가 통과**했다(`test_responses.py` 제외). 제2편 전체 추출기와 하이브리드 선급 검색의 테스트를 추가했다. [검증 기록](../docs/next-steps.md#2026-11-24-제2편-전체-추출과-하이브리드-검색)

```sh
uv sync --locked
uv run --locked pytest -q
# Responses의 오프라인 SDK 검사까지 포함
uv sync --locked --extra llm
uv run --locked --extra llm pytest -q
```

| 파일 | 검증 대상 |
| --- | --- |
| `test_contracts.py` | strict 타입·ID·추가 필드·중복 JSON key·NaN·선행 DAG·이동 시간 행렬 |
| `test_repository.py`, `test_events.py` | 중복/충돌, immutable 근거, 현재 근거 조회, 제한별 복구, 과거/잘못된 회차·반증 근거 거부 |
| `test_constraints.py`, `test_scheduler.py` | 필수/제외, 진행 고정, continuation, CP-SAT 해, 단계별 incumbent·해 상태 |
| `test_checker.py` | 솔버 함수와 독립된 검사. 보류/능력/선행/로봇·구역 중복/이동·준비/진행 변경/구역 예약 위반 주입 |
| `test_application.py` | 검사–적용 사이 갱신, 실제 두 연결 동시 CAS, 저장 중 실패 rollback, 제한된 재시도, 중복 착수·실패 정책 |
| `test_simulator.py`, `test_review_regressions.py` | 완료→외부 사건→착수 순서, 이동/준비 중 취소, 위치·진행 W18 보존, 초기 실제 상태 일관성 |
| `test_information_boundary.py` | 공개 로더의 실제 파일 접근, 금지 의존관계, extra-field 거부와 미래/oracle/truth sentinel이 솔버 입력에 없는지 검사 |
| `test_integration.py` | D01–D04 전체 실행·별도 평가·CLI 조회·출력 덮어쓰기 거부 |
| `test_reports.py` | 보고 strict 계약·현재 근거 조회·권한/대상/인용 검증·오류 fallback·호출/조회/크기 상한·수리와 실제 완료 구분 |
| `test_reports_integration.py` | 정형/fake 8개 사례 실행과 독립 채점 동등성, 모델/솔버 미래정보 경계, 보고 중복·충돌·stale·원자 rollback, CLI와 manifest |
| `test_llm_budget.py` | 요청 전 원자 예약, 보고/실행/프로젝트 한도, 영속 요청 횟수, 재시작·경쟁·정산 오류·다른 DB 보존 |
| `test_responses.py` | 실제 SDK의 모의 HTTP 직렬화, native function 연결, privacy·오류/usage·비동기 deadline·숨은 retry 방지 |
| `test_responses_integration.py` | 모의 Responses D01과 fake/독립 평가 동등성, 미래/정답 wire 차단, 사전 승인/자격/hash 차단·preflight |
| `test_report_retrieval.py` | 실행 후 공용 결과 DB 기록, 기준 시각·같은 사례 제외와 벡터 캐시, 결과 DB를 읽는 단독 분석, 과거 결과 전송 승인과 모의 Responses 요청 |
| `test_extract_part2_rules.py` | 추출기의 항·호 분할, 연속 번호만 항으로 인정, 긴 항 자르기, 수식 글리프 변환, 전체 추출본(있을 때)의 범위와 로드 |
| `test_rule_hybrid.py` | 키워드가 놓친 표현을 임베딩이 찾는지, 장 접두어로 같은 조 번호 분리, 조당 2개 상한, 벡터 캐시 재사용과 API 없는 주제 검사, 임베딩 실패 |
| `test_evaluation.py` | 수작업 허용 실행과 잘못된 실행·복구·검사기 판정 등을 주입하여 독립 채점·추적·해시 검사 |
| `test_x01_arms.py` | 단일(B3)·역할 분리(C) 구조의 모든 사례 독립 채점 통과, split fake 대본 재생, Wilson·CMH 계산, 프롬프트가 바뀌면 다른 팔로 나뉨 |
| `test_edd_compare.py` | X05 배차 계획의 검사기 통과, 고정 시드 재현, 지표와 솔버 목적값 일치 |
| `test_drive.py` | 보드 업로드 요약의 허용 필드·홈 경로 거부·덮어쓰기 거부, board-sync 미리 보기와 행 단위 반영, `experiment`가 브라우저 로그인을 기다리지 않음 |

`pytest` console entry와 `python -m pytest`의 경로 차이를 해결하기 위해 pytest 설정에서 프로젝트 루트를 추가했다. 평가 모듈을 테스트가 import하기 위한 설정이며 운영 패키지가 평가 자료를 읽도록 만든 것이 아니다.

실제 CP-SAT의 정상 해와 작은 모순 모델의 INFEASIBLE을 실행했다. UNKNOWN 및 이전 유효해를 보존한 FEASIBLE_NOT_PROVEN 분기는 명시적으로 오류를 주입했다. 실제 시간 초과나 성능 한계를 측정했다고 해석하지 않는다.

`outputs/verification-20261106-final/pytest.xml` 및 D01–D04 DB/CSV/JSONL은 로컬 생성물이며 Git에서 제외한다. 저장소에 남는 `evidence/2026-11-06.json`에는 테스트별 이름, 실제 결과, 실행 요약, 모든 생성물 해시와 재현 명령이 있다. 문장형 어댑터의 추가 검증은 [2026-11-07 증거](evidence/2026-11-07-reports.json)와 다음 작업 문서에 별도로 남긴다. 가짜 모델은 미리 정한 응답만 돌려주므로 실제 자연어 정확도·API 성능 검증이 아니다. 이 기록은 2026-11-06 개발 검증에 한정된다. 이후 [X01 본 실험](../docs/x01-main.md) 480회와 정답표 팀 검토를 마쳤다.

SDK가 없는 기본 환경에서는 SDK 의존 검사만 skip될 수 있다. 전체 공급자 검증은 `--extra llm` 환경에서 실행하며, 키나 인터넷 연결은 필요 없다. 실제 계정 권한·과금·언어 성능은 이 테스트로 확인하지 않는다. 새 SDK 미설치 환경에서 기존 186개만 별도 수집하여 모두 통과한 증거도 남겼다.
