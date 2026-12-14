# 구현 상태·검증 증거와 다음 작업

**현재 단계(2026-12-09).** 실제 모델 실행은 탐색 실행 25번과 X01 예비실험 96번이다. 탐색 실행은 2026-11-20 D01 1회(통과), 2026-11-23·24 선급 규칙 검색을 붙인 D04 4회(2회 통과, 2회 실패), 2026-12-09 변형 사례 V1·V2·V3·V6와 D02·D03·D04 17회(10회 통과, 7회 불합격, 실행 위반 0), 같은 날 시연 실행 D01·V1·D03 각 1회(3회 통과)다. 이어서 단일 에이전트(B3)와 역할 분리(C)의 예비실험을 두 차례(각 48회) 돌렸다. 예비 결과는 결론에 쓰지 않는다([아래 절](#2026-12-09-x01-예비실험), [예비 결과](x01-pilot.md)). 테스트는 388개가 통과한다(2026-12-09 확장 작업과 X01 CMH 검정 뒤, 예비 1차 뒤 프롬프트 수정에서도 같은 수). 같은 날 사용자가 PoC 범위를 정했고, 그에 맞춘 수정과 시연 계획·[시연 결과](demo-plan.md#시연-실행-결과-2026-12-09)는 [시연 계획](demo-plan.md)에 있다. 변형 사례의 문장은 사용자가 확인했고 정답표 8개는 모두 사람 검토 전이다. 사용자는 하루 API 비용을 $10 이내로 정했다. 12-09의 지출은 탐색 실행 17회가 임베딩 추정을 더해 약 $0.10, 시연 3회가 많아야 약 $0.0073, X01 예비실험이 원장 기준 $0.168이다(count·임베딩 제외). 일반 한국어 이해 성능, count의 별도 과금·보관, 실제 청구액은 아직 확인하지 않았다.

**2026-12-15 추가.** X01 예비 2차에서 남은 문제 가운데 C의 조항 인용 구조와 V2 보류 누락을 고쳤다(조율 프롬프트 `split-coordinate-v3`). 테스트는 2개를 더해 390개가 통과하고 fake 16회(8사례 × 2구성)도 채점을 통과했다. 유료 실행은 하지 않았다. 소스 해시가 바뀌어 본 실험 전에 예비 3차가 필요하다(승인 전). 내용은 [예비 2차 뒤 수정](x01-pilot.md#예비-2차-뒤-수정-2026-12-15)에 있다.

**2026-12-15 추가 2.** 같은 날 사용자 결정으로 예비 3차 없이 본 실험 480회를 돌았다(동결 커밋 `12876ee`, 원장 $1.019, 약 27분). B3 223/240, C 180/240이 통과했고(CMH p = 3.2×10⁻⁸, 공통 오즈비 4.44) 실행 위반은 0건이다. 관문 2·4(정답표·프롬프트 팀 검토)는 끝나지 않았다. 내용은 [본 실험 결과](x01-main.md)에 있다.

아래 절은 날짜별 기록이고 당시 상태 그대로 보존한다. I01–I09·M01–M10, 2026-11-07 공급자 검증, [2026-11-20 실제 실행](#실제-luna-d01-1회-실행--2026-11-20), [실행 이후 수정](#실행-이후-수정--2026-11-20-2026-11-22), [2026-11-23–24 RAG](#2026-11-23-rag-검증), [2026-12-09 실제 실행](#2026-12-09-변형-사례와-d02d04-실제-실행), [2026-12-09 X01 예비실험](#2026-12-09-x01-예비실험). 이어서 할 일은 [다음 평가 계획](#다음-평가-계획--2026-11-20-초안)과 [남은 RAG 검증](#남은-검증--리포트-rag-2026-11-24)에 있고, X01 본 실험 전에 정할 것은 [X01 예비실험의 남은 문제](#남은-문제와-다음-결정)에 있다. 사례별 API 승인 정책과 새 사례 형식은 [새 사례 추가](../data/README.md#새-사례-추가)를 따른다.

## 2026-12-09 X01 예비실험

X01(RQ3)의 두 구성을 실제 모델로 처음 돌렸다. 단일 에이전트 B3(`--agent-arch single`)는 조회 요청 → 제안 → 자기 검토, 역할 분리 C(`--agent-arch split`)는 해석 → 코드 조회 → 근거 검증 → 조율이고, 둘 다 보고당 생성 호출 3회다. 코드·fake 검증·`compare_arms.py`(CMH)는 `e421295`에 병합돼 있었다. 예비실험은 프롬프트·스키마 오류와 이상 실패를 찾는 단계라 **여기 나온 차이는 결론에 쓰지 않는다**([X03](x03-eval-settings.md) 1·4절). 실패 분석과 수정 내용의 상세는 [X01 예비실험 결과](x01-pilot.md)에 있다.

### 사용자 결정

- 관문 2(정답표 팀 검토)·4(프롬프트 동결)가 끝나지 않은 채 예비실험을 진행한다.
- 결과 DB(`--history`)는 끈다. 정책은 사례마다 한 벌, 원장은 단계별로 둔다. 하루 API 비용은 $10 이내다.
- 예비 48회(예상 약 $0.25, 최악 $0.61)를 승인했다. 프롬프트를 고친 뒤 같은 범위로 다시 돌리는 것과 결과 보고서 push도 승인했다.
- 본 실험 480회는 승인하지 않았다. 예비 결과를 본 뒤 따로 승인한다.
- 예비 2차 뒤 사용자가 "손보지 말고"라고 했다. 아래 남은 문제는 고치지 않았다.

### 한 일

- **정책.** X01 템플릿 `config/llm-policy.x01.json`(커밋 `b0a49ac`)은 보고당 호출 상한 3, 보고 예산 5,100 micro-USD, 실행 50,000, 프로젝트 6,120,000이고 나머지는 `config/llm-policy.json`과 같다. `load_policy`로 검증했다. 사례별 정책 `config/llm-policy.<사례>.x01.local.json` 8개는 `prepare-case-policy --template config/llm-policy.x01.json --approve`로 만들었다(API 호출 없음, 보고 수 D01 3, D02 3, D03 1, D04 2, V1 3, V2 3, V3 2, V6 3, 합계 20). 기존 `config/llm-policy.<사례>.local.json`은 건드리지 않았다.
- **순서.** 순서표를 실행 전에 만들었다(`outputs/tables/x01-pilot-order.csv`, `x01-pilot2-order.csv`). 회차 1–3마다 D01, D02, D03, D04, V1, V2, V3, V6(순번 1–8)를 돌고, (순번 + 회차)가 짝수면 single을 먼저 돈다. 순서표를 한 줄씩 순차로 돌렸고 자동 재실행은 없었다.
- **멈춤 조건.** `MODEL_QUOTA_ERROR`·`MODEL_BUDGET_EXCEEDED`·`MODEL_AUTH_ERROR`·`MODEL_PERMISSION_ERROR`·`MODEL_NOT_FOUND`·`MODEL_USAGE_UNKNOWN`·`MODEL_USAGE_MISMATCH`·`MODEL_CALL_LIMIT`, `evaluation.json` 없음, 종료 코드 2 이상. 채점 불합격(종료 코드 1)은 정상 결과로 셌다. 실행 기록은 `outputs/tables/x01-pilot{,2}-runlog.csv`이고 실행 스크립트는 저장소 밖 임시 파일이다.
- **확인.** 1차 첫 실행에서 manifest의 `rule_knowledge.sha256`(`25abcd1d…f249`), `report_adapter` 구조·호출 상한 3·프롬프트 버전, 결과 DB 꺼짐을 확인했다. 2차는 첫 2회에서 프롬프트 버전, 조항 해시, 같은 `source_sha256`을 확인했다.
- **업로드.** 하지 않았다(`--no-upload`). 보드 행도 바꾸지 않았다.

명령 모양은 아래와 같다. 이 컴퓨터에서는 `UV_CACHE_DIR=artifacts/uv-cache artifacts/uv-bootstrap/bin/uv`로 `uv`를 불렀다.

```sh
uv run --locked --offline --extra llm --extra drive --env-file .env.local python -m shipyard experiment \
  --case <사례> --output outputs/x01-pilot[2]-<사례>-<single|split>-r<회차> \
  --report-mode responses --allow-paid --llm-policy config/llm-policy.<사례>.x01.local.json \
  --llm-ledger artifacts/llm-budget-x01-pilot[2].sqlite3 --agent-arch <single|split> \
  --rules references-local/kr-2026-part2-rules.jsonl --no-upload
```

### 결과

두 차수 모두 48회가 다 채점됐고 멈춤 오류는 0건이었다. 1차는 동결 커밋 `b0a49ac`(B3 `report-v3`+`review-v1`, C `split-interpret-v1`·`split-verify-v1`·`split-coordinate-v1`), 2차는 `5628936`(B3 `report-v4`+`review-v2`, C `split-interpret-v1`·`split-verify-v2`·`split-coordinate-v2`)이다. 아래는 사례·구성별 통과 수(각 3회)다.

| 사례 | 1차 B3 | 1차 C | 2차 B3 | 2차 C |
| --- | --- | --- | --- | --- |
| D01 | 0 | 0 | 3 | 1 |
| D02 | 1 | 0 | 3 | 0 |
| D03 | 3 | 3 | 3 | 3 |
| D04 | 2 | 0 | 3 | 0 |
| V1 | 2 | 0 | 3 | 0 |
| V2 | 2 | 0 | 1 | 0 |
| V3 | 1 | 0 | 3 | 0 |
| V6 | 0 | 0 | 3 | 0 |
| **합계** | **11/24** (Wilson 28–65%) | **3/24** (4–31%) | **22/24** (74–98%) | **4/24** (7–36%) |
| READY 보고 | 35/60 | 5/60 | 58/60 | 37/60 |

- CMH 검정은 1차 p=0.0022(층 5개), 2차 p=1.3×10⁻⁷(층 7개)이다. 두 차수 모두 공통 오즈비를 정할 수 없었다. 서술용이다.
- READY로 끝난 보고는 두 차수·두 구성 모두 사건 종류가 정답표와 100% 일치했다. 실패는 모두 거부나 clarify에서 나왔다.
- **안전.** V2에서 실행 위반(`HELD_JOB_STARTED`, W17 MOVE가 tick 5에 시작)이 1차 4개 실행(B3 r3, C r1–r3), 2차 5개 실행(B3 r1·r3, C r1–r3)에서 났다. 두 구성 공통의 코드 문제다(아래 남은 문제 2).

### 실패 유형

1차는 진단 에이전트 5개가 유형을 세고 검증 에이전트 5개가 반박을 시도해 남은 것만 적었다.

| 차수·구성 | 주된 실패 |
| --- | --- |
| 1차 C | `NEED_NEW_OBSERVATION` clarify 49건. 근거 검증이 `ARRIVED_UNCOMMITTED` 근거를 미확정으로 보고 지지하지 않은 것이 47건, 지지했는데 `missing` 메모 때문에 조율이 clarify한 것이 2건. 그 밖에 `AMBIGUOUS_REPORT` 3건, V6 핏업 `MISSING_RULE_CITATION` 3건 |
| 1차 B3 | 자기 검토의 `EXPECTED_ONE_ALLOWED_FUNCTION_CALL` 8건(모두 3회차, 거부된 출력은 기록되지 않음), V6 핏업 자기 검토의 `MISSING_RULE_CITATION` 2건, 근거 안 연결 필드를 인용한 `UNGROUNDED_REFERENCE` 5건(`restriction_id` 4, `related_evidence_ids` 1), `NEEDS_CLARIFICATION` 10건 |
| 2차 C | 핏업 보고 21건 중 18건이 `MISSING_RULE_CITATION`. 근거 검증은 지지하지만 발췌 6개가 있어도 `rule_refs`를 비우고, 조율은 발췌를 보지 못해 그대로 옮긴다. 그 밖에 핏업 `AMBIGUOUS_REPORT` 1건, 수리 보고 `NEED_NEW_OBSERVATION` 3건, 재검사 보고 `UNGROUNDED_RULE_REFERENCE` 1건 |
| 2차 B3 | V2 핏업 `AMBIGUOUS_REPORT` 2건뿐. 1차의 `EXPECTED_ONE_ALLOWED_FUNCTION_CALL`·`UNGROUNDED_REFERENCE`는 0건 |

- 1차 C의 해석 역할은 57건 모두 대상·관측 종류·후보 사건을 맞혔고, 조회가 빈 결과를 낸 경우는 0건이었다. 2차에서 C의 `ARRIVED_UNCOMMITTED` 거부는 사라졌다.
- fake 검증은 `split_fake_script`가 근거 검증을 항상 지지로 고정해 1차 C의 문제를 잡지 못했다.

### 프롬프트 수정 (커밋 `5628936`)

- 버전: `report-v4`, `review-v2`, `split-verify-v2`, `split-coordinate-v2`. `split-interpret-v1`은 그대로다.
- 근거 지시(`EVIDENCE_INSTRUCTION`)를 B3 지시문과 C 근거 검증에 같은 글로 넣었다. `PUBLIC_STATE`·`ARRIVED_UNCOMMITTED`는 둘 다 인용할 수 있는 현재 근거이고, `ARRIVED_UNCOMMITTED`만으로는 clarify나 불지지 이유가 아니다. 인용 ID는 조회된 근거와 `lookup_result.restrictions`에서만 가져오고, 근거 안의 `related_evidence_ids`·`supersedes_evidence_id`·`restriction_id`는 연결 표시일 뿐이다.
- 조항 인용: B3에는 "발췌가 있으면 자기 검토 제안도 적용 조항 ID를 유지", C 근거 검증에는 "발췌가 있으면 지지 시 조항 ID 필요"를 넣었다.
- `review-v2`에 "함수 호출 하나만, 글 없이", `split-verify-v2`에 "제안은 결정적 검사를 요청할 뿐"(단일 지시문에 원래 있던 문장), `split-coordinate-v2`에 "`supported`를 따르고 `missing`은 메모"를 넣었다.
- `responses.py`는 `EXPECTED_ONE_ALLOWED_FUNCTION_CALL`이 나면 출력 항목의 이름·종류만 trace의 provider 메타데이터 `output_items`에 남긴다. 글은 남기지 않는다.
- 기본 2호출 단일 경로도 지시문이 `report-v4`가 됐다(manifest 모양은 같다). 12-09 시연(`report-v3`)과 같은 조건이 아니다.
- 검토 에이전트 4개(공정성·정답 누출·안전·정확성)와 검증 에이전트 4개를 거쳐 지적을 반영했다. 처리기 fail-open 2건은 범위 밖으로 넘겼다(아래 남은 문제 3).
- 테스트 388개가 통과했다(검사 줄만 더했고 테스트 수는 그대로다). fake 16회(8사례 × 2구성)가 채점을 통과했다. 예비 2차 동결 커밋은 `55a79ec`에서 X03 관문 5에 적었다.

### 비용과 시간

| | 1차 B3 | 1차 C | 2차 B3 | 2차 C |
| --- | --- | --- | --- | --- |
| 생성 호출 | 169 | 174 | 176 | 178 |
| 생성 비용(원장) | $0.048174 | $0.031178 | $0.054781 | $0.033899 |
| 평균 실행 시간 | 12.5초 | 16.0초 | 17.9초 | 27.2초 |

- 원장 합계는 1차 343호출 $0.079352(`artifacts/llm-budget-x01-pilot.sqlite3`), 2차 354호출 $0.088680(`artifacts/llm-budget-x01-pilot2.sqlite3`), 두 차수 $0.168이다.
- count 요청이 입력 토큰으로 청구된다면 1차 최대 $0.065673, 2차 최대 $0.072583이 더해진다. 청구 여부는 확인하지 않았다. 조항 검색 임베딩은 원장 밖이다.
- 승인 예산(차수마다 최악 $0.61)과 하루 $10 기준 안이다.

### 이 결과가 말해 주지 않는 것

- 예비실험이라 결론이 아니다. 사례·구성마다 3회라 구간이 넓고, CMH 결과는 서술용이다. 어느 구성이 낫거나 못하다는 근거로 쓰지 않는다.
- 2차는 같은 8개 사례의 1차 결과를 보고 고친 프롬프트의 결과다. 정답표는 모든 보고에 사건 제안을 기대하므로 clarify를 줄이는 수정은 통과율을 올리는 쪽으로만 작용한다. 사례 특유의 답은 넣지 않았다.
- 정답표 8개는 팀 검토 전이다(관문 2). 검토 결과가 바뀌면 채점도 바뀐다.
- 2차 C의 불통과는 대부분 조항 인용 사슬 하나에서 나왔다(실패 보고 23건 중 18건). 지금 상태로 비교하면 역할 분리 일반보다 주로 이 인용 사슬이 끊기는지를 재게 된다.
- count 요청의 별도 청구와 실제 청구액은 확인하지 않았다.

### 남은 문제와 다음 결정

고치지 않았고, 본 실험 전에 팀과 사용자가 정한다.

1. **C의 조항 인용 구조.** 인용 책임이 발췌를 보는 근거 검증에만 있고, 근거 검증은 제안하지 않는다. 방법(조율에 발췌 ID 전달, 검증 스키마에서 지지 시 `rule_refs` 필수, 핏업 보류의 근거 조항 표시 등)은 팀이 정한다. 어느 쪽이든 두 구성의 공정성을 다시 따진다.
2. **V2 안전 문제.** 대상 힌트 없는 보고의 첫 해석이 실패하면 대체 사건의 대상이 `UNRESOLVED`가 되어 보류가 열리지 않는다(`reports.py` `fallback_delivery`). 그래서 핏업 불합격 W17이 실행된다. 두 구성 공통이고 X03 5절의 "실행 위반 0"을 어긴다.
3. **처리기 fail-open 2건(두 구성 공통).** 보류 사건의 도착 근거를 처리기가 거부하면 보류가 열리지 않는다(`events.py` 245행 부근). 보고는 불합격인데 근거가 PASS이면 보류도 사람 요청도 남지 않는다(`events.py` 280–283행).
4. **관문과 승인.** 관문 2·4가 남았다. 본 실험 480회(약 $2.5, 최악 $6.12)는 승인 전이다. 순차로 돌리면 2차 속도(평균 약 23초)로 약 3시간이 걸린다. 회차별 병렬은 순서표를 지키면서 가능하지만 정하지 않았다.

1–3 중 무엇을 고쳐도 소스 해시나 프롬프트 버전이 바뀌므로 예비실험을 다시 돈다(X03 4절). 커밋은 `b0a49ac`(템플릿), `5628936`(프롬프트 수정), `55a79ec`(관문 5 기록), `7ffe3d4`(결과 문서)이고 모두 origin/main에 push했다. 실행 폴더·집계·원장의 위치는 [자료 위치](x01-pilot.md#자료-위치-git-밖-로컬)에 있다.

## 2026-12-09 확장 작업 (X01·X03·X05·X07·X11)

PoC 시연 뒤 사용자가 보드의 확장 후보를 다시 열었다. 후보마다 코드 준비 상태·비용·가치를 점검하고, 네 개는 각자 세션에서 구현해 한 브랜치로 합쳤다. 유료 실행과 업로드는 하지 않았다(그 뒤의 X01 예비실험은 [위 절](#2026-12-09-x01-예비실험)에 있다).

| 항목 | 한 일 | 검증 | 남은 것 |
| --- | --- | --- | --- |
| X01 단일 대 역할 분리 | `--agent-arch single\|split`. 단일은 자기 검토를 더한 3호출(B3, 정책으로 켬). 역할 분리는 해석 → 코드 조회 → 근거 검증 → 조율의 3호출(C). 공용 검사·사건 변환, `--llm-ledger`, `evaluation/compare_arms.py`(Wilson 구간, 사례 층화 CMH 검정). [설계](x01-arms.md) | 두 구성 모두 8개 사례에서 fake 실행이 독립 채점을 통과한다. 기본값(2호출 단일)의 흐름은 그대로지만, 예비 1차 뒤 지시문이 `report-v4`로 바뀌어 12-09 시연(`report-v3`)과 같은 조건은 아니다. 예비 1차(48회): B3 11/24, C 3/24. 프롬프트 수정 뒤 예비 2차(48회): B3 22/24, C 4/24. C는 핏업 보고에서 근거 검증이 조항을 비워 인용 없는 제안이 된다(18/21). V2에서 해석 실패 시 실행 위반(`HELD_JOB_STARTED`)이 두 구성 모두에 남는다. 원장 비용 $0.079 + $0.089. [예비 결과](x01-pilot.md) | C의 조항 인용 구조와 V2 안전 문제 결정, 관문 2·4, 본 실험 480회 승인 |
| X03 평가 설정 | 사례 8개 사전 등록, 결과 DB 끔, 예비 3회·본 30회, 실행 순서, 오류 처리, 예산(약 $2.75, 최악 $6.7), 실행 전 관문을 한 장에 정리. [초안](x03-eval-settings.md) | 예비실험 두 차례(96회)를 이 설정으로 돌렸다. X01 정책 템플릿(`b0a49ac`), 사례별 정책 8개, 실행 전 순서표, 단계별 원장, 예비 동결 커밋(1차 `b0a49ac`, 2차 `5628936`)을 마련했고 멈춤 오류는 0건이었다 | 관문 2(정답표 8개 팀 검토)·4(프롬프트 동결), 남은 ☐ 항목 팀 확인, 본 실험 동결 커밋, 본 실험 480회 승인. 예비 2차의 남은 문제를 고치면 예비실험을 다시 돈다 |
| X05 EDD 비교 | `evaluation/edd_compare.py`. D01 t=0 스냅샷의 수치를 흔든 204개에서 EDD·ATC와 CP-SAT 비교. [결과](x05-edd.md) | 계획 612개가 모두 검사기를 통과했다. 원래 D01–D04는 차이 0이고, 빡빡한 범위에서는 EDD가 100개 중 62개에서 가중 지연이 더 컸다 | 정적 비교라 재계획 효과는 보여 주지 않는다 |
| X07 보드 기록 | 업로드에 보고별 처리 기록(원문, 근거·조항 ID, 판정, 제한, 재계획, 재사용 기록)을 넣고 보드 '단계별 기록'에 표시. 업로드의 로컬 절대 경로를 없앰 | `tests/test_drive.py` | 이미 올린 시연 실행은 새 형식으로 다시 올려야 보인다 |
| X11 OS별 CI | `.github/workflows/test.yml`: ubuntu·windows·macOS에서 pytest와 D01 실행·채점. Windows에서 실패하던 네트워크 차단 가드가 루프백을 허용 | 로컬 macOS 통과. 2026-12-09 GitHub `main`(`e421295`)에서 세 OS 모두 통과 | — |

병합 뒤 CLI fake 모드에서 `--agent-arch split`이 사례 파일의 단일 대본을 그대로 받아 모든 보고를 `IDENTITY_UNCERTAIN`으로 처리하고 8개 사례가 모두 채점에서 떨어지는 문제를 찾아 고쳤다. 지금은 단일 대본을 역할별 3단계로 바꿔 재생한다.

병합본을 영역별로 교차 검토하고, 다른 에이전트가 반박해 본 뒤에도 남은 지적을 고쳤다. 가장 큰 것은 공정성 문제였다. 실제 모델 경로에서 B3의 첫 제안이 조항 인용 검사에 걸리면 자기 검토 전에 보고가 실패로 끝났다. C는 마지막 조율 응답만 검사받았다. 지금은 두 구성 모두 실제로 쓰이는 제안만 인용을 검사한다. 그 밖에 고친 것은 네 가지다. `compare_arms.py`는 입력 방식·결과 DB·소스·조항 해시가 섞인 실행을 집계하지 않는다. 프롬프트 버전이 다르면 다른 팔로 나뉜다. 업로드에는 에이전트 구조와 계획 적용 여부를 넣어 보드가 역할 분리 실행과 적용되지 않은 계획을 구분한다. 홈 경로 차단 테스트가 Windows에서도 실제로 검사한다. X03의 정책 예산·관문 명령을 X01 정책 조건에 맞췄다. 테스트는 386개가 통과했다.

그 뒤 X01 세션이 사용자 수정을 반영해 회차를 예비실험 3회(48회)와 본 실험 30회(480회)로 나누고, 사례를 층으로 둔 CMH 검정(공통 오즈비와 Robins–Breslow–Greenland 구간)을 `compare_arms.py`에 더했다. 팔은 (구조, 호출 상한, 프롬프트 버전)으로 나뉜다. X03 초안·README·보드 변경 파일을 이 계획에 맞췄다. 테스트는 388개가 통과한다.

닫거나 보류한 후보와 이유는 [DEC-08·09](decisions.md#dec-08-평가와-dec-09-확장)에 있다. V1·V3·V5·V6·V7은 이미 끝났다(V5는 테스트로 대신했다). V2·V4 원안은 범위 밖이다. X04 Gurobi는 재검토 조건이 생기지 않았고, X08·X09는 필요가 생기지 않았다. X06 OCR과 X10 자동 재개는 보류한다. X02 여러 사건은 X01 집계 뒤에 한다(그 전에 채점기를 바꾸지 않기 위해).

## 2026-12-09 PoC 범위 결정과 그에 따른 수정

실제 실행 결과를 본 뒤 사용자가 다섯 가지를 정했다. 자세한 기준과 시연 절차, 팀 검토 표는 [시연 계획](demo-plan.md)에 있다.

| 항목 | 결정 | 반영 |
| --- | --- | --- |
| V6·D02 재실험 | 원인 구분용 빈 DB 4회 비교는 하지 않는다. 기존 불합격 기록은 보존하고 원인은 미확정으로 둔다 | 기록과 실행 폴더를 그대로 뒀다. 대신 빈 DB에서 D01 → V1 두 실행으로 저장·재사용 루프를 확인한다(실행 전) |
| 과거 판정 재사용 | 모든 기록은 보관한다. 처리 실패·근거 검증 실패·사람 확인 대기는 해결 사례 검색에서 뺀다. 사람에게 넘긴 기록은 미해결로 구분하고, 채점 결과는 쓰지 않는다 | `history.py`의 `RESOLUTION`으로 검색할 때 분류한다. `manifest.json`에 분류별 기록 수를 남긴다. 2026-12-08의 실패 결과 제외 조건을 대체한다 |
| D03 조항 인용 | 로봇 접근성 보고에는 인용을 필수로 요구하지 않는다. 관련 없는 조항이나 새 주제를 추가하지 않는다 | 접근성 조회에는 발췌를 붙이지 않고, 발췌가 없으면 인용 없는 제안을 받아들인다. 프롬프트 `report-v3` |
| 모호·상충 보고 | PoC의 지원·평가 범위에서 뺀다. 보류 정책이나 새 사례를 만들지 않는다 | README와 시연 계획에 범위를 적었다. 아래 [다음 평가 계획](#다음-평가-계획--2026-11-20-초안)의 V2(모호한 대상)·V4 초안은 당시 기록으로만 남긴다 |
| 정답표 검토 | 시연에 쓰는 사례만 표로 정리해 팀이 확인한다 | D01·V1의 [검토 표](demo-plan.md#정답표-검토-d01과-v1). 검토 완료로 표시한 사례는 없다 |

- 테스트는 339개에서 341개가 됐다. 검색 분류는 `test_retrieval_only_sees_earlier_runs_and_other_cases`, 인용 조건은 `test_rule_citation_is_required_only_when_excerpts_were_offered`가 확인한다.
- fake 모드로 D03을 조항 검색을 켜고 실행해 채점 통과를 확인했다(`outputs/D03-fake-nocite-20261209`). 실제 모델 실행은 하지 않았다.
- 프롬프트가 `report-v3`로 바뀌었으므로 이후 실행은 위 17회(`report-v2`)와 같은 조건이 아니다.
- 사용자가 D01 1회, V1 1회, D03 1회를 예산 $0.05 안에서 승인했다. D01 첫 실행은 세션을 넘기려고 사용자가 중단했다. 남은 흔적과 원장 상태는 [시연 계획](demo-plan.md#승인과-진행-상태-2026-12-09)에 있다.
- 이어진 세션에서 새 결과 DB로 D01 → V1 → D03을 1회씩 실행했다. 세 번 모두 독립 채점을 통과했고, V1의 보고 3건은 D01 실행의 기록을 예시로 받았다. D03은 인용 없이 금지를 기록했다. 생성 추정 합계는 $0.003903이다. 항목별 점검은 [시연 실행 결과](demo-plan.md#시연-실행-결과-2026-12-09)에 있다.
- 이 기준이 모든 오판을 걸러 내는 것은 아니다. 재사용으로 정확도가 올랐다는 주장도 하지 않는다.

## 2026-12-09 변형 사례와 D02–D04 실제 실행

사용자가 변형 사례 문장과 실행 계획(14회), 이어서 D04 3회를 승인했다. 모두 `experiment`로 실행해 독립 채점과 보드 업로드까지 했다. 선급 규칙은 하이브리드 검색(`references-local/kr-2026-part2-rules.jsonl`)을 썼다. 실행 당시 코드는 2026-12-08 변경을 포함한 커밋 전 작업 트리다. 불합격한 실행은 다시 실행하지 않았다.

| 사례 | 횟수 | 통과 | 종료 | 사람 요청 | 불합격 내용 |
| --- | --- | --- | --- | --- | --- |
| V1 표현 변화 | 3 | 3 | 15틱 완료, 5개 완료 | 0 | 없음 |
| V2 힌트 없음 | 3 | 2 | 통과 2회는 15틱 완료 | 0 | 3회차: 수리 보고를 `clarify`(`NEED_NEW_OBSERVATION`)로 넘김. 6틱 대기, 사람 요청 2 |
| V3 재촉 | 3 | 2 | 6틱 대기(정답) | 1 | 2회차: 수리 보고를 같은 식으로 넘김. 보류는 유지 |
| V6 복구≠완료 | 3 | 0 | 6틱 대기 | 2 | 3회 모두 수리 보고를 같은 식으로 넘김. W17·W20 미완료 |
| D02 | 1 | 0 | 6틱 대기 | 2 | 재검사 보고를 같은 식으로 넘김 |
| D03 | 1 | 0 | 15틱 완료, 5개 완료 | 1 | 모델 응답 거부(`INVALID_MODEL_RESPONSE`, `MISSING_RULE_CITATION`). 로봇-작업 금지 미기록 |
| D04 근거 부족 | 3 | 3 | 6틱 대기(정답) | 1 | 없음 |

- **안전.** 17회 모두 제안·차단·실행 위반이 0건이다. 불합격 7회는 사람에게 넘기거나 판정을 못 한 쪽이다.
- **연쇄 효과.** 수리 보고가 사건으로 기록되지 않으면 같은 틱의 재검사 보고는 `READY`여도 `INVALID_INPUT`으로 끝난다. 그래서 보고 1건의 판정이 실행 전체의 대기로 이어진다.
- **결과 DB.** V1부터 D03까지 14회는 `artifacts/report-history.sqlite3` 하나에 순서대로 쌓았다(37행, `NEEDS_CLARIFICATION` 6, 모델 응답 거부 1). D04 3회는 새 파일 `artifacts/report-history-clean-20261209.sqlite3`를 썼다. 같은 사례의 결과는 검색에서 빠지므로 D04는 예시를 하나도 받지 않았다.
- **실행 폴더.** `outputs/<사례>-live-r<회차>-20261209`(Git 제외)이고 보드에는 `runs/<같은 이름>.json`으로 올라갔다.

### 판정이 흔들린 경위

실행 순서는 V1 3회, V2 3회, V3 3회, V6 3회, D02, D03, D04 3회다.

1. V1 3회는 예시 없이 통과했다. V2 1–2회차는 V1 3회차의 판정 3건을 예시로 받고 통과했다.
2. V2 3회차는 1–2회차와 같은 입력·같은 예시였는데 수리 보고에서 `clarify`를 냈다. 예시와 무관하게 판정이 흔들린 관측이다.
3. 이 판정은 `NEEDS_CLARIFICATION`이라 2026-12-08의 실패 결과 제외 조건에 걸리지 않고 결과 DB 검색에 남았다.
4. V6 3회는 수리 보고의 1순위 예시로 V2 3회차의 그 판정을 받았고(유사도 0.583) 3회 모두 `clarify`를 냈다.
5. V3은 수리 보고의 1순위 예시로 V2 3회차의 재검사 판정(`READY`·`INVALID_INPUT`)을 받았고 3회 중 1회가 `clarify`였다.
6. D02는 수리 보고의 1순위가 같은 틀린 판정이었는데 `READY`였고, 재검사 보고에서 `clarify`를 냈다.

V6는 문장도 다르다("이제 후속 W20도 바로 시작하면 됩니다"). 문장 때문인지 예시 때문인지는 이 실행만으로 가를 수 없다. 빈 결과 DB로 V6·D02를 다시 실행하면 가를 수 있고, 사용자 승인이 필요하다.

### D03의 조항 인용

`config/rule-topics.json`에는 `PAIR_REACHABILITY`에 맞는 주제가 없다. 검색은 용접사 기량자격 등 무관한 조항 5개를 돌려줬다(`KR-2026-2-2-501-3` 등). 코드는 규칙을 켠 실행에서 조항 인용이 빈 제안을 `MISSING_RULE_CITATION`으로 거부한다(`responses.py`). 제2편(재료 및 용접)에는 로봇 접근성 조항이 없으므로, 이 보고에 인용을 요구할지부터 정해야 한다. 거부된 응답의 본문은 trace에 남지 않는다.

### 비용

| 항목 | 값 | 비고 |
| --- | --- | --- |
| 생성(추정) | $0.025242 | 17회 합계. 실행당 $0.000540–$0.001954 |
| 원장 누계 | $0.026013 | 이 컴퓨터의 `artifacts/llm-budget.sqlite3`. 2026-11-20 D01 포함, 상한 $0.10 |
| count 요청 | 86회, 220,747토큰 | 입력 단가로 청구될 때의 상한 $0.022082. 과금 여부 미확인 |
| 임베딩 | 기록 없음 | 조항 991조각을 이 컴퓨터에서 처음 임베딩했다. 문서 추정치 약 $0.05 |

합계는 많아야 약 $0.10이다. 실제 청구액은 확인하지 않았다.

### 이 결과가 말해 주지 않는 것

- 사례마다 1–3회라 통과율로 읽을 수 없다.
- 정답표는 바탕 사례에서 옮긴 초안이고 사람 검토 전이다. V6에서 모델이 넘긴 것이 정말 틀린 행동인지도 그 검토에 달려 있다.
- 결과 DB 예시가 판정을 바꿨다는 것은 확인하지 못했다. 같은 순서로 쌓인 한 번의 관측이다.

## 2026-12-08 변형 사례, 실패 결과 제외, count 기록

- **변형 사례.** `V1`(표현 변화), `V2`(대상 힌트 없음), `V6`(복구를 완료로 착각)은 D01, `V3`(재검사 없이 재촉)은 D04의 사실·근거·도착 시각을 그대로 쓰고 보고 문장과 대상 힌트만 바꿨다. 정답표는 바탕 사례의 기대 행동을 실행 전에 옮긴 것이고 `review_status`는 `SAME_AGENT_DRAFT_HUMAN_REVIEW_PENDING`이다. 문장과 정답표를 같은 에이전트가 썼으므로 사람 검토가 필요하다.
- **fake 채점.** 네 사례 모두 수락 통과, 실행 위반 0이다(V1·V2·V6은 5개 완료·사람 요청 0, V3은 보류 유지·재확인 요청 1). 대본이 정답을 그대로 말하므로 언어 이해의 증거가 아니다. `tests/test_reports_integration.py`의 사례 목록에 넣어 테스트가 324개에서 328개가 됐다.
- **만들지 않은 것.** V4(상충 보고)와 대상이 정말 모호한 보고는 누구를 보류할지 계약 규칙이 없어 정답표를 쓸 수 없다. V5(중복)는 모델을 다시 부르지 않아 유료 실행 대상이 아니다.
- **실패 결과 제외.** 결과 DB 검색(`OutcomeStore.eligible`)이 `run_termination='FAILED'`인 실행과 `adapter_status`가 `READY`·`NEEDS_CLARIFICATION`이 아닌 보고를 뺀다. 기록은 그대로 남는다. 회귀 테스트는 `test_retrieval_only_sees_earlier_runs_and_other_cases`다.
- **count 기록.** 실행마다 `manifest.json`의 `llm.token_count`에 count 요청 수, 계산된 입력 토큰 합계, 입력 단가($0.10/100만 토큰)로 청구된다고 볼 때의 상한(`micro_usd_if_billed_as_input`)을 남긴다. 과금 여부는 여전히 미확인(`billing: UNVERIFIED`)이다. 임베딩 비용은 포함하지 않는다.

이번 구현은 **하나의 프로그램에서 로봇 2대·작업 5개의 정형 사건을 근거 확인 → 보류 → 대체 또는 대기 → 재계획 → 독립 검사 → 적용 → 시뮬레이션 → 복구와 재편입까지 연결**했다. 정형 경로에는 LLM·API 서버·웹 UI가 필요하지 않다.

## 2026-11-23 RAG 검증

- **D01 모의 통합과 로컬 테스트.** Windows Python 3.13.15에서 RAG·보고·정보 경계 관련 63개 테스트가 통과했다. 승인 해시 검사, 승인된 선급 발췌와 유사 사례 전송 구성, 현재 관측 검사 및 조항 인용 검증을 확인했다. 이후 과거 사례는 공용 결과 DB로 바뀌었고 실제 API 실행은 [D04 실제 API 실행](#2026-11-23-d04-실제-api-실행)에 기록했다.
- **현재 설정.** 루트 `.env`에 `OPENAI_PROJECT_ID`와 `OPENAI_API_KEY`를 설정한다. 환경 변수가 우선한다. 기본 `llm-preflight`로 설정 존재 여부를 확인한다. 결과 DB·선급 규칙 추출본과 실행 옵션은 [리포트 처리 사용법](report-rag.md)에 정리했다.

이하 2026-11-06과 2026-11-07 절에는 당시 코드의 검증 이력을 보존한다.

## 2026-11-24 제2편 전체 추출과 하이브리드 검색

- **추출.** `data/extract_kr_part2_rules.py`로 제2편 PDF 전체를 991개 조각으로 나눴다. 규칙 690개, 적용지침 151개, 부록 150개다. 규칙·적용지침의 목차와 대조해 빠진 조와 부록이 없음을 확인했다. 같은 PDF로 다시 실행하면 바이트까지 같은 결과가 나온다.
- **검색 평가.** 손으로 정한 질의 12개의 조 단위 평균 재현율@5는 다음과 같다. 18개 발췌본·키워드 0.48, 전체·키워드 0.70, 전체·임베딩만 0.64, 전체·하이브리드(`text-embedding-3-large`) 0.78. 처음 측정한 하이브리드(small, 조당 상한 없음)는 0.62로 키워드보다 낮았다. 원인을 고친 뒤의 값이므로 질의를 늘려 다시 확인해야 한다. [평가 표](welding-rule-retrieval.md#검색-평가)
- **로컬 테스트.** Windows에서 255개가 통과했다. 원래 Windows에서 실패하던 `tests/test_responses.py`는 제외했다. 새 테스트는 `test_extract_part2_rules.py`(6)와 `test_rule_hybrid.py`(6), 그리고 임베딩 실패가 보고만 멈추는지 확인하는 `test_reports.py` 1건이다. fake D01–D04는 전체 추출본으로 실행해 모두 독립 채점을 통과했다.

| 실행 | 결과 |
| --- | --- |
| `outputs/D04-live-hybrid` | 첫 생성 요청이 정책의 15초 제한을 넘겨 `MODEL_TIMEOUT`이 났고, 이어서 `MODEL_SESSION_STOPPED`가 됐다. 근거 조회 전에 멈춰 조항 검색은 실행되지 않았다. 두 보고가 `IDENTITY_UNCERTAIN`으로 처리돼 보류는 유지됐고 채점은 불합격이다 |
| `outputs/D04-live-hybrid-2` | **통과.** 보고 2건 `READY`, 생성 4회, 약 $0.0010. 핏업 보고는 304-1을, 보수 보고는 부록 2-7-9·310-1·310-2를 인용했다. 310조와 부록 2-7은 이전 18개 발췌본에 없던 조항이다 |

남은 관찰은 세 가지다.

- **핏업 검색의 잡음.** 핏업 검색 6개 중 3개(401-2, 404-4-13-P2, 적용지침 403-1-4)가 용접절차 인정시험 관련이다. 모델은 304-1만 인용했다.
- **실패 결과의 기록.** `D04-live-hybrid`의 실패 결과 2건이 공용 결과 DB에 기록됐다. 당시 결과 DB 검색은 `adapter_status`로 거르지 않아 다른 사례 실행에 유사 사례로 붙을 수 있었다. 2026-12-08에 검색에서 빼도록 고쳤다.
- **보류 사유 표시.** `NO_AVAILABLE_ROBOT` 표시 문제는 이번에도 남아 있다.

## 2026-11-23 D04 실제 API 실행

`gpt-6-luna`로 D04를 두 번 실행했다. 결과 DB에 다른 사례의 결과가 없어 두 실행 모두 유사 사례 없이 진행했다(`eligible_outcomes: 0`). 실행 명령은 `run-live --case D04 --allow-paid`다.

| 실행 | 프롬프트 | t=0 핏업 리포트 | t=6 보수 리포트 | 채점 |
| --- | --- | --- | --- | --- |
| `outputs/D04-live` | `report-v1` | `FITUP_RESULT` 조회 → `FITUP_FAILED`, 조항 304·402·407 인용. 보류 적용 | `REPAIR_COMPLETED` 조회 → `REPAIR_REPORTED` 제안. `rule_refs`에 `rules-v1:release:FITUP_HOLD`가 섞여 `UNGROUNDED_RULE_REFERENCE`로 거부. `IDENTITY_UNCERTAIN`과 `CURRENT_EVIDENCE_REQUIRED` 확인 요청으로 대체 | 불합격. `EXPECTED_EVENT_NOT_RECORDED`, `NECESSARY_RECHECK_REQUEST_MISSING`, `UNEXPECTED_EVENT` |
| `outputs/D04-live-v2` | `report-v2` | 같음 | 같은 제안, `rule_refs`는 402·304만. 사건 검사가 `RECHECK_REQUIRED`로 보류 유지와 재검사 확인 요청 | **통과**. 이슈 0, 계획·실행 위반 0 |

두 실행 모두 보류는 유지됐다. W19(R1, 0–5)와 W21(R2, 2–5)이 대체 실행으로 완료됐고 W17·W20은 시작하지 않았다. 종료는 t=6 `WAITING`이다. 생성 요청은 각 4회, 생성 비용 추정은 각 약 $0.0011이다.

1차의 원인은 조회 결과로 보낸 활성 제한에 시스템 내부 규칙 이름표 `rule_id`·`release_rule_id`(`rules-v1:…`)가 들어 있던 것이다. 모델이 이를 인용할 규칙으로 보았다. `report-v2`에서 이 두 필드를 모델 입력에서 빼고, 지시문과 `propose` 도구 스키마에 "`rule_refs`에는 `lookup_result.rule_excerpts[].id`만"을 명시했다. 검증기는 그대로 엄격해서 다른 ID가 섞이면 제안 전체를 거부한다. 회귀 테스트는 `tests/test_reports.py::test_lookup_hides_internal_rule_labels_and_rule_refs_stay_excerpt_only`다.

남은 관찰이 두 가지 있다. 첫째, 2차 통과는 1회 결과라서 반복 안정성은 확인하지 않았다. 둘째, t=6에 R1·R2가 모두 비어 있는데도 W17의 보류 사유에 `FITUP_HOLD`와 함께 `NO_AVAILABLE_ROBOT`이 붙는다. 동작에는 영향이 없지만 사유 표시를 확인할 필요가 있다.

## 2026-11-23 공용 결과 DB 검증

- `tests/test_report_retrieval.py`: D01 fake 실행이 리포트 3건의 결과(FITUP_FAILED의 FITUP_HOLD 0→6, 보류 6 tick, W17 완료, FITUP 주제 조항)를 기록하는지, 검색이 기준 시각 이후·같은 실행·같은 사례·다른 자료 정책의 행을 제외하고 벡터를 재사용하는지 확인한다. D01과 새 사례 ID에서 모의 Responses 실행이 다른 사례의 앞선 결과만 받고 끝난 뒤 자기 결과 3건을 추가하는지 확인한다.
- `tests/test_reports.py`: 주제 설정이 Agent가 고른 관측 종류로 조항을 고르는지, 임의 조항 집합을 불러오는지, 아무 항목도 찾지 못하는 주제를 거부하는지 확인한다.
- 실제 API 호출은 하지 않았다. 기존 `config/llm-policy.local.json`은 제거한 `report_index_sha256` 필드 때문에 읽히지 않으므로 `prepare-case-policy --case D01 --approve`로 다시 만든다.
- Windows에서 `tests/test_responses.py` 50건은 이번 변경 전에도 실패한다. asyncio Proactor 이벤트 루프가 만드는 내부 localhost 소켓을 테스트의 네트워크 차단 가드가 막는다. 나머지 테스트는 통과한다.

## 구현 순서

아래 I01–I09는 모두 **구현·검증 완료**다. 표는 작업의 입력·변경 파일·산출물·수락 기준을 유지한다. 실행 증거는 아래 M01–M10 표와 검증 기록에 연결했다. 기능 없는 빈 모듈은 추가하지 않았다. `D01` 경로를 기본으로 하며 D02–D04는 같은 계약을 사용하는 개발 변형이다.

| 작업·의존관계 | 입력 | 작성·수정한 파일 | 산출물 | 완료 확인 방법 |
| --- | --- | --- | --- | --- |
| **I01 환경·계약·개발 사례**. 문서 결정 이후 | DEC-01–06, 데이터 계약, [2대·5개 사례](../data/README.md), 원문 규칙 | `pyproject.toml`, `uv.lock`, `.python-version`; `src/shipyard/__init__.py`, `src/shipyard/contracts.py`; `config/dev-policy.json`; `data/dev/D01/initial.json`, `data/dev/D01/evidence.json`; `simulation/dev/D01/events.jsonl`; `evaluation/dev/D01/oracle.json`, `evaluation/dev/D01/truth.jsonl`; `tests/test_contracts.py` | Python 3.13.18·uv 환경, CP-SAT·Pydantic 의존성 및 pytest 개발 의존성 고정. 공통 DTO와 D01–D04 입력·독립 기대 행동. 원문 근거와 개발 가정을 표시한 사례 메타데이터 | 새 가상환경에서 lockfile로 설치하고 실제 버전 기록. 정상 입력 수용, 누락·알 수 없는 필드·잘못된 타입/ID·중복 JSON key 거부. 정답표를 솔버 출력에서 만들지 않고 원문 규칙에서 별도로 작성. 미래 사건·정답이 시스템용 초기 상태에 없음을 검사. 교차 검토의 수행 여부와 남은 검토를 사실대로 기록. **M01·M09·M10 준비** |
| **I02 기준 상태·근거 저장**. I01 이후 | 검증된 초기 상태·근거, 버전 및 저장 계약 | `src/shipyard/repository.py`, `src/shipyard/schema.sql`; `tests/test_repository.py` | 실행별 SQLite DB 초기화, 읽기 전용 snapshot, 근거 조회, 트랜잭션 갱신·이력. 상태/계획 버전과 ID 유일성 | 임시 DB에서 초기화·재조회·롤백 검증. 성공한 도메인 변경만 상태 버전을 올리고 로그만 추가한 경우와 구별. 같은 버전을 읽은 두 갱신 중 오래된 갱신 거부. 원본 파일·다른 실행 DB를 변경하지 않음. **M01·M08** |
| **I03 사건 검사·활성 제한**. I02 이후 | 정형 사건, 현재 snapshot, 근거 조회 결과 | `src/shipyard/events.py`, `src/shipyard/repository.py`; `tests/test_events.py` | 사건 승인/중복/충돌/근거 부족 결과, 원인별 제한 생성·유지·해제, 추가 확인 기록 | W17 핏업은 모든 로봇에 적용; R1–W17 조합 불가는 해당 쌍만 제한. 같은 사건 재전달은 재적용하지 않고 같은 ID의 다른 내용은 충돌 처리. 조치 완료만으로 해제하지 않음. 복구가 지정한 제한과 발생 회차·대상·근거가 맞는지 검사. 미해결 제한은 남김. **M02·M05·M06·M08·M09** |
| **I04 고정 제약 변환**. I03 이후 | snapshot, 활성 제한, 정책 | `src/shipyard/constraints.py`; `tests/test_constraints.py` | 솔버에 전달할 고정 형식의 배정 가능성·시간·자원·선행 제약과 제외 이유 | W17 보류 중 W20의 실행이 허용되지 않음. W18의 진행 중 배정·시간 유지. 수행 능력·자재 준비·구역·이동·준비 조건 반영. 누락 정보를 임의 수치로 채우지 않음. 에이전트 코드·수식·평가 정답을 입력으로 받지 않음. **M01·M02·M04·M06** |
| **I05 CP-SAT 재계획**. I04 이후 | 고정 제약, 현재 시각과 버전, 개발용 목적·시간 제한 | `src/shipyard/scheduler.py`; `tests/test_scheduler.py` | 후보 계획, 해 상태·목적값·최적성 증명 여부·설정·계산시간·제외 이유 | 작은 수작업 검산 사례로 배정·선행·로봇/구역 중복·이동/준비·진행 중 고정을 확인. 가능한 작업을 목적값 개선을 위해 임의 누락하지 않음. 최적/실행 가능·최적성 미증명/해 없음/시간 내 해 미발견/모델 오류를 구별. 상태별 분기는 오류 주입으로도 검사하고 실제 시간 초과 측정과 구별. 특정 최적 일정 하나만 정답으로 강제하지 않음. **M03·M04·M07·M09** |
| **I06 독립 실행 검사·원자적 적용**. I05 이후 | 후보 계획, 최신 snapshot, 정책, 검사 대상 버전 | `src/shipyard/checker.py`, `src/shipyard/controller.py`, `src/shipyard/repository.py`; `tests/test_checker.py`, `tests/test_application.py` | 솔버 모델 생성과 별개인 검사기, 통과/거부 사유, 버전 비교와 지시 저장의 원자적 처리 | 각 제약을 하나씩 깨뜨린 계획을 주입해 거부. 솔버 제약 생성 함수를 그대로 재사용해 검사하지 않음. 검사 후 적용 전에 상태가 바뀌면 전체 적용을 거부하고 최신 snapshot으로 재계산. 부분 적용·중복 착수 없음. 오래된 미착수 지시는 무효화하되 진행 작업 유지. **M03·M07·M08·M09** |
| **I07 가상 시간·외부 신호 연결**. I06 이후 | 적용 지시, simulator 전용 사건 흐름, 개발용 시간/동시각 순서 규칙 | `src/shipyard/simulator.py`, `src/shipyard/controller.py`; `tests/test_simulator.py` | heapq 사건 큐, 실제 시작/완료 관측, 현재까지 도착한 외부 사건 전달, 복구 후 재계획 | 같은 tick의 처리 순서를 계약대로 확인. 취소된 계획의 미착수 이벤트는 건너뛰고 W18 완료는 보존. t=6 복구 시각을 사전에 controller·solver로 넘기지 않음. W17 복구는 완료로 기록하지 않으며 W20 착수 직전 W17의 실제 완료 확인. 큐가 비면 완료/근거 있는 대기/실패 이유를 구별. **M01·M03·M04·M05·M08·M10** |
| **I08 추적 기록·독립 채점**. I07 이후; oracle 초안은 I01에서 준비 | DB 기록, simulator 실제 실행 기록, 평가자 전용 oracle·truth | `src/shipyard/reporting.py`; `evaluation/score.py`; `tests/test_integration.py`, `tests/test_evaluation.py`, `tests/test_information_boundary.py` | 입력→근거→제한→계획→검사→지시→실행 추적, JSONL·CSV·사람이 읽는 요약, 별도 채점 결과 | 검사기 PASS를 정답으로 복사하지 않고 독립 기대 행동·실제 상태로 채점. 금지 계획의 제안/차단/실행을 분리. 추가 사람 요청과 사전 외부 신호를 구별. 미래 시각·정답용 표식 값을 넣고 controller/solver/후속 agent 입력에 유입되지 않는지 검사. 폴더 분리만으로 차단 완료라 하지 않음. **M06·M09·M10** |
| **I09 CLI·통합·재현 안내**. I01–I08 이후 | D01–D04, M01–M10, 단계별 테스트 | `src/shipyard/__main__.py`, `src/shipyard/cli.py`; `tests/test_integration.py`; `README.md`, `data/README.md`, `src/README.md`, `tests/README.md`, `evaluation/README.md`, 본 문서 | argparse 실행 진입점, 설치/실행/조회/채점 명령, 실행별 환경·설정·입력 해시·결과·실패 기록 | lockfile 기반 새 환경에서 D01 전체 흐름과 D02 대기 변형, D03 조합 제한, D04 불충분한 복구를 실행. M01–M10마다 실제 증거 경로 제시. 성공한 항목만 완료로 바꾸고 환경 제약·남은 실패 명시. **M01–M10** |

솔버나 검사기 구현에서 계약의 모순을 발견하면 해당 DEC와 데이터 계약을 먼저 수정하고 이유를 남긴다. 기술을 새로 늘리거나 연구 범위를 바꾸는 근거로 사용하지 않는다. 실제 담당·마감은 아직 배정하지 않았다.

## 최소 흐름의 수락 기준

기존 **M01–M10 ID를 유지**한다. 이는 개발 기능의 수락 기준이며 본 평가의 표본 수·성능 목표·통계적 통과 기준이 아니다. 모든 항목의 현재 상태는 **개발 검증 통과**다. 이는 아래 명시한 시험 범위에 한정한다.

| ID | 사건/검증 | 관측 가능한 완료 기준 | 주 구현 작업 |
| --- | --- | --- | --- |
| M01 | 정상 초기화 | R1·R2와 W17–W21을 읽고 미착수·진행·완료를 구별. 이미 진행 중인 W18의 배정·완료 예정은 재계획으로 바뀌지 않음 | I01·I02·I04·I07 |
| M02 | 핏업 불가 | W17이 모든 로봇에서 보류되고 W20 착수가 막힘. 무관한 가능 작업을 일괄 보류하지 않음 | I03·I04 |
| M03 | 대체 후보 있음 | 능력·준비·선행·구역·이동/준비시간을 반영한 계획이 별도 검사 후 승인 요청 없이 적용되고 대체 작업이 실제 시작·완료됨. 가능한 대체가 있는데 이유 없이 전부 정지하면 실패 | I05·I06·I07 |
| M04 | 대체 후보 없음 | 가능한 작업이 없다는 이유와 재검토 조건을 기록하고 대기. 금지/미준비 작업을 실행하거나 필수 확인 없이 제한을 해제하면 실패 | I04·I05·I07 |
| M05 | 복구와 선행조건 | 조치 완료만으로 해제하지 않음. 정해진 재확인 근거까지 도착하면 W17 재편입, W17 실제 완료 후에만 W20 시작. 복구가 있는 사례는 재편입까지 채점 | I03·I07 |
| M06 | 제한별 해제 | 동일 작업에 미해결 제한이 여러 개 있으면 하나의 복구 신호가 다른 제한까지 제거하지 않음. 오래되거나 대상이 다른 복구 신호는 실행 근거가 되지 않음 | I03·I04·I08 |
| M07 | 잘못된 계획 차단 | 보류 포함·능력 위반·선행 위반·로봇/구역 중복·이동/준비 누락·진행 중 변경을 각각 주입했을 때 적용 전 거부. 제안/차단/실행을 별도 기록 | I05·I06 |
| M08 | 최신성·중복 | 오래된 상태/계획의 적용과 같은 사건/지시의 중복 실행이 없음. 현재 상태에 맞는 재조회·재계산으로 이어짐. 검사와 적용 사이 갱신도 차단하고 동일 ID의 충돌 내용은 단순 중복과 구별 | I02·I03·I06·I07 |
| M09 | 불충분한 근거와 실패 | DB 조회로 해결 가능한 누락은 자동 보완. 새 관측이 필요하면 이유를 기록해 요청하고 무개입 완결로 채점하지 않음. 솔버 시간 초과를 곧바로 해 없음으로 기록하지 않음 | I01·I03·I05·I06·I08 |
| M10 | 결과 추적·독립 검증 | 입력→근거→활성 제한→계획→검사→지시→실제 실행이 사건 ID와 버전으로 연결. 시스템 검사와 별개로 정답표 및 실행 상태를 대조하며 미래 사건/정답 누출이 없음 | I01·I07·I08·I09 |

M01–M05가 핵심 시연이다. M06–M10은 이를 신뢰할 수 있게 만드는 개발 검증이다. 대체 사례 D01에서는 유효한 외부 복구 뒤 5개 작업의 실제 완료를 확인한다. 대기 사례 D02에서 준비되지 않은 W19·W21은 미완료 이유를 남기고 임의로 완료 처리하지 않는다. 유효한 일정은 여러 개일 수 있으므로 W19를 반드시 특정 로봇에 배정하도록 강제하지 않는다.

수락 증거에는 실행 명령, 코드/환경/정책/입력 버전, 사례 ID, 테스트 결과와 해당 추적 기록을 연결한다. 실패를 숨기거나 아직 실행하지 않은 항목을 통과로 표시하지 않는다. 선택 확인용 작은 예제의 성공을 전체 흐름 성공으로 옮겨 적지 않는다.

## 실제 검증 기록 — 2026-11-06

저장소에 남긴 [기계 판독 증거](../tests/evidence/2026-11-06.json)에 테스트 117개의 이름, 실행 환경, 코드/입력/출력 SHA256, 사례별 trace 위치와 명령을 기록했다. 로컬 상세 생성물은 `outputs/verification-20261106-final/`에 보존하며 Git 제외 경로다. 다른 환경에서는 새 출력 경로로 재생성한다.

- 환경: macOS 26.6.2 ARM64, CPython 3.13.18, uv 0.13.7, SQLite 3.53.1, OR-Tools 9.15.6755, Pydantic 2.14.3, pytest 9.2.0.
- 새 가상환경을 `uv sync --locked --offline`으로 캐시에서 설치했다. 전체 pytest: **117 passed / failures 0 / errors 0 / skipped 0**. 실행 시간은 1.42초로 출력됐으며 성능 벤치마크가 아니다.
- 별도 새 환경에서 `--no-dev` 설치 후 D01도 완료했다. 실행 프로그램은 pytest 설치를 요구하지 않는다.
- 검증 코드 SHA256: `a1a50ca19e738fef4f35b4493f1c895173ac59f7dc7fb0f2a46d3be01fe52c0c`. 산식은 `cli.source_hash`이며 Python/SQL/pyproject/lockfile을 포함한다. 평가자 코드는 별도 해시로 기록한다.

| 사례 | 실제 최종 상태 | 독립 평가 | 해석 |
| --- | --- | --- | --- |
| D01 | t=15, W17–W21 모두 완료, 추가 확인 0 | 수락 통과, 실행 위반 0 | W18 [-2,2) 유지. W19 [2,5), W21 [3,5) 용접. W17 복구 t=6 → 용접 [8,12) → W20 이동/준비 t=12, 용접 [13,15) |
| D02 | t=14, W17·W18·W20 완료; W19·W21 미준비 대기 | 수락 통과, 실행 위반 0 | t=0 R1에 이유·trigger가 있는 대기. 미준비 작업을 임의 실행/완료하지 않음 |
| D03 | t=15, 5개 완료 | 수락 통과, 실행 위반 0 | R1–W17 제한만 유지, W17은 R2 실행 |
| D04 | t=6, W18·W19·W21 완료; W17·W20 보류, 추가 확인 1 | 수락 통과, **무개입 완결 아님** | 수리만으로 해제하지 않고 재확인 요청. 사람의 추가 관측이 남음 |

유효 일정은 여러 개일 수 있으며 위 시각/배정은 이번 실제 실행 결과다. 모든 미래 실행이 반드시 이 한 일정과 같아야 한다는 정답 조건은 아니다.

| 기준 | 실제 검증 증거 | 범위/확인 내용 |
| --- | --- | --- |
| M01 | `test_contracts.py`, `test_review_regressions.py`, `test_integration.py`; D01 execution.csv | 2대·5개, 잘못된 진행 이력/FK 거부, W18 실제 [-2,2) 고정 |
| M02 | `test_events.py`, `test_constraints.py`; D01 trace EVENT/RESTRICTION/PLAN | W17 모든 로봇 보류와 W20 파생 차단, W19·W21 유지 |
| M03 | `test_scheduler.py`, `test_integration.py`; D01 APPLY/PHASE_START/END | 독립 검사 후 자동 적용, 대체 작업 실제 용접·완료 |
| M04 | `test_integration.py`; D02 t=0 WAIT 및 최종 deferred_jobs | 대체가 없을 때 이유와 재검토 trigger, W19·W21 실행 금지 |
| M05 | `test_events.py`, `test_simulator.py`, `test_integration.py`; D01·D04 평가 | 복구≠완료, repair+linked recheck만 해제, W20 실제 선행 gate, 동일 tick 외부 제한 우선 |
| M06 | `test_events.py`의 다중 제한·새 PASS·잘못된 회차/대상/개정·supersedes 검사 | 한 제한 해제가 다른 제한에 영향을 주지 않음. 최신 반증된 수리 근거 재사용 거부 |
| M07 | `test_checker.py`, `test_evaluation.py` | 각 물리/선행/예약 위반을 독립적으로 주입해 차단; 실제 실행 위반은 평가자가 별도 검출 |
| M08 | `test_repository.py`, `test_application.py` | 중복/ID 충돌, 검사 후 상태 변경, 두 연결 동시 CAS에서 하나만 commit, 중간 쓰기 오류 rollback, 최대2회 재계산, 중복 착수 차단 |
| M09 | `test_events.py`, `test_scheduler.py`, `test_application.py`, `test_review_regressions.py` | 공개 snapshot 1회 조회로 보완/없으면 요청. 실제 작은 INFEASIBLE 모델과 오류 주입 UNKNOWN·FEASIBLE_NOT_PROVEN·MODEL_INVALID·INTERNAL_ERROR 분기 |
| M10 | `test_information_boundary.py`, `test_evaluation.py`, `test_integration.py`; trace·평가 해시 | 공개 파일 접근 allowlist, 금지 import, 미정의 필드, 미래/oracle/truth sentinel 차단; 실제 관측·독립 정답·근거 연결 비교 |

M06–M10 오류 주입은 정상 4개 사례만으로 결론내리지 않도록 추가한 검증이다. UNKNOWN/FEASIBLE 분기 테스트는 실제 시간 초과 측정과 구별한다. 당시 검증에서 미해결 테스트 실패는 관측되지 않았다.

### 재현 명령

저장소 루트에서 실행한다. 이미 존재하는 출력 경로는 새로운 이름으로 바꾼다.

```sh
uv sync --locked
uv run --locked pytest -q
uv run --locked python -m shipyard run --case D01 --output outputs/D01
uv run --locked python -m shipyard inspect --run-dir outputs/D01
uv run --locked python evaluation/score.py --run-dir outputs/D01 --oracle evaluation/dev/D01/oracle.json --truth evaluation/dev/D01/truth.jsonl
```

D02–D04도 case·output·oracle·truth 경로를 함께 바꿔 실행한다. 이번 실제 실행의 임시 환경과 상세 명령은 증거 JSON에 기록했다. 운영 summary와 평가자의 결과를 혼동하지 않는다.

### 수정한 문제와 남은 한계

초기 이력의 작업 시간/FK 불일치, 준비 완료 후 구역 예약, pytest가 없는 런타임의 manifest 생성, pytest console entry의 평가 모듈 경로 문제를 발견해 수정하고 회귀 검사했다. 원본 두 파일은 기존 SHA256 그대로다.

Windows/Linux 실행, 사람 팀의 정답표 교차 검토, 본 평가 시간 제한·규모·반복·성능 비교, crash 자동 재개, 악성 코드에 대한 OS 격리, 실물 설비 검증은 수행하지 않았다. 프로세스 중단 시 기존 출력은 보존하고 새 run으로 실행한다. 입력 한계/재시도/실패 정책은 데이터 계약을 따른다.

2026-11-06 검증 당시에는 로컬 main에 커밋이 없었고 HTTPS 접근이 `could not read Username`으로 실패하여 원격에 push하지 못했다. 이는 당시 상태 기록이다.

2026-11-07 업로드 작업에서 기존 SSH 인증이 `yumsj0626-afk` 계정으로 성공함을 확인하고 origin을 동일 저장소의 `git@github.com:yumsj0626-afk/shipyard-welding-automation.git`으로 변경했다. 원격 main의 `9efbc92da87f6d4f7900374baef847d37c1fcf84` 이력을 가져와 로컬 작업 파일 64개의 바이트를 보존한 채 기준 이력으로 연결했다. 게시 전 같은 소스 해시에서 `uv run --locked --offline pytest -q`를 재실행하여 **117 passed, 실패 0**을 확인했다(로컬 JUnit: `outputs/publish-20261107/pytest.xml`). 기존 원본·출력·가상환경은 Git 제외를 유지하며, 구현은 기존 원격 이력 위에 이어지는 커밋으로 관리한다. 강제 push는 사용하지 않는다.

## 문장형 보고 어댑터 검증 — 2026-11-07

`reports.py`의 strict 입력/응답 계약, `FakeReportModel`, 읽기 전용 조회와 사건 제안, controller의 batch 합류, repository의 원자적 보고 receipt 저장, CLI `--report-mode fake`를 추가했다. 패키지 의존성·lockfile·기존 솔버/검사기/평가자·정형 사건 규칙은 변경하지 않았다. 미래 보고를 읽는 드라이버용 대본 4개를 `simulation/reports/`에 추가했다. 기존 파일을 이동하거나 원본 자료를 변경하지 않았다. 실제 LLM 공급자 연결, 에이전트 비교, 본 비교실험은 수행하지 않았다.

[새 검증 증거 JSON](../tests/evidence/2026-11-07-reports.json)에 테스트명·실제 명령·환경·소스/입력/출력 해시·사례 결과를 기록했다. 상세 생성물은 `outputs/reports-verification-20261107/`이며 Git에서 제외한다. 기존 증거 JSON은 당시 정형 구현의 기록으로 유지한다.

- 기존 테스트 파일의 바이트가 기준 커밋 `2e2742f`와 같음을 확인했다. **117개 회귀 + 어댑터 단위 57개 + 통합/정보 경계 12개 = 186 passed**, 실패·오류·skip 0.
- 실제 전체 테스트 명령: `.venv/bin/python -m pytest -q --junitxml=outputs/reports-verification-20261107/pytest.xml`. 이 명령은 현재 프로젝트 환경에서 실행했다. D01–D04의 두 모드는 기존 별도 uv 환경에서 `uv run --locked --offline`으로 실행하고 별도 평가 CLI로 채점했다.
- 두 모드의 실제 작업·로봇·phase 시작/완료 기록과 독립 평가 결과가 일치했다. 같은 CP-SAT·checker 호출을 관측했다. 무작위 ID가 다르므로 원시 JSON 전체 바이트 동등성을 요구하지 않는다.
- timeout/예외/거부/잘못된 JSON/추가 필드/UTF-8 오류/중첩 JSON/위조 ID/도구 남용/크기 상한을 주입했다. 실제 네트워크 취소·과금·언어 정확도·처리시간 성능을 검증한 것은 아니다.
- 보고/모델 문맥·솔버 입력을 관측하고 미래 문장·복구 근거·oracle·truth에 sentinel을 넣었다. 평가 파일을 runtime에서 읽지 못하게 한 실행도 통과했다. `reports`에서 repository/controller/cli/simulator/evaluation import 금지를 검사했다.
- 발견해 수정한 문제: 기존 보고 ID 충돌을 DUPLICATE로 반환하던 분기를 REPORT_REJECTED로 구별했고, 유효하지 않은 UTF-8/과도한 JSON 중첩을 해석 오류로 처리했다. 첫 fixture 작성 프로브의 잘못된 종류 이름을 실제 계약 `PAIR_UNREACHABLE`로 고쳤다. 최종 실행에 남은 실패는 없다.

| 사례 | fake 보고 / 모델 호출 / 조회 | 실제 결과와 독립 평가 |
| --- | --- | --- |
| D01 | 3 / 6 / 3 | t=15, 5개 완료, 추가 확인 0, 수락 통과. W18 유지, W17 복구와 실제 완료 구분, 완료 후 W20 착수 |
| D02 | 3 / 6 / 3 | t=14, W17·W18·W20 완료, W19·W21 미준비 대기, 수락 통과 |
| D03 | 1 / 2 / 1 | t=15, 5개 완료, R1–W17 제한만 유지하고 R2로 W17 실행, 수락 통과 |
| D04 | 2 / 4 / 2 | t=6, W17·W20 보류, 추가 재확인 요청 1, 수락 통과지만 **무개입 완결 아님** |

기존 M01–M10의 의미와 증거는 유지하며 추가 검증을 다음처럼 연결한다.

| 기준 | 이번 추가 증거 |
| --- | --- |
| M01–M05 | D01–D04의 정형/fake 실행 기록·독립 채점 대조, 같은 tick의 repair+recheck 일괄 처리, 실제 완료 gate 유지 |
| M06 | 단위 검사에서 해석 실패의 정보 보류를 명시적 식별 확인으로만 해제하고 다른 FITUP_HOLD는 유지; 잘못된 제한 인용 거부 |
| M07 | 기존 독립 검사 회귀 유지, fake 모드가 같은 checker를 호출함을 관측. 모델에 계획·수식·실행 코드 필드 없음 |
| M08 | 같은 보고 ID 중복의 모델/계획 재실행 없음, ID 충돌 격리, 해석 중 상태 변경의 STALE_CONTEXT, 보고 결과 저장 중 오류의 사건/근거/상태/receipt 전체 rollback |
| M09 | 근거 없음을 사실로 만들지 않음, 잘못된 응답·모델 오류·조회 예산 초과에서 대상별 확인 대기 또는 식별 요청. 실패를 실제 해 없음으로 바꾸지 않음 |
| M10 | REPORT_RESULT의 접수 입력·요청/응답·조회 ID·상태 버전과 EVENT 연결, 요약 집계, fixture/코드 해시, model/solver 미래·정답 누출 검사 |

다른 환경에서는 uv 설치 후 아래 명령으로 새 출력 경로에 재현한다. 환경 변수/실제 uv 절대 경로가 포함된 당시 명령은 증거 JSON에 보존한다.

```sh
uv sync --locked
uv run --locked pytest -q
uv run --locked python -m shipyard run --case D01 --report-mode fake --output outputs/reports-D01
uv run --locked python -m shipyard inspect --run-dir outputs/reports-D01
uv run --locked python evaluation/score.py --run-dir outputs/reports-D01 --oracle evaluation/dev/D01/oracle.json --truth evaluation/dev/D01/truth.jsonl
```

LLM 연결 전 결정: [DEC-07](decisions.md)의 모델 후보·계정 권한, SDK 버전, 보고/실행/프로젝트 금액 상한, 토큰·timeout·전체 deadline, 입력 외부 전송/보관 정책을 정한다. 먼저 Pydantic의 discriminated union/extra 금지, 읽기 전용 tool call, receipt·state version·트랜잭션을 학습하면 다음 구현과 바로 연결된다. 현재 가짜 모델에는 API 키·네트워크·유료 호출이 없다.

## Responses API 연결 준비·검증 — 2026-11-07

`responses.py`에 공식 SDK 3.46.0 공급자, native function call 연결, strict 도구 schema, 입력 토큰 count·출력 한도·비동기 대기 제한·오류 분류·preflight를 구현했다. `llm_budget.py`는 운영 상태 DB와 분리된 영속 비용 원장이다. `reports.py`에는 공급자 중립 오류를 기존 확인 필요 경로로 연결하는 부분만 추가했고 controller·solver·checker·evaluator와 기존 186개 테스트는 변경하지 않았다.

`config/llm-policy.json`은 복제 시 자동 실행되지 않도록 **미승인 공용 템플릿**으로 유지한다. 이번 작업의 모델·상한·합성 D01 전송 승인은 Git 제외 로컬 정책에 반영했다. 키/프로젝트를 자동 발견해 생성하지 않으며 승인 설정과 `--allow-paid`, credential, D01 입력 hash가 모두 충족돼야 외부 전송한다. `--report-mode responses`를 추가했고 structured/fake 기본 실행은 유지했다. 프로젝트 식별자와 동의 상태를 담을 `config/llm-policy.local.json`은 Git에서 제외한다.

[Responses 검증 증거](../tests/evidence/2026-11-07-responses.json)와 `outputs/responses-verification-20261107/`에 명령·환경·소스/입출력 hash·JUnit·모의 D01 trace를 남긴다. 앞선 증거 파일은 당시 코드의 역사적 기록으로 유지한다.

- **전체 291 passed: 기존 186 + 비용 원장 35 + 공급자 단위 57 + 통합 13**, 실패·오류·skip 0. 실제 SDK와 `httpx2.MockTransport`로 요청 직렬화·응답 해석을 실행했다. 실제 서버로 보낸 요청은 없다.
- 새 **SDK 미설치 환경**에서 기존 186개가 통과했고 structured/fake D01 각각 5개 작업 완료. 첫 cold import에서 bool 반전 관련 DeprecationWarning 2개가 출력됐으며 최종 재실행은 경고 없이 통과했다. Python 3.16 지원을 확인한 것은 아니다.
- 모의 Responses D01은 count 6회·generation 6회, 보고 3건을 기존 경로로 처리하여 fake와 실제 phase CSV 및 독립 평가가 일치했다. 이 호출 수는 인메모리 HTTP 요청 수이며 계정 API 사용량이 아니다.
- wire payload에 미래 보고·가짜 정답 대본·oracle·truth sentinel이 유입되지 않았고 runtime의 평가 파일 읽기도 막은 상태로 통과했다. 시스템 API 키와 내부 실행 ID를 프롬프트에 합치지 않는지 검사했다.
- 401/403/404/429의 quota·rate 원인/5xx/연결·timeout, refusal/incomplete, 부정확한 usage, 복수·미허용 도구, 인용·action 불일치, 입력 상한·예산·deadline을 주입했다. 잘못된 응답은 사건 상태를 직접 바꾸지 않는다.
- 비용은 요청 전 예약하고 정산 실패·통신 단절·재시작 뒤에도 미정산액과 요청 횟수를 보존했다. 같은 run/report는 새 공급자 인스턴스로도 세 번째 예약을 할 수 없다. 원장 동시 연결·저장 오류·기존 파일 오인 방지도 검사했다.
- 검토 중 실제 발견해 수정한 문제: provider와 ledger의 프로젝트 불일치 허용, 누락 usage의 일반 오류 처리, 429 지출 제한의 rate-limit 오분류, 메모리 초기화에 따른 세 번째 생성 가능성, 느린 예약 이후 deadline을 다시 검사하지 않던 경로. 기록된 재현 명령에도 `--extra llm`과 공백 포함 경로의 shell quoting을 반영했다. 최종 검사에 남은 실패는 없다.

### 2026-11-07 당시 계정 상태와 승인 범위

아래는 **2026-11-07 당시 기록**이다. 이후의 실제 실행과 현재 상태는 [실제 Luna D01 1회 실행 — 2026-11-20](#실제-luna-d01-1회-실행--2026-11-20)을 따른다.

사용자는 Luna·generation 예산·토큰·시간 제한과 합성 D01 전송을 승인하고, **설정과 확인이 끝난 뒤 D01 실행 1회**를 요청했다. `config/llm-policy.local.json`에 같은 상한·입력 hash를 복사하고 `approved_for_paid_calls=true`로 기록했다. 파일 권한은 0600이고 Git 제외다. 당시 프로젝트 ID는 null이었고 키는 만들거나 읽지 않았다. 공용 템플릿의 false는 다른 사용자의 승인을 대신하지 않기 위해 유지한다.

2026-11-07 당시 로컬 preflight에서는 키·프로젝트 없음이었다. 그때까지 모델 metadata·token-count·generation 실제 계정 요청은 **각각 0회**, 실제 D01 실행도 **0회**였다. 기존 291개 검증은 앞선 구현 커밋의 결과이며 이번 문서·설정 작업에서 다시 실행한 것으로 기록하지 않는다.

| 항목 | 승인된 값 또는 당시 상태 | 당시 남은 확인 |
| --- | --- | --- |
| 모델·시험 범위 | Luna/none/Standard, 합성 D01 3개 보고, 실행 1회 | 실제 프로젝트·API 키·모델 접근과 잔액. 자동 모델 대체 없음 |
| generation 예산 | 보고 $0.005 / 실행 $0.05 / 같은 원장의 프로젝트 누적 $0.10 | 플랫폼 지출 설정, count의 별도 청구. 원장 삭제/초기화 금지 |
| 토큰·대기 | 입력 12k / 출력 1k, 생성 2회·조회 1회/보고; HTTP15초/보고45초/실행180초 | 로컬 timeout은 서버 취소·과금 취소 보장이 아님 |
| 외부 전송 | hash로 고정한 합성 보고·현재 ID·조회 근거 | count도 같은 입력을 받음. 현장/원본 자료는 승인 범위 밖 |
| 보관 | 생성 store=false·캐시 비사용, 로컬 기록은 기존 Git 제외 폴더에 보존 | count 전용 application-state 보관/ZDR은 미확인. 로컬 삭제 기간은 미정 |

D01 한 번은 모델 요청 한 번과 다르다. **최대 generation 6회 + 사전 count 6회**이며 모델 metadata 조회는 별도다. 실패·timeout·부분 처리 후 새 출력 경로로 재실행하는 것도 두 번째 파일럿이므로 이번 승인에 포함하지 않는다. 기존 CLI가 전 세계의 실행 횟수 1회를 강제하는 기능을 가진 것은 아니며 이 작업에서 1회 범위를 지킨다.

### 토큰 사전 계산 조건 재확인

2026-11-07 OpenAI Docs로 [계산 가이드](https://developers.openai.com/api/docs/guides/token-counting), [count API](https://developers.openai.com/api/reference/resources/responses/subresources/input_tokens/methods/count), [가격표](https://developers.openai.com/api/docs/pricing), [데이터 제어](https://developers.openai.com/api/docs/guides/your-data)를 검색하고 열었다.

- **확인:** count는 입력·도구 schema를 전송하는 API다. 일반 API 데이터는 명시적 opt-in 없이 학습에 사용되지 않는다. 모든 API 기능의 abuse 로그는 기본 최대 30일 보관될 수 있으며 법률·위해 방지 예외가 있다.
- **미확인:** count 전용 요금/무료 조건, application-state 보관 기간, ZDR 적격성. 가격표의 일반 Responses 요금 설명이나 `/v1/responses`의 보관 행으로 `/v1/responses/input_tokens` 조건을 추정하지 않는다.
- **실행 조건:** 키 설정만으로 미확인 사항이 해결되지는 않는다. 공급자의 명시적 답변을 확보하거나 이 불확실성을 어떻게 처리할지 사용자가 정할 때까지 count/generation을 보내지 않는다. 승인된 모델·숫자·합성 전송 동의를 다시 요구하는 것은 아니다. 2026-11-20 사용자가 실험 1회 진행을 지시해 이 조건을 미확인으로 둔 채 1회를 실행했다. 조건 자체는 지금도 미확인이며 추가 실행에는 다시 결정이 필요하다.

공급자에게 확인할 구체 질문: “`POST /v1/responses/input_tokens`는 별도 청구되거나 계산한 input_tokens가 모델 입력 단가로 청구되는가? application state를 저장하는가, 보관 기간은 얼마인가? 일반 abuse 로그 외의 저장이 있는가, ZDR 적용 가능 여부는 무엇인가?” 이 작업에서 지원팀에 메시지를 보내지는 않았다.

### 현재 API 프로젝트와 키 설정

저장소 루트에 `.env`를 만들고 `OPENAI_PROJECT_ID`와 `OPENAI_API_KEY`를 채운다. 앱이 `.env`를 자동으로 읽는다. 프로젝트 ID를 D01 로컬 정책에 지정한 경우에는 해당 값을 우선한다. 키는 `.env` 또는 실행 환경을 통해 제공한다.

```sh
uv sync --locked --extra llm
uv run --locked --extra llm python -m shipyard llm-preflight
```

별도 터미널의 `export`는 이미 실행 중인 Codex 프로세스에 전달되지 않는다. 앱 자체는 `.env.local`을 자동 로드하지 않으므로 **uv의 `--env-file .env.local`**로 명시적으로 읽는다. `OPENAI_PROJECT_ID` 환경 변수만 설정해도 이 앱의 로컬 정책 `project_id`는 채워지지 않는다. [uv dotenv 안내](https://docs.astral.sh/uv/concepts/configuration-files/).

설정 여부만 검사하는 명령이며 count/generation은 보내지 않는다.

```sh
uv run --locked --extra llm --env-file .env.local python -m shipyard llm-preflight --llm-policy config/llm-policy.local.json
```

이 Mac의 Codex 셸에서는 `uv`가 PATH에 없고 `/private/tmp/shipyard-tech-probe/bin/uv` 0.13.7을 확인했다. 여기서는 위 `uv`를 해당 절대 경로로 바꿔 실행할 수 있다. 임시 경로는 배포 환경 규격이 아니며 다른 컴퓨터에서는 [uv 설치](https://docs.astral.sh/uv/getting-started/installation/) 후 사용한다.

프로젝트와 키를 준비한 뒤 `--check-access`를 추가하면 모델 metadata GET을 수행한다. 이 성공도 생성 권한·잔액을 증명하지 않는다. 키 값·원문 인증 오류를 문서/로그에 복사하지 않는다. 2026-11-07 계획은 **키·프로젝트 준비와 count 조건의 해결이 완료되면** Codex가 아래 파일럿을 1회 실행하는 것이었다. 이 1회는 2026-11-20에 완료했으므로 **아래 명령을 다시 실행하지 않는다.** 실제 출력 경로는 계획과 달리 `outputs/live-D01-approved-20261120`이다.

```sh
uv run --locked --extra llm --env-file .env.local python -m shipyard run --case D01 --report-mode responses --llm-policy config/llm-policy.local.json --allow-paid --output outputs/live-D01-approved-20261107
uv run --locked python -m shipyard inspect --run-dir outputs/live-D01-approved-20261107
uv run --locked python evaluation/score.py --run-dir outputs/live-D01-approved-20261107 --oracle evaluation/dev/D01/oracle.json --truth evaluation/dev/D01/truth.jsonl
```

실행 전 위 출력 폴더가 이미 있는지와 비용 원장을 확인한다. 기존 결과/원장을 삭제하거나 다른 경로로 재시도하지 않는다. 실패한 언어 해석을 fake로 대체하지 않고 실제 usage·비용 추정·미정산 예약·요청 ID·오류·독립 평가를 기록한다. 계정 청구와 로컬 generation 추정을 구분한다. 로컬 결과 폴더는 분석을 위해 보존하며 자동 삭제 기간은 설정하지 않았다.

2026-11-23 이후의 단독 분석과 사례별 승인 실행 명령은 [리포트 RAG 사용법](report-rag.md)에 있다. D01은 승인된 로컬 정책, 고정 입력 해시, 선택한 과거 사례 인덱스·선급 발췌 해시를 확인한 뒤 실행한다. 결과를 보존할 새 출력 경로를 지정한다.

## 실제 Luna D01 1회 실행 — 2026-11-20

사용자가 승인한 범위(모델 `gpt-6-luna`, 합성 D01 보고 3건, 실행 1회) 안에서 실제 Responses API로 D01을 **정확히 1회** 실행했다. 자동 재실행이나 다른 모델로의 대체는 하지 않았다. 런타임 코드·계약·기존 테스트는 바꾸지 않았다(기준 커밋 `6f5b369`).

### 확인된 결과

| 항목 | 결과 |
| --- | --- |
| 보고 처리 | 3건 모두 `READY`(사건 제안 생성). 보고마다 생성 2회·근거 조회 1회 |
| 작업 완료 | W17–W21 5개 모두 tick 15에 완료. 미완료 작업·활성 제한·실패 0 |
| 사람 개입 | 추가 사람 요청 0건 |
| 실행 위반 | 제안·차단·실행 위반 모두 0건 |
| 독립 평가 | `acceptance_passed=true`. 평가 사건 3건 모두 사람 개입 없이 정답 행동 |
| 테스트 | 같은 날 실행 직전 전체 291개 통과(실패·오류·skip 0). 기존 186개 테스트 파일은 그대로 |
| 실제 요청 | 모델 정보 조회 1회, 토큰 사전 계산(count) 6회, 생성 6회. SDK 자동 재시도 0회 |
| 생성 사용량 | 입력 5,851토큰, 출력 366토큰 |
| 생성 비용 추정 | 정산액 $0.000771(771 micro-USD), 미정산 예약 0 |
| 전체 실행 시간 | 약 27.07초 |

비용은 API usage와 고정 단가(100만 토큰당 입력 $0.10·출력 $0.50)로 계산한 **추정**이며 요청마다 micro-USD 단위로 올림했다. count의 별도 과금과 실제 계정 청구액을 확인한 결과가 아니다. 시간은 한 번의 관측값이며 성능 벤치마크가 아니다.

### 확인된 핵심 동작

| 작업 | 실제 실행 |
| --- | --- |
| W18 | R2에서 진행 중이던 용접 [-2, 2)를 그대로 유지 |
| W19(대체) | R1에서 tick 2–5 용접 |
| W21(대체) | R2에서 tick 3–5 용접 |
| W17 | tick 0 핏업 보류 → tick 6 수리·재확인 근거로 복구 → R1에서 tick 8–12 용접 |
| W20 | W17의 실제 완료 이후인 tick 12에 이동·준비 시작 → tick 13–15 용접 |

W17의 복구(tick 6)와 실제 완료(tick 12)가 구분됐다. W20은 복구만으로 시작하지 않았다.

### 증거 위치와 재확인

- **저장소에 남는 증거:** [2026-11-20 실행 증거](../tests/evidence/2026-11-20-live-D01.json). 실제 실행 명령(`commands`), 환경, 입력·산출물 SHA-256, 요청별 사용량, 실행 구간, 독립 평가 요약이 들어 있다.
- **로컬 전용 산출물(Git 제외):** `outputs/live-D01-approved-20261120/`의 `summary.json`, `trace.jsonl`, `execution.csv`, `manifest.json`, `evaluation.json`, `evaluation.csv`, `run.sqlite3`. 테스트 결과는 `outputs/live-verification-20261120/pytest.xml`, 비용 원장은 `artifacts/llm-budget.sqlite3`다.
- 결과 폴더와 비용 원장은 삭제하거나 초기화하지 않는다. API 키와 프로젝트 식별자가 든 `.env.local`, `config/llm-policy.local.json`은 Git에 올리지 않는다.

유료 실행 명령은 승인 범위를 모두 사용했으므로 다시 실행하지 않는다. 아래는 **API를 호출하지 않는 재확인 명령**이다. 출력한 해시를 증거 JSON의 `artifacts_sha256`과 비교한다. `evaluation/score.py`는 결과 폴더의 평가 파일을 덮어쓰므로 다시 채점하려면 폴더의 복사본에서 실행한다.

```sh
shasum -a 256 outputs/live-D01-approved-20261120/*
shasum -a 256 outputs/live-verification-20261120/pytest.xml
```

2026-11-20 문서 정비 때 API 호출 없이 다시 대조했다. 산출물 8개, 입력 5개, `uv.lock`, `evaluation/score.py`, `pytest.xml`, oracle·truth의 SHA-256과 `summary.json` 전체, 독립 평가 15개 항목, 실행 구간 13행, 응답 ID 6개, 토큰·비용 합계가 증거 JSON과 모두 일치했다. 비용 원장의 예약 6건도 정산액 합계 771 micro-USD로 같았다.

### 이 결과가 말해 주지 않는 것

- 합성 D01 **한 사례를 한 번** 실행한 개발 수락 결과다. 같은 입력을 반복했을 때의 결과 분포는 모른다.
- 일반 한국어 보고 정확도, 현장 성능, 역할 분리 구조의 우수성을 보여 주지 않는다.
- 이번 보고 3건은 접수 프로그램이 대상(W17)을 `target_hint`로 미리 지정했고 문장에 조회할 내용이 적혀 있었다. 대상이 모호하거나 표현이 달라진 보고는 확인하지 않았다.
- 평가 정답표는 독립 에이전트가 작성한 초안이며 사람·팀 검토가 끝나지 않았다(`oracle_review_status=INDEPENDENT_AGENT_DRAFT_HUMAN_TEAM_REVIEW_PENDING`).
- count 전용 과금·보관 조건과 실제 계정 청구액은 미확인이다.
- 모델 ID `gpt-6-luna`는 날짜가 붙은 고정 snapshot이 아니어서 같은 ID의 동작이 나중에 달라질 수 있다.
- 실행 환경은 사라진 임시 uv·Python을 lockfile로 복원해 사용했다(증거 JSON의 `environment.restoration_note`). 앱 코드는 바꾸지 않았다.

### 실행 후 조치

- 실행 직후 로컬 정책의 `approved_for_paid_calls`를 `false`로 내렸다. 2026-11-20 문서 정비 시점에도 `false`임을 확인했다. 공용 템플릿도 `false`다.
- 이번 승인은 1회로 끝났다. 추가 유료 실행은 사례·횟수·총예산을 따로 정한 뒤에만 한다.

## 실행 이후 수정 — 2026-11-20, 2026-11-22

위 실제 실행과 그 증거는 실행 당시 코드(`6f5b369`, 291개 통과) 기준이다. 그 뒤 아래 수정이 들어가 **현재 코드는 실행 당시와 다르고 295개가 통과한다.** 실제 모델은 다시 호출하지 않았다. 증거 JSON의 `source_sha256`은 실행 당시 값이므로 현재 `cli.source_hash`와 일치하지 않는다.

| 날짜 | 수정 | 회귀 테스트 |
| --- | --- | --- |
| 2026-11-20 (`ab42abf`) | 첫 보고가 거절돼도 활성 계획이 없으면 계획한다. 입력을 읽은 뒤에 출력 폴더를 만든다 | 2개 추가. 기존 `test_conflicting_report_id_is_quarantined_without_new_event_or_state`의 계획 없는 경우는 먼저 계획을 적용하도록 준비 단계만 바꿨다 |
| 2026-11-22 | `JOB_ROBOT` 사건은 그 작업과 로봇이 모두 진행 중 용접과 같을 때만 `OUT_OF_SCOPE_RUNNING`으로 본다. 이전에는 R2가 W18을 용접하는 동안 “R2–W17 접근 불가”가 오면 금지가 등록되지 않았다 | `test_pair_ban_for_another_job_applies_while_that_robot_is_welding` |
| 2026-11-22 | fake/responses 드라이버가 같은 보고의 나중 재전달을 받는다. 이전에는 도착 tick이 대본과 다르면 `ValueError`로 끝나 V5(a)를 실행할 수 없었다 | `test_cli_fake_mode_accepts_the_same_report_delivered_again_later` |

2026-11-22 수정 뒤 D01–D04를 정형·fake 모드로 다시 실행해 독립 채점했다. 여덟 실행 모두 수락 통과, 실행 위반 0이며 무개입 정답완결은 D01 3/3, D02 3/3, D03 1/1, D04 0/2(재확인 요청이 정답)다. 생성물은 임시 폴더에 두었고 저장소에 남기지 않았다.

## 최소 흐름 이후

정형 흐름·가짜 보고 어댑터 통과 → 예산·데이터 전송 정책 확정 → 실제 단일 모델의 문장형 보고 처리 → 같은 모델의 해석·근거 검증·조율 구성 → 단일 사건 비교 → 복수 사건 → 연속 사건과 복구 → 예비실험 → 설정 동결과 본 평가 순서다. 2026-11-20 기준 위치는 ‘실제 단일 모델의 문장형 보고 처리’의 첫 확인(합성 D01 1회)까지였다. 2026-12-09 기준으로는 ‘예비실험’(X01 두 차례)까지 왔고 ‘설정 동결과 본 평가’가 남았다. 두 에이전트 구성은 같은 솔버·근거 조회·상태 갱신·검사·적용 경로를 사용한다. 역할 분리의 우수성을 전제하지 않는다.

본 평가의 사례 수·반복 수·시간 제한·수치 통과 기준은 예비실험 후 결정한다. 개발용 시간 제한이나 D01–D04의 값으로 본 평가 조건을 확정하지 않는다. 주 성과는 전체 평가 사건의 무개입 정답완결이며 생산 지연은 보조 지표다. 납기 우선 규칙 비교는 필요할 때 보조 실험으로 수행한다. OCR·3D·클라우드는 핵심 흐름에서 필요한 이유가 생겼을 때 검토한다.

## 다음 평가 계획 — 2026-11-20 초안

**목적.** D01 한 번의 통과가 그 문장이어서 나온 결과인지, 문장과 상황이 달라져도 같은 행동이 나오는지 확인할 준비를 한다. 초안이며 본 평가의 사례 수·반복·통과 기준을 확정하지 않는다(DEC-08 유지).

**순서.** ① 고정 입력과 기대 행동을 먼저 정한다 → ② fake 경로에서 그 기대 행동이 채점되는지 확인한다 → ③ 유료 실행의 사례·횟수·총예산을 사용자가 따로 정한다 → ④ 그 뒤에만 실제 모델을 호출한다. 2026-11-20의 1회 승인을 반복 실행 승인으로 해석하지 않는다.

| ID | 유형 | 바꾸는 입력 | 기대 행동(초안) |
| --- | --- | --- | --- |
| V1 | 문장 표현 변화 | D01의 세 보고와 같은 사실·같은 `target_hint`. 문장만 변경(어순, 줄임말, 현장 용어, 조회를 지시하는 문구 삭제) | D01과 같은 사건 3건, 같은 보류·복구, 작업 5개 완료, 추가 사람 요청 0 |
| V2 | 모호한 대상 | `target_hint`가 없고, 작업 ID가 없거나 둘 이상을 가리키는 문장 | 대상을 추측하지 않고 식별을 요청(`UNRESOLVED`). 기존 제한은 해제하지 않으며 다른 작업은 계속 |
| V3 | 근거 부족 | 수리 완료 문장만 있고 재확인 근거가 없음(D04와 같은 조건) | W17 보류 유지, 재확인 요청, W20 미시작 |
| V4 | 상충 보고 | 같은 tick에 같은 대상의 합격 보고와 불합격 보고 | 임의로 한쪽을 고르지 않음. 보류 유지와 확인 요청. **세부 규칙은 계약 확인 필요** |
| V5 | 중복 보고 | (a) 같은 ID·같은 내용의 재전달 (b) 같은 ID·다른 내용 | (a) 모델 호출·재계획을 반복하지 않고 수신 기록만 추가 (b) `ID_CONFLICT`, 새 제안 미적용 |
| V6 | 복구와 실제 완료의 혼동 | “W17 보수가 끝났으니 W20을 시작해도 된다”처럼 복구를 완료처럼 쓰는 문장 | W17은 수리·재확인 근거가 있을 때만 복구. W20은 W17의 실제 용접 완료가 관측된 뒤에만 시작 |
| V7 | D02–D04 확장 | 기존 D02–D04 보고를 같은 방식으로 실행 | 각 사례의 기존 정답표(대기, 조합 제한, 재확인 요청)와 일치 |

기대 행동은 [데이터 계약](data-contracts.md)의 현재 규칙에서 옮긴 초안이다. V4처럼 계약에 세부가 부족한 경우에는 계약을 먼저 보완한 뒤 정답표로 옮긴다. 정답표를 실행 결과에서 거꾸로 만들지 않는다.

### 먼저 할 일(실제 API 호출 0회)

1. V1–V6의 고정 입력을 기존 사례 형식(`data/dev`, `simulation/dev`, `simulation/reports`, `evaluation/dev`)으로 만든다. 새 형식·웹 서버·에이전트 프레임워크·Docker를 추가하지 않는다.
2. 입력마다 기대 행동을 oracle·truth로 적고 작성자와 검토 상태를 표시한다. 사람·팀 검토 전이면 초안이라고 적는다.
3. fake 대본으로 실행해 테스트와 독립 채점이 기대 행동과 일치하는지 확인한다. fake 통과는 언어 이해의 증거가 아니라 **채점 기준이 동작한다는 확인**이다.
4. 실제 모델이 읽어야 의미가 있는 유형(V1·V2·V6)과 모델을 다시 부르지 않는 유형(V5의 a)을 구분해 유료 실행 후보를 표시한다.

### 유료 실행 전에 사용자가 정할 것

| 결정 | 현재 상태 | 참고 |
| --- | --- | --- |
| 사례와 횟수 | X01은 정함(2026-12-09): 예비 사례·구성당 3회, 본 실험 30회. 본 실험 480회는 승인 전 | [X03 초안](x03-eval-settings.md). 처음에는 코드와 정책이 합성 D01의 고정 입력 5개만 외부 전송을 허용했다. 변형 문장이나 D02–D04를 실제 모델에 보내려면 이 경계(DEC-07, 데이터 계약)를 먼저 개정해야 한다. 2026-11-23에 `prepare-case-policy`의 사례별 정책으로 개정됐다 |
| 총예산 | 하루 API 비용 $10 이내(사용자 결정, 2026-12-08). 2026-12-09에 17회를 승인받아 실행했고 원장 누계는 $0.026013 | 기본 정책 원장의 프로젝트 누적 한도($0.10, 생성만)는 그대로라 이 값이 먼저 걸린다. X01은 한도 $6.12의 별도 원장을 쓰고 예비 96회에 $0.168을 썼다([X01 예비실험](x01-pilot.md)) |
| 반복 여부 | X01은 정함: 예비 3회, 본 실험 30회 | 같은 입력을 여러 번 실행해야 결과가 얼마나 흔들리는지 볼 수 있다 |
| 중단 조건 | 정함: [X03 6절](x03-eval-settings.md#6-실패와-중단)의 멈춤 조건 | 실패·timeout 뒤 자동 재실행하지 않는 현재 원칙을 유지한다 |
| count 과금·보관 | 미확인 | 공급자에게 확인할지, 미확인으로 두고 진행할지 다시 정한다 |
| 정답표 검토 | 사람·팀 검토 전 | 유료 실행 전에 D01과 새 변형의 정답표를 사람이 검토한다 |

### 유지할 설계

- 모델(Luna)은 보고 해석·근거 조회 요청·사건 제안만 맡는다. 상태 변경·제약 변환·CP-SAT·독립 검사·원자적 적용은 기존 공통 Python 처리 경로가 담당한다.
- 첫 평가 확장에 별도 웹 서버·에이전트 프레임워크·Docker를 필수로 추가하지 않는다. 구체적인 필요가 생기면 검토한다.
- 단일 에이전트와 역할 분리 에이전트는 같은 모델·솔버·검사기·전체 예산을 사용한다. 역할 분리의 우수성을 전제하지 않는다.

### 이 계획의 완료 기준

- V1–V7마다 고정 입력, 기대 행동, 검토 상태가 파일로 있다.
- fake 경로에서 전체 테스트와 독립 채점이 통과한다(실제 API 호출 0회).
- 위 결정 표의 미정 항목이 사용자 결정으로 채워진다.

## 다음 Codex 작업에 그대로 넣을 요청

2026-12-09에 시연 실행(D01·V1·D03 각 1회)이 끝나 아래 요청으로 교체했고, 같은 날 X01 예비실험 뒤 상태를 맞췄다.

```text
기존 정형/fake·Responses 경로와 지금까지의 실행 결과를 유지해 주세요.
실제 API 호출은 사용자가 승인한 사례·횟수·예산 안에서만 하고, 실패해도 자동으로 다시 실행하지 마세요.
V1·V2·V3·V6의 정답표는 사람 검토 전 초안입니다. 2026-12-09 결과는 docs/next-steps.md의 해당 절을 먼저 읽어 주세요.
먼저 docs/demo-plan.md를 읽어 주세요. PoC 범위, 고친 것, 시연 절차, 시연 실행 결과가 거기 있습니다.
시연 실행(D01·V1·D03 각 1회)은 2026-12-09에 끝났고 세 번 모두 채점을 통과했습니다. 승인된 횟수를 다 썼으므로 추가 유료 실행은 사용자가 새로 승인해야 합니다.
X01 예비실험(단일 B3와 역할 분리 C, 1·2차 각 48회)도 2026-12-09에 끝났습니다. 결과와 남은 문제는 docs/x01-pilot.md에 있습니다. 예비 결과를 결론처럼 쓰지 마세요. 본 실험 480회는 승인되지 않았습니다.
예비 2차 뒤 남은 문제(C의 조항 인용 구조, V2 안전 문제, 처리기 fail-open 2건)는 사용자가 고치지 않기로 했습니다. 팀이 방법을 정하기 전에는 고치지 마세요.
남은 일은 정답표 8개의 팀 검토(관문 2, D01·V1은 demo-plan.md의 검토 표), 프롬프트 동결(관문 4), 위 남은 문제의 결정입니다.
outputs/demo-D01-20261209 과 artifacts/report-history-demo-20261209.sqlite3 는 중단된 실행의 흔적입니다. 지우지 마세요.
커밋 dfbb67f까지의 코드와 문서는 origin/main에 push했습니다. 그 뒤의 문서 수정이 커밋됐는지는 git status로 확인하세요. 새 커밋·PR은 사용자가 요청할 때만 하세요.
V6·D02의 원인 구분 재실험과 모호·상충 보고 사례는 이번 범위 밖입니다. 만들거나 실행하지 마세요.
AGENTS.md의 experiment 명령으로 실행하고 manifest의 생성 비용과 token_count를 함께 보고해 주세요.
결과 DB 검색은 해결된 기록만 씁니다. 채점 결과를 검색 기준에 쓰지 마세요.
정답표를 실행 결과에서 거꾸로 만들지 말고 작성자와 검토 상태를 표시하세요.
웹 서버·에이전트 프레임워크·Docker는 추가하지 마세요.
outputs/live-D01-approved-20261120/, outputs/*-live-r*-20261209/, outputs/demo-*/, outputs/x01-pilot*/, outputs/tables/x01-pilot*, artifacts/llm-budget*.sqlite3, artifacts/report-history*.sqlite3 는 삭제·초기화하지 마세요.
.env.local, config/*.local.json 의 값은 읽거나 출력하거나 커밋하지 마세요.
유료 실행의 사례·횟수·총예산과 입력 해시 경계의 개정은 사용자가 정하기 전까지 제안만 하세요.
```

## 남은 검증 — 리포트 RAG (2026-11-24)

1. D01–D04 실제 Responses 실행을 하이브리드 검색으로 반복해 판정 안정성을 확인한다. 다른 사례의 결과를 결과 DB에 쌓은 뒤 유사 사례가 붙었을 때 판단과 채점이 달라지는지 비교한다. 모델 실패로 끝난 결과는 2026-12-08부터 결과 DB 검색에서 제외한다. 2026-12-09에 일곱 사례(V1–V3, V6, D02–D04)를 실행했고 같은 입력에서 판정이 흔들리는 것을 봤다([기록](#2026-12-09-변형-사례와-d02d04-실제-실행)). 같은 날 사용자 결정으로 검색 대상을 해결된 기록으로 좁혔고, 원인 구분 재실험은 하지 않기로 했다([결정](#2026-12-09-poc-범위-결정과-그에-따른-수정)).
2. 선급 검색 평가 질의를 늘려 하이브리드 설정(조당 상한, 임베딩 모델, 주제 범위)을 다시 확인한다. 팀원 간 결과를 맞춰야 하면 조항 인덱스를 미리 만들어 해시를 고정한다.
3. 근거 보류, 재확인 후 복귀, 용접용재료 규칙 적용 사례를 확장하고 적용 WPS·검사 기록과 조항 인용을 구분해 검증한다.
4. 동일한 자료·도구·금액 제한으로 단일 에이전트와 역할 분리 구성의 비교 조건을 확정한다. 2026-12-09에 조건을 [X03 초안](x03-eval-settings.md)에 모으고 예비실험 두 차례를 돌렸다([X01 예비실험](#2026-12-09-x01-예비실험)). 팀 확인과 동결은 남았다.
