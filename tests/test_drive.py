import json
from pathlib import Path

import pytest

from shipyard.drive import build_run_payload, sync_board, upload_run


HOME_PATH = '/Users/someone/repo'
# 보고 하나: 유사 사례 → 모델(프롬프트·조항 본문·사용량) → 근거 조회 → 조항 인용, 그 뒤 사건·제한·재계획
TRACE = [
    {'seq': 1, 'tick': 0, 'stage': 'PLAN', 'outcome': 'OPTIMAL', 'data': {'plan': {'solver_result': {'stages': [{'name': 'weighted_tardiness', 'objective': 9}]}}}},
    {'seq': 2, 'tick': 0, 'stage': 'EVENT', 'outcome': 'APPLIED',
     'data': {'event': {'event_id': 'E-fitup-W17', 'kind': 'FITUP_FAILED', 'evidence_ids': ['EV-fitup-W17'], 'target': {'scope': 'JOB', 'job_id': 'W17'}}}},
    {'seq': 3, 'tick': 0, 'stage': 'RESTRICTION', 'outcome': 'ACTIVE',
     'data': {'restriction': {'restriction_id': 'R-W17', 'kind': 'FITUP_HOLD', 'opened_event_id': 'E-fitup-W17', 'opened_tick': 0,
                              'released_event_id': None, 'released_tick': None, 'status': 'ACTIVE'}}},
    {'seq': 4, 'tick': 0, 'stage': 'REPORT_RESULT', 'outcome': 'READY',
     'data': {'status': 'READY', 'reason_codes': [], 'model_calls': 2,
              'received_report': {'report': {'report_id': 'E-fitup-W17', 'received_tick': 0, 'text': 'W17 취부 NG입니다.'}},
              'trace': [{'step': 'SIMILAR_REPORTS', 'matches': [{'id': 'run-d01:E-fitup-W17', 'score': 0.55, 'text': 'SECRET-PAST-TEXT'}]},
                        {'step': 'MODEL', 'request': {'instructions': 'SECRET-PROMPT', 'rules': [{'text': 'SECRET-RULE-TEXT'}]},
                         'provider': {'input_tokens': 1807, 'estimated_generation_micro_usd': 207}},
                        {'step': 'LOOKUP', 'evidence_ids': ['EV-fitup-W17'], 'rule_refs': ['KR-1', 'KR-2']},
                        {'step': 'RULE_CITATIONS', 'rule_refs': ['KR-1']}]}},
    {'seq': 5, 'tick': 0, 'stage': 'PLAN', 'outcome': 'OPTIMAL',
     'data': {'plan': {'plan_id': 'plan:1', 'solver_result': {'stages': [{'name': 'weighted_tardiness', 'objective': 0}, {'name': 'robot_changes', 'objective': 1}]}}}},
    {'seq': 6, 'tick': 0, 'stage': 'APPLY', 'outcome': 'APPLIED', 'data': {'plan_id': 'plan:1'}},
]


def make_run(tmp_path, *, evaluation=True):
    run = tmp_path / 'D01-x'
    run.mkdir()
    (run / 'manifest.json').write_text(json.dumps({'case_id': 'D01', 'report_mode': 'fake', 'started_at': '2026-12-01T00:00:00+00:00',
                                                   'llm': {'project': 'SECRET-PROJECT'}, 'packages': ['x'], 'policy': {'name': 'SECRET-POLICY'},
                                                   'command': f'uv run python -m shipyard run --rule-topics {HOME_PATH}/config/rule-topics.json',
                                                   'argv': [f'{HOME_PATH}/src/shipyard/__main__.py'],
                                                   'report_adapter': {'prompt_version': 'report-v3', 'max_model_calls': 2, 'max_lookups': 1},
                                                   'history': {'store': 'h.sqlite3', 'recorded_outcomes': 1, 'recording_error': None,
                                                               'retrieval': {'eligible_outcomes': 3, 'stored_by_resolution': {'RESOLVED': 3},
                                                                             'chat_model': 'SECRET-MODEL'}}}))
    (run / 'summary.json').write_text(json.dumps({'termination': 'COMPLETED', 'completed_jobs': ['W17'],
                                                  'reports': {'count': 1, 'statuses': {'READY': 1}, 'model_calls': 2, 'lookups': 1}}))
    (run / 'execution.csv').write_text('job_id,robot_id,phase,start_tick,end_tick,to_zone_id,zone_id\nW19,R1,WELD,2,5,C,C\n')
    (run / 'trace.jsonl').write_text(''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in TRACE), encoding='utf-8')
    if evaluation:
        (run / 'evaluation.json').write_text(json.dumps({'acceptance_passed': True, 'events': [],
                                                         'evaluation_provenance': {'evaluator_path': f'{HOME_PATH}/evaluation/score.py'}}))
    return run


