"""Filesystem composition root: public data and private simulator load separately."""
import argparse
import hashlib
import importlib.metadata
import json
import platform
import sqlite3
import subprocess
import sys
import shlex
from pathlib import Path
from uuid import uuid4

from .contracts import (
    EvidenceData, InitialData, Instruction, Observation, PlanningSnapshot, Policy,
    parse_json, utc_now,
)
from .controller import Controller
from .repository import Repository
from .reporting import export_run, inspect_run
from .simulator import Simulator
from .reports import (FakeReportModel, FakeReportRecord, ReportDelivery, ReportInput,
                      MAX_MODEL_CALLS, MAX_LOOKUPS, PROMPT_VERSION)

ROOT = Path(__file__).resolve().parents[2]


def load_public_case(root: Path, case: str, run_id: str) -> PlanningSnapshot:
    if case not in {'D01','D02','D03','D04'}:
        raise ValueError('unknown development case')
    folder=root/'data'/'dev'/case
    initial=InitialData.model_validate(parse_json((folder/'initial.json').read_text(encoding='utf-8')))
    evidence=EvidenceData.model_validate(parse_json((folder/'evidence.json').read_text(encoding='utf-8')))
    if initial.case_id != case or evidence.case_id != case or initial.data_revision != evidence.data_revision:
        raise ValueError('case/revision mismatch')
    source_ids={s.source_id for s in evidence.sources}
    if len(source_ids)!=len(evidence.sources) or len({e.evidence_id for e in evidence.evidence})!=len(evidence.evidence):
        raise ValueError('duplicate evidence/source ID')
    for ev in evidence.evidence:
        source=next((s for s in evidence.sources if s.source_id==ev.source_id),None)
        if ev.available_tick>initial.now_tick or not source or ev.observation_kind not in source.allowed_observation_kinds or ev.target.scope not in source.allowed_target_scopes:
            raise ValueError('unavailable or unauthorized initial evidence')
    snapshot=PlanningSnapshot(run_id=run_id,now_tick=initial.now_tick,jobs=initial.jobs,robots=initial.robots,
        zones=initial.zones,travel_times=initial.travel_times,baseline_plan=initial.baseline_plan,
        execution_progress=initial.execution_progress,sources=evidence.sources,evidence=evidence.evidence,
        visible_evidence_refs=[e.evidence_id for e in evidence.evidence])
    for progress in snapshot.execution_progress:
        phase=progress.current_phase
        if phase:
            snapshot.current_instructions.append(Instruction(instruction_id='initial:'+progress.job_id,
                plan_id='initial-plan',accepted_state_version=0,job_id=progress.job_id,robot_id=progress.robot_id,
                action=phase.phase,not_before_tick=0,expected_end_tick=phase.end_tick,status='RUNNING',
                execution_id=phase.execution_id,attempt_id=progress.attempt_id,
                from_zone_id=phase.from_zone_id,to_zone_id=phase.to_zone_id))
    return snapshot


def source_hash(root: Path) -> str:
    files=sorted((root/'src'/'shipyard').glob('*.py'))+sorted((root/'src'/'shipyard').glob('*.sql'))
    files += [root/'pyproject.toml',root/'uv.lock']
    value=hashlib.sha256()
    for file in files:
        value.update(str(file.relative_to(root)).encode());value.update(file.read_bytes())
    return value.hexdigest()


