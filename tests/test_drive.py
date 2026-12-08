import json

import pytest

from shipyard.drive import build_run_payload, upload_run


def make_run(tmp_path, *, evaluation=True):
    run = tmp_path / 'D01-x'
    run.mkdir()
    (run / 'manifest.json').write_text(json.dumps({'case_id': 'D01', 'report_mode': 'fake', 'started_at': '2026-12-01T00:00:00+00:00',
                                                   'llm': {'project': 'SECRET-PROJECT'}, 'packages': ['x']}))
    (run / 'summary.json').write_text(json.dumps({'termination': 'COMPLETED', 'completed_jobs': ['W17']}))
    (run / 'execution.csv').write_text('job_id,robot_id,phase,start_tick,end_tick,to_zone_id,zone_id\nW19,R1,WELD,2,5,C,C\n')
    if evaluation:
        (run / 'evaluation.json').write_text(json.dumps({'acceptance_passed': True, 'events': []}))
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


def test_experiment_runs_scores_and_never_waits_for_a_browser_login(tmp_path, capsys):
    from shipyard import cli
    out = tmp_path / 'D01-exp'
    code = cli.main(['experiment', '--case', 'D01', '--output', str(out), '--folder', 'folder123',
                     '--token', str(tmp_path / 'no-token.json'), '--client-secret', str(tmp_path / 'no-client.json')])
    result = json.loads(capsys.readouterr().out)
    assert code == 0 and result['run']['termination'] == 'COMPLETED'
    assert result['evaluation']['exit_code'] == 0 and (out / 'evaluation.json').exists()
    assert 'skipped' in result['upload']