class FakeResponse:
    def __init__(self, body): self.body = body
    def raise_for_status(self): pass
    def json(self): return self.body


class FakeSession:
    def __init__(self, existing):
        self.existing, self.posts = existing, []
    def get(self, url, params):
        hit = any(name in params['q'] for name in self.existing)
        return FakeResponse({'files': [{'id': 'found'}] if hit else []})
    def post(self, url, **kwargs):
        self.posts.append((url, kwargs))
        return FakeResponse({'id': f'new{len(self.posts)}'})


def upload(run, session, **kwargs):
    return upload_run(run, 'folder123', client_secret=run / 'none', token_path=run / 'none', session=session, **kwargs)


def test_payload_keeps_only_run_facts(tmp_path):
    payload = build_run_payload(make_run(tmp_path), 'D01-x')
    assert payload['manifest']['case_id'] == 'D01' and 'llm' not in payload['manifest']
    assert 'SECRET-PROJECT' not in json.dumps(payload)
    assert payload['execution'] == [{'job_id': 'W19', 'robot_id': 'R1', 'phase': 'WELD', 'start_tick': '2', 'end_tick': '5',
                                     'to_zone_id': 'C', 'zone_id': 'C'}]
    assert payload['evaluation'] == {'acceptance_passed': True, 'events': []}


def test_payload_summarizes_each_report_without_paths_rule_text_policy_or_usage(tmp_path):
    payload = build_run_payload(make_run(tmp_path), 'D01-x')
    assert payload['reports'] == [{
        'report_id': 'E-fitup-W17', 'tick': 0, 'text': 'W17 취부 NG입니다.', 'status': 'READY',
        'event_kind': 'FITUP_FAILED', 'event_outcome': 'APPLIED', 'evidence_ids': ['EV-fitup-W17'], 'rule_refs': ['KR-1'],
        'opened': ['R-W17'], 'released': [],
        'replan': {'tick': 0, 'status': 'OPTIMAL', 'applied': True, 'objectives': {'weighted_tardiness': 0, 'robot_changes': 1}},
        'similar': [{'id': 'run-d01:E-fitup-W17', 'score': 0.55}]}]
    assert payload['history'] == {'recorded_outcomes': 1, 'eligible_outcomes': 3, 'stored_by_resolution': {'RESOLVED': 3}}
    assert 'command' not in payload['manifest'] and 'argv' not in payload['manifest']
    # 에이전트 구조·호출 상한과 보고 수·호출 수는 X01 팔 구분용으로 올리고, 비용·토큰은 올리지 않는다
    assert payload['manifest']['report_adapter']['max_model_calls'] == 2 and payload['summary']['reports']['model_calls'] == 2
    text = json.dumps(payload, ensure_ascii=False)
    for leaked in ('/Users/', HOME_PATH, 'SECRET-PROMPT', 'SECRET-RULE-TEXT', 'SECRET-PAST-TEXT', 'SECRET-POLICY', 'SECRET-MODEL',
                   'micro_usd', 'input_tokens'):
        assert leaked not in text


def test_a_replan_that_was_not_applied_is_marked(tmp_path):
    run = make_run(tmp_path)
    (run / 'trace.jsonl').write_text(''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in TRACE[:-1]), encoding='utf-8')
    assert build_run_payload(run, 'D01-x')['reports'][0]['replan']['applied'] is False


