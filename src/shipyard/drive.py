"""실행 결과를 팀 구글 드라이브 폴더의 runs/에 올린다. 보드(board/index.html)가 이 파일을 읽어 실험 결과와 실행 구간을 보여 준다.

실행이 끝난 뒤 CLI(upload-drive, experiment)가 부른다. 모델 도구나 실행 경로(controller·simulator)에서는 쓰지 않는다.
"""

import csv
import json
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path

SCOPES = ['https://www.googleapis.com/auth/drive']
API = 'https://www.googleapis.com/drive/v3/files'
UPLOAD = 'https://www.googleapis.com/upload/drive/v3/files'
FOLDER_TYPE = 'application/vnd.google-apps.folder'
ALL_DRIVES = {'supportsAllDrives': 'true', 'includeItemsFromAllDrives': 'true'}
# 드라이브 검색식에 그대로 들어가므로 따옴표·공백이 없는 이름만 받는다
NAME = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,127}')
# 실행 기록을 넘어서는 값(로컬 정책·패키지 목록·LLM 사용량)은 올리지 않는다
MANIFEST_KEYS = ('case_id', 'run_id', 'report_mode', 'started_at', 'finished_at', 'source_sha256', 'command')


def build_run_payload(run_dir: Path, label: str) -> dict:
    read = lambda name: json.loads((run_dir / name).read_text(encoding='utf-8'))
    manifest = read('manifest.json')
    with (run_dir / 'execution.csv').open(encoding='utf-8', newline='') as file:
        execution = list(csv.DictReader(file))
    return {
        'schema': 'shipyard-board-run/1',
        'label': label,
        'uploaded_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'manifest': {key: manifest.get(key) for key in MANIFEST_KEYS},
        'summary': read('summary.json'),
        'evaluation': read('evaluation.json') if (run_dir / 'evaluation.json').exists() else None,
        'execution': execution,
    }


def default_folder(root: Path) -> str | None:
    """환경 변수가 있으면 그것을, 없으면 저장소의 config/drive.json 폴더 ID를 쓴다."""
    path = root / 'config/drive.json'
    return os.environ.get('SHIPYARD_DRIVE_FOLDER') or (json.loads(path.read_text(encoding='utf-8'))['folder_id'] if path.exists() else None)


def authorized_session(client_secret: Path, token_path: Path, interactive: bool = True):
    try:
        from google.auth.exceptions import RefreshError
        from google.auth.transport.requests import AuthorizedSession, Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
    except ImportError as error:
        raise RuntimeError('드라이브 업로드에는 추가 설치가 필요해요: uv sync --locked --extra drive') from error
    creds = Credentials.from_authorized_user_file(str(token_path), SCOPES) if token_path.exists() else None
    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
        except RefreshError:
            creds = None  # 취소되거나 만료된 로그인은 브라우저 로그인으로 다시 받는다
    if not creds or not creds.valid:
        if not interactive:  # 에이전트·자동 실행 중에는 브라우저를 띄워 멈추지 않는다
            raise RuntimeError('드라이브 로그인 정보가 없거나 만료됐어요. upload-drive 명령을 한 번 직접 실행해 브라우저로 로그인해 주세요.')
        if not client_secret.exists():
            raise OSError(f'OAuth 클라이언트 파일이 없어요: {client_secret} (board/README.md 참고)')
        creds = InstalledAppFlow.from_client_secrets_file(str(client_secret), SCOPES).run_local_server(port=0)
    token_path.parent.mkdir(parents=True, exist_ok=True)
    token_path.touch(mode=0o600, exist_ok=True)
    token_path.write_text(creds.to_json(), encoding='utf-8')
    return AuthorizedSession(creds)


def _find(session, query: str):
    response = session.get(API, params={'q': query, 'fields': 'files(id)', **ALL_DRIVES})
    response.raise_for_status()
    files = response.json()['files']
    return files[0]['id'] if files else None


def upload_run(run_dir: Path, folder_id: str, *, label: str | None = None,
               client_secret: Path, token_path: Path, session=None, interactive: bool = True) -> dict:
    label = label or run_dir.name
    if not NAME.fullmatch(label):
        raise ValueError(f'이름에는 영문·숫자·_.- 만 쓸 수 있어요: {label!r}. --label로 다른 이름을 주세요.')
    if not NAME.fullmatch(folder_id):
        raise ValueError(f'드라이브 폴더 ID 형식이 아니에요: {folder_id!r}')
    payload = build_run_payload(run_dir, label)
    session = session or authorized_session(client_secret, token_path, interactive)

    runs_id = _find(session, f"'{folder_id}' in parents and name='runs' and mimeType='{FOLDER_TYPE}' and trashed=false")
    if runs_id is None:
        response = session.post(API, params={'fields': 'id', 'supportsAllDrives': 'true'},
                                json={'name': 'runs', 'mimeType': FOLDER_TYPE, 'parents': [folder_id]})
        response.raise_for_status()
        runs_id = response.json()['id']
    name = f'{label}.json'
    if _find(session, f"'{runs_id}' in parents and name='{name}' and trashed=false"):
        raise ValueError(f'드라이브 runs 폴더에 {name}이 이미 있어요. 덮어쓰지 않아요. --label로 다른 이름을 주세요.')

    boundary = f'shipyard-{uuid.uuid4().hex}'
    meta = {'name': name, 'mimeType': 'application/json', 'parents': [runs_id]}
    body = (f'--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{json.dumps(meta)}\r\n'
            f'--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{json.dumps(payload, ensure_ascii=False)}\r\n'
            f'--{boundary}--\r\n').encode('utf-8')
    response = session.post(UPLOAD, params={'uploadType': 'multipart', 'fields': 'id', 'supportsAllDrives': 'true'},
                            data=body, headers={'Content-Type': f'multipart/related; boundary={boundary}'})
    response.raise_for_status()
    return {'uploaded': f'runs/{name}', 'file_id': response.json()['id']}
