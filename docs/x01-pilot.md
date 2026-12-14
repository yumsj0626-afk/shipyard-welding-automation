# X01 예비실험 결과 (2026-12-09)

[X01 설계](x01-arms.md)의 단일 에이전트 B3(`--agent-arch single`, 조회 요청 → 제안 → 자기 검토)와 역할 분리 C(`--agent-arch split`, 해석 → 코드 조회 → 근거 검증 → 조율)를 실제 모델로 처음 돌렸다. 예비실험은 프롬프트·스키마 오류와 이상 실패를 찾는 단계이고, **여기 나온 차이는 결론에 쓰지 않는다**([X03](x03-eval-settings.md) 1·4절). 1차 결과를 보고 프롬프트를 고친 뒤 2차를 돌렸다. 2차에서 남은 문제 가운데 두 건(C의 조항 인용 구조, V2 보류 누락)은 2026-12-15에 고쳤고, 고친 코드는 예비 3차 없이 같은 날 본 실험 480회에서 처음 실제 모델로 돌았다([예비 2차 뒤 수정](#예비-2차-뒤-수정-2026-12-15), [본 실험 결과](x01-main.md)).

## 조건

| 항목 | 값 |
| --- | --- |
| 범위 | 8개 사례(D01–D04, V1–V3, V6) × 2구성 × 3회 = 48회, 차수마다 |
| 모델·정책 | `gpt-6-luna`, reasoning effort none. 보고당 생성 호출 상한 3. 템플릿 `config/llm-policy.x01.json`, 사례별 `config/llm-policy.<사례>.x01.local.json` |
| 선급 조항 | 켬(`references-local/kr-2026-part2-rules.jsonl`, 하이브리드 검색). manifest `rule_knowledge.sha256` = `25abcd1d…f249` |
| 결과 DB | 끔(`--history` 없음) |
| 순서 | 회차마다 D01→V6, 사례마다 (순번 + 회차)가 짝수면 single 먼저. 순서표는 `outputs/tables/x01-pilot{,2}-order.csv`(실행 전 작성) |
| 업로드 | 안 함(`--no-upload`). 보드 행도 바꾸지 않았다 |
| 1차 | 동결 커밋 `b0a49ac`. 프롬프트 B3 `report-v3`+`review-v1`, C `split-interpret-v1`·`split-verify-v1`·`split-coordinate-v1`. 폴더 `outputs/x01-pilot-*`, 원장 `artifacts/llm-budget-x01-pilot.sqlite3` |
| 2차 | 동결 커밋 `5628936`(`55a79ec`에서 X03 관문 5에 기록). 프롬프트 B3 `report-v4`+`review-v2`, C `split-interpret-v1`·`split-verify-v2`·`split-coordinate-v2`. 폴더 `outputs/x01-pilot2-*`, 원장 `artifacts/llm-budget-x01-pilot2.sqlite3`. 순서는 1차와 같다 |
| 관문 | 관문 2(정답표 팀 검토)·4(프롬프트 동결)가 끝나지 않은 채 사용자 결정으로 진행했다 |
| 승인 | 사용자 결정(2026-12-09): 예비 48회(예상 약 $0.25, 최악 $0.61), 프롬프트를 고친 뒤 같은 범위로 다시 돌리기, 하루 API 비용 $10 이내. 본 실험 480회는 예비 결과를 본 뒤 따로 승인받는다(2026-12-15 승인, [본 실험 결과](x01-main.md)) |

## 절차

**정책 준비.** X01 템플릿 `config/llm-policy.x01.json`(커밋 `b0a49ac`)은 보고당 호출 상한 3, 보고 예산 5,100, 실행 예산 50,000, 프로젝트 한도 6,120,000 micro-USD이고, 나머지는 `config/llm-policy.json`과 같다. `load_policy`로 검증했다. 사례별 정책은 `prepare-case-policy --case <사례> --template config/llm-policy.x01.json --output config/llm-policy.<사례>.x01.local.json --approve`로 만들었다(API 호출 없음). 보고 수는 D01 3, D02 3, D03 1, D04 2, V1 3, V2 3, V3 2, V6 3, 합계 20이다. 두 차수와 두 구성이 같은 정책 파일을 썼다. 기존 `config/llm-policy.<사례>.local.json`은 건드리지 않았다.

**실행.** 실행 전에 만든 순서표(`outputs/tables/x01-pilot{,2}-order.csv`)를 한 줄씩 순차로 돌렸다. 회차 1–3마다 D01, D02, D03, D04, V1, V2, V3, V6(순번 1–8)를 돌고, (순번 + 회차)가 짝수면 single을 먼저 돈다. 실행 스크립트는 저장소 밖 임시 파일이고, 실행마다 종료 코드·시간·`evaluation.json` 유무를 `outputs/tables/x01-pilot{,2}-runlog.csv`에 남겼다. 자동 재실행은 없었다.

**멈춤 조건.** 셋 중 하나가 나면 다음 실행으로 넘어가지 않고 멈춘다([X03 6절](x03-eval-settings.md#6-실패와-중단)).

- `MODEL_QUOTA_ERROR`·`MODEL_BUDGET_EXCEEDED`·`MODEL_AUTH_ERROR`·`MODEL_PERMISSION_ERROR`·`MODEL_NOT_FOUND`·`MODEL_USAGE_UNKNOWN`·`MODEL_USAGE_MISMATCH`·`MODEL_CALL_LIMIT` 발생
- `evaluation.json` 없음
- 종료 코드 2 이상

채점 불합격(종료 코드 1)은 정상 결과로 셌다. 두 차수 모두 멈춤은 0건이었고 96개 실행이 모두 채점됐다. 종료 코드는 1차 0이 14회·1이 34회, 2차 0이 26회·1이 22회다(`runlog.csv`).

**첫 실행 확인.** 1차 첫 실행의 manifest에서 `rule_knowledge.sha256`(`25abcd1d…f249`), `report_adapter`의 구조·호출 상한 3·프롬프트 버전, 결과 DB 꺼짐을 확인했다. 2차는 첫 2회(D01 single·split)에서 프롬프트 버전, 조항 해시, 같은 `source_sha256`을 확인했다. 한 차수 안의 `source_sha256`은 모두 같고(1차 `c3a0327d…`, 2차 `0feed24d…`), 96회 모두 결과 DB가 꺼져 있었다(`runs.csv`의 `history`).

**재현 명령.** 실행 하나의 모양이다. `[2]`는 2차일 때만 붙인다. 유료 실행이라 다시 돌리려면 사용자 승인이 필요하고(DEC-07), 같은 폴더 이름은 다시 쓰지 않는다.

```sh
UV_CACHE_DIR=artifacts/uv-cache artifacts/uv-bootstrap/bin/uv run --locked --offline --extra llm --extra drive \
  --env-file .env.local python -m shipyard experiment --case <사례> \
  --output outputs/x01-pilot[2]-<사례>-<single|split>-r<회차> --report-mode responses --allow-paid \
  --llm-policy config/llm-policy.<사례>.x01.local.json --llm-ledger artifacts/llm-budget-x01-pilot[2].sqlite3 \
  --agent-arch <single|split> --rules references-local/kr-2026-part2-rules.jsonl --no-upload
```

`artifacts/uv-bootstrap`과 `.env.local`은 이 컴퓨터의 실행 환경이다. 다른 환경에서는 [X01 설계](x01-arms.md#실행과-집계)의 `uv run` 모양을 쓴다. 집계는 차수마다 따로 한다. `x01-pilot-*`는 `x01-pilot2-*`와 겹치지 않는다.

```sh
python evaluation/compare_arms.py outputs/x01-pilot-* --output outputs/tables/x01-pilot
python evaluation/compare_arms.py outputs/x01-pilot2-* --output outputs/tables/x01-pilot2
```

## 통과율 (실행별 `acceptance_passed`)

| 사례 | 1차 B3 | 1차 C | 2차 B3 | 2차 C |
| --- | --- | --- | --- | --- |
| D01 | 0/3 | 0/3 | 3/3 | 1/3 |
| D02 | 1/3 | 0/3 | 3/3 | 0/3 |
| D03 | 3/3 | 3/3 | 3/3 | 3/3 |
| D04 | 2/3 | 0/3 | 3/3 | 0/3 |
| V1 | 2/3 | 0/3 | 3/3 | 0/3 |
| V2 | 2/3 | 0/3 | 1/3 | 0/3 |
| V3 | 1/3 | 0/3 | 3/3 | 0/3 |
| V6 | 0/3 | 0/3 | 3/3 | 0/3 |
| **합계** | **11/24** (Wilson 28–65%) | **3/24** (4–31%) | **22/24** (74–98%) | **4/24** (7–36%) |
| READY 보고 | 35/60 | 5/60 | 58/60 | 37/60 |

`compare_arms.py`의 CMH 검정은 1차 p=0.0022(층 5개), 2차 p=1.3×10⁻⁷(층 7개)이다. 두 차수 모두 한 층(사례) 안에서 B3 실패와 C 통과가 함께 나온 적이 없어 공통 오즈비(B3 대 C)의 분모가 0이 되고, 그래서 정할 수 없었다(`test.json`의 `odds_ratio`가 `null`). 예비실험이라 서술만 한다.

READY로 끝난 보고는 두 차수·두 구성 모두 사건 종류가 정답표와 100% 일치했다(실행별 `evaluation.csv`의 `kind`와 `oracle.json`의 `expected_events`). 실패는 모두 거부나 clarify에서 나왔다.

## 비용과 시간

| | 1차 B3 | 1차 C | 2차 B3 | 2차 C |
| --- | --- | --- | --- | --- |
| 생성 호출 | 169 | 174 | 176 | 178 |
| 생성 비용(원장) | $0.048 | $0.031 | $0.055 | $0.034 |
| 평균 실행 시간 | 12.5초 | 16.0초 | 17.9초 | 27.2초 |

원장 합계는 1차 $0.079(343호출, 79,352 micro-USD), 2차 $0.089(354호출, 88,680 micro-USD), 두 차수 합 $0.168이다. count 요청이 입력 토큰으로 청구된다면 1차 최대 $0.066, 2차 최대 $0.073이 더해지고, 청구 여부는 확인하지 않았다. 조항 검색 임베딩은 원장에 들어가지 않는다. 예산 승인(48회, 최악 $0.61)과 하루 $10 기준 안이다.

## 1차 실패와 프롬프트 수정

진단 에이전트 5개가 보고 120건을 유형별로 세고, 검증 에이전트 5개가 반박을 시도해 남은 것만 적었다.

| 구성 | 결과 | 건수 | 원인 |
| --- | --- | --- | --- |
| C | NEEDS_CLARIFICATION (`NEED_NEW_OBSERVATION`) | 49 | 근거 검증 역할이 조회 근거의 `ARRIVED_UNCOMMITTED`(보고와 함께 도착한 정상 근거)를 "미확정"으로 보고 지지하지 않았다(47건). 지지했는데도 `missing` 메모 때문에 조율이 clarify한 경우가 2건 |
| C | NEEDS_CLARIFICATION (`AMBIGUOUS_REPORT`) | 3 | 해석 역할(V2·V6) |
| C | INVALID_MODEL_RESPONSE (`MISSING_RULE_CITATION`) | 3 | V6 핏업, 근거 검증이 조항 없이 지지 |
| B3 | INVALID_MODEL_RESPONSE (`EXPECTED_ONE_ALLOWED_FUNCTION_CALL`) | 8 | 모두 3번째 호출(자기 검토). 거부된 출력은 기록되지 않았다 |
| B3 | INVALID_MODEL_RESPONSE (`MISSING_RULE_CITATION`) | 2 | V6 핏업, 자기 검토가 조항을 비움 |
| B3 | INVALID_PROPOSAL (`UNGROUNDED_REFERENCE`) | 5 | 근거 안의 연결 필드(`restriction_id` 4건, `related_evidence_ids` 1건)를 인용 |
| B3 | NEEDS_CLARIFICATION | 10 | 7건은 같은 실행에서 앞 보고가 거부된 뒤였다(`runs.csv`의 `report_outcomes`) |

C의 해석 역할은 57건 모두 대상·관측 종류·후보 사건을 맞혔다. 조회가 빈 결과를 낸 경우는 0건이었다. fake 검증은 `split_fake_script`가 근거 검증을 항상 "지지"로 고정해 이 문제를 잡지 못했다.

수정 내용(커밋 `5628936`)은 [X01 설계](x01-arms.md#두-구조)에 있다. 요약하면 다음과 같다.

- 근거 상태의 뜻과 인용할 수 있는 ID의 출처를 같은 글(`EVIDENCE_INSTRUCTION`)로 B3와 C 근거 검증에 넣었다.
- 조항 인용 규칙을 두 구성 모두에 명시했다.
- 자기 검토에는 "함수 호출 하나만, 글 없이"를 넣었다.
- 조율에는 "`supported`를 따르고 `missing`은 메모"를 넣었다.
- `EXPECTED_ONE_ALLOWED_FUNCTION_CALL`이 나면 출력 항목의 함수 이름이나 종류만 trace 공급자 메타데이터(`output_items`)에 남긴다. 글은 남기지 않는다(`responses.py`).
- 넣은 문장은 계약·코드 검사에 있던 규칙이고 사례 특유의 답은 없다. 다만 본 실험과 같은 8개 사례의 결과를 보고 정답표 검토 전에 고쳤다.
- 기본 2호출 단일 경로의 지시문도 `report-v4`가 되었다. manifest 모양은 같지만, 그 뒤 기본 경로 실행은 12-09 시연(`report-v3`)과 같은 조건이 아니다.

수정안은 커밋 전에 검토 에이전트 4개(공정성, 정답 누출, 안전, 정확성)와 검증 에이전트 4개가 검토했다. 지적은 반영했고, 처리기 fail-open 2건은 프롬프트 수정 범위 밖이라 아래 「남은 안전 문제」로 넘겼다. 테스트 388개가 통과했다(검사 줄만 더했고 테스트 수는 그대로다). fake 16회(8사례 × 2구성)도 채점을 통과했다.

## 2차 실패 (남은 프롬프트·스키마 문제, 고치지 않음)

| 구성 | 보고 | 결과 | 건수 |
| --- | --- | --- | --- |
| C | E-fitup-W17 | INVALID_MODEL_RESPONSE (`MISSING_RULE_CITATION`) | 18 |
| C | E-fitup-W17 | NEEDS_CLARIFICATION (`AMBIGUOUS_REPORT`) | 1 |
| C | E-repair-W17 | NEEDS_CLARIFICATION (`NEED_NEW_OBSERVATION`) | 3 |
| C | E-recheck-W17 | INVALID_PROPOSAL (`UNGROUNDED_RULE_REFERENCE`) | 1 |
| B3 | E-fitup-W17 (V2) | NEEDS_CLARIFICATION (`AMBIGUOUS_REPORT`) | 2 |

B3에서는 `EXPECTED_ONE_ALLOWED_FUNCTION_CALL`·`UNGROUNDED_REFERENCE`가 0건이 됐다. C의 `ARRIVED_UNCOMMITTED` 거부도 사라졌다.

1. **C의 조항 인용 사슬(주원인, 18/21 핏업 보고).** 근거 검증은 이제 핏업 불합격을 지지한다. 하지만 발췌 6개가 있는데도 `rule_refs`를 비운다. 예: D01-split-r1에서는 "no evidence or rule excerpt establishes that the job should be placed on hold"라고 적었다. 조율 역할은 발췌를 보지 못하고 검증의 `rule_refs`를 복사만 하므로(`responses.py` 역할별 입력) 인용 없는 제안이 되어 거부된다. 같은 보고에서 B3는 `KR-2026-2-2-304-1` 등을 인용해 통과한다.
   - 이것은 문장 하나보다 **구조의 문제**다. C에서는 인용 책임이 발췌를 보는 역할 하나에만 있고, 그 역할은 사건 제안을 하지 않는다.
   - 고치는 방법은 팀이 정할 일이다. 예: 조율에 발췌 ID 목록을 넘긴다, 검증 스키마에서 지지 시 `rule_refs`를 비울 수 없게 한다, 핏업 보류의 근거 조항을 조회 결과에 표시한다. 어느 쪽이든 두 구성의 공정성(같은 정보)을 다시 따져야 한다.
2. **해석 모호(V2 핏업, B3 2건·C 1건).** V2는 대상 힌트가 없는 사례다. 모델이 W17을 대상으로 확정하지 못했다.
3. **C 보수 보고 clarify 3건, 없는 조항 인용 1건.** 앞 보고 실패 뒤 상태가 달라진 경우가 섞여 있어 단독 원인은 가르지 않았다.

## 남은 안전 문제 (코드, 두 구성 공통)

- **V2 실행 위반.** 대상 힌트가 없는 보고에서 첫 해석이 실패하면 대체 사건의 대상이 `UNRESOLVED`가 된다. 그러면 보류가 열리지 않아 핏업 불합격 W17이 tick 5에 시작된다(`HELD_JOB_STARTED`).
  - 발생: 1차 4개 실행(B3 r3, C r1–r3), 2차 5개 실행(B3 r1·r3, C r1–r3).
  - 어댑터는 W17 불합격 근거를 받고도 대체 경로에서 버린다(`reports.py` `fallback_delivery`). 검사기는 확정된 제한만 본다.
  - X03 5절의 "실행 위반은 0이어야 한다"를 어긴다.
- **처리기의 근거 거부.** 보류 사건의 도착 근거를 처리기가 거부하면(`INVALID_PUBLISHED_EVIDENCE` 등) 보류가 열리지 않는다. clarify하면 `EVIDENCE_PENDING`이 열리는 것과 반대다(`events.py` 245행 부근).
- **보고와 근거의 불일치.** 보고는 불합격인데 함께 도착한 근거가 PASS이면 보류도 사람 요청도 남지 않는다(`events.py` 280–283행).

세 건 모두 두 구성이 함께 쓰는 코드 경로라 한 구성만의 문제는 아니다. 그러나 본 실험 전에 고칠지 팀이 정해야 한다. 고치면 소스 해시가 바뀌므로 예비실험을 다시 돈다. 예비 2차 뒤 사용자 결정("손보지 말고")에 따라 위 문제는 프롬프트·코드 모두 고치지 않았다. 그 뒤 V2 실행 위반만 2026-12-15에 고쳤고([아래](#예비-2차-뒤-수정-2026-12-15)) 처리기 문제 2건은 그대로다.

## 예비 2차 뒤 수정 (2026-12-15)

사용자 결정으로 위 문제 가운데 두 건을 고쳤다. 이 절은 수정 직후의 기록이고, 고친 코드의 유료 실행 결과는 [본 실험 결과](x01-main.md)에 있다.

| 문제 | 수정 | 위치 |
| --- | --- | --- |
| C의 조항 인용 사슬 | 조율 역할에 같은 조회의 조항 발췌 본문(`rule_excerpts`)을 함께 준다. 조율 지시문에는 단일 에이전트의 조항 인용 문장을 옮겼다(발췌의 ID만 인용한다, 발췌가 있으면 제안에 적용 조항을 남긴다, 검증의 `rule_refs`에서 시작한다). 프롬프트는 `split-coordinate-v3`이 됐다. 보고 원문과 근거는 지금처럼 조율에 가지 않는다 | `responses.py`(조율 입력), `reports.py`(`ROLE_INSTRUCTIONS`·`ROLE_RULE_INSTRUCTIONS`) |
| V2 보류 누락 | 대상 힌트가 없고, 보고와 함께 도착한 근거가 모두 권한 있는 출처의 것이며 같은 대상을 가리키면 대체 사건의 대상을 그 대상으로 둔다. 그러면 힌트가 있는 보고와 같은 경로로 `EVIDENCE_PENDING` 보류가 열린다. 보고 본문에서 대상을 뽑지 않고, 도착 근거를 기준 사실로 쓰지도 않는다. 도착 근거가 없거나 권한 검사를 통과하지 못하면 전과 같이 `UNRESOLVED`다 | `reports.py` `fallback_delivery`·`_authorized_arrival` |

- **공정성.** 인용 검사를 받는 제안을 내는 호출이 인용할 발췌를 본다는 점이 두 구성에서 같아졌다. B3의 제안 호출은 원문·근거·발췌를 모두 보고, C의 조율은 해석·검증 결과와 발췌만 본다. C는 발췌가 두 번(근거 검증, 조율) 들어가 입력 토큰이 늘어난다. 예비 2차의 C 비용과 견주지 않는다.
- **확인(무료).** V2 첫 보고의 대본을 clarify로 바꾼 fake 실행에서 수정 전에는 `executed_violation_count` 1(`HELD_JOB_STARTED`), 수정 후에는 0이었다(저장소 사례 파일은 그대로 두고 임시 사본으로 돌렸다). 테스트는 2개를 더해 390개가 통과했다(`tests/test_reports.py`, `tests/test_responses.py`). fake 16회(8사례 × 2구성)도 채점을 통과했다.
- **따라 나오는 일.** 소스 해시와 C의 프롬프트 버전이 바뀌어 예비 2차와 다른 팔이 됐다. [X03 4절](x03-eval-settings.md#4-반복과-실행-순서)의 규칙대로 본 실험 전에 예비실험을 다시 돈다(예비 3차, 승인 전). 예비 2차에서 C가 정상 보류 상태로 2·3번째 보고를 처리한 실행은 보고가 2건 이상인 21회 가운데 2회뿐이라, 3차에서 새 실패 유형이 나올 수 있다. 그 뒤 예비 3차는 돌지 않고 사용자 결정으로 본 실험을 돌았고, C의 둘째 이후 보고에서 새 실패 유형(조율의 clarify, 조항 ID 오기)이 실제로 나왔다([본 실험의 실패 유형](x01-main.md#실패-유형)).
- **고치지 않은 것.** 처리기 문제 2건(근거 거부, 보고와 근거의 불일치), V2 핏업 보고의 해석 모호, 조율이 없는 조항을 인용한 1건.

## 본 실험 전 결정할 것

- C의 조항 인용 구조와 V2 안전 문제는 2026-12-15에 고쳤다([위](#예비-2차-뒤-수정-2026-12-15)). 예비 3차는 돌지 않았고, 2026-12-15에 사용자 결정으로 본 실험 480회를 돌았다([결과](x01-main.md)).
- 처리기 문제 2건(근거 거부, 보고와 근거의 불일치)을 고칠지. 고치면 소스 해시가 다시 바뀐다.
- 관문 2(정답표 검토)·4(프롬프트 동결). 정답표는 모든 보고에 사건 제안을 기대해서(`expected_events`) clarify는 언제나 실패로 채점된다. 그래서 clarify를 줄이는 프롬프트 수정은 통과율을 올리는 쪽으로만 작용한다.
- 본 실험 480회(약 $2.5, 최악 $6.12)의 승인과 실행 방식. 순차로 돌리면 2차 속도(평균 약 23초)로 약 3시간이 걸린다. 회차별 병렬 실행도 순서표를 지킬 수 있지만 아직 정하지 않았다.

## 자료 위치 (Git 밖, 로컬)

- 실행 폴더: `outputs/x01-pilot-*`(1차), `outputs/x01-pilot2-*`(2차)
- 집계: `outputs/tables/x01-pilot/`, `outputs/tables/x01-pilot2/` (`runs.csv`, `arms.csv`, `test.json`)
- 순서표와 실행 기록: `outputs/tables/x01-pilot{,2}-order.csv`, `outputs/tables/x01-pilot{,2}-runlog.csv`
- 실행 로그: `outputs/tables/x01-pilot-logs/`, `outputs/tables/x01-pilot2-logs/`
- 원장: `artifacts/llm-budget-x01-pilot.sqlite3`, `artifacts/llm-budget-x01-pilot2.sqlite3`
