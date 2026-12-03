#!/usr/bin/env python3
"""Exercise current CLI/backend/publication with controlled WG15 test records."""
import argparse
import tempfile
import hashlib
import json
from pathlib import Path
import shutil
import sys
import time

from bundled_explorer import installed, wait_for

REPO = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--binary', type=Path, default=REPO / '.build/debug/invar')
parser.add_argument('--output', type=Path)
parser.add_argument('--case', choices=['valid', 'missing', 'stale', 'ownership', 'generated'], action='append')
args = parser.parse_args()
BASE = (args.output or Path(tempfile.mkdtemp(prefix='invar-architecture-trace-'))).resolve()
BASE.mkdir(parents=True, exist_ok=True)
BINARY = args.binary.resolve()

for mode in args.case or ['valid', 'missing', 'stale', 'ownership', 'generated']:
    workspace = BASE / (mode + '-' + str(time.time_ns()))
    workspace.mkdir()
    state = workspace.parent / (workspace.name + '-state')
    observations = workspace.parent / (workspace.name + '-observations')
    observations.mkdir()
    source = b'struct Runner { func run() {} }'
    (workspace / 'Runner.swift').write_bytes(source)
    (workspace / 'Boundary.md').write_text('Reviewed external actor and storage boundaries; controlled integration fixture.\n')
    (workspace / 'SPEC.md').write_text('## Acceptance\n| ID | Requirement |\n|---|---|\n| R01 | Current exact architecture integration evidence covers all declared subjects. |\n')
    (workspace / 'model.json').write_text('{"fixture":"Controlled orchestration only; no production formal claim"}\n')
    (workspace / 'case.txt').write_text(mode)
    shutil.copy2(REPO / 'Tools/Fixtures/architecture-trace/verify.py', workspace / 'runner.py')
    shutil.copy2(REPO / 'Sources/InvarSkills/skills/invar/scripts/project_report.py', workspace / 'project_report.py')
    boundary = hashlib.sha256((workspace / 'Boundary.md').read_bytes()).hexdigest()
    digest = hashlib.sha256(source).hexdigest()
    citation = '// Source: Boundary.md:1 sha256=' + boundary
    architecture = f'''workspace "WG15 controlled fixture" {{
 !impliedRelationships false
 model {{
  group "Operations" {{
   {citation}
   operator = person "Operator"
  }}
  group "Platform" {{
   {citation}
   fixture = softwareSystem "Fixture" {{
    group "Backend" {{
     // Entry: type 0..<{len(source)} sha256={digest} Runner.swift
     // Source: Runner.swift:1 sha256={digest}
     runtime = container "Worker" "Processes requests" "Swift" "worker"
     {citation}
     storage = container "Store" "Stores results" "SQLite" "database"
    }}
   }}
  }}
  // Source: Runner.swift:1 sha256={digest}
  operator -> fixture "Uses"
  // Source: Runner.swift:1 sha256={digest}
  operator -> runtime "Starts"
  // Source: Runner.swift:1 sha256={digest}
  runtime -> storage "Writes"
 }}
 views {{
  systemContext fixture Context {{
   include *
  }}
  container fixture Containers {{
   include *
  }}
 }}
}}
'''
    (workspace / 'ARCHITECTURE.dsl').write_text(architecture)
    budget = {'maximumWorkers': 2, 'memoryMiB': 4096, 'runTimeoutSeconds': 300, 'timeoutSeconds': 120, 'maximumProcesses': 8, 'maximumCPUSeconds': 120, 'maximumWorkspaceBytes': 536870912, 'maximumOutputBytes': 8388608}
    interpreter = Path(sys.executable).resolve()
    tools = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in [interpreter, workspace / 'project_report.py']}
    (workspace / 'Verification/Project').mkdir(parents=True)
    project = {'id': 'wg15-controlled-normal-path', 'subjectID': 'pending-subject', 'command': [str(interpreter), 'runner.py'], 'toolDigests': tools, 'reportBuilder': str(workspace / 'project_report.py'), 'reportBuilderInterpreter': str(interpreter), 'report': 'Verification/Project/Report.json', 'contracts': ['SPEC.md', 'ARCHITECTURE.dsl', 'Boundary.md', 'Runner.swift', 'model.json', 'case.txt', 'runner.py', 'project_report.py'], 'budget': budget, 'required': True}
    configuration = workspace / 'Verification/Project/invar.json'
    project['contracts'].extend(['Verification/review.trace', 'Verification/architecture.baseline'])
    baseline_path = workspace / 'Verification/architecture.baseline'
    baseline_path.write_text('{}')
    (workspace / 'Verification/review.trace').write_text('{}')
    configuration.write_text(json.dumps({'schemaVersion': 1, 'project': project}, indent=2))
    with installed(BINARY, workspace, state, command_timeout=60) as (invoke, read, post):
        status = wait_for(lambda: invoke('status'), lambda value: value['state'] in {'ready', 'approvalRequired'})
        if status['state'] == 'approvalRequired':
            provider, = (item for item in read('extensions.pending') if item['manifest']['extensionID'] == 'invar')
            assert Path(provider['peer']['executable']).samefile(BINARY)
            post('/extensions', {'method': 'extensions.approve', 'params': {
                'id': provider['id'], 'permissions': provider['manifest']['requestedPermissions']
            }}, read('host.context')['csrf'])
            wait_for(lambda: invoke('status'), lambda value: value['state'] == 'ready')
        overview = wait_for(lambda: read('graph.overview', {'level': 'context'}), lambda value: any(item['name'] == 'Fixture' for item in value.get('nodes', [])), timeout=30)
        system = next(item for item in overview['nodes'] if item['name'] == 'Fixture')
        project['subjectID'] = system['id']
        configuration.write_text(json.dumps({'schemaVersion': 1, 'project': project}, indent=2))
        config_digest = hashlib.sha256((configuration).read_bytes()).hexdigest()
        wait_for(lambda: read('inputs.manifest', {'snapshotID': read('workspace.status')['snapshotID']}), lambda value: value.get('manifest', {}).get('files', {}).get('Verification/Project/invar.json') == config_digest, timeout=30)
        workspace_id = read('workspace.status')['workspaceID']
        for settle in range(3):
            probe_plan = invoke('plan', '--contracts', 'Verification/Project/invar.json', '--key', mode + '-discover-plan-' + str(settle), '--wait', 'true')
            assert probe_plan['state'] == 'completed', probe_plan
            probe_info = invoke('plan-info', '--plan', probe_plan['resultID'])
            probe_run = invoke('run', '--plan', probe_plan['resultID'], '--key', mode + '-discover-run-' + str(settle), '--wait', 'true')
            assert probe_run['state'] == 'completed', probe_run
            probe_publication = wait_for(lambda: invoke('publication', '--operation-id', probe_run['id']), lambda value: value and value['state'] == 'committed')
            probe_views = read('extensions.view', {'snapshotID': probe_info['input']['snapshotID']})
            probe_view = next(item for item in probe_views['publications'] if item['generation'] == probe_publication['generation'])
            probe_report = next(item['data']['metadata']['verificationReport'] for item in probe_view['contributions'] if item['id'].startswith('invar:project-report-'))
            assert probe_report['outcome'] == 'incomplete', probe_report
            index = probe_report['architectureIndex']
            current, subjects = index['snapshotID'], index['subjects']
            assert current == probe_info['input']['snapshotID']
            (observations / ('observed-discovery-' + str(settle) + '.json')).write_text(json.dumps({'plan': probe_plan, 'run': probe_run, 'publication': probe_publication, 'report': probe_report}, indent=2))
            assert subjects, index
            operations = {'Uses': ('Operator', 'Fixture'), 'Starts': ('Operator', 'Worker'), 'Writes': ('Worker', 'Store')}
            by_name = {subject['name']: subject['id'] for subject in subjects}
            expectations = []
            for name in ['Operator', 'Fixture', 'Worker', 'Store', *operations]:
                row = {'id': by_name[name], 'requirements': ['R01']}
                if name in operations:
                    sender, receiver = operations[name]
                    row.update(source=by_name[sender], target=by_name[receiver], operation=name,
                               location={'path': 'Runner.swift', 'sha256': digest, 'line': 1})
                expectations.append(row)
            baseline_path.write_text(json.dumps({'schemaVersion': 1, 'subjects': expectations, 'specifications': [
                {'source': {'path': 'SPEC.md', 'sha256': hashlib.sha256((workspace / 'SPEC.md').read_bytes()).hexdigest()},
                 'sections': [{'heading': '## Acceptance', 'kind': 'table'}]}]}))
            navigation = []
            trace_rows = []
            for subject in subjects:
                row = {'id': subject['id'], 'requirements': ['R01'], 'owned': subject['owned'], 'dependencies': subject['dependencies']}
                for field in ['entryID', 'source', 'target']:
                    if field in subject:
                        row[field] = subject[field]
                if subject['kind'] == 'runtime':
                    entry = subject['entry']
                    component = read('graph.overview', {'snapshotID': current, 'focus': subject['entryID'], 'level': 'component'})
                    code = read('graph.children', {'snapshotID': current, 'focus': subject['entryID'], 'level': 'file'})
                    assert any(node['name'] == 'Runner' for node in component['nodes']), component
                    assert any(node['name'] == 'run' for node in code['nodes']), code
                    row['location'] = {'path': entry['path'], 'sha256': entry['digest'], 'line': 1}
                    navigation.append({'subject': subject['id'], 'entryID': subject['entryID'], 'component': component, 'code': code})
                else:
                    citation = subject['citations'][0]
                    row['location'] = {'path': citation['path'], 'sha256': citation['digest'], 'line': citation['line']}
                trace_rows.append(row)
            trace = {'workspaceID': workspace_id, 'snapshotID': current, 'observations': trace_rows}
            if mode == 'missing':
                trace['observations'] = trace_rows[:-1]
            elif mode == 'stale':
                trace['snapshotID'] = 'stale-snapshot'
            elif mode == 'ownership':
                runtime = next(item for item in trace_rows if item.get('entryID'))
                runtime['owned'] = runtime['dependencies']
            (workspace / 'Verification/review.trace').write_text((json.dumps({'requestRunnerGeneration': True}) if mode == 'generated' else json.dumps(trace, indent=2)) + '\n')
            (observations / 'observed-pre-run-index.json').write_text(json.dumps({'workspaceID': workspace_id, 'snapshotID': current, 'subjects': subjects}, indent=2))
            (observations / 'observed-pre-run-navigation.json').write_text(json.dumps(navigation, indent=2))
            time.sleep(0.5)
            if read('workspace.status')['snapshotID'] == current:
                break
        else:
            raise AssertionError('Review sidecar changed snapshot repeatedly; cannot bind pre-run trace')
        plan = invoke('plan', '--contracts', 'Verification/Project/invar.json', '--key', mode + '-plan', '--wait', 'true')
        (observations / 'observed-plan.json').write_text(json.dumps(plan, indent=2))
        assert plan['state'] == 'completed', plan
        plan_info = invoke('plan-info', '--plan', plan['resultID'])
        (observations / 'observed-plan-info.json').write_text(json.dumps(plan_info, indent=2))
        run = invoke('run', '--plan', plan['resultID'], '--snapshot-id', plan_info['input']['snapshotID'],
                     '--entity-id', system['id'], '--key', mode + '-run', '--wait', 'true')
        (observations / 'observed-run.json').write_text(json.dumps(run, indent=2))
        assert run['state'] == 'completed', run
        result = invoke('report', '--run', run['resultID'])
        (observations / 'observed-report.json').write_text(json.dumps(result, indent=2))
        publication = wait_for(lambda: invoke('publication', '--operation-id', run['id']), lambda value: value and (value['state'] == 'committed' or mode == 'generated' and value['state'] == 'delivered'))
        (observations / 'observed-publication.json').write_text(json.dumps(publication, indent=2))
        published = read('extensions.view', {'snapshotID': plan_info['input']['snapshotID']})
        (observations / 'observed-explorer.json').write_text(json.dumps(published, indent=2))
        if mode == 'generated':
            rejected = any(item.get('diagnosticCode') == 'INPUT_MISMATCH' for item in result['attempts'])
            assert rejected, result
            summary = {'mode': mode, 'workspace': str(workspace), 'runID': run['resultID'], 'planID': plan['resultID'], 'outcome': 'rejected-unsealed-trace', 'publication': publication, 'scope': 'Actual backend rejection of a runner-authored trace that was absent from sealed inputs'}
            (BASE / (mode + '-summary.json')).write_text(json.dumps(summary, indent=2))
            print(json.dumps({key: summary[key] for key in ['mode', 'workspace', 'runID', 'outcome']}), flush=True)
            continue
        match, = (item for item in published['publications']
                  if item['generation'] == publication['generation'] and item['binding']['entityIDs'] == [system['id']]
                  and item['runID'] == 'invar:' + run['id'])
        report = next(item['data']['metadata']['verificationReport'] for item in match['contributions'] if item['id'].startswith('invar:project-report-'))
        assert report['mapBinding'] == {
            'workspaceID': workspace_id, 'snapshotID': plan_info['input']['snapshotID'], 'entityID': system['id']
        }
        expected = 'passed' if mode == 'valid' else 'incomplete'
        assert report['outcome'] == expected, report
        if mode != 'valid':
            assert report['workflow']['returnTo'] == 'integration', report['workflow']
        summary = {'mode': mode, 'workspace': str(workspace), 'runID': run['resultID'], 'planID': plan['resultID'], 'outcome': report['outcome'], 'workflow': report['workflow'], 'publication': publication, 'scope': 'Controlled normal-path orchestration test; not production formal/correspondence evidence'}
        (BASE / (mode + '-summary.json')).write_text(json.dumps(summary, indent=2))
        print(json.dumps({key: summary[key] for key in ['mode', 'workspace', 'runID', 'outcome']}), flush=True)