def test_payload_from_an_old_run_without_trace_or_history_still_builds(tmp_path):
    run = make_run(tmp_path)
    (run / 'trace.jsonl').unlink()
    manifest = json.loads((run / 'manifest.json').read_text())
    del manifest['history']
    (run / 'manifest.json').write_text(json.dumps(manifest))
    payload = build_run_payload(run, 'D01-x')
    assert payload['reports'] == [] and payload['history'] is None


def test_payload_refuses_any_value_holding_this_machines_home_path(tmp_path, monkeypatch):
    run = make_run(tmp_path)
    monkeypatch.setattr(Path, 'home', classmethod(lambda cls: tmp_path))  # Windows는 HOME이 아니라 USERPROFILE을 본다
    (run / 'summary.json').write_text(json.dumps({'termination': 'COMPLETED', 'note': str(run / 'run.sqlite3')}))
    with pytest.raises(ValueError, match='홈 경로'):
        build_run_payload(run, 'D01-x')


def test_payload_without_scoring_marks_evaluation_missing(tmp_path):
    assert build_run_payload(make_run(tmp_path, evaluation=False), 'D01-x')['evaluation'] is None


def test_upload_creates_runs_folder_then_file(tmp_path):
    session = FakeSession(existing=[])
    result = upload(make_run(tmp_path), session)
    (folder_url, folder), (file_url, file) = session.posts
    assert folder['json'] == {'name': 'runs', 'mimeType': 'application/vnd.google-apps.folder', 'parents': ['folder123']}
    body = file['data'].decode()
    assert '"name": "D01-x.json"' in body and '"parents": ["new1"]' in body and '"schema": "shipyard-board-run/1"' in body
    assert result == {'uploaded': 'runs/D01-x.json', 'file_id': 'new2'}


def test_upload_refuses_to_overwrite(tmp_path):
    session = FakeSession(existing=["name='runs'", "name='D01-x.json'"])
    with pytest.raises(ValueError, match='이미 있어요'):
        upload(make_run(tmp_path), session)
    assert session.posts == []


@pytest.mark.parametrize('label', ["it's", 'a b', '한글'])
def test_upload_rejects_names_that_break_drive_queries(tmp_path, label):
    with pytest.raises(ValueError):
        upload(make_run(tmp_path), FakeSession([]), label=label)


class FakeBoard:
    """board.json 하나만 있는 드라이브 폴더. concurrent를 주면 다음 본문 읽기 직후 다른 사람이 저장한 것처럼 바뀐다."""
    def __init__(self, board, concurrent=None):
        self.board, self.concurrent, self.version, self.patches = board, concurrent, 7, []
    def get(self, url, params):
        if 'q' in params:
            return FakeResponse({'files': [] if self.board is None else [{'id': 'b1'}]})
        if params.get('alt') != 'media':
            return FakeResponse({'version': str(self.version)})
        body = json.loads(json.dumps(self.board))
        if self.concurrent:
            self.board, self.concurrent, self.version = self.concurrent, None, self.version + 1
        return FakeResponse(body)
    def patch(self, url, **kwargs):
        self.patches.append(json.loads(kwargs['data']))
        self.version += 1
        return FakeResponse({'version': str(self.version)})


KNOWN = {'tasks', 'decisions'}
BOARD = {'version': 1, 'collections': {'tasks': {'T01': {'title': '보드', 'status': '진행'}, 'T02': {'title': '채점', 'status': '대기'}},
                                       'decisions': {'OPEN-01': {'status': '열림'}}}}


def sync(changes, session, **kwargs):
    return sync_board(changes, 'folder123', known=KNOWN, client_secret=None, token_path=None, session=session, **kwargs)


