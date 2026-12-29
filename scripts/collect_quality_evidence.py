"""Retrieve retained CI evidence and merge with the durable archive."""
import argparse, json, subprocess, tempfile
from pathlib import Path

def gh(*args):
    return subprocess.check_output(['gh', *args], text=True)

def collect():
    reports = []
    for workflow in ('quality-checks', 'owl-validation'):
        runs = json.loads(gh('run','list','--workflow',workflow+'.yml','--branch','main','--event','push','--status','completed','--limit','50','--json','databaseId,headSha'))
        for run in runs:
            with tempfile.TemporaryDirectory() as tmp:
                result = subprocess.run(['gh','run','download',str(run['databaseId']),'-n','semantic-quality-'+workflow,'-D',tmp], capture_output=True, text=True)
                if result.returncode:
                    print(f"Evidence unavailable for run {run['databaseId']}: {result.stderr.strip()}")
                    continue
                report = json.loads((Path(tmp)/'quality-report.json').read_text())
                if report['commit'] != run['headSha'] or str(report['run_id']) != str(run['databaseId']) or report['workflow'] != workflow:
                    raise ValueError('Evidence identity mismatch')
                reports.append(report)
    return sorted(reports,key=lambda r:r['observed_at'])

def merge_reports(*collections):
    merged = {}
    for reports in collections:
        for report in reports:
            key = (report['workflow'], str(report['run_id']), str(report['attempt']))
            if key in merged and merged[key] != report:
                raise ValueError(f'Conflicting evidence: {key}')
            merged[key] = report
    return sorted(merged.values(), key=lambda r: (r['observed_at'], r['workflow'], str(r['run_id']), str(r['attempt'])))


def read_archive():
    ref = 'refs/heads/automation/semantic-quality-history'
    result = subprocess.run(['git', 'ls-remote', '--exit-code', '--heads', 'origin', ref], capture_output=True, text=True)
    if result.returncode == 2:
        return []
    result.check_returncode()
    subprocess.run(['git', 'fetch', '--no-tags', 'origin', ref], check=True)
    return json.loads(subprocess.check_output(['git', 'show', 'FETCH_HEAD:history.json'], text=True))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--archive-only', action='store_true')
    parser.add_argument('--output', default='quality-evidence.json')
    args = parser.parse_args()
    archive = read_archive()
    reports = merge_reports(archive, [] if args.archive_only else collect())
    Path(args.output).write_text(json.dumps(reports, indent=2)+'\n', encoding='utf-8')
