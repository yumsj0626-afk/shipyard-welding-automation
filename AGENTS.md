# 에이전트 작업 규칙

이 저장소에서 코드를 고치거나 실험을 돌리는 에이전트(Codex, Claude Code 등)가 따르는 규칙이에요.

## 사례를 실행할 때

`run` 대신 `experiment`를 써요. 실행 → 독립 채점 → 팀 보드 업로드를 한 번에 해요.

```sh
uv run --locked --extra drive python -m shipyard experiment --case D01 --output outputs/<새-폴더-이름>
```

- 출력 폴더는 매번 새 이름을 써요. 보드에도 이 폴더 이름으로 올라가요. 영문·숫자·`_.-`만 써요.
- 결과는 `config/drive.json`의 팀 드라이브 폴더(`runs/`)로 올라가 [팀 보드](https://yumsj0626-afk.github.io/shipyard-welding-automation/)에 나타나요.
- 출력 JSON의 `upload`에 `skipped`가 있으면 올라가지 않은 거예요. 실행·채점 결과는 로컬에 그대로 있으니, 이유를 사용자에게 알려 주세요. 로그인 정보가 없거나 만료된 경우에는 사용자가 `upload-drive`를 한 번 직접 실행해 로그인해야 해요.
- 시험 삼아 돌리는 실행은 `--no-upload`를 붙여요.
- 선급 조항·앞선 결과 검색(RAG)을 켜려면 같은 명령에 `--rules references-local/kr-2026-part2-rules.jsonl --history artifacts/report-history.sqlite3`를 붙여요. 이 두 옵션은 `--report-mode fake`나 `responses`에서만 받아요(기본 `structured`는 거부해요). 추출본은 Git에 없으니 [팀 드라이브](https://drive.google.com/drive/folders/1FopOUEwjvXHZrlupf2i8W1M06m8q6a1K)의 `references/` 폴더에서 받아 `references-local/`에 둬요([docs/report-rag.md](docs/report-rag.md)).
- 종료 코드: 실행 실패 1, 채점 기준 미충족 1, 실행 단계의 입력·실행 오류 2, 그 밖에는 0이에요. 채점 단계에서 정답 파일이 없거나 읽지 못해도 1이에요.

## 보드 행을 고칠 때

할 일·결정·명세 같은 보드 행은 변경 파일(JSON)을 쓰고 `board-sync --changes <파일>`로 미리 본 뒤, 사용자가 승인하면 `--apply`를 붙여 반영해요([board/README.md](board/README.md)).

## 지켜야 할 경계

- 보드 업로드는 실행이 끝난 뒤 CLI가 하는 일이에요. 보고를 해석하는 모델에게 업로드·파일 쓰기·외부 전송 도구를 주지 않아요([docs/architecture.md](docs/architecture.md)의 의존관계 규칙).
- 유료 LLM 실행(`--report-mode responses --allow-paid`)은 사용자가 승인한 사례·횟수·예산 안에서만 해요([docs/decisions.md](docs/decisions.md) DEC-07).
- `config/*.local.json`(OAuth 클라이언트·로그인 토큰·로컬 LLM 정책)은 읽거나 출력하거나 커밋하지 않아요.
