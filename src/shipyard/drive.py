"""실행 결과를 팀 구글 드라이브 폴더의 runs/에 올린다. 보드(board/index.html)가 이 파일을 읽어 실험 결과와 실행 구간을 보여 준다.

저장소에 적은 변경 파일을 board.json에 행 단위로 반영하는 일(board-sync)도 여기서 한다.

실행이 끝난 뒤 CLI(upload-drive, experiment, board-sync)가 부른다. 모델 도구나 실행 경로(controller·simulator)에서는 쓰지 않는다.
"""

import csv
import json
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path

from .history import outcomes_from_trace

SCOPES = ['https://www.googleapis.com/auth/drive']
API = 'https://www.googleapis.com/drive/v3/files'
UPLOAD = 'https://www.googleapis.com/upload/drive/v3/files'
FOLDER_TYPE = 'application/vnd.google-apps.folder'
ALL_DRIVES = {'supportsAllDrives': 'true', 'includeItemsFromAllDrives': 'true'}
# 드라이브 검색식에 그대로 들어가므로 따옴표·공백이 없는 이름만 받는다
NAME = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,127}')
# 실행 기록을 넘어서는 값(로컬 정책·패키지 목록·LLM 비용·토큰)과 로컬 절대 경로가 든 값(command·argv)은 올리지 않는다.
# report_adapter는 에이전트 구조·프롬프트 버전·호출 상한뿐이라 올린다(X01 팔 구분).
MANIFEST_KEYS = ('case_id', 'run_id', 'report_mode', 'started_at', 'finished_at', 'source_sha256', 'report_adapter')


def report_steps(trace: list[dict]) -> list[dict]:
    """보고마다 원문 → 조회한 근거·인용 조항 ID → 판정 → 제한 → 직후 재계획 → 유사 사례를 한 행으로 줄인다.
    조항 본문·모델 요청과 응답·사용량은 넣지 않는다."""
    results = [row for row in trace if row['stage'] == 'REPORT_RESULT']
    plans = [row for row in trace if row['stage'] == 'PLAN']
    applied = {row['data']['plan_id'] for row in trace if row['stage'] == 'APPLY' and row.get('outcome') == 'APPLIED'}
    steps = []
    for row, outcome in zip(results, outcomes_from_trace(trace, {'jobs': []})):
        adapter = row['data']['trace']
        plan = next((p for p in plans if p['seq'] > row['seq']), None)
        solver = plan['data']['plan']['solver_result'] if plan else None
        steps.append({
            'report_id': outcome['report_id'], 'tick': outcome['received_tick'], 'text': outcome['text'],
            'status': outcome['adapter_status'], 'event_kind': outcome['event_kind'], 'event_outcome': outcome['event_outcome'],
            'evidence_ids': [i for s in adapter if s['step'] == 'LOOKUP' for i in s.get('evidence_ids', [])],
            'rule_refs': outcome['rule_refs'],
            'opened': [r['restriction_id'] for r in outcome['restrictions'] if r['opened_by_this_report']],
            'released': [r['restriction_id'] for r in outcome['restrictions'] if r['released_by_this_report']],
            'replan': solver and {'tick': plan['tick'], 'status': plan['outcome'],
                                  'applied': plan['data']['plan']['plan_id'] in applied,
                                  'objectives': {s['name']: s['objective'] for s in solver['stages']}},
            'similar': [{'id': m['id'], 'score': m['score']} for s in adapter if s['step'] == 'SIMILAR_REPORTS' for m in s['matches']],
        })
    return steps


def build_run_payload(run_dir: Path, label: str) -> dict:
    read = lambda name: json.loads((run_dir / name).read_text(encoding='utf-8'))
    manifest = read('manifest.json')
    with (run_dir / 'execution.csv').open(encoding='utf-8', newline='') as file:
        execution = list(csv.DictReader(file))
    evaluation = read('evaluation.json') if (run_dir / 'evaluation.json').exists() else None
    if evaluation:
        evaluation.pop('evaluation_provenance', None)  # 채점 명령과 입력 파일의 로컬 절대 경로
    trace = (run_dir / 'trace.jsonl').read_text(encoding='utf-8').splitlines() if (run_dir / 'trace.jsonl').exists() else []
    history = manifest.get('history')
    retrieval = (history or {}).get('retrieval') or {}
    payload = {
        'schema': 'shipyard-board-run/1',
        'label': label,
        'uploaded_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'manifest': {key: manifest.get(key) for key in MANIFEST_KEYS},
        'summary': read('summary.json'),
        'evaluation': evaluation,
        'execution': execution,
        'reports': report_steps([json.loads(line) for line in trace if line.strip()]),
        'history': history and {'recorded_outcomes': history.get('recorded_outcomes'),
                                'eligible_outcomes': retrieval.get('eligible_outcomes'),
                                'stored_by_resolution': retrieval.get('stored_by_resolution')},
    }
    # 위에서 고른 값에 로컬 경로가 섞여 들어와도 공개될 수 있는 보드로는 보내지 않는다
    if len(str(Path.home())) > 1 and json.dumps(str(Path.home()), ensure_ascii=False)[1:-1] in json.dumps(payload, ensure_ascii=False):
        raise ValueError('올릴 내용에 이 컴퓨터의 홈 경로가 들어 있어 올리지 않아요. drive.build_run_payload에서 그 값을 빼 주세요.')
    return payload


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


