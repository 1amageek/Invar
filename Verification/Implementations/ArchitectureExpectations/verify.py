"""Execute the bounded routing checker under Invar and preserve original receipts."""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
ROOT = Path.cwd()
BASE = Path('Verification/Implementations/ArchitectureExpectations')
SPEC = Path('Verification/Specifications/ArchitectureExpectations')
SHARED = Path('Verification/Specifications/ArchitectureTrace')
OUTPUT = BASE / 'observations'
SOURCES = [Path('Sources/InvarSkills/skills/invar/scripts/project_report.py'), *[
    Path('Sources/VerificationCore/Assessment') / name for name in [
        'ProjectArchitectureAssessment.swift', 'ProjectWorkflowAssessment.swift', 'ProjectReportAssessment.swift']]]
MODEL = BASE / 'Routing.lean'
IDS = ['WG16', 'WG17', 'WG18', 'WG19']


def ref(path):
    return {'path': str(path), 'sha256': hashlib.sha256((ROOT / path).read_bytes()).hexdigest()}


def save(path, value):
    (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / path).write_text(json.dumps(value, indent=2) + '\n')
    return ref(path)


OUTPUT.mkdir(parents=True, exist_ok=True)
tools = json.loads((ROOT / BASE / 'tools.json').read_text())
provenance = json.loads((ROOT / BASE / 'native-provenance.json').read_text())
for value in provenance['inputs']:
    assert ref(value['path']) == value, 'Prepared native source changed'
assert hashlib.sha256(Path(tools['native']).read_bytes()).hexdigest() == tools['nativeSHA256']
receipt_paths = [OUTPUT / 'implementation-receipt.json', OUTPUT / 'correspondence-receipt.json']
if all((ROOT / path).exists() for path in receipt_paths):
    for path in receipt_paths:
        original = json.loads((ROOT / path).read_text())
        for value in original['inputs'] + original['outputs']:
            assert ref(value['path']) == value, 'Original checker evidence changed'
else:
    command = [sys.executable, '-B', str(BASE / 'compare.py'), '--native', tools['native'],
               '--lean', tools['lean'], '--output', str(OUTPUT)]
    result = subprocess.run(command, capture_output=True, text=True, timeout=110)
    (ROOT / OUTPUT / 'checker.txt').write_text(result.stdout + result.stderr)
    assert result.returncode == 0, result.stdout + result.stderr
    comparison = json.loads((ROOT / OUTPUT / 'comparison.json').read_text())
    assert comparison['caseCount'] == 256 and comparison['mismatchCount'] == 0
    inputs = [ref(path) for path in SOURCES + [MODEL, BASE / 'OBLIGATIONS.md', BASE / 'compare.py',
        BASE / 'RoutingChecker.swift', BASE / 'native-provenance.json', BASE / 'tools.json',
        Path('Tools/project-report.test.py'), Path('Sources/VerificationCore/Domain/Canonical.swift'),
        Path('Sources/VerificationCore/Domain/InvarError.swift')]]
    outputs = [ref(OUTPUT / name) for name in ['comparison.json', 'vectors.json', 'results.json', 'lean.txt', 'checker.txt']]
    for path, activity, domain, method in [
        (receipt_paths[0], 'implementationCheck', 'generatedModel.routing', 'proof'),
        (receipt_paths[1], 'correspondenceCheck', 'translation.validated', 'translationValidation')]:
        claim = {'id': 'routing-model' if activity == 'implementationCheck' else 'routing-bounded-correspondence',
            'requirements': IDS, 'domain': domain, 'method': method, 'outcome': 'passed',
            'sourceInputs': [ref(value) for value in SOURCES], 'modelInputs': [ref(MODEL)],
            'scope': 'First return owner for the reviewed independent architecture routing projection. ' + comparison['assumptions'],
            'bounds': comparison['bounds'],
            'obligations': [{**ref(MODEL), 'selector': name} for name in [
                'absentBaselineReturnsRequirements', 'absentEdgeReturnsRequirements', 'wrongOperationReturnsRequirements',
                'absentSpecificationReturnsRequirements', 'wrongPairReturnsIntegration',
                'readyRequiresExactIndependentPairs', 'validWitness', 'swappedWitness']]}
        save(path, {'schemaVersion': 2, 'activity': activity, 'executed': True, 'command': command,
                    'exitCode': result.returncode, 'inputs': inputs, 'outputs': outputs, 'claims': [claim]})

reviews = [SPEC / 'requirements-review.json', SPEC / 'specification-review.json']
reviews.extend(BASE / name for name in ['implementation-review.json', 'correspondence-review.json'] if (ROOT / BASE / name).exists())
manifest = {'schemaVersion': 2, 'title': 'WG16-WG19 bounded architecture routing verification',
    'inventory': {'source': ref('Sources/InvarSkills/SPEC.md'), 'sections': [{'heading': '### Independent architecture expectations', 'kind': 'table'}]},
    'productionInputs': [ref(path) for path in SOURCES], 'architectureInputs': [ref('ARCHITECTURE.dsl')],
    'governingDocuments': [ref('SPEC.md'), ref(SPEC / 'OBLIGATIONS.md')],
    'requirements': [{'id': identity, 'specification': {'claims': [identity.lower() + '-lean']},
        'implementation': {'claims': ['routing-model']}, 'correspondence': {'claims': ['routing-bounded-correspondence']}} for identity in IDS],
    'reviews': [ref(path) for path in reviews], 'receipts': [ref(SPEC / 'observations/lean-receipt.json'), *[ref(path) for path in receipt_paths]]}
manifest_path = BASE / 'Project/runs/routing/manifest.json'
save(manifest_path, manifest)
module_spec = importlib.util.spec_from_file_location('bootstrap_report', ROOT / SHARED / 'project_report.py')
builder = importlib.util.module_from_spec(module_spec)
module_spec.loader.exec_module(builder)
document = builder.build(ROOT, manifest)
report_path = BASE / 'Project/Report.json'
save(report_path, document)
print(json.dumps({'manifest': str(manifest_path), 'report': str(report_path)}))
raise SystemExit({'passed': 0, 'failed': 5, 'incomplete': 6}[document['metadata']['verificationReport']['outcome']])