def test_board_sync_overwrites_only_given_fields_and_adds_new_rows():
    session = FakeBoard(json.loads(json.dumps(BOARD)))
    result = sync({'collections': {'tasks': {'T01': {'status': '완료'}, 'T08': {'title': '새 일'}}}}, session, apply=True)
    (saved,) = session.patches
    assert saved['collections']['tasks'] == {'T01': {'title': '보드', 'status': '완료'}, 'T02': {'title': '채점', 'status': '대기'},
                                             'T08': {'title': '새 일'}}
    assert saved['collections']['decisions'] == BOARD['collections']['decisions'] and saved['version'] == 1
    assert result['applied'] and result['version'] == '8'
    assert result['changes'] == [
        {'collection': 'tasks', 'id': 'T01', 'before': {'title': '보드', 'status': '진행'}, 'after': {'title': '보드', 'status': '완료'}, 'fields': ['status']},
        {'collection': 'tasks', 'id': 'T08', 'before': None, 'after': {'title': '새 일'}, 'fields': ['title']}]


def test_board_sync_dry_run_reports_rows_and_never_writes():
    session = FakeBoard(json.loads(json.dumps(BOARD)))
    result = sync({'collections': {'decisions': {'OPEN-01': {'status': '닫힘'}}}}, session)
    assert session.patches == [] and session.board == BOARD
    assert result == {'applied': False, 'changes': [{'collection': 'decisions', 'id': 'OPEN-01', 'before': {'status': '열림'},
                                                     'after': {'status': '닫힘'}, 'fields': ['status']}]}


def test_board_sync_skips_the_write_when_nothing_changes():
    session = FakeBoard(json.loads(json.dumps(BOARD)))
    assert sync({'collections': {'tasks': {'T01': {'status': '진행'}}}}, session, apply=True) == {'applied': False, 'changes': []}
    assert session.patches == []


@pytest.mark.parametrize('changes', [{'collections': {'secrets': {'X': {'a': 1}}}}, {'collections': {}}, {'tasks': {}},
                                     {'collections': {'tasks': {'T01': '완료'}}}, {'collections': {'tasks': {' ': {'a': 1}}}}])
def test_board_sync_rejects_unknown_collections_and_bad_shapes_before_any_request(changes):
    with pytest.raises(ValueError):
        sync(changes, None, apply=True)  # 세션이 없어도 형식 오류가 먼저 난다


def test_board_sync_rereads_once_when_the_board_changed_after_reading():
    other = json.loads(json.dumps(BOARD))
    other['collections']['tasks']['T02']['status'] = '완료'  # 읽은 직후 다른 사람이 T02를 고쳤다
    session = FakeBoard(json.loads(json.dumps(BOARD)), concurrent=other)
    sync({'collections': {'tasks': {'T01': {'status': '완료'}}}}, session, apply=True)
    (saved,) = session.patches
    assert saved['collections']['tasks']['T01']['status'] == '완료' and saved['collections']['tasks']['T02']['status'] == '완료'


def test_board_sync_needs_an_existing_board():
    with pytest.raises(ValueError, match='board.json이 없어요'):
        sync({'collections': {'tasks': {'T01': {'status': '완료'}}}}, FakeBoard(None), apply=True)


def test_board_sync_cli_exits_2_with_a_reason_instead_of_opening_a_browser(tmp_path, capsys):
    from shipyard import cli
    changes = tmp_path / 'changes.json'
    changes.write_text(json.dumps({'collections': {'tasks': {'T01': {'status': '완료'}}}}))
    code = cli.main(['board-sync', '--changes', str(changes), '--apply', '--folder', 'folder123',
                     '--token', str(tmp_path / 'no-token.json'), '--client-secret', str(tmp_path / 'no-client.json')])
    assert code == 2 and 'RuntimeError' in capsys.readouterr().err


def test_experiment_runs_scores_and_never_waits_for_a_browser_login(tmp_path, capsys):
    from shipyard import cli
    out = tmp_path / 'D01-exp'
    code = cli.main(['experiment', '--case', 'D01', '--output', str(out), '--folder', 'folder123',
                     '--token', str(tmp_path / 'no-token.json'), '--client-secret', str(tmp_path / 'no-client.json')])
    result = json.loads(capsys.readouterr().out)
    assert code == 0 and result['run']['termination'] == 'COMPLETED'
    assert result['evaluation']['exit_code'] == 0 and (out / 'evaluation.json').exists()
    assert 'skipped' in result['upload']
