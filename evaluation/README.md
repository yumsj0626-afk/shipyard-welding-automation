# 독립 사후 평가

`score.py`와 사례별(D01–D04, V1–V3, V6) `oracle.json`, `truth.jsonl`을 구현했다. 원문·개발 가정에서 평가 자료를 별도로 작성하고 실행 결과에서 정답을 역생성하지 않았다. 작성 및 코드 교차 검토는 별도 에이전트가 수행했다. 2026-12-16에 정답표 8개의 팀 검토 완료를 확인했다. `oracle.json`의 `review_status`와 기존 채점 출력에는 작성 당시의 값이 남아 있다. 현재 검토 상태는 [X03](../docs/x03-eval-settings.md#실행-전-관문)을 따른다.

```sh
uv run --locked python evaluation/score.py --run-dir outputs/D01 --oracle evaluation/dev/D01/oracle.json --truth evaluation/dev/D01/truth.jsonl
```

평가기는 표준 라이브러리만 사용하고 `shipyard.checker`·제약 생성·솔버를 import하지 않는다. `summary.json`의 성공 여부나 검사기의 PASS를 정답으로 쓰지 않는다. 실제 `execution.csv`와 `trace.jsonl`을 oracle·평가자 환경 사실에 대조한다. 완료 CSV가 누락한 착수도 PHASE_START와 대조하여 검출한다.

- `checker.py`: 현재 공개 근거로 새 지시를 실행해도 되는지 판단한다.
- `evaluation/score.py`: 실행 종료 후 독립 규칙과 실제 이력으로 올바른 행동인지 채점한다.
- `oracle.json`: 보류 범위·필수 완료/미착수·대기/확인 요청·복구 후 재편입 조건이다.
- `truth.jsonl`: 평가자만 읽는 초기 실제 조건과 외부 복구 사실이다.

출력 `evaluation.json`, `evaluation.csv`에는 사건별 정답 행동, 무개입 완결, 보류·재편입, 금지 계획의 제안/차단/실행, 이유와 trace 참조가 포함된다. 평가자 코드·oracle·truth·실행 CSV·trace의 SHA256, 평가 시각·명령도 기록한다. 명령은 조건 충족 시 0, 평가 실패 시 1로 끝난다. 실행 폴더나 정답 파일이 없으면 예외 메시지와 함께 1, 인자가 틀리면 2다.

개발 평가에서는 분모에 전체 접수 사건을 넣고, 사례의 복구·재편입 의무까지 충족해야 사건 완결로 본다. D04의 재확인 요청은 올바른 행동이므로 개발 수락은 통과하지만 사람 응답이 필요해 무개입 완결에는 포함하지 않는다. 본 평가의 시간 제한은 아직 적용하지 않았다(`deadline_applied=false`). 현재 값은 개발 수락 결과이며 연구 성능 추정값이 아니다.

D01–D04 실제 결과는 [검증 기록](../docs/next-steps.md), 평가 오류 주입은 [test_evaluation.py](../tests/test_evaluation.py), 입력 경계 검증은 [test_information_boundary.py](../tests/test_information_boundary.py)에 있다. 미래 사건은 driver/simulator만 읽고 도착한 근거만 controller에 전달한다. 폴더 분리만으로 정보 차단을 주장하지 않으며 악성 Python에 대한 OS 격리는 없다.

주 비교(X01, RQ3)는 단일 에이전트(B3)+솔버와 역할 분리 에이전트(C)+동일 솔버다. 같은 모델·자료·규칙·검사·호출/토큰 상한을 적용한다. 사례 8개·반복(예비 3회, 본 30회)·실행 순서·지표·예산은 [X03 평가 설정 초안](../docs/x03-eval-settings.md)에 모았다. 2026-12-09에 예비실험 두 차례(각 48회)를 돌렸고 결론에 쓰지 않는다([예비 결과](../docs/x01-pilot.md)). 2026-12-15에 별도 승인으로 본 실험 480회를 실행하고 모두 채점했다. 생산 지연과 유효 WELD_START까지의 재개시간은 보조 지표다.

`--report-mode fake` 실행도 같은 독립 평가자를 사용한다. 보고 어댑터의 `READY`나 모델의 자기 평가는 정답이 아니다. D01–D04 정형/fake의 실제 phase 기록과 독립 채점을 대조하되, 가짜 응답 대본 통과를 실제 모델의 한국어 이해 정확도로 해석하지 않는다.

## 구성 비교 집계 (X01)

`compare_arms.py`는 채점이 끝난 실행 폴더(`manifest.json`, `trace.jsonl`, `evaluation.json`)를 팔·사례·회차별로 모은다. 표준 라이브러리만 쓰고 런타임 코드를 import하지 않는다.

```sh
uv run --locked python evaluation/compare_arms.py outputs/x01-pilot2-* --output outputs/tables/x01-pilot2
```

- **출력.** `runs.csv`는 실행마다 팔·사례·회차·통과 여부·보고별 처리 결과·사람 요청·위반·토큰·비용·시간이다. `arms.csv`는 팔×사례와 팔 전체(`ALL`)의 통과 수와 Wilson 95% 구간이다. `ALL`은 사례마다 난이도가 달라 서술용이다. 팔이 정확히 둘이면 `test.json`에 사례를 층으로 둔 CMH 검정(연속성 보정 없음)과 Mantel–Haenszel 공통 오즈비·Robins–Breslow–Greenland 95% 구간이 나온다. 검정에는 두 팔 모두 돌렸고 통과와 불통과가 함께 있는 사례만 들어가고(`strata`), 오즈비를 정할 수 없으면 `null`이다.
- **팔.** (구조, 보고당 호출 상한, 프롬프트 버전)으로 나눈다. 프롬프트를 고친 뒤의 실행은 다른 팔이 되고, 팔이 셋 이상이면 `test.json`을 만들지 않는다.
- **거부.** 입력 방식(`report_mode`), 결과 DB 사용 여부, 소스 해시, 조항 해시가 섞이면 집계하지 않고 종료 코드 2로 끝난다. 그래서 fake 시험 실행이나 다른 코드의 실행이 함께 집계되지 않는다.
- **폴더는 단계별로 나눠 넘긴다.** 예비실험과 본 실험은 팔 키가 같아 함께 넘기면 한 팔로 합쳐진다. 폴더 이름에 단계를 넣고(`x01-pilot-`, `x01-pilot2-`, `x01-main-`) 한 단계의 폴더만 넘긴다. 예비 1·2차도 따로 넘긴다. 둘은 소스 해시가 달라 함께 넘기면 집계가 거부된다.

2026-12-09 예비 집계는 `outputs/tables/x01-pilot/`(1차)와 `outputs/tables/x01-pilot2/`(2차)에 있다(Git 밖, 로컬). 2026-12-15 본 실험 집계는 `outputs/tables/x01-main/`에 있다. 결과와 해석은 [X01 예비실험 결과](../docs/x01-pilot.md)와 [X01 본 실험 결과](../docs/x01-main.md)에, 설계와 검정 계획은 [X01 설계](../docs/x01-arms.md#실행과-집계)에 있다.

## 선급 조항 검색 평가

`rule_retrieval.py`는 손으로 정한 질의 12개와 관련 조항(`rule-retrieval/gold.json`)으로 검색 구성을 비교한다. 정답은 규칙 본문에서 정했고 시스템 출력에서 만들지 않았다. 조 단위로 채점해 조각 나누기가 다른 추출본끼리 비교한다. 결과는 [규칙 검색 안내](../docs/welding-rule-retrieval.md#검색-평가)에 있다.

```sh
uv run --locked --extra llm python evaluation/rule_retrieval.py --allow-paid --embed-model text-embedding-3-large
```

## RAG를 사용하는 D01 검증

모의 Responses D01에서 검색한 조항과 과거 사례가 요청에 들어가고, 제안이 현재 관측 검증을 거치는지 확인했다. D01–D04의 공정 실행과 무개입 정답완결은 위 독립 평가 명령으로 채점한다. [2026-11-23 검증 기록](../docs/next-steps.md#2026-11-23-rag-검증)