def apply_board_changes(board: dict, changes: dict, known) -> list[dict]:
    """board를 그 자리에서 고치고 실제로 달라진 행의 전후를 돌려준다. 있는 id는 준 필드만 덮어쓰고, 없는 id는 새 행이 된다. 삭제는 없다."""
    collections = changes.get('collections') if isinstance(changes, dict) else None
    if not isinstance(collections, dict) or not collections:
        raise ValueError('변경 파일은 {"collections": {"묶음": {"id": {"필드": 값}}}} 모양이어야 해요.')
    diff = []
    for kind, rows in collections.items():
        if kind not in known:
            raise ValueError(f'모르는 묶음이에요: {kind!r}. board/seed.json에 있는 묶음만 고칠 수 있어요: {", ".join(sorted(known))}')
        if not isinstance(rows, dict) or not all(row_id.strip() and isinstance(fields, dict) for row_id, fields in rows.items()):
            raise ValueError(f'{kind} 아래에는 비어 있지 않은 id와 {{"필드": 값}} 사전이 와야 해요.')
        target = board.setdefault('collections', {}).setdefault(kind, {})
        for row_id, fields in rows.items():
            before = target.get(row_id)
            after = {**(before or {}), **fields}
            if after != before:
                target[row_id] = after
                diff.append({'collection': kind, 'id': row_id, 'before': before, 'after': after,
                             'fields': sorted(key for key in fields if before is None or key not in before or before[key] != fields[key])})
    return diff


def sync_board(changes: dict, folder_id: str, *, known, apply: bool = False,
               client_secret: Path, token_path: Path, session=None) -> dict:
    """변경 파일을 팀 드라이브의 board.json에 행 단위로 반영한다. apply가 아니면 바뀔 행만 돌려주고 쓰지 않는다."""
    if not NAME.fullmatch(folder_id):
        raise ValueError(f'드라이브 폴더 ID 형식이 아니에요: {folder_id!r}')
    apply_board_changes({}, changes, known)  # 형식 오류는 로그인·네트워크 전에 거른다
    session = session or authorized_session(client_secret, token_path, interactive=False)
    file_id = _find(session, f"'{folder_id}' in parents and name='board.json' and trashed=false")
    if file_id is None:
        raise ValueError('드라이브 폴더에 board.json이 없어요. 보드 화면에서 ‘시작 데이터 넣기’를 먼저 해 주세요.')

    def get(**params):
        response = session.get(f'{API}/{file_id}', params={**params, 'supportsAllDrives': 'true'})
        response.raise_for_status()
        return response.json()

    # shortcut: 드라이브는 조건부 저장이 없어, 쓰기 직전에 버전을 확인하고 바뀌었으면 한 번만 다시 읽는다(board/index.html의 save와 같은 한계). 같은 순간 저장이 겹치면 한쪽이 덮일 수 있다. 팀이 커지면 구글 시트나 DB로 옮긴다.
    for retry in (False, True):
        seen = get(fields='version')['version']
        board = get(alt='media')
        diff = apply_board_changes(board, changes, known)
        if not apply or not diff:
            return {'applied': False, 'changes': diff}
        if retry or get(fields='version')['version'] == seen:
            break
    response = session.patch(f'{UPLOAD}/{file_id}', params={'uploadType': 'media', 'fields': 'version', 'supportsAllDrives': 'true'},
                             data=json.dumps(board, ensure_ascii=False).encode('utf-8'), headers={'Content-Type': 'application/json'})
    response.raise_for_status()
    return {'applied': True, 'version': response.json()['version'], 'changes': diff}
