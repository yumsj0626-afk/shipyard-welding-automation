# X01 단일 에이전트(B3)와 역할 분리(C) 비교 설계

2026-12-09 작성. 중간보고서 R §4.7 표 9와 기준 문서 B §5의 주 실험(RQ3)이다. 같은 솔버·검사기·시뮬레이터 위에서 보고 해석 구조만 바꿔 비교한다. 역할 분리가 낫다고 미리 가정하지 않는다([설계 대조](design-comparison.md)). 지금까지는 코드와 fake 검증만 했고 유료 실행은 하지 않았다.

## 두 구조

| | B3 단일 + 자기 검토 (`--agent-arch single`) | C 역할 분리 (`--agent-arch split`) |
| --- | --- | --- |
| 1회차 | 모델이 `lookup_evidence`(대상·관측 종류)를 요청하거나 clarify | 해석 역할: 대상, 관측 종류, 후보 사건, 미확인 항목(`interpret`) 또는 clarify |
| 조회 | 코드가 1회 실행 | 코드가 해석 결과로 1회 실행 |
| 2회차 | 같은 대화에서 `propose` 또는 clarify | 근거 검증 역할: `supported`, `evidence_ids`, `restriction_ids`, `rule_refs`, `missing` |
| 3회차 | 같은 대화에서 자기 검토: 제안을 다시 보고 그대로·고쳐서 `propose`, 또는 clarify | 조율 역할: 해석과 검증 결과만 보고 `propose` 또는 clarify |
| 역할 사이 전달 | 한 대화 | 스키마를 통과한 JSON만. 대화 기록은 넘기지 않음 |
| 프롬프트 버전 | `report-v3` + `review-v1` | `split-interpret-v1`, `split-verify-v1`, `split-coordinate-v1` |

- 근거 검증 역할은 보고 원문을 받지 않고, 조율 역할은 원문과 조회 결과를 받지 않는다. 앞선 결과 예시(결과 DB)는 해석 역할에만 간다.
- 정책의 보고당 호출 상한이 2인 `single`(기본값)은 지금까지와 같은 2호출 흐름이고 manifest도 같다. 상한이 3이면 3회차에 자기 검토를 한다. `split`은 정확히 3회를 쓰고, 재조회 루프는 없다.
- 두 구조 모두 [reports.py](../src/shipyard/reports.py)의 같은 함수로 모델 응답을 검사하고(`ask`), 조회를 실행하고(`lookup`), 최종 제안을 사건으로 바꾼다(`finalize`). 코드는 조회 대상과 최종 제안만 검사한다. B3의 첫 제안과 C의 검증 결과는 중간 산출물이라 검사하지 않고 다음 호출로 넘긴다.

## 공정성 조건

- 같은 모델, 같은 정책 파일(보고당 호출 상한 3, 호출당 입력·출력 토큰 상한, 시간 제한), 같은 조항 파일·검색 방식, 같은 controller·솔버·검사기·시뮬레이터·채점기.
- 보고당 조회 1회. 원장은 정책의 `max_model_calls_per_report`만큼 보고당 요청 칸을 예약한다.
- 두 팔은 같은 사례·회차를 돌리고, 결과 DB(`--history`)는 끈다. 앞선 실행이 다음 실행의 예시가 되면 회차끼리 독립이 아니다.

## 실행과 집계

fake 검증은 `tests/test_x01_arms.py`가 한다. 사례 파일의 단일 대본(조회, 제안)에서 팔별 3단계 대본을 만들어 D01·V6를 두 구조로 돌리고 독립 채점을 통과하는지 본다. 사례 파일(`simulation/reports/*.jsonl`)은 승인된 입력 해시에 묶여 있어 고치지 않았다.

유료 실행 한 번의 모양(승인 전에는 실행하지 않는다):

```sh
uv run --locked --extra llm --extra drive python -m shipyard experiment --case D01 \
  --output outputs/x01-D01-split-r1 --report-mode responses --allow-paid \
  --llm-policy config/llm-policy.D01.x01.local.json --llm-ledger artifacts/llm-budget-x01.sqlite3 \
  --agent-arch split --rules references-local/kr-2026-part2-rules.jsonl --no-upload
```

집계는 실행 폴더들을 넘긴다. `runs.csv`에 실행마다 팔·사례·회차·통과 여부·보고별 처리 결과·사람 요청 수·위반 수·토큰·비용·시간이, `arms.csv`에 팔×사례와 팔 전체의 통과율과 Wilson 95% 구간이 나온다. 사례를 합친 `ALL` 행은 사례마다 난이도가 달라 서술용이다.

```sh
python evaluation/compare_arms.py outputs/x01-* --output outputs/tables/x01
```

## 유료 실행 전에 남은 결정 (사용자·팀)

1. **평가 설정 동결(X03).** 사례 8개(D01–D04, V1–V3, V6, 보고 20건)를 사전 등록할지, 회차 3회, 통과 기준(사례별 독립 채점 통과율, 사람 요청·위반 수의 비교 방식)을 정한다. 8사례 × 3회 × 2팔 = 48회, 보고 120건, 모델 호출 360회다.
2. **프롬프트 동결과 팀 검토.** 역할별 지시문(`ROLE_INSTRUCTIONS`)과 자기 검토 지시문(`REVIEW_INSTRUCTION`)은 초안이다. 실행 중에 고치면 버전을 올리고 그 전 결과와 섞지 않는다. 정답표도 아직 팀 검토 전이다.
3. **예산과 새 원장.** 추정 비용은 약 $0.25다. 모든 호출이 토큰 상한을 다 쓰는 최악은 360 × $0.0017 ≈ $0.61이고, 토큰 계산 API의 별도 청구는 아직 확인하지 않았다. 정책에는 `max_model_calls_per_report: 3`과 보고 예산 5,100 이상(3 × 1,700)이 필요하다. 기존 원장 `artifacts/llm-budget.sqlite3`는 프로젝트별 한도가 고정돼 있어 쓰지 않고, `--llm-ledger`로 새 원장을 쓴다. 새 원장의 프로젝트 한도는 처음 연 값으로 고정되므로 48회 전체를 담을 값으로 정한다.
4. **사례별 정책 파일.** 위 설정의 템플릿으로 `prepare-case-policy --template <템플릿> --output config/llm-policy.<사례>.x01.local.json --approve`를 사례마다 만든다. 기존 `config/llm-policy.<사례>.local.json`은 상한 2라 그대로 둔다. 두 팔은 같은 파일을 쓴다.
5. **조항 검색.** 두 팔 모두 같은 `--rules`와 검색 방식을 쓴다. `hybrid`는 임베딩 호출 비용이 따로 들고, `keyword`는 들지 않는다.
6. **업로드.** 시험 실행은 `--no-upload`. 보드에 올릴지는 본 실행 뒤에 정한다.

결정 기록(DEC)과 README·다음 작업 문서의 수정은 병합 뒤에 한다.