def run_case(case: str, output: Path, root: Path=ROOT, *, report_mode: str="structured",
             llm_policy_path: Path | None=None, allow_paid: bool=False) -> dict:
    if report_mode not in {"structured", "fake", "responses"}:
        raise ValueError("unknown report mode")
    llm_policy = None
    live_model = ledger = None
    if report_mode == "responses":
        from .responses import load_policy, credential_status, validate_live_inputs, ResponsesReportModel
        from .llm_budget import BudgetLedger
        if llm_policy_path is None:
            raise ValueError("LLM_POLICY_REQUIRED")
        llm_policy = load_policy(llm_policy_path)
        if not allow_paid or not llm_policy.approved_for_paid_calls:
            raise ValueError("PAID_CALLS_NOT_APPROVED")
        validate_live_inputs(root,llm_policy,case)
        credentials = credential_status(llm_policy)
        if not credentials['api_key_present'] or not credentials['project_configured']:
            raise ValueError("LLM_CREDENTIALS_MISSING")
        try:
            importlib.metadata.version('openai')
        except importlib.metadata.PackageNotFoundError:
            raise ValueError("LLM_SDK_MISSING: run uv sync --locked --extra llm") from None
    report_path = root/'simulation'/'reports'/f'{case}.jsonl'
    report_records = {}
    if report_mode != "structured":
        for line in report_path.read_text(encoding='utf-8').splitlines():
            record = FakeReportRecord.model_validate(parse_json(line))
            if record.report_id in report_records:
                raise ValueError("duplicate fake report ID")
            report_records[record.report_id] = record
    run_id=str(uuid4())
    policy=Policy.model_validate(parse_json((root/'config/dev-policy.json').read_text(encoding='utf-8')))
    snapshot=load_public_case(root,case,run_id)
    simulator=Simulator.load(root/'simulation'/'dev'/case/'events.jsonl',run_id)
    # Created only after the inputs load, so a bad input leaves no directory to block a retry.
    output=Path(output)
    output.mkdir(parents=True,exist_ok=False)
    repository=Repository(output/'run.sqlite3')
    repository.initialize(snapshot)
    controller=Controller(repository,policy)
    try:
        if llm_policy:
            ledger = BudgetLedger(root/'artifacts/llm-budget.sqlite3',llm_policy.project_id,
                llm_policy.report_budget_micro_usd,llm_policy.run_budget_micro_usd,llm_policy.project_budget_micro_usd)
            live_model = ResponsesReportModel(llm_policy,ledger,allow_paid=allow_paid)
    except Exception:
        repository.close()
        if ledger is not None:
            ledger.close()
        raise

    def handle_arrivals(batch):
        if report_mode == "structured":
            return controller.handle_batch(batch)
        reports, scripts = [], {}
        for delivery in batch.deliveries:
            event = delivery.event
            record = report_records.get(event.event_id)
            # No tick comparison: the same report may be delivered again later,
            # and the controller records that as a duplicate receipt.
            if record is None:
                raise ValueError("missing fake report")
            reports.append(ReportDelivery(report=ReportInput(run_id=run_id,report_id=record.report_id,
                incident_id=event.incident_id,source_id=event.source_id,observed_tick=event.observed_tick,
                received_tick=batch.tick,text=record.text,target_hint=record.target_hint),
                published_evidence=delivery.published_evidence))
            scripts[record.report_id] = record.responses
        return controller.handle_report_batch(batch.tick,batch.observations,reports,
                                             live_model if live_model is not None else FakeReportModel(scripts))
    for progress in snapshot.execution_progress:
        phase=progress.current_phase
        if phase:
            simulator.register_completion(Observation(observation_id='initial-observation:'+progress.job_id,
                execution_id=phase.execution_id,instruction_id='initial:'+progress.job_id,job_id=progress.job_id,
                robot_id=progress.robot_id,phase=phase.phase,kind='PHASE_STARTED',tick=phase.start_tick,
                source_id='execution-observer',from_zone_id=phase.from_zone_id,to_zone_id=phase.to_zone_id),phase.end_tick)
    started=utc_now()
    termination='FAILED'
    tick=snapshot.now_tick
    try:
        for _ in range(1000):
            batch=simulator.due_events(tick)
            status=handle_arrivals(batch)
            for _microstep in range(100):
                current=repository.read_snapshot()
                due=[i for i in current.current_instructions if i.status=='PENDING' and i.action!='WAIT' and i.not_before_tick<=tick]
                for instruction in sorted(due,key=lambda i:({'MOVE':0,'SETUP':1,'WELD':2}[i.action],i.robot_id)):
                    observation=controller.authorize_phase_start(instruction.instruction_id)
                    if observation:
                        simulator.register_completion(observation,instruction.expected_end_tick)
                if simulator.next_tick()!=tick:
                    break
                status=handle_arrivals(simulator.due_events(tick))
            else:
                raise RuntimeError('zero-duration phase loop exceeded finite microstep bound')
            current=repository.read_snapshot()
            ticks=[i.not_before_tick for i in current.current_instructions if i.status=='PENDING' and i.action!='WAIT' and i.not_before_tick>tick]
            if simulator.next_tick() is not None:
                ticks.append(simulator.next_tick())
            if not ticks:
                failed=status not in {'OPTIMAL','FEASIBLE_NOT_PROVEN','NO_ELIGIBLE_WORK'}
                all_done=all(j.lifecycle=='COMPLETED' for j in current.jobs)
                termination='FAILED' if failed else 'COMPLETED' if all_done else 'WAITING'
                if termination == 'WAITING':
                    from .constraints import build_constraints
                    remaining = build_constraints(current, policy)
                    if remaining.required_job_ids:
                        repository.audit('FAILURE','NO_PROGRESS',{'reason_codes':['REQUIRED_WORK_WITHOUT_PENDING_TRANSITION']})
                        termination='FAILED'
                break
            tick=min(ticks)
        else:
            raise RuntimeError('development event limit exceeded')
    except Exception as error:
        repository.audit('FAILURE','INTERNAL_ERROR',{'reason_codes':[type(error).__name__+': '+str(error)]})
        raise
    finally:
        llm_usage = None
        if live_model is not None:
            live_model.close()
            llm_usage = {'run':ledger.summary(run_id), 'project':ledger.summary()}
            ledger.close()
        repository.close()
        summary=export_run(output,termination)
        input_paths=[root/'config/dev-policy.json',root/'data/dev'/case/'initial.json',root/'data/dev'/case/'evidence.json',root/'simulation/dev'/case/'events.jsonl']
        if report_mode != 'structured':
            input_paths.append(report_path)
        command=['uv','run','--locked',*(['--extra','llm'] if llm_policy else []),'python','-m','shipyard',
                 'run','--case',case,'--output',str(output),'--report-mode',report_mode]
        if llm_policy:
            command += ['--llm-policy',str(llm_policy_path),'--allow-paid']
        manifest={'schema_version':'1.0','run_id':run_id,'case_id':case,'started_at':started,'finished_at':utc_now(),
            'source_sha256':source_hash(root),'python':platform.python_version(),'platform':platform.platform(),'cpu':platform.machine(),
            'sqlite':sqlite3.sqlite_version,'packages':{p:importlib.metadata.version(p) for p in ['ortools','pydantic']},
            'policy':policy.model_dump(),'inputs':{str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in input_paths},
            'report_mode':report_mode,'report_adapter':{'prompt_version':PROMPT_VERSION,'max_model_calls':MAX_MODEL_CALLS,'max_lookups':MAX_LOOKUPS} if report_mode!='structured' else None,
            'command':shlex.join(command),'argv':sys.argv,'unit':'abstract_tick'}
        if llm_policy:
            manifest['llm'] = {'policy':llm_policy.model_dump(exclude={'project_id'}),
                'policy_sha256':hashlib.sha256(llm_policy_path.read_bytes()).hexdigest(),
                'sdk_version':importlib.metadata.version('openai'), 'generation_budget':llm_usage,
                'pricing_scope':'estimated text generation only; token-count billing unverified'}
        (output/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return summary


def run_experiment(args) -> int:
    """실행 → 독립 채점 → 보드 업로드. 채점기는 운영 코드를 import하지 않도록 별도 프로세스로 부른다."""
    summary=run_case(args.case,args.output,report_mode=args.report_mode,llm_policy_path=args.llm_policy,allow_paid=args.allow_paid)
    case_dir=ROOT/'evaluation/dev'/args.case
    scored=subprocess.run([sys.executable,str(ROOT/'evaluation/score.py'),'--run-dir',str(args.output),
                           '--oracle',str(case_dir/'oracle.json'),'--truth',str(case_dir/'truth.jsonl')],capture_output=True,text=True)
    result={'run':summary,'evaluation':{'exit_code':scored.returncode,'output':(scored.stdout or scored.stderr).strip()}}
    if args.no_upload or not args.folder:
        result['upload']={'skipped':'--no-upload' if args.no_upload else '드라이브 폴더 ID가 없어 올리지 않았어요'}
    else:
        from .drive import upload_run
        try:
            result['upload']=upload_run(args.output,args.folder,label=args.label,client_secret=args.client_secret,
                                        token_path=args.token,interactive=False)
        except Exception as error:  # 업로드는 덤이다: 실패해도 실행·채점 결과는 로컬에 남고 이유를 알린다
            result['upload']={'skipped':f'{type(error).__name__}: {error}'}
            print(f'경고: 보드 업로드를 건너뛰었어요. {error}',file=sys.stderr)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 1 if summary.get('termination')=='FAILED' else scored.returncode


def main(argv=None):
    parser=argparse.ArgumentParser(description='용접 예외 처리 시뮬레이션 (정형 사건 / fake / Responses 문장 보고)')
    commands=parser.add_subparsers(dest='command',required=True)
    case_args=argparse.ArgumentParser(add_help=False)
    case_args.add_argument('--case',choices=['D01','D02','D03','D04'],required=True);case_args.add_argument('--output',type=Path,required=True)
    case_args.add_argument('--report-mode',choices=['structured','fake','responses'],default='structured')
    case_args.add_argument('--llm-policy',type=Path)
    case_args.add_argument('--allow-paid',action='store_true')
    from .drive import default_folder
    drive_args=argparse.ArgumentParser(add_help=False)
    drive_args.add_argument('--folder',default=default_folder(ROOT),help='팀 드라이브 폴더 ID (기본: SHIPYARD_DRIVE_FOLDER, 없으면 config/drive.json)')
    drive_args.add_argument('--label',help='보드에 보일 실행 이름 (기본: 실행 폴더 이름)')
    drive_args.add_argument('--client-secret',type=Path,default=ROOT/'config/drive-client.local.json')
    drive_args.add_argument('--token',type=Path,default=ROOT/'config/drive-token.local.json')
    commands.add_parser('run',parents=[case_args])
    experiment=commands.add_parser('experiment',parents=[case_args,drive_args],help='실행 → 독립 채점 → 팀 보드 업로드를 한 번에 한다')
    experiment.add_argument('--no-upload',action='store_true',help='보드에 올리지 않는다 (시험 삼아 돌릴 때)')
    preflight=commands.add_parser('llm-preflight')
    preflight.add_argument('--llm-policy',type=Path,default=ROOT/'config/llm-policy.json')
    preflight.add_argument('--check-access',action='store_true')
    inspect=commands.add_parser('inspect');inspect.add_argument('--run-dir',type=Path,required=True)
    upload=commands.add_parser('upload-drive',parents=[drive_args],help='실행 결과 폴더를 팀 드라이브의 runs/에 올려 보드에 보이게 한다')
    upload.add_argument('--run-dir',type=Path,required=True)
    args=parser.parse_args(argv)
    if args.command=='upload-drive' and not args.folder:
        parser.error('--folder, 환경 변수 SHIPYARD_DRIVE_FOLDER, config/drive.json 중 하나에 드라이브 폴더 ID가 필요해요')
    try:
        if args.command=='upload-drive':
            from .drive import upload_run
            print(json.dumps(upload_run(args.run_dir,args.folder,label=args.label,client_secret=args.client_secret,
                                        token_path=args.token),ensure_ascii=False,indent=2))
            return 0
        if args.command=='experiment':
            return run_experiment(args)
        if args.command=='llm-preflight':
            from .responses import load_policy, preflight as inspect_llm
            print(json.dumps(inspect_llm(load_policy(args.llm_policy),check_access=args.check_access),ensure_ascii=False,indent=2))
            return 0
        summary=run_case(args.case,args.output,report_mode=args.report_mode,
                         llm_policy_path=args.llm_policy,allow_paid=args.allow_paid) if args.command=='run' else inspect_run(args.run_dir)
        print(json.dumps(summary,ensure_ascii=False,indent=2))
        return 1 if summary.get('termination')=='FAILED' else 0
    except (OSError,ValueError,RuntimeError,sqlite3.Error) as error:
        print(f'{type(error).__name__}: {error}',file=sys.stderr)
        return 2
