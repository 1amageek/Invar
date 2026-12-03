"""Execute the reviewed finite routing projection against actual builder/native/model paths."""
import argparse
import hashlib
import importlib.util
import itertools
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
BASE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--native', type=Path)
parser.add_argument('--lean', type=Path)
parser.add_argument('--output', type=Path)
args = parser.parse_args()
fixture_path = ROOT / 'Tools/project-report.test.py'
module_spec = importlib.util.spec_from_file_location('routing_fixture', fixture_path)
fixture = importlib.util.module_from_spec(module_spec)
module_spec.loader.exec_module(fixture)


def document(vector):
    case = fixture.ProjectReportTests()
    case.setUp()
    try:
        case.routing_fixture('valid')
        index = json.loads(case.index_path.read_text())
        if not vector['edge']:
            index['subjects'] = [item for item in index['subjects'] if item['id'] != 'send']
        if not vector['operation']:
            next(item for item in index['subjects'] if item['id'] == 'consume')['citations'][0]['line'] = 3
        case.index_path.write_text(json.dumps(index))
        if not vector['specifications']:
            case.manifest['inventory']['documents'].pop()
            case.manifest['requirements'] = [row for row in case.manifest['requirements'] if row['id'] != 'R02']
            for phase in fixture.module.PHASES:
                case.receipts[phase]['claims'] = [claim for claim in case.receipts[phase]['claims'] if 'R02' not in claim['requirements']]
                case.update_receipt(phase)
        if not vector['baseline']:
            case.manifest.pop('architectureBaseline', None)
        ids = [row['id'] for row in case.manifest['requirements']]
        trace = {'workspaceID': 'test-workspace', 'snapshotID': 'test-snapshot', 'observations': []}
        source = next(item['location'] for item in case.expectations['subjects'] if item['id'] == 'send')
        for item in index['subjects']:
            subject = 0 if item['id'] == 'send' else 1
            requirements = [req for number, req in enumerate(['R01', 'R02'])
                            if vector['pairs'] & (1 << (subject * 2 + number)) and req in ids]
            if requirements:
                trace['observations'].append({'id': item['id'], 'requirements': requirements,
                    'source': item['source'], 'target': item['target'], 'owned': [], 'dependencies': [],
                    'location': {**source, 'line': item['citations'][0]['line']}})
        case.trace = lambda: trace
        case.make_reviews()
        for index, reference in enumerate(case.manifest['reviews']):
            review = json.loads((case.root / reference['path']).read_text())
            review['inputs'] = [item for item in review['inputs'] if not item['path'].endswith('-review.json')]
            if review['stage'] == 'integration':
                review['inputs'].extend(case.manifest['reviews'][:index])
            review['inputs'].append({field: source[field] for field in ['path', 'sha256']})
            review['requirements'] = ids
            if 'intent' in review:
                review['intent'] = [item for item in review['intent'] if item['requirementID'] in ids]
            case.manifest['reviews'][index] = case.write(reference['path'], json.dumps(review))
        return fixture.module.build(case.root, case.manifest)
    finally:
        case.doCleanups()


vectors = [dict(zip(['baseline', 'edge', 'operation', 'specifications'], bits), pairs=mask)
           for bits in itertools.product([False, True], repeat=4) for mask in range(16)]
documents = [document(vector) for vector in vectors]
python_results = [doc['metadata']['verificationReport']['workflow']['returnTo'] or 'ready' for doc in documents]
expected = [('requirements' if not all(vector[key] for key in ['baseline', 'edge', 'operation', 'specifications'])
             else 'ready' if vector['pairs'] == 9 else 'integration') for vector in vectors]
results = {'oracle': expected, 'python': python_results}
with tempfile.TemporaryDirectory(prefix='invar-routing-comparison-') as temporary:
    work = Path(temporary).resolve()
    vector_file = work / 'vectors.json'
    vector_file.write_text(json.dumps(vectors, separators=(',', ':')))
    if args.native:
        reports = work / 'reports.json'
        reports.write_text(json.dumps(documents, separators=(',', ':')))
        actual = subprocess.run([str(args.native), str(reports)], capture_output=True, text=True, timeout=30, check=True)
        results['native'] = json.loads(actual.stdout)
    if args.lean:
        actual = subprocess.run([str(args.lean), '--run', str(BASE / 'Routing.lean'), str(vector_file)],
                                capture_output=True, text=True, timeout=30)
        assert actual.returncode == 0, actual.stdout + actual.stderr
        assert 'sorryAx' not in actual.stdout
        results['model'] = json.loads(actual.stdout.strip().splitlines()[-1])
        model_log = actual.stdout + actual.stderr
    mismatches = [index for index in range(len(vectors)) if len({value[index] for value in results.values()}) != 1]
    summary = {'caseCount': len(vectors), 'mismatchCount': len(mismatches), 'mismatchIndexes': mismatches[:16],
               'counts': {owner: expected.count(owner) for owner in ['requirements', 'integration', 'ready']},
               'checkedPaths': list(results), 'bounds': 'Two directed relationships, two requirement IDs, all16 observed pair subsets and four independent authority/contract flags; first return owner only.',
               'assumptions': 'Other stage evidence, source bytes, review binding and source snapshot are fixed valid; actual parser/OS/UI behavior outside these constructed cases is not generalized.'}
    if args.output:
        args.output.mkdir(parents=True, exist_ok=True)
        (args.output / 'comparison.json').write_text(json.dumps(summary, indent=2) + '\n')
        (args.output / 'vectors.json').write_bytes(vector_file.read_bytes())
        (args.output / 'results.json').write_text(json.dumps(results, separators=(',', ':')))
        if args.lean:
            (args.output / 'lean.txt').write_text(model_log)
    print(json.dumps(summary))
    assert not mismatches, summary
