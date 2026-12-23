# 프로젝트 보드

구현 명세, 처리 흐름, 실험 결과, 결정 사항, 할 일을 팀이 함께 보고 고치는 웹 페이지예요. 페이지는 GitHub Pages에 올라가고, **데이터는 팀 구글 드라이브 폴더**에 있어요.

- 보드에서 고친 내용은 드라이브의 `board.json`에 저장돼요. 다른 사람 화면에는 30초 안에 반영돼요.
- 실험 결과는 Python 명령으로 드라이브의 `runs/` 폴더에 올리면 보드의 ‘실험 비교’와 ‘처리 흐름’ 타임라인·단계별 기록에 나타나요.
- 기본은 드라이브 폴더를 공유받은 구글 계정만 볼 수 있어요. 아래 ‘공개 보기’를 켜면 누구나 로그인 없이 볼 수 있고, 고치는 건 여전히 로그인한 사람만 해요.

## 처음 한 번 하는 설정

### 1. Google Cloud 프로젝트 (한 사람만)

1. [Google Cloud 콘솔](https://console.cloud.google.com/)에서 새 프로젝트를 만들어요.
2. **API 및 서비스 → 라이브러리**에서 **Google Drive API**를 사용 설정해요.
3. **OAuth 동의 화면**을 만들어요.
   - 사용자 유형: 외부
   - 게시 상태: **테스트**로 둬요. 공개 앱 심사를 받지 않아도 돼요.
   - 테스트 사용자: 팀원 구글 계정을 모두 추가해요. 여기 없는 계정은 로그인할 수 없어요.
4. **사용자 인증 정보 → OAuth 클라이언트 ID**를 두 개 만들어요.

| 종류 | 설정 | 어디에 쓰나 |
| --- | --- | --- |
| 웹 애플리케이션 | 승인된 자바스크립트 원본: `https://yumsj0626-afk.github.io`, `http://localhost:8000` | 클라이언트 ID를 `board/index.html`의 `CONFIG.clientId`에 넣어요 |
| 데스크톱 앱 | 없음 | JSON을 내려받아 `config/drive-client.local.json`으로 저장해요. Git에는 올라가지 않아요. 팀원에게는 메신저로 따로 전달해요 |

로그인할 때 “Google에서 확인하지 않은 앱” 화면이 나오면 **계속**을 누르면 돼요. 테스트 모드라서 나오는 화면이에요. 보드는 다른 사람이 올린 결과 파일까지 읽어야 해서 **드라이브 전체 권한**을 요청해요.

### 2. 드라이브 폴더 (한 사람만)

1. 구글 드라이브에 폴더를 하나 만들고 팀원에게 **편집자**로 공유해요.
2. 폴더를 열었을 때 주소 `https://drive.google.com/drive/folders/여기가_폴더_ID`의 마지막 부분을 `board/index.html`의 `CONFIG.folderId`에 넣어요. CLI 업로드도 같은 폴더를 쓰도록 `config/drive.json`의 `folder_id`도 같은 값으로 바꿔요.

### 3. GitHub Pages (한 사람만)

1. 저장소 **Settings → Pages → Source**를 **GitHub Actions**로 바꿔요.
2. `CONFIG`를 채운 `board/index.html`을 main에 푸시하면 자동으로 배포돼요.
3. 주소: `https://yumsj0626-afk.github.io/shipyard-welding-automation/`

처음 열고 로그인하면 “드라이브 폴더가 비어 있어요”가 나와요. **시작 데이터 넣기**를 누르면 지금까지 정리한 내용(`seed.json`)이 폴더에 `board.json`으로 들어가요. 저장소가 공개라서 `seed.json`도 공개돼요. 이후에 보드에서 고친 내용은 드라이브에만 있어요.

### 4. 공개 보기 (선택, 한 사람만)

로그인 없이 누구나 보게 하려면 두 가지를 해요.

1. Google Cloud **사용자 인증 정보 → 사용자 인증 정보 만들기 → API 키**를 만들어요. 만든 키의 설정에서
   - **API 제한사항**: Google Drive API만 고르고
   - **애플리케이션 제한사항**: 웹사이트, `https://yumsj0626-afk.github.io/*`와 `http://localhost:8000/*`
   로 제한한 뒤 키를 `board/index.html`의 `CONFIG.apiKey`에 넣어요. 이렇게 제한한 키는 공개 페이지에 넣어도 돼요.
2. 드라이브 폴더 공유를 **“링크가 있는 모든 사용자: 뷰어”**로 바꿔요. 팀원은 계속 편집자로 둬요.

공개하면 실험 결과뿐 아니라 **할 일, 담당자, 회의록, 결정 메모도 모두 공개**돼요. 폴더 ID가 공개 저장소에 있어서 드라이브 폴더 자체도 누구나 열 수 있어요. 공개하기 싫은 내용은 보드와 그 폴더에 두지 마세요.

## X01 본 실험 조회

[실험 비교](https://yumsj0626-afk.github.io/shipyard-welding-automation/#experiments)에서 **X01 본 실험**을 열고 사례를 선택하면 단일 B3와 역할 분리 C의 회차별 판정을 볼 수 있어요. 실행 이름을 누르면 해당 실행의 타임라인과 단계별 기록이 열려요. 같은 회차 번호는 표시 순서이며 통계적으로 짝지은 표본을 뜻하지 않아요.

2026-12-23에 올린 `runs/x01-main.json`은 각 실행을 `build_run_payload`로 변환해 `shipyard-board-x01/1`의 `runs` 배열에 넣은 파일이에요. 기존 실행 파일과 구분하고 480건을 한 번에 읽어요. 원본과 집계표가 있는 환경에서 아래 명령으로 다시 만들 수 있어요. 새 파일만 생성하고 업로드나 유료 호출은 하지 않아요.

```sh
uv run --locked python evaluation/export_x01_board.py outputs/x01-main.json
```

같은 480회를 개별 파일로 중복해서 올리지 마세요. 이 묶음은 보드의 편집용 `board.json`과 별개예요.

## 실험 결과 올리기

### 처음 한 번: 로그인

```sh
uv sync --locked --extra drive
uv run --locked --extra drive python -m shipyard upload-drive --run-dir outputs/live-D01-approved-20261120
```

브라우저가 열리고 구글 로그인을 해요. 로그인 정보는 `config/drive-token.local.json`에 저장되고 Git에는 올라가지 않아요. 이후로는 자동으로 올라가요.

### 평소: 실행하면 자동으로 올라가요

```sh
uv run --locked --extra drive python -m shipyard experiment --case D01 --output outputs/D01-3
```

`experiment`는 **실행 → 독립 채점 → 보드 업로드**를 한 번에 해요. 저장소의 [AGENTS.md](../AGENTS.md)에 이 규칙을 적어 두어서, 이 저장소에서 일하는 코딩 에이전트(Codex, Claude Code)도 실험을 돌리면 같은 명령을 써요.

- 폴더 ID는 `config/drive.json`에서 읽어요. 다른 폴더에 올리려면 `--folder`나 환경 변수 `SHIPYARD_DRIVE_FOLDER`를 줘요.
- 로그인 정보가 없거나 만료됐으면 브라우저를 띄워 멈추지 않고 업로드만 건너뛰어요. 실행·채점 결과는 로컬에 남고, 출력의 `upload.skipped`에 이유가 나와요. 그때는 위 ‘처음 한 번’ 명령으로 다시 로그인해요.
- 시험 삼아 돌릴 때는 `--no-upload`를 붙여요.
- 이미 돌린 실행만 따로 올릴 때는 `upload-drive --run-dir …`를 써요.
- 올라가는 것은 `summary.json`, `evaluation.json`(채점 명령·입력 경로 제외), `execution.csv`, `manifest.json`의 실행 정보 일부와 과거 기록 재사용 건수, 그리고 `trace.jsonl`에서 추린 보고별 기록(원문, 조회한 근거 ID, 인용 조항 ID, 판정, 만들고 푼 제한, 직후 재계획의 상태와 목적값, 참고한 앞선 기록 ID와 유사도)이에요. 에이전트 구조·프롬프트 버전·호출 상한과 보고 수·호출 수도 올려요. LLM 정책·비용·토큰 사용량·프롬프트 본문·조항 본문·패키지 목록·실행 명령은 올리지 않고, 이 컴퓨터의 홈 경로가 섞여 있으면 올리지 않고 멈춰요.
- 보드에 보이는 이름은 실행 폴더 이름이에요. 바꾸려면 `--label D01-reworded-1`처럼 줘요. 영문·숫자·`_.-`만 쓸 수 있어요.
- 같은 이름이 이미 있으면 덮어쓰지 않고 멈춰요. 잘못 올렸다면 드라이브 `runs/` 폴더에서 파일을 지우면 보드에서도 사라져요.
- 채점 전에 올리면 ‘개발 수락’이 ‘미채점’으로 보여요.
- 업로드는 실행이 끝난 뒤 CLI가 하는 일이에요. 보고를 해석하는 모델에게 도구로 주지 않아요([아키텍처](../docs/architecture.md)의 모델 권한 원칙).
- OAuth 동의 화면이 **테스트** 상태면 Google이 로그인 정보를 7일 정도 뒤에 만료시키는 것으로 안내하고 있어요. 그러면 자동 업로드가 건너뛰어지니, 일주일에 한 번쯤 ‘처음 한 번’ 명령으로 다시 로그인해요.

## 보드 행을 명령으로 고치기

할 일·결정·명세 같은 행은 보드 화면에서 고쳐도 되고, 변경 내용을 JSON 파일로 적어 `board-sync`로 반영해도 돼요. 모델은 쓰지 않고 파일에 적은 그대로 반영해요.

```json
{"collections": {"tasks": {"T08": {"status": "완료"}}, "decisions": {"OPEN-01": {"status": "닫힘"}}}}
```

```sh
uv run --locked --extra drive python -m shipyard board-sync --changes board/changes/t08-done.json
uv run --locked --extra drive python -m shipyard board-sync --changes board/changes/t08-done.json --apply
```

- 첫 명령은 미리 보기예요. 바뀔 행의 전(`before`)·후(`after`)만 출력하고 드라이브에는 쓰지 않아요. `--apply`를 붙여야 실제로 써요.
- 있는 id면 적은 필드만 덮어쓰고, 없는 id면 새 행으로 추가해요. 행 삭제는 지원하지 않아요. 보드 화면에서 지워요.
- 묶음 이름은 `seed.json`의 `collections`에 있는 것만 받아요(`tasks`, `decisions`, `spec` 등). 필드 이름은 검사하지 않으니 미리 보기에서 확인해요.
- 쓰기 직전에 드라이브의 최신 `board.json`을 다시 확인하고 그 행만 바꿔요. 그 사이에 다른 사람이 저장했으면 한 번 다시 읽어 적용해요.
- 로그인 정보가 없거나 만료됐으면 브라우저를 띄우지 않고 이유를 출력한 뒤 종료 코드 2로 끝나요. ‘처음 한 번: 로그인’ 명령으로 로그인한 뒤 다시 실행해요.

## 알아 둘 점

- 두 사람이 **같은 순간** 저장하면 한쪽 변경이 덮일 수 있어요. 저장 직전에 최신본을 다시 읽어 그 행만 바꾸기 때문에 보통은 문제가 없지만, 팀이 커지면 구글 시트나 DB로 옮기는 걸 검토해요.
- 로그인은 1시간쯤 지나면 만료돼요. 그러면 다시 로그인하라는 안내가 나와요.
- Python으로 올린 실행은 보드에서 고칠 수 없어요. ‘작업 재개시간’은 지표 정의가 확정되지 않아 비워 둬요.
- 내 컴퓨터에서 먼저 확인하려면 `board/`에서 `python3 -m http.server 8000`을 실행하고 `http://localhost:8000`을 열어요.
