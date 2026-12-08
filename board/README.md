# 프로젝트 보드

구현 명세, 처리 흐름, 실험 결과, 결정 사항, 할 일을 팀이 함께 보고 고치는 웹 페이지예요. 페이지는 GitHub Pages에 올라가고, **데이터는 팀 구글 드라이브 폴더**에 있어요.

- 보드에서 고친 내용은 드라이브의 `board.json`에 저장돼요. 다른 사람 화면에는 30초 안에 반영돼요.
- 실험 결과는 Python 명령으로 드라이브의 `runs/` 폴더에 올리면 보드의 ‘실험 비교’와 ‘처리 흐름’ 타임라인에 나타나요.
- 드라이브 폴더를 공유받은 구글 계정만 데이터를 볼 수 있어요. 페이지 주소를 알아도 로그인 없이는 데이터가 보이지 않아요.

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
2. 폴더를 열었을 때 주소 `https://drive.google.com/drive/folders/여기가_폴더_ID`의 마지막 부분을 `board/index.html`의 `CONFIG.folderId`에 넣어요.

### 3. GitHub Pages (한 사람만)

1. 저장소 **Settings → Pages → Source**를 **GitHub Actions**로 바꿔요.
2. `CONFIG`를 채운 `board/index.html`을 main에 푸시하면 자동으로 배포돼요.
3. 주소: `https://yumsj0626-afk.github.io/shipyard-welding-automation/`

처음 열고 로그인하면 “드라이브 폴더가 비어 있어요”가 나와요. **시작 데이터 넣기**를 누르면 지금까지 정리한 내용(`seed.json`)이 폴더에 `board.json`으로 들어가요. 저장소가 공개라서 `seed.json`도 공개돼요. 이후에 보드에서 고친 내용은 드라이브에만 있어요.

## 실험 결과 올리기

```sh
uv sync --locked --extra drive
export SHIPYARD_DRIVE_FOLDER=폴더_ID
uv run --locked python -m shipyard run --case D01 --output outputs/D01-3
uv run --locked python evaluation/score.py --run-dir outputs/D01-3 --oracle evaluation/dev/D01/oracle.json --truth evaluation/dev/D01/truth.jsonl
uv run --locked --extra drive python -m shipyard upload-drive --run-dir outputs/D01-3
```

- 처음 올릴 때 브라우저가 열리고 구글 로그인을 해요. 로그인 정보는 `config/drive-token.local.json`에 저장되고 Git에는 올라가지 않아요.
- 올라가는 것은 `summary.json`, `evaluation.json`, `execution.csv`, 그리고 `manifest.json`의 실행 정보 일부예요. LLM 정책·사용량·패키지 목록은 올리지 않아요.
- 보드에 보이는 이름은 실행 폴더 이름이에요. 바꾸려면 `--label D01-reworded-1`처럼 줘요. 영문·숫자·`_.-`만 쓸 수 있어요.
- 같은 이름이 이미 있으면 덮어쓰지 않고 멈춰요. 잘못 올렸다면 드라이브 `runs/` 폴더에서 파일을 지우면 보드에서도 사라져요.
- 채점 전에 올리면 ‘개발 수락’이 ‘미채점’으로 보여요.
- 업로드는 사람이 실행이 끝난 뒤 부르는 명령이에요. 모델에게 도구로 주지 않아요([아키텍처](../docs/architecture.md)의 모델 권한 원칙).

## 알아 둘 점

- 두 사람이 **같은 순간** 저장하면 한쪽 변경이 덮일 수 있어요. 저장 직전에 최신본을 다시 읽어 그 행만 바꾸기 때문에 보통은 문제가 없지만, 팀이 커지면 구글 시트나 DB로 옮기는 걸 검토해요.
- 로그인은 1시간쯤 지나면 만료돼요. 그러면 다시 로그인하라는 안내가 나와요.
- Python으로 올린 실행은 보드에서 고칠 수 없어요. ‘작업 재개시간’은 지표 정의가 확정되지 않아 비워 둬요.
- 내 컴퓨터에서 먼저 확인하려면 `board/`에서 `python3 -m http.server 8000`을 실행하고 `http://localhost:8000`을 열어요.
