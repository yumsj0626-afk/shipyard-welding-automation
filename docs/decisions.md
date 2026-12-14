# 최소 구현을 위한 기술 결정

2026-11-20 갱신(DEC-07에 승인된 합성 D01 1회의 실제 실행 결과 반영). 2026-11-07 갱신(DEC-07 Responses 공급자 연결과 D01 1회 파일럿의 사용자 승인)은 당시 기록으로 보존한다. 최신 사용자 요청 → 프로젝트 기준 문서 B v1.0 → 원본 보고서 R 순으로 적용한다. **DEC-01–06의 개발용 기본안을 정형 사건 최소 구현에 적용했다. 본 평가 조건의 확정을 뜻하지 않는다.** 실제 구현 범위·실행 결과는 [다음 단계와 검증 기록](next-steps.md)에 연결한다. 사용자가 결정을 위임한 범위의 선택이며 팀의 별도 승인·실행 검토를 받은 것으로 기록하지 않는다. 기존 DEC ID를 유지한다.

2026-11-23–24 갱신(리포트 RAG): 선급 조항·앞선 결과 검색에 관한 결정은 DEC-07의 2026-11-23·24 절에 기록한다.

2026-12-09 갱신(X01 예비실험): 유료 실행의 승인 범위·비용은 [DEC-07의 2026-12-09 절](#x01-예비실험-승인과-실행--2026-12-09), 결과 요약과 남은 결정은 [DEC-10](#dec-10-단일-에이전트와-역할-분리-비교를-범위에-다시-넣음-2026-12-09)에 기록한다. 상세 결과는 [X01 예비실험](x01-pilot.md)에 있다.

원문 식별: R=`references-local/midterm-report.docx`, B=`references-local/project-baseline-v1.txt`. 두 파일에 실제 접근해 다시 읽었고 SHA-256은 [출처 기록](sources.md)과 같다. 원본의 기술명을 무조건 유지하지 않고 아래 요구사항과 연결해 판단했다.

| ID | 상태 | 결정 |
| --- | --- | --- |
| DEC-01 | 채택 | 공통 솔버 하나: OR-Tools CP-SAT 9.15.6755 |
| DEC-02 | 채택 | CPython 3.13.18, uv 0.13.7, SQLite, argparse, heapq, pytest |
| DEC-03 | 채택 | JSON/JSONL + Pydantic 2.14.3, 명시적 사건·근거·제한·버전 계약 |
| DEC-04 | 개발 기본안 채택 | 필요한 후보 전부 배치, 무근거 유휴 방지, 가중 지연 → 변경량 → 완료시각 순. 검사 통과한 실행 가능 해 자동 적용 |
| DEC-05 | 개발 기본안 채택 | 해 없음·미발견·미증명·근거 부족·오래된 계획을 분리 |
| DEC-06 | 개발 가정 채택 | 기존 2대·5개 수치, 정수 tick, 준비와 용접의 구역 점유, 명시적 사건 순서 |
| DEC-07 | SDK 연결·리포트 RAG 채택 / 실제 실행: 탐색 25회(DEC-08)·X01 예비 96회 | 2026-11-20 Luna로 합성 D01을 1회 실행해 개발 수락 통과. 유료 실행은 승인한 사례·횟수·예산 안에서만 함. count 전용 과금·보관과 실제 청구액은 미확인. 2026-11-23 선급 조항·앞선 결과 검색을 추가했고 D01 연동은 모의 SDK로 검증. 2026-12-09 승인된 X01 예비 1·2차(각 48회)를 실행, 원장 합계 $0.168. 본 실험 480회는 미승인 |
| DEC-08 | 보류(초안 있음, 예비 1·2차 실행, 동결 전) | 본 평가 규모·반복·수치 통과 기준은 예비실험 후 동결. 2026-12-09 [X03 초안](x03-eval-settings.md), 같은 날 X01 예비 1·2차를 마쳤으나 관문 2·4가 남아 아직 동결하지 않음. 팀 확인 전 |
| DEC-09 | 보류(웹 UI 일부) | OCR·웹 UI·3D·클라우드는 필요가 확인될 때만 추가. 웹 UI는 팀 보드로 대신함 |
| DEC-10 | 채택 / 예비실험 2회 완료, 본 실험 전 | 2026-12-09 단일 에이전트와 역할 분리 비교를 다시 범위에 넣음. 구현·가짜 모델 검증 완료. 같은 날 사용자 결정으로 관문 2·4 전에 예비 1·2차를 실행([결과](x01-pilot.md), 결론에 쓰지 않음). 본 실험은 관문 2·4, 남은 문제 결정, 사용자 승인 뒤 |

## DEC-01 솔버

**R §4.4 → 배정·선행·로봇/구역 배타·이동/준비·진행 작업 고정 → CP-SAT 유지.** B §6과 최신 사용자 지시에 따라 Gurobi 경험 및 학생 라이선스를 함께 검토했다. CP-SAT를 채택한 이유는 구간 일정 제약에 잘 맞고 팀마다 라이선스 자격·키·갱신을 준비하지 않아도 공통 실행 경로를 재현할 수 있기 때문이다. Gurobi가 느리거나 부적합하다는 결론은 아니다.

| 기준 | OR-Tools CP-SAT | Gurobi |
| --- | --- | --- |
| 실제 제약 표현 | Boolean 배정, optional interval, `NoOverlap`, 조건부 선행·전환 제약 | 이진 배정·순서, 선형/indicator 시간 제약. 모두 표현 가능 |
| 이동·준비 | 인접 작업 arc와 조건부 시간차를 별도 작성. `NoOverlap`만으로 이동이 생기지 않음 | 인접 순서와 indicator 또는 검증한 유한 big-M을 직접 구성 |
| 진행 중 고정 | 배정·시작·종료가 고정된 interval | 변수 bounds/equality 고정 |
| 다목적 | 상위 단계가 OPTIMAL인 경우 값을 고정하고 다음 solve | 우선순위를 가진 다목적 API 제공 |
| 구현·학습 | interval/presence/reification 학습 필요. 원본의 CP-SAT 구조 재사용 | 사용자의 경험은 장점. 구간 배타 및 전환 모델을 직접 정식화 |
| 팀 실행·비용 | Apache-2.0, 라이선스 키 불필요. 설치 뒤 로컬 실행 | 적격 학술 용도는 무료일 수 있으나 라이선스 형태와 사용자·환경 조건 확인 필요 |
| 재현 | 버전·정렬 입력·seed·worker·파라미터 기록 | 같은 정보와 라이선스/지원 환경 확보 필요 |
| 이번 결론 | **단일 기본 솔버** | 추가 솔버 구현은 보류. CP-SAT의 표현/성능 문제가 예비실험에서 확인되면 재검토 |

공식 근거: [CP-SAT와 해 상태](https://developers.google.com/optimization/cp/cp_solver), [job shop 예제](https://developers.google.com/optimization/scheduling/job_shop), [Python API](https://or-tools.github.io/docs/pdoc/ortools/sat/python/cp_model.html), [전환시간 예제](https://github.com/google/or-tools/blob/stable/examples/contrib/scheduling_with_transitions_sat.py), [Gurobi indicator](https://docs.gurobi.com/projects/optimizer/en/current/reference/python/model.html#Model.addGenConstrIndicator), [Gurobi 다목적](https://docs.gurobi.com/projects/optimizer/en/current/features/multiobjective.html).

Gurobi 13.0.3 공식 지원 표는 Python 3.10–3.14 및 운영체제별 조건을 명시한다. 사용자의 **실제 라이선스 종류는 확인하지 않았다.** Named-User와 WLS의 사용 조건은 다르다. WLS는 인터넷·갱신·동시 세션 조건이 있고, 구체 제한 문서는 등록자 사용과 키 공유 제한을 명시한다. 일반 안내표의 여러 사용자 표시만으로 한 학생의 키를 팀/CI/클라우드에서 공유할 수 있다고 해석하지 않는다. 팀원 각자의 적격 라이선스 또는 기관/명시 허용 조건을 확인해야 한다. [지원 플랫폼](https://docs.gurobi.com/projects/optimizer/en/current/reference/releasenotes/platforms.html), [학술 라이선스 종류](https://support.gurobi.com/hc/en-us/articles/360040541251-How-do-I-obtain-a-free-academic-license), [WLS 조건](https://support.gurobi.com/hc/en-us/articles/13210193318033-What-is-an-Academic-WLS-license), [WLS 공유 제한](https://support.gurobi.com/hc/en-us/articles/34672988479633-What-are-the-restrictions-on-using-an-academic-WLS-license), [클라우드 조건](https://support.gurobi.com/hc/en-us/articles/360037221732-What-are-the-options-for-using-an-academic-license-on-the-cloud).

## DEC-02 언어와 실행 기반

**R §4.1·4.2·4.6 → 하나의 관계형 기준 상태와 결정적 처리·경량 시뮬레이션 → 단일 Python 프로그램과 SQLite.** 원본의 논리 구성을 유지하면서 아직 없던 제품·패키지·실행 방식을 구체화한다. 별도 API 서버·서비스별 DB·메시지 브로커는 두 로봇 사례에 필요한 책임이 없다.

| 항목 | 현실적 후보와 부담 | 채택 이유와 역할 |
| --- | --- | --- |
| 언어/런타임 | Python: 솔버·검증 연결이 직접적, 타입/예외 학습 필요. TypeScript: 웹에는 편리하지만 Python 솔버와 경계 추가. Julia: 최적화에 적합하지만 별도 생태계 학습 | **CPython 3.13.18**. 한 언어로 상태·제약·시뮬레이션·평가를 구현. GPU 불필요 |
| 패키지 | pip+venv: 친숙하지만 Python/전이 의존성 고정 절차가 나뉨. Poetry: 프로젝트 관리 가능. uv: 새 명령을 배우지만 Python·lock·실행 관리 통합 | **uv 0.13.7**. `.python-version`, `pyproject.toml`, `uv.lock`으로 Python·의존성을 고정하고 `uv sync --locked` 사용 |
| 저장 | JSON만: 읽기 쉽지만 여러 상태/로그의 원자적 갱신을 직접 구현. PostgreSQL: 동시 접속에 유리하나 서버 운영 추가 | **SQLite + 표준 `sqlite3`**. 실행별 DB 하나, 한 writer, 트랜잭션/PK/FK/UNIQUE. ORM·WAL은 처음에는 불필요 |
| 시뮬레이션 | SimPy 4.1.2: process/resource에 유리, generator 학습과 자원 배정 중복 가능. 직접 큐: 업무 순서를 직접 써야 하지만 작음 | **표준 `heapq`**. `(tick, phase_priority, sequence)` 큐와 명시적 취소·재검사. 물리·용접 열모델 없음 |
| 테스트 | unittest: 표준이나 사례 표/fixture가 장황. pytest: fixture·parametrize·임시 DB에 적합 | **pytest 9.2.0 개발 의존성**. M01–M10 고정 사례부터. Hypothesis는 후속 순서조합 검증 후보 |
| 실행/출력 | notebook: 탐색에 편리하지만 숨은 상태 위험. Typer: 편의 기능과 의존성 추가. FastAPI/웹 UI: 서버·UI 상태까지 관리 | **argparse CLI**의 `run`, `inspect`. DB에서 JSONL 추적과 CSV 요약을 내보냄. 평가자는 별도 오프라인 명령 |

SQLite만 상태·근거·지시·추적의 기준 저장소다. JSONL/CSV는 내보낸 읽기 자료이며 수정해 기준 상태에 역반영하지 않는다. `PRAGMA foreign_keys=ON`, 명시적 `BEGIN IMMEDIATE/COMMIT/ROLLBACK`, 버전 조건부 갱신을 사용한다. 계산 중에는 쓰기 트랜잭션을 열어 두지 않는다. [SQLite 트랜잭션](https://www.sqlite.org/lang_transaction.html), [격리](https://www.sqlite.org/isolation.html), [Python sqlite3](https://docs.python.org/3.13/library/sqlite3.html).

최소 구현에서는 `runs.snapshot_json`에 공개 상태를 보관하고 사건·근거·계획·검사·지시·관측·로그를 ID로 조회하는 키 테이블을 함께 둔다. 작업·로봇·구역마다 별도 테이블과 동기화 코드를 먼저 만들지 않았다. R §4.2의 일관된 기준 상태와 R §4.5의 원자적 적용 요구를 유지하면서 저장 구현을 줄인 선택이다. 객체 관계는 도메인 검사, 저장 행의 유일성과 run/plan 관계는 SQL 제약, 상태 최신성은 트랜잭션 안의 버전 비교로 검사한다. 정확한 테이블·로그 형식은 [데이터 계약](data-contracts.md)에 기록한다.

### 버전과 실행 조건

아래는 2026-11-06 공식 문서/배포 정보에서 확인한 기준이다. 최신 버전이라는 일반 주장은 하지 않는다. 런타임·직접 의존성은 아래 버전을 기준으로 고정했고 전이 의존성은 `uv.lock`에 기록한다. 보안 패치나 호환성 때문에 변경하면 이유와 작은 재검증 결과를 기록한다.

| 구성 | 채택 버전/조건 | 환경·비용·공식 근거 |
| --- | --- | --- |
| CPython | 3.13.18, 일반 GIL 빌드 | 3.13 계열은 보안 수정 단계. PSF 라이선스. [릴리스](https://www.python.org/downloads/release/python-31318/), [지원 상태](https://devguide.python.org/versions/). 공식 소스 배포와 uv 관리 빌드를 구분 |
| uv | 0.13.7 | Apache-2.0 또는 MIT. macOS/Linux/Windows 지원; Tier 1·최소 OS는 [플랫폼 정책](https://docs.astral.sh/uv/reference/policies/platforms/) 참조. [배포](https://pypi.org/project/uv/), [lock/sync](https://docs.astral.sh/uv/concepts/projects/sync/), [라이선스](https://docs.astral.sh/uv/reference/policies/license/) |
| OR-Tools | 9.15.6755 | Apache-2.0. Python 3.13의 Windows x64/macOS ARM64·Intel/Linux wheel 확인. [공식 배포](https://pypi.org/project/ortools/). 전이 패키지의 OS 조건까지 실제 설치에서 확인 |
| Pydantic | 2.14.3 | MIT, Python 3.10+. Rust 기반 core는 wheel로 설치하며 Rust를 배울 필요 없음. [설치](https://docs.pydantic.dev/latest/install/), [배포](https://pypi.org/project/pydantic/) |
| SQLite/표준 모듈 | 선택한 Python 빌드에 포함된 버전을 manifest에 기록 | SQLite public domain, 서버/계정 없음. [사용 조건](https://www.sqlite.org/copyright.html). SQLite 별도 패키지를 설치하지 않음 |
| pytest | 9.2.0 | MIT, Python 3.10+, macOS/Windows/POSIX. [시작](https://docs.pytest.org/en/stable/getting-started.html), [라이선스](https://docs.pytest.org/en/stable/license.html), [배포](https://pypi.org/project/pytest/) |

팀 공통 재현 대상은 macOS ARM64/Intel, Windows 11 x64, Ubuntu 24.04 x64를 우선한다. 이는 프로젝트의 시험 대상이지 모두 실행 검증됐다는 뜻이 아니다. 처음 확인은 로컬 macOS ARM64만이었다. 2026-12-09부터 CI가 ubuntu·windows·macOS에서 테스트와 D01 실행·채점을 돌리고 `main`에서 세 OS 모두 통과했다. GitHub 러너의 결과이며 팀원 컴퓨터의 메모리·설치 권한은 아직 확인하지 않았다. Docker·클라우드는 필수 환경에서 제외한다. 같은 lockfile도 플랫폼별 wheel이 달라질 수 있으므로 OS/CPU/Python/SQLite/패키지 버전을 결과와 함께 남긴다. 단일 worker와 seed를 고정해도 wall-clock 제한과 장비 부하가 같지 않으면 동일 incumbent를 보장하지 않는다.

## DEC-03 데이터와 갱신 계약

**R §4.2·표7, §4.3 → 출처·현재성·JSON 사건과 공통 검증 → JSON/JSONL + Pydantic 2 + SQLite 원자 갱신.** YAML은 사람이 쓰기 편하지만 타입 해석·추가 parser가 생기고, dataclass 단독은 경계 검증을 직접 구현해야 한다. JSON Schema 단독도 가능하나 Python 도메인 객체와 이중 관리가 생긴다. Pydantic 모델에서 JSON Schema를 생성해 문서/후속 LLM 출력과 연결한다.

`strict=True`, `extra='forbid'`, 정수 tick, 명시적 nullable/UNKNOWN, enum을 사용한다. JSON 로더는 중복 key와 NaN/Infinity를 거부한다. 타입 검증이 대상 존재·권한·근거 유효성까지 보증하지 않으므로 도메인 검사를 추가한다. [strict mode](https://docs.pydantic.dev/latest/concepts/strict_mode/), [JSON Schema](https://docs.pydantic.dev/latest/concepts/json_schema/), [Python JSON](https://docs.python.org/3.13/library/json.html).

필수 필드·상태 전이·중복·복구·검사와 적용 사이 충돌은 [데이터 계약](data-contracts.md)이 기준이다. SQL이나 수식을 받아 실행하는 입력은 없다. 같은 사건은 한 번만 적용하고, 사건 기록·제한·상태 변경·로그를 한 트랜잭션에 기록한다. 임의 TTL로 핏업 제한을 해제하지 않는다.

구현 과정에서 다음 계약을 구체화했다. 새 기술이나 연구 범위를 추가한 변경은 아니다.

- R §2.3 표4·B §3의 조합별 제한/복구를 위해 `PAIR_REACHABILITY_CHANGED`를 추가했다. FAIL 전용 `PAIR_UNREACHABLE`과 구별하며 같은 조합의 최신 PASS와 제한 ID·회차가 맞을 때만 해제한다.
- R §4.2의 출처 확인과 R §4.4의 변경량 목적을 위해 공개 snapshot에 현재 `evidence`, `sources`, `baseline_plan`을 포함했다. 미래 사건·평가자 정보는 포함하지 않는다.
- 지시에 `accepted_state_version`, `accepted_plan_version`, `attempt_id`, 이동 from/to를 기록한다. 계획 교체와 실제 실행 회차·위치를 연결하고 진행 phase를 보존하기 위한 필드다.
- 검사 위반은 코드/대상 문자열 목록, 감사 로그는 공통 envelope와 단계별 `data` 객체로 구현했다. 모든 단계에 쓰이지 않는 중첩 필드를 반복하지 않고 원문 사건·근거·계획·검사·관측을 ID로 연결한다. 후속 분석에 필드별 질의가 필요하면 구조를 확장한다.

## DEC-04 목적함수와 자동 적용

**R §4.4 → 가중 납기 지연 우선, 변경 후순위 → 사전식 목적 유지.** R §4.5의 미정 예외 승인 한도는 B §2·3·6에 따라 개발용 정책으로 구체화한다. 납기 한도 초과만으로 사람 승인을 요구하는 기능은 첫 사례에 넣지 않는다.

1. 제약 변환기가 현재 근거로 `required_job_ids`와 사유별 `deferred_jobs`를 정한다. 솔버가 임의로 작업을 빼서 목적값을 줄이지 못하게 한다.
2. 개발 정책은 **지금 유효한 작업 구간을 시작할 수 있는 유휴 로봇이 있으면 적어도 하나를 지금 착수**하게 한다. ‘착수’는 이동부터다. 초기 위치·준비·구역과 실제 선행 완료를 검토한 즉시 가능 조합을 계산하고, 그 조합의 `assigned AND move_start == now` indicator 합을 1 이상으로 둔다. 이 집합이 비면 해당 규칙을 추가하지 않는다. 무조건 모든 로봇을 바쁘게 만드는 규칙은 아니다.
3. 이 운영 규칙과 하드 제약 아래 `T=sum(weight*max(0,weld_end-due))` → 기존 유효 계획 대비 로봇 변경 작업 수 → 공통 작업의 용접 시작시각 절대 변화 합 → 용접 완료시각 합을 순서대로 최소화한다. 최초 계획에 비교 시각이 없으면 해당 변경 항목은 0 및 비교 불가 사유를 기록한다. 진행 작업은 목적이 아니라 고정 제약이다.
4. 상위 목적이 OPTIMAL일 때만 해당 최적값을 등식으로 고정하고 다음 단계를 푼다. FEASIBLE이면 마지막 독립 검사 가능한 incumbent를 반환하고 하위 목적은 수행하지 않는다. 하위 단계 UNKNOWN/예산 소진에도 이전 incumbent를 보존해 FEASIBLE_NOT_PROVEN으로 반환하며, 네 목적 모두 증명해야 전체 OPTIMAL이다. 아무 단계에서도 해가 없을 때만 NO_SOLUTION_WITHIN_LIMIT이다. 하위 단계가 앞 단계의 해와 모순되면 모델 오류로 진단한다. 숫자 가중합의 거대한 가중치로 우선순위를 흉내 내지 않는다.
5. 실행 가능한 해는 근거·물리 제약·최신성·작업 포함·정책 검사를 모두 통과하면 자동 적용한다. FEASIBLE_NOT_PROVEN도 허용하고 최적성 미증명과 bound를 기록한다. 임의 코드/수식이나 근거 부족을 승인으로 우회하지 않는다.

2번은 빠른 후속 지시를 우선하기 위한 **개발 가정**이다. 전환 부담 때문에 의도적으로 기다리는 정책은 첫 데이터의 전환시간 1에서 적용하지 않는다. 알려지지 않은 복구 시각을 기대하며 기다리지 않는다. 실제 전환 비용이 있는 정책은 예비실험 전 별도 근거·비교 조건으로 재검토한다. 본 연구의 주 지표는 여전히 무개입 정답완결이며 위 목적값은 보조 운영 지표다.

## DEC-05 실패와 재시도

**R §4.4·4.5, B §6 → 솔버 결과와 실행 가능성을 혼동하지 않음 → 결과별 행동 계약 채택.** [데이터 계약](data-contracts.md)의 상태표를 사용한다. 빈 후보 집합의 정상 대기, INFEASIBLE, 시간 내 해 미발견, 최적성 미증명, 근거 부족, 오래된 계획을 각각 기록한다.

개발 기본은 전체 사전식 solve 벽시계 예산 5초, `num_search_workers=1`, `random_seed=0`이다. 각 목적 단계에 남은 예산만 준다. UNKNOWN이면 자동 시간 연장·같은 입력 무한 재시도를 하지 않는다. 앞 목적 단계의 유효 해가 있으면 보존한다. 최신성 충돌만 최신 스냅샷으로 최대 2회 다시 계획하고 계속 충돌하면 `RETRY_EXHAUSTED`로 신규 지시를 보류한다. DB busy는 1초 timeout 후 충돌/오류로 기록한다. 조회로 근거를 보완하는 결정적 pass는 1회이며 새 관측이 필요하면 대상 범위와 질문을 남긴다. 이는 개발 상한이며 연구 통과시간·최적 성능 수치가 아니다.

## DEC-06 수치와 시간

**R §2.2 표2·§4.6, B §2·4 → 같은 가상 사례를 끝까지 연결 → 기존 2대·5개 수치를 개발 fixture v1로 채택.** 시간·납기·가중치·능력·구역은 모두 [data/README](../data/README.md)의 실험용 가정이다. 1 tick은 추상 시뮬레이션 시간 1단위이며 현장 초/분 환산값이 없다. W18의 -2 시작은 초기 용접 이력만 허용하며 알 수 없는 과거 준비/이동 시각은 생성하지 않는다. 선행 완료 전 MOVE까지 금지하는 보수적 기본안을 추가하고 용접 재개시간은 실제 WELD_START로 측정한다.

로봇은 이동·준비·용접 동안 점유하고 구역은 **준비 시작부터 용접 종료까지** 점유한다. 이동은 구역을 점유하지 않는다. 이동 중 충돌·통로·기하학은 모델 밖이다. 동일 tick 순서는 실제 완료/phase 종료 → 도착 외부 사건 일괄 반영 → 재계획·적용 → 새 phase 시작이다. 진행 용접은 고정하며 이동/준비 도중 새 제한은 현재 phase 종료 후 다음 phase를 차단한다. 상세는 계약을 따른다.

현재 미착수 후보의 horizon은 `now + max(진행 구간의 잔여시간,0) + sum(미완료 작업의 처리시간 + 최대 이동시간 + 준비시간)`으로 보수적 직렬 상한을 잡는다. 현재 알려진 release가 있으면 그 최대값을 시작 기준에 포함한다. 알려지지 않은 복구 시각은 사용하지 않는다. 유한 horizon에서 INFEASIBLE이라는 사실을 공정의 영구 불가능으로 확대하지 않는다.

## DEC-07 문장형 보고 어댑터와 이후 LLM 연결

**R §4.3, B §4·5 → 보고 해석·근거 확인을 공통 정형 경로에 연결 → 공급자와 분리된 얇은 어댑터를 채택한다.** 가짜 모델로 검증한 `보고 → 읽기 전용 근거 조회 → 사건 제안 → 기존 검증·처리` 경계에 Responses API 공급자 어댑터를 추가한다. **OpenAI Python SDK 3.46.0**을 선택적 `llm` extra로 고정했고 Python 3.13 환경에서 설치·호출 signature를 확인했다. 가짜 모델과 모의 HTTP 응답 검사는 한국어 해석 성능이나 실제 API의 안정성·비용을 측정하지 않는다. 2026-11-07 채택 당시에는 실제 계정 API·토큰 count·모델 생성 호출이 없었다. 2026-11-20에 승인된 합성 D01 1회를 실행했고 결과는 [아래 절](#2026-11-20-승인된-합성-d01-1회-실행-결과)에 있다. 정형 사건과 fake 실행에는 SDK가 필요 없다. 구체 구현·검증 결과는 [검증 기록](next-steps.md)을 따른다. 2026-11-23에는 선급 조항과 유사 사례를 함께 쓰는 D01 경로를 모의 검증했다.

`ReportAdapter -> EventProposal`에서 보고 본문과 모델 출력은 검증 대상이다. 모델에는 현재 공개 정보와 읽기 전용 조회 결과를 전달하며, 선택한 경로에 따라 유사 사례와 선급 조항을 제공한다. 사건의 권한·대상·근거·버전은 프로그램이 검사한다. 미래 사건과 평가자 사실·정답을 입력에서 제외한다. [데이터 계약](data-contracts.md)

| 후보 | 이번 선택과 유지/변경 이유 |
| --- | --- |
| 가짜 모델 + 공급자 중립 인터페이스 | **유지**. 네트워크·요금 없이 정상 제안, 조회, 거절, 형식 오류, timeout, 한도 초과를 고정 입력으로 재현. R의 해석/조율 역할을 유지하면서 공급자 연결의 회귀 기준으로 사용 |
| 공식 SDK + 작은 호출 루프 | **채택**. 선택적 `openai==3.46.0`과 Responses API의 strict function calling. 같은 어댑터 뒤에서 공급자 응답·오류를 공통 결과로 변환하며 기존 정형 검사 경로를 재사용 |
| LangGraph | 장기 실행·checkpoint·복잡한 분기가 필요해질 때 후보. 현재 짧은 호출 경로에는 프레임워크 상태를 추가하지 않음 |
| 로컬 모델 | 외부 전송을 줄일 수 있지만 하드웨어·라이선스·한국어 해석·스키마 준수 검증이 추가됨. 첫 유료 연결 후보를 대체해야 할 근거가 생기면 재검토 |

### 초기 파일럿 기록 — 2026-11-07

보고당 최대 생성 2회·조회 1회, 보고 4,000자·응답 16,384 UTF-8 bytes·문맥 32,768 UTF-8 bytes의 **개발용 공통 경계**를 유지한다. 한도를 넘으면 추측한 사건을 적용하지 않고 명시적 실패/확인 필요 결과를 반환한다. 사용자는 아래 모델·generation 예산·토큰·시간 제한과 합성 D01 전송을 승인했다. **필요한 설정과 확인을 마친 뒤 D01 실행 1회**가 승인 범위이며 반복 실험·자동 재시도는 포함하지 않는다. 이 1회는 2026-11-20에 실행해 승인 범위를 모두 사용했다. 한 번의 실행은 성능 측정이 아니므로 실제 성능 측정 결과는 아직 없다. `config/llm-policy.json`은 `approved_for_paid_calls=false`, `project_id=null`로 두며 키가 존재한다는 이유로 생성이나 토큰 count를 시작하지 않는다. CLI의 `--allow-paid`와 정책 승인을 모두 확인하고 합성 D01 입력 다섯 파일의 SHA-256을 검사한다. SDK는 실제 공급자 클라이언트가 필요할 때 import하므로 기존 정형/fake 실행은 선택적 extra와 분리된다.

| 항목 | 파일럿 설정 | 의미와 남은 확인 |
| --- | --- | --- |
| 모델/모드 | `gpt-6-luna`, `reasoning.effort="none"`, `service_tier="default"` | 짧은 보고 해석용 첫 후보. 2026-11-20 실행에서 이 프로젝트·키의 생성 6회가 성공. 한국어 산업 용어의 일반 정확도는 미측정 |
| SDK/생성 | `openai==3.46.0`, 보고당 최대 2회 생성·읽기 전용 조회 1회 | 설치·signature 확인과 실제 서비스 호환성 검증은 구별 |
| 입력/출력 토큰 | 요청당 입력 최대 12,000 / `max_output_tokens=1,000` | 동일 생성 payload의 입력을 `responses.input_tokens.count`로 사전 검사. 출력 한도는 보이지 않는 형식/추론 토큰도 포함 |
| 사전 count | 생성 전 최대 1회, 보고당 최대 2회 | 보고 데이터를 외부에 보내는 별도 API 요청. 승인 후에만 실행하며 2026-11-20에 6회 성공. 별도 과금·무료 조건은 확인하지 못함 |
| 시간/재시도 | HTTP timeout 15초, 보고 deadline 45초, 실행 deadline 180초, SDK 자동 재시도 0회 | 서버 처리·과금 취소를 보장하는 값이 아님. timeout/결과 미확정은 자동 재송신하지 않음 |
| 로컬 비용 예산 | 보고당 **$0.005**, 실행당 **$0.05**, 프로젝트 누적 **$0.10** | 정수 micro-USD 5,000 / 50,000 / 100,000으로 관리하는 승인된 generation 한도. 영속 원장에 사전 예약하며 결과 미확정 비용은 예약분 유지. 계정 전체 청구 상한과 구별 |
| 생성의 저장/캐시 | `store=false`, `background=false`, `stream=false`, explicit cache 모드·breakpoint 없음 | 생성 `create`에만 전달. count의 SDK 규격에는 이 옵션이 없으며 같은 보관 조건이라고 추정하지 않음. ZDR 승인이나 abuse-monitoring 미보관도 뜻하지 않음 |
| 첫 파일럿 자료 | 합성 D01, 최대 3개 보고 | 사용자 전송 승인 완료. D01 1회에 생성·count 각각 최대 6회이며 2026-11-20에 각 6회를 사용. 실제 현장 자료는 범위 밖이며 ZDR은 미확인 |

토큰 count API가 입력 형식·도구·스키마·메시지 경계까지 포함하는 입력 토큰 수를 반환하는 것은 공식 문서에서 확인했다. 그러나 확인한 가이드·API reference·가격표에는 count 요청의 별도 단가나 무료 조건이 명시되어 있지 않았다. count의 보관 조건도 생성의 `store=false`에서 유추하지 않는다. 따라서 위 generation 단가에 근거한 로컬 비용 원장을 count 등 모든 청구까지 포함하는 절대 상한이라고 쓰지 않는다. count의 청구·보관 조건과 프로젝트 지출 설정은 2026-11-07에 유료 파일럿 전 확인 항목으로 남겼다. 2026-11-20 실행 이후에도 확인하지 못한 상태다. [토큰 계산 가이드](https://developers.openai.com/api/docs/guides/token-counting), [count API](https://developers.openai.com/api/reference/resources/responses/subresources/input_tokens/methods/count), [가격표](https://developers.openai.com/api/docs/pricing).

2026-11-07 재확인에서도 count 전용 단가·무료 조건은 찾지 못했다. 일반 Responses 가격 설명만으로 count가 무료이거나 계산한 토큰이 과금된다고 단정할 수 없다. [데이터 제어](https://developers.openai.com/api/docs/guides/your-data)는 **모든 API 기능**의 abuse-monitoring 로그를 기본 최대 30일 보관할 수 있다고 명시한다(법률·위해 방지 예외). 이 일반 정책은 count에도 고려해야 한다. 다만 endpoint 표에 `/v1/responses/input_tokens` 별도 행이 없어 count의 application-state 보관 기간·ZDR 적격성·무보관은 미확인이다. 공급자 확인 전에는 무료·무보관으로 표시하거나 생성의 `store=false`를 그대로 적용하지 않는다. 2026-11-07에는 사용자가 “필요한 설정과 확인이 끝나면” 실행하도록 지시했으므로, 이 미확인 사항을 해소하거나 그 불확실성의 처리 방식을 정하기 전에는 count/generation을 실행하지 않기로 했다. 2026-11-20 사용자가 키 연결을 마치고 실험 1회 진행을 지시해, 이 조건을 미확인으로 둔 채 1회를 실행했다. 이 지시는 count 조건이 확인됐다는 뜻이 아니다.

비용 예약은 운영 상태 DB와 분리한 `artifacts/llm-budget.sqlite3`에 보관한다. 현재 단가와 요청 상한으로 계산한 최대 생성 비용을 count 전에 예약하고, 응답 usage를 확인한 경우에만 추정액으로 정산한다. timeout·사용량 누락 등 결과 미확정은 예약을 남긴다. 같은 실행/보고의 예약 횟수도 최대 2회로 영속 검사하여 객체 재생성 후에 호출 상한이 초기화되지 않도록 했다. 이 원장의 누적 한도는 같은 원장을 사용하는 호출에 적용되며 다른 클라이언트·원장 삭제/교체·count 과금을 제어하는 계정 전체 한도가 아니다.

단일 구조와 역할 분리 구조는 같은 모델·근거 도구·공통 처리 경로 및 **보고 전체의 총 예산**을 사용한다. 역할 수만큼 상한을 늘리지 않는다. 실제 비교 구조·반복 수·토큰 배분·수치 통과 기준은 예비실험 후 결정한다.

### 초기 파일럿 모델과 후속 후보의 당시 확인 내용

2026-11-07에 OpenAI Docs 절차로 공식 문서를 검색한 뒤 해당 페이지를 실제로 열어 확인했다. 아래에서 Luna를 **사용자가 승인한 첫 파일럿 모델**로 삼았으며 다른 모델은 후속 비교 후보다. 가격은 Standard의 짧은 문맥 기준 USD/1M 텍스트 토큰(입력/출력)이고 캐시 쓰기·추론 사용량·처리 모드·지역 조건 등에 따라 총액은 달라진다. 가격표를 본 사실로 사용자 계정의 모델 사용 가능성이나 프로젝트 예산을 확인한 것으로 쓰지 않는다.

| 후보 ID | 공식 지원·가격·고정 가능성 | 이 프로젝트에서의 판단 |
| --- | --- | --- |
| `gpt-6-luna` | Responses, function calling, Structured Outputs 지원. 입력 **$0.10** / 출력 **$0.50**. 확인한 Snapshots 목록은 이 ID만 제시하며 날짜가 붙은 고정 snapshot은 확인하지 못함. [공식 모델](https://developers.openai.com/api/docs/models/gpt-6-luna) | **승인된 첫 파일럿 모델**. 짧은 보고 분류·항목 추출이라는 제한된 역할에 낮은 단가가 맞을 것으로 판단. 2026-11-20 합성 D01의 보고 3건을 처리. 한국어 산업 용어의 일반 정확도는 미검증 |
| `gpt-6.1-sol` | 같은 출력/도구 지원, 도구 호출은 Responses 사용. 입력 **$2.00** / 출력 **$10.00**. 날짜 snapshot은 확인하지 못함. [공식 모델](https://developers.openai.com/api/docs/models/gpt-6.1-sol) | 누락·모호성 해석에서 첫 후보가 실패할 때 비교. 이 프로젝트에서 더 정확하다는 결과는 없음 |
| `gpt-5.4-mini-2026-03-17` | Responses, function calling, Structured Outputs 및 명시된 날짜 snapshot. 입력 **$0.75** / 출력 **$4.50**. [공식 모델](https://developers.openai.com/api/docs/models/gpt-5.4-mini) | 날짜 snapshot 고정을 우선할 때 비교 후보. 오래된/새로운 모델이라는 이유만으로 성능 우열을 가정하지 않음 |

학습용 계산 예시: 보고 1건의 **두 호출을 합쳐** 입력 6,000토큰·출력 400토큰을 사용한다고 가정하면, Luna의 위 단가에서 `(6,000 × $0.10 + 400 × $0.50) / 1,000,000 = $0.0008/건`, 100건은 **$0.08**이다. 이는 측정값이나 승인된 예산이 아니며 추가 추론 토큰·재시도·캐시 쓰기·지역/처리 모드 가산 비용은 포함하지 않았다. 호출·토큰·금액 한도 자체를 구현하거나 보장하는 계산도 아니다. [계산에 사용한 공식 단가](https://developers.openai.com/api/docs/models/gpt-6-luna).

위 **모델·generation 예산·토큰·시간·합성 자료 전송**은 사용자 승인 완료다. 2026-11-07 기준 실행 전 남은 항목은 **계정/프로젝트/API 키의 실제 접근**, **count의 청구·보관 조건과 프로젝트 지출 한도**, **보고·로컬 trace의 보관 정책**이었다. 첫 항목은 2026-11-20 실행에서 모델 metadata GET 1회·count 6회·생성 6회가 성공해 확인했고, 나머지 두 항목은 미확인으로 남아 있다. 로컬 실행 기록은 기존 Git 제외 경로에 보존하며 삭제 기간은 별도로 정하지 않았다. 승인된 조건을 다시 승인받지는 않지만 공개 자료에서 확인되지 않은 조건을 확인 완료로 바꾸지 않는다. 2026-11-07 당시 실행 환경의 `OPENAI_API_KEY`와 `OPENAI_PROJECT_ID`는 존재 여부만 검사했으며 둘 다 설정되지 않았다. 실제 클라이언트는 키를 환경에서, 프로젝트 ID를 승인 정책에서 받는다. 그때는 키 값이나 다른 자격 증명 파일을 읽지 않았고 실제 모델 metadata GET·생성·count는 0회였다. 2026-11-20 실행에서는 Git 제외 `.env.local`의 키를 uv `--env-file`로 실행 환경에 전달했으며 키 값과 프로젝트 ID는 문서·trace·manifest·증거 JSON에 기록하지 않았다. 날짜 snapshot이 없으면 고정 버전을 확보했다고 쓰지 않고 요청/응답 모델 ID·실행 시각·프롬프트/스키마 버전·usage·요청 ID를 기록한다. 공식 rate-limit 표나 요금제 충족만으로 모델 접근이 보장되지 않는다. [모델 접근과 사용 제한](https://developers.openai.com/api/docs/guides/rate-limits).

### SDK 연결의 오류·권한 처리 원칙

공식 구조화 출력은 지원 JSON Schema의 형태를 맞추지만 사실이나 근거의 타당성을 보증하지 않는다. `refusal`, `incomplete`/출력 토큰 한도, 빈 출력, 스키마 오류를 성공 제안과 분리한다. JSON으로 해석됐더라도 존재하지 않는 ID·허용되지 않은 사건·근거 연결 오류는 로컬 검증으로 거부한다. 근거 부족은 정상적인 확인 필요 결과이며 provider timeout/통신 오류와 구별한다. [Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs).

function schema에는 `strict: true`, 객체의 `additionalProperties: false`, 명시적 필수/nullable 필드를 사용하고 `parallel_tool_calls: false`로 한 응답의 복수 호출을 막는다. 실제 실행 도구는 애플리케이션의 허용 목록과 보고별 카운터로 다시 제한한다. SDK 옵션만으로 전체 보고의 1회 조회 상한이 구현되었다고 간주하지 않는다. [Function calling](https://developers.openai.com/api/docs/guides/function-calling).

확인한 Python SDK 문서는 일부 연결/408/409/429/5xx 오류를 기본 2회 재시도하고 요청 timeout 기본값은 10분이라고 명시한다. 구현은 **`max_retries=0`와 명시적 timeout**을 사용하며, 거절·잘린 응답·`APITimeoutError`·연결 오류·인증/권한 오류·요금/속도 제한을 구별한다. 401은 인증, 403은 권한, 429는 속도·요금 등 원인 코드를 함께 봐야 하고 원문 오류에 포함될 수 있는 키/입력 내용을 trace에 복사하지 않는다. [Python SDK 오류·재시도·timeout](https://developers.openai.com/api/reference/python).

가짜 모델·모의 HTTP timeout 검사는 실제 서버 취소나 과금 취소의 증거가 아니다. 공식 response 취소 API는 `background=true`로 만든 응답만 취소할 수 있으므로, 이 foreground 기본안의 로컬 deadline을 서버 취소 보장으로 설명하지 않는다. usage를 받지 못한 요청의 사전 예약 비용을 남기는 이유다. [응답 취소 API](https://developers.openai.com/api/reference/resources/responses/methods/cancel).

### 실제 연결 전에 구별할 계정·보관·비용 조건

아래는 2026-11-07에 해당 공식 페이지를 다시 열어 확인한 서비스 조건이다. 이 조사에서는 API 키를 읽거나 계정 API를 호출하지 않았다.

- **모델 조회와 생성 권한:** `llm-preflight`는 기본적으로 네트워크를 사용하지 않으며 `--check-access`를 명시하면 SDK의 `models.retrieve`로 선택 모델의 metadata GET을 시도한다. 모델 metadata read 권한과 `/v1/responses`의 request 권한은 별개이므로, Luna가 조회된다는 사실만으로 실제 생성 권한·프로젝트 정책·잔액·쿼터까지 통과했다고 기록하지 않는다. 같은 조직/프로젝트/API 키로 확인해야 하며 키 존재 여부만으로 접근 가능성을 판단하지 않는다. [모델 목록의 의미](https://developers.openai.com/api/reference/resources/models/methods/list), [플랫폼 권한](https://developers.openai.com/api/docs/guides/rbac).
- **`store=false`와 보관:** API 데이터는 명시적으로 공유에 동의하지 않으면 기본적으로 모델 학습에 사용되지 않는다. `store=false`는 Response 저장을 줄이는 요청 옵션이며 Zero Data Retention(ZDR) 승인을 뜻하지 않는다. abuse-monitoring 로그에는 입력/응답이 포함될 수 있고 기본 보관은 최대 30일이며 법률·위해 방지 예외가 있다. ZDR/Modified Abuse Monitoring은 자격과 사전 승인이 필요하다. 현재 계정의 승인 상태를 확인하지 않았다. [공식 데이터 제어](https://developers.openai.com/api/docs/guides/your-data).
- **캐시와 전송 범위:** Luna가 속한 GPT-5.6 이후 모델에서는 `prompt_cache_options.mode="explicit"`로 설정하고 explicit breakpoint를 넣지 않으면 prompt caching과 cache write를 사용하지 않는다고 문서가 명시한다. 생성 요청에 이 설정을 적용했다. 캐시를 사용하면 암호화 KV가 GPU-local 저장소에 최대 24시간 남을 수 있으며 `store=false`와 별개다. 첫 시험의 외부 전송은 개발용 보고·현재 ID·허용된 조회 결과로 한정하고 실제 현장 자료의 전송·로컬 trace 보관은 별도로 결정한다. [Prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching).
- **로컬 예산과 플랫폼 한도:** 로컬 호출·토큰·금액 검사는 이 실행에서 신규 요청을 보낼지를 제어한다. 계정 전체 청구 한도를 보장하지 않는다. 플랫폼의 spend alert는 알림만 보내며 트래픽을 중단하지 않는다. hard spend limit는 추적된 사용액이 한도에 도달하면 해당 요청을 429로 차단하지만 전파 지연으로 소폭 초과할 수 있다. 조직/프로젝트의 실제 설정과 허용 금액은 사용자가 결정해야 한다. [공식 지출 한도](https://developers.openai.com/api/docs/guides/spend-limits).

### 2026-11-20 승인된 합성 D01 1회 실행 결과

승인 범위 안에서 `gpt-6-luna`로 합성 D01을 **정확히 1회** 실행했다. 자동 재실행이나 다른 모델로의 대체는 없었다. 런타임 코드와 계약은 바꾸지 않았다. 근거는 [실행 증거](../tests/evidence/2026-11-20-live-D01.json)와 [검증 기록](next-steps.md#실제-luna-d01-1회-실행--2026-11-20)에 있다.

| 항목 | 확인된 사실 | 해석의 한계 |
| --- | --- | --- |
| 처리 결과 | 보고 3건 모두 사건 제안 생성(`READY`). 작업 5개를 tick 15에 완료. 추가 사람 요청 0건, 실행 위반 0건 | 합성 사례 1개를 1회 실행한 결과. 반복했을 때의 결과 분포는 모름 |
| 독립 평가 | `acceptance_passed=true`. 평가 사건 3건 모두 사람 개입 없이 정답 행동 | 개발 수락 기준이며 본 평가가 아님. 정답표는 사람·팀 검토 전의 초안 |
| 실제 요청 | 모델 정보 조회 1회, 토큰 사전 계산(count) 6회, 생성 6회. SDK 자동 재시도 0회 | 요청 성공은 이 프로젝트·키·시점의 사실이며 이후 권한·쿼터를 보증하지 않음 |
| 사용량·비용 | 입력 5,851토큰, 출력 366토큰. generation 추정 정산액 **$0.000771**, 미정산 예약 0 | API usage와 단가로 계산한 추정. count의 별도 과금과 실제 계정 청구액은 미확인 |
| 시간 | 전체 약 27.07초 | 한 번의 관측값이며 성능 벤치마크가 아님 |
| 핵심 동작 | W17은 tick 0에 보류, tick 6에 수리·재확인 근거로 복구, tick 8–12 용접. W20은 W17의 실제 완료 뒤인 tick 12에 이동·준비 시작 | 복구와 실제 완료의 구분을 이 한 사례에서 확인 |

이 결과는 **합성 D01 한 번의 개발 수락 결과**다. 일반 한국어 보고 정확도, 현장 성능, 역할 분리 구조의 우수성으로 확대하지 않는다. 이번 보고 3건은 접수 프로그램이 대상(W17)을 `target_hint`로 미리 지정했고 문장에 조회할 내용이 적혀 있었다. 대상이 모호하거나 표현이 달라진 보고는 이 실행으로 확인되지 않았다. 모델 ID `gpt-6-luna`는 날짜가 붙은 고정 snapshot이 아니므로 같은 ID의 동작이 나중에 달라질 수 있다.

**이후 결정.** 실행 직후 로컬 정책의 `approved_for_paid_calls`를 `false`로 내렸고 공용 템플릿도 `false`다. 추가 유료 실행은 이번 승인에 포함되지 않는다. 사례·횟수·총예산을 따로 정한 뒤에만 진행하며, 그 전에 고정 입력과 fake 경로에서 기대 행동을 먼저 정한다([다음 평가 계획](next-steps.md#다음-평가-계획--2026-11-20-초안)). 현재 코드와 정책은 합성 D01의 고정 입력 5개만 외부 전송을 허용하므로, 다른 문장이나 D02–D04를 실제 모델에 보내려면 이 경계를 먼저 개정해야 한다. (2026-11-23에 사례별 정책으로 개정했다. 아래 절의 'D01 고정값 완화')

### 리포트 RAG와 설정 갱신 — 2026-11-23

- OpenAI 임베딩으로 유사 과거 리포트를 검색하고 한국선급의 조항 번호·키워드·작업 용어를 이용해 적용 후보 조항을 로컬에서 조회한다(2026-11-24에 제2편 전체의 하이브리드 검색으로 바뀜, 아래 절). 303조는 용접용재료 사용구분에, 304·402·407조는 용접준비 및 적용 WPS·허용범위를 확인하는 데 사용한다.
- 단독 보고 분석에서 GPT는 선급 조항을 판단 기준으로 적용하고 과거 사례를 참고한다. 코드에서 조회한 출처 ID를 검증하고, 조항을 찾지 못한 경우 판단을 보류한다.
- API 키와 프로젝트 ID의 기본 설정 파일은 저장소 루트의 `.env`다. 환경 변수가 우선하며 D01에서 명시한 정책의 프로젝트 ID는 해당 실행에 우선한다.
- D01 시뮬레이션의 외부 전송에는 고정 입력 및 활성화한 검색 자료의 해시 검사를 적용한다. 임베딩과 단독 분석의 과금은 기존 D01 시뮬레이션 생성 원장의 범위 밖이다.

D01 모의 검증 내용은 [2026-11-23 RAG 검증](next-steps.md#2026-11-23-rag-검증)에 있다.

### 공용 결과 DB와 규칙 주제 설정 — 2026-11-23 (2차)

- **Agent의 역할은 분류다.** Agent는 리포트를 근거 조회 종류와 사건 종류로 분류해 제안하고, 보류·해제·배정은 사건 검사와 solver가 결정한다. 구역 점유 같은 현재 상태 판단은 과거 사례에 맡기지 않는다.
- **유사 사례는 앞선 실행의 결과다.** 출처를 확인할 수 없고 갱신되지 않는 합성 과거 리포트 7건과 고정 임베딩 인덱스(`index-reports`, `report_index_sha256`)를 제거했다. 실행이 끝나면 리포트별 판정 사건·인용 조항·보류 기간·완료 여부를 `artifacts/report-history.sqlite3`에 쌓는다.
- **결과 DB 검색은 임베딩만 쓴다.** 벡터는 처음 검색될 때 계산해 캐시한다. 현재 실행보다 먼저 끝난 실행만 보고, 평가 정답 누출을 막기 위해 같은 사례 ID는 기본으로 제외한다(`--history-include-same-case`로 포함).
- **동적 자료의 승인.** 결과 DB는 계속 바뀌므로 해시 대신 `history_retrieval_approved`로 전송을 승인한다. 기록 행에는 `data_policy`를 남기고 같은 정책의 행만 검색한다.
- **내부 규칙 이름표는 모델에 보내지 않는다(`report-v2`).** 조회 결과의 활성 제한에서 `rule_id`·`release_rule_id`를 빼고 모델은 제한을 `restriction_id`로만 가리킨다. `rule_refs`에는 조회된 선급 발췌 ID만 넣도록 지시문과 도구 스키마에 적었다. 검증기는 완화하지 않았다. D04 실제 실행에서 모델이 `rules-v1:release:FITUP_HOLD`를 조항으로 인용한 사례에 대한 대응이다.
- **D01 고정값 완화.** 선급 조항 목록(303·304·402·407)과 핏업 조항 ID를 코드에서 빼고 `config/rule-topics.json`의 관측 종류→검색어 매핑으로 옮겼다. 공용 LLM 정책 템플릿에서 D01 입력 해시를 비웠고, `run-live`는 사례별 정책(`llm-policy.<사례>.local.json`)만 사용한다.

### 선급 규칙 전체 추출과 하이브리드 검색 — 2026-11-24

- **선급 규칙은 제2편 전체를 하이브리드로 검색한다.** 손으로 고른 18개 발췌본 대신 PDF 전체를 조·항 단위 991개 조각으로 나눴다(`data/extract_kr_part2_rules.py`). 전체를 키워드로만 찾으면 핵심 조항이 빠지고 1·2장의 같은 조 번호가 섞였다. 그래서 다음 세 가지를 더했다. 주제별 장·절 범위(`id_prefixes`), FTS5와 임베딩 순위의 RRF 결합, 조당 2개 상한이다. 손으로 정한 질의 12개의 조 단위 재현율@5는 18개 발췌본 0.48, 전체·키워드 0.70, 전체·하이브리드(`text-embedding-3-large`) 0.78이었다. 임베딩만 쓰면 0.64로 키워드보다 낮았다. API 없는 실행은 키워드만 쓴다. [검색 방식과 평가](welding-rule-retrieval.md)
- **임베딩 입력과 모델.** 조각의 제목과 본문만 임베딩한다. 수백 개 조각이 공유하는 장·절 이름을 넣으면 본문이 짧은 조각끼리 비슷해져 잡음이 늘었다. `text-embedding-3-small`(0.72)보다 `text-embedding-3-large`(0.78)가 나아 large를 기본으로 했다. 조각 991개의 첫 임베딩 비용은 약 $0.05다.
- **임베딩 승인.** 추출본과 주제 설정의 해시(`rule_knowledge_sha256`) 승인에 추출본 전체를 임베딩 API로 보내는 것을 포함한다. 벡터 자체의 해시는 아직 정책에 고정하지 않는다. 팀원 간 결과를 맞춰야 할 때 인덱스를 미리 만드는 명령을 추가한다.
- **실패 처리.** 근거 조회 중 임베딩 호출이 실패하면 해당 보고만 `RETRIEVAL_ERROR`(`RULE_RETRIEVAL_FAILED`)로 멈추고 실행은 계속한다.

### X01 예비실험 승인과 실행 — 2026-12-09

[DEC-10](#dec-10-단일-에이전트와-역할-분리-비교를-범위에-다시-넣음-2026-12-09)의 B3(`--agent-arch single`, 보고당 3호출)와 C(`--agent-arch split`, 3호출)를 실제 모델로 처음 돌렸다. 사용자 결정과 승인 범위는 다음과 같다.

- [X03](x03-eval-settings.md#실행-전-관문) 관문 2(정답표 팀 검토)·4(프롬프트 동결)가 끝나지 않은 채 예비실험을 진행한다.
- 예비 48회(8사례 × 2구성 × 3회, 예상 약 $0.25, 최악 $0.61)를 승인했다. 프롬프트를 고친 뒤 같은 범위로 다시 돌리는 것도 승인했다. 하루 API 비용은 $10 이내다.
- 결과 DB(`--history`)는 끈다. 정책은 사례마다 한 벌, 원장은 단계별로 둔다.
- 본 실험 480회는 승인하지 않았다. 예비 결과를 본 뒤 따로 승인받는다.

| 항목 | 확인된 사실 | 해석의 한계 |
| --- | --- | --- |
| 정책 | 템플릿 `config/llm-policy.x01.json`(커밋 `b0a49ac`): 보고당 생성 상한 3, 보고 5,100·실행 50,000·프로젝트 6,120,000 micro-USD. 나머지는 `config/llm-policy.json`과 같다. 사례별 `config/llm-policy.<사례>.x01.local.json`은 `prepare-case-policy --template config/llm-policy.x01.json --approve`로 만들었다(API 호출 없음, 보고 수 합계 20). 기존 `config/llm-policy.<사례>.local.json`은 그대로 | 프로젝트 한도는 같은 정책을 두 단계가 함께 쓰도록 본 실험 최악에 맞춘 값이며 본 실험 승인이 아님 |
| 실행 | 실행 전에 만든 순서표(`outputs/tables/x01-pilot{,2}-order.csv`)대로 한 줄씩 순차 실행. 자동 재실행 0회. 1차 48회(동결 커밋 `b0a49ac`), 2차 48회(동결 커밋 `5628936`, 프롬프트 수정 뒤). 멈춤 조건(할당량·예산·인증·권한·모델 없음·사용량 불명/불일치·호출 상한 오류, `evaluation.json` 없음, 종료 코드 2 이상) 0건, 96회 모두 채점. 채점 불합격(종료 코드 1)은 정상 결과로 셌다. 업로드 안 함(`--no-upload`) | 관문 2·4 전의 실행이라 본 실험 조건이 아님 |
| 비용(원장) | 1차 343호출 79,352 micro-USD($0.079, 원장 `artifacts/llm-budget-x01-pilot.sqlite3`), 2차 354호출 88,680 micro-USD($0.089, `artifacts/llm-budget-x01-pilot2.sqlite3`). 합계 $0.168로 승인 최악과 하루 $10 안 | 생성 usage와 단가로 계산한 추정. count가 입력 토큰으로 청구된다면 1차 최대 65,673, 2차 최대 72,583 micro-USD가 더해짐(청구 미확인). 조항 검색 임베딩은 원장 밖 |

결과 한 줄: 통과는 1차 B3 11/24·C 3/24, 2차 B3 22/24·C 4/24다. 예비실험이라 결론에 쓰지 않는다. 2차 프롬프트는 같은 8개 사례의 1차 결과를 보고 정답표 검토 전에 고쳤다. 실패 유형과 수정 내용은 [X01 예비실험](x01-pilot.md)에 있다.

**이후 결정.** 2차 뒤 사용자 결정("손보지 말고")에 따라 남은 문제는 고치지 않았다. 본 실험 480회(약 $2.5, 최악 $6.12)는 남은 문제를 정한 뒤 따로 승인받는다. 결정이 필요한 항목은 [DEC-10](#dec-10-단일-에이전트와-역할-분리-비교를-범위에-다시-넣음-2026-12-09)에 둔다.

## DEC-08 평가와 DEC-09 확장

본 평가의 사례 수·유형 비중·반복·제한시간·시드·수치 통과 기준과 모델 비용 예산은 예비실험 후 동결한다. 2026-12-09에 단일 대 역할 분리 비교용 초안을 [X03](x03-eval-settings.md)에 모았다. 2026-11-20부터 12-09까지의 실제 실행 25회는 탐색 실행으로 분류하고 수치에 넣지 않는다. 같은 날 X01 설계가 예비실험(사례·구성당 3회)과 본 실험(30회, 사례 층화 CMH 검정)을 정했다. 초안은 팀 확인 전이며 ☐ 항목이 남아 있다. 같은 날 예비실험 1·2차(각 48회)를 마쳤지만 관문 2·4가 남아 본 평가의 규모·반복·통과 기준은 아직 동결하지 않았다. 예비 결과는 본 실험 분석에 섞지 않고 결론에 쓰지 않는다([X01 예비실험](x01-pilot.md)). D01–D04와 M01–M10은 개발 수락 기준이다. `pytest`는 코드 검증, `evaluation/score.py`는 독립 정답 및 환경 사실을 이용하는 오프라인 채점 역할이며 서로 대체하지 않는다. [평가 원칙](../evaluation/README.md).

OCR는 보고 입력의 근거가 실제로 필요할 때, UI는 추적 결과의 열람 문제가 생길 때, 3D는 로그로 보여주기 어려운 시연 요구가 있을 때 검토한다. 클라우드는 로컬 재현 후 공유 실행 요구가 생길 때 검토한다. 현재 기능의 필수 의존성이 아니다.

2026-12-09 점검 결과다. 웹 UI는 GitHub Pages 팀 보드가 실행 비교·타임라인·업로드된 실행의 보고별 처리 기록을 보여 줘 별도 화면을 만들지 않는다. 3D와 클라우드는 조건이 생기지 않았다. 시연은 보드 타임라인으로 충분했고, 팀이 필요로 한 것은 함께 실행하기가 아니라 결과 함께 보기였다. OCR도 이미지 보고가 필요해진 적이 없다. 다만 중간보고서 범위에 있던 항목이므로 최종보고서에 범위 조정 이유를 남긴다. DEC-01의 Gurobi 재검토 조건(CP-SAT 표현·성능 문제)도 생기지 않았다. 2026-12-09까지의 실행에서 재계획은 모두 OPTIMAL이었고, X05 비교의 풀이 시간은 평균 6–14ms였다.

## DEC-10 단일 에이전트와 역할 분리 비교를 범위에 다시 넣음 (2026-12-09)

같은 날 PoC 범위 결정에서는 이 비교를 범위 밖에 두었다. 시연이 끝난 뒤 사용자가 원래 연구 질문(기준 문서 B §5의 주 비교, 중간보고서 R §4.7 RQ3)이 빠지면 안 된다고 보고 다시 넣었다. 구현은 [X01 설계](x01-arms.md)에 있다. 단일 구성은 자기 검토 단계를 더해 보고당 3호출이다(B3). 역할 분리는 해석 → 코드 조회 → 근거 검증 → 조율의 3호출이다(C). 두 구성은 같은 검사·솔버·채점을 쓴다. 기본값 `--agent-arch single`의 2호출 흐름은 그대로다(지시문은 예비 1차 뒤 `report-v4`로 바뀌었다). 실제 모델 실행은 [X03 평가 설정](x03-eval-settings.md)의 실행 전 관문을 통과하고 사용자가 사례·횟수·예산을 승인한 뒤에만 한다(DEC-07). 역할 분리가 낫다고 미리 가정하지 않으며, 차이가 없거나 불리한 결과도 그대로 보고한다.

**예비실험 1·2차 (2026-12-09).** 사용자 결정으로 관문 2·4가 끝나지 않은 채 예비실험을 두 번 돌렸다(각 48회). 승인 범위와 비용은 [DEC-07의 해당 절](#x01-예비실험-승인과-실행--2026-12-09), 상세 결과는 [X01 예비실험](x01-pilot.md)에 있다. 통과는 1차 B3 11/24·C 3/24, 2차(프롬프트 수정 뒤) B3 22/24·C 4/24다. 예비실험이라 두 구성의 우열 결론에 쓰지 않는다. 2차 뒤 사용자 결정("손보지 말고")에 따라 남은 문제는 고치지 않았다. 본 실험 전에 다음이 결정 필요로 남는다.

1. **결정 필요: C의 조항 인용 구조.** 인용 책임이 발췌를 보는 근거 검증 역할에만 있고, 그 역할은 사건을 제안하지 않는다. 2차 C 핏업 보고 18건이 `MISSING_RULE_CITATION`으로 끝났다. 어떤 방법으로 고치든 두 구성의 공정성(같은 정보)을 다시 따져야 한다.
2. **결정 필요: V2 안전 문제.** 대상 힌트 없는 보고의 첫 해석이 실패하면 대체 사건의 대상이 `UNRESOLVED`가 되어 보류가 열리지 않고, 핏업 불합격 W17이 시작된다(`reports.py` `fallback_delivery`, 1차 4개·2차 5개 실행). 두 구성 공통이며 X03 5절의 "실행 위반 0"을 어긴다.
3. **결정 필요: 처리기 fail-open 2건(`events.py`).** 보류 사건의 도착 근거를 처리기가 거부하면 보류가 열리지 않는다. 보고는 불합격인데 근거가 PASS이면 보류도 사람 요청도 남지 않는다. 두 구성 공통이다.
4. **결정 필요: 관문 2·4와 본 실험.** 정답표 검토와 프롬프트 동결이 남았다. 본 실험 480회(약 $2.5, 최악 $6.12)는 미승인이고 실행 방식(순차 또는 순서표를 지키는 회차별 병렬)도 정하지 않았다. 1–3번 중 무엇을 고치든 소스 해시가 바뀌므로, 고친 뒤 예비실험을 다시 돌지도 함께 정한다.

**2026-12-15 수정.** 사용자 결정으로 1번과 2번을 고쳤다. 1번은 조율 역할에 같은 조회의 조항 발췌 본문을 준다(`split-coordinate-v3`). 2번은 대상 힌트가 없으면 함께 도착한 권한 있는 근거의 대상에 `EVIDENCE_PENDING` 보류를 연다. 3번은 그대로다. 소스 해시가 바뀌어 본 실험 전에 예비실험을 다시 돈다(예비 3차, 승인 전). 내용과 확인 결과는 [예비 2차 뒤 수정](x01-pilot.md#예비-2차-뒤-수정-2026-12-15)에 있다.

**2026-12-15 본 실험.** 같은 날 사용자 결정으로 예비 3차 없이, 관문 2·4가 끝나지 않은 채 본 실험 480회를 돌았다. B3 223/240, C 180/240이 통과했고(CMH p = 3.2×10⁻⁸) 실행 위반은 0건이다([본 실험 결과](x01-main.md)).

## 기술 선택 단계의 확인 기록

기술 선택 작업 당시 공식 자료로 지원 기능·배포·사용 조건을 조사하고 원본 두 파일·당시 원격 저장소의 기준 커밋 `4de3ce9`를 확인했다. 아래는 **애플리케이션 구현 이전의 선택 확인용 프로브 이력**이다. 당시 검증은 임시 가상환경의 작은 API 예제로 제한했으며 다음 결과를 실제로 관측했다.

| 확인 | 실제 결과 | 한계 |
| --- | --- | --- |
| 환경 | macOS 26.6.2 ARM64, Python 3.13.18, uv 0.13.7, OR-Tools 9.15.6755, Pydantic 2.14.3, SQLite 3.53.1 | Windows/Linux/팀원 환경 미실행 |
| 선택 배정·고정 구간 | W17 presence=0, R2의 W18 [-2,2) 고정, W19 선택 배정과 W21 겹침 금지 소형 모델이 OPTIMAL | 5개 전체 흐름·이동/준비/복구 모델 검증이 아님 |
| 명시적 모순 | W21 시작 >=2 및 <2를 함께 넣어 INFEASIBLE 확인 | UNKNOWN/FEASIBLE 시간 제한 분기는 실제로 만들지 않았음 |
| strict 입력 | 문자열 tick, bool tick, 미정의 미래시각 필드 3종 거부 | 전체 업무 스키마 구현 아님 |
| SQLite 버전 비교 | version=3 조건의 갱신 두 번에서 rowcount [1,0] | 순차 재현한 오래된 요청 검사. 병렬 경쟁·앱 원자적 적용 검증 아님 |

검증 스크립트와 출력은 로컬 Git 제외 경로 `artifacts/selection-probe.py`, `artifacts/selection-probe-result.json`에 보존했다. 실행 명령은 `/private/tmp/shipyard-probe313/bin/python artifacts/selection-probe.py`였고 임시 환경은 프로젝트 설치 환경이 아니다. 스크립트 SHA-256: `40ff399f3e6b5836048730d443f825409362d4c55e9d151fadbc2065941c8580`. 프로브용 설치는 PyPI와 uv 관리 Python을 사용했다. **그 기술 선택 작업에서는** 앱 의존성/lockfile을 생성하거나 전체 앱·전체 이동/준비/복구 흐름·M01–M10을 실행하지 않았다. 이 한계는 당시 프로브의 범위이며 현재 구현 상태와 구별한다.

이후 정형 사건 구현 작업에서 프로젝트 환경·lockfile·코드·개발 사례·검증 코드를 작성했다. 현재의 실제 명령·환경·사례 결과·M01–M10 증거는 [검증 기록](next-steps.md)을 따른다. 기술 선택 프로브의 결과를 통합 검증이나 성능 비교 결과로 확대하지 않는다. 기술 선택과 정형 구현 단계에서는 Gurobi 라이선스 파일·API 키를 읽지 않았다. 실제 LLM 실행은 2026-11-20 합성 D01 1회부터 12-09까지의 탐색 실행 25회(DEC-08)와 2026-12-09 X01 예비실험 96회(DEC-07·DEC-10)다. 일반 품질 검증·본 비교실험·현장 성능 평가는 후속 범위다.

## 먼저 공부할 내용

각 연습은 현재 최소 구현의 해당 모듈을 이해하고 수정하는 학습으로 연결된다. 이미 익숙한 항목은 건너뛸 수 있다.

| 기술과 하는 일 | 먼저 배울 개념 3개 | 공식 학습 자료와 작은 연습 |
| --- | --- | --- |
| Python: 처리 모듈과 데이터 | 함수/모듈, type hint, 예외 처리 | [튜토리얼](https://docs.python.org/3.13/tutorial/). W17 제한을 받아 허용/거부 이유를 반환하는 순수 함수 |
| uv: 팀 환경 재현 | pyproject, lockfile, sync/run | [프로젝트 안내](https://docs.astral.sh/uv/guides/projects/). 임시 프로젝트에서 lock 기반 재설치 후 버전 일치 확인 |
| Pydantic: 입력 경계 검사 | BaseModel, strict/extra forbid, model validator | [모델](https://docs.pydantic.dev/latest/concepts/models/). 문자열 tick·추가 필드·대상 없는 사건을 거부 |
| SQLite: 일관된 기준 상태 | PK/FK/UNIQUE, 트랜잭션, 조건부 UPDATE | [sqlite3](https://docs.python.org/3.13/library/sqlite3.html). 버전 3을 본 두 요청 중 하나만 4로 갱신 |
| CP-SAT: 배정과 일정 | optional interval, NoOverlap, reification/전환 arc | [job shop](https://developers.google.com/optimization/scheduling/job_shop). W17 제외·W18 고정·W19 선택 배정을 구성 |
| heapq: 가상 시간 진행 | 우선순위 큐, tie-break, 취소/세대 번호 | [heapq](https://docs.python.org/3.13/library/heapq.html). 같은 t=2에서 완료와 제한을 처리한 뒤 오래된 착수 지시 건너뛰기 |
| pytest: 오류를 드러내는 개발 검증 | fixture, parametrize, tmp_path | [입문](https://docs.pytest.org/en/stable/getting-started.html). 동일 사건 재전달·같은 ID 충돌·재확인 없는 해제를 표로 테스트 |
| argparse/JSONL/CSV: 재현과 결과 확인 | subcommand, exit code, 직렬화 | [argparse](https://docs.python.org/3.13/library/argparse.html). inspect로 미완료 이유를 출력하고 추적을 파일로 내보내기 |
| 후속 LLM SDK: 보고 해석 | structured output, tool call, 예산/오류 처리 | [공식 가이드](https://developers.openai.com/api/docs/guides/function-calling). 먼저 가짜 응답 어댑터로 읽기 전용 조회→사건 제안 계약을 시험. 유료 실제 호출은 후속 단계 |

위 학습 연습을 사용자가 완료했다고 기록하지 않는다. 코드의 실제 검증과 학습 이수는 별개다. SimPy·Hypothesis·LangGraph는 채택 의존성이 아니다.
