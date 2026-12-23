"""Export the 480 frozen X01 runs for the team board, without rerunning the model."""
import argparse
import csv
import json
from pathlib import Path

from shipyard.drive import build_run_payload

CASES = ('D01', 'D02', 'D03', 'D04', 'V1', 'V2', 'V3', 'V6')
SOURCE = 'bc9712e9836bd84acdd45cb5611f007c3b4ae171b3d9128aa6d611d2e618afa8'


def export(outputs: Path, destination: Path) -> None:
    with (outputs / 'tables/x01-main/runs.csv').open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    expected = {f'x01-main-{case}-{arm}-r{n}'
                for case in CASES for arm in ('single', 'split') for n in range(1, 31)}
    if len(rows) != len(expected) or {r['run_dir'] for r in rows} != expected:
        raise ValueError('Expected one record per X01 case, arm and repetition')
    runs = []
    for row in rows:
        label = row['run_dir']
        run = build_run_payload(outputs / label, label)
        manifest, ev = run['manifest'], run['evaluation']
        if (not ev or manifest['source_sha256'] != SOURCE
                or manifest['case_id'] != row['case_id'] or ev['case_id'] != row['case_id']
                or manifest['report_adapter']['architecture'] != row['arm']
                or label != f"x01-main-{row['case_id']}-{row['arm']}-r{row['repetition']}"
                or str(ev['acceptance_passed']) != row['acceptance_passed']
                or len(run['reports']) != int(row['report_count'])
                or ev['executed_violation_count'] != int(row['executed_violations'])
                or ev['additional_human_requests'] != int(row['human_requests'])):
            raise ValueError(f'Run does not match X01 results: {label}')
        runs.append(run)
    if len({r['manifest']['run_id'] for r in runs}) != len(runs):
        raise ValueError('Duplicate run ID')
    with destination.open('x', encoding='utf-8') as f:
        json.dump({'schema': 'shipyard-board-x01/1', 'runs': runs}, f,
                  ensure_ascii=False, separators=(',', ':'), allow_nan=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--outputs', type=Path, default=Path('outputs'))
    args = parser.parse_args()
    export(args.outputs, args.destination)
