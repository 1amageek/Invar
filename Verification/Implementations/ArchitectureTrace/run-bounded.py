"""Run the bounded source/model validator through an Invar-owned project activity."""
import hashlib
import gzip
import importlib.util
import json
from pathlib import Path
import runpy
import contextlib
import io
import subprocess
import sys

ROOT = Path.cwd()
BASE = Path('Verification/Implementations/ArchitectureTrace')
OUTPUT = BASE / 'observations'
SPEC_BASE = Path('Verification/Specifications/ArchitectureTrace')

def ref(path):
    return {'path': str(path), 'sha256': hashlib.sha256((ROOT / path).read_bytes()).hexdigest()}

def save(path, value):
    (ROOT / path).write_text(json.dumps(value, indent=2) + '\n')
    return ref(path)

# Rehydrate unchanged original checker outputs through the bounded contract profile.
archive = json.loads((ROOT / BASE / 'evidence-archive.json').read_text())
for artifact in archive['artifacts']:
    compressed = artifact['compressed']
    assert ref(compressed['path']) == compressed, 'Compressed evidence changed'
    count = artifact['byteCount']
    assert 0 < count <= 5 * 1024 * 1024, 'Retained evidence exceeds its bound'
    with gzip.open(ROOT / compressed['path'], 'rb') as stream:
        content = stream.read(count + 1)
    assert len(content) == count and hashlib.sha256(content).hexdigest() == artifact['sha256'], 'Original evidence identity changed'
    target = ROOT / artifact['path']
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        assert target.read_bytes() == content, 'Existing evidence differs from original output'
    else:
        target.write_bytes(content)

try:
    with contextlib.redirect_stdout(io.StringIO()):
        runpy.run_path(str(BASE / 'verify.py'), run_name='__main__')
except SystemExit as exit_value:
    if exit_value.code not in [0, 5, 6]:
        raise
# The inner project runner emits its transport line. Return only this runner's final line.
receipt_path = OUTPUT / 'bounded-receipt.json'
if (ROOT / receipt_path).exists():
    original = json.loads((ROOT / receipt_path).read_text())
    for reference in original['inputs'] + original['outputs']:
        assert ref(reference['path']) == reference, 'Bounded correspondence evidence changed'
    receipt = ref(receipt_path)
else:
    command = [sys.executable, str(BASE / 'validate-bounded.py')]
    result = subprocess.run(command, capture_output=True, text=True, timeout=240)
    (ROOT / OUTPUT / 'bounded-workflow.txt').write_text(result.stdout + result.stderr)
    if result.returncode != 0:
        raise RuntimeError('Bounded source/model validator failed: ' + result.stdout + result.stderr)
    validation = json.loads((ROOT / OUTPUT / 'bounded-validation.json').read_text())
    assert validation['caseCount'] == 6144 and validation['mismatchCount'] == 0
    implementation = json.loads((ROOT / OUTPUT / 'lean-current-receipt.json').read_text())['claims'][0]
    sources, models = implementation['sourceInputs'], implementation['modelInputs']
    inputs = {item['path']: item for item in validation['inputs'] + sources + models}
    claims = [
        {'id': 'wg15-bounded-correspondence', 'requirements': ['WG15'], 'domain': 'translation.validated',
         'outcome': 'passed', 'method': 'translationValidation',
         'scope': validation['scope'] + ' Assumptions: exact normalized projection, trusted source/citation and pre-run sealed-reference preprocessing held valid; no broader input-language claim.',
         'bounds': '6144 vectors: three concrete one-subject shapes times all 2^11 independent guard combinations; source/model equality only in this declared projection.',
         'sourceInputs': sources, 'modelInputs': models,
         'obligations': [{**ref(BASE / 'FiniteEligibility.lean'), 'selector': 'FiniteEligibility.evaluatorMatchesModel'}]},
        {'id': 'wg15-broader-correspondence-gap', 'requirements': ['WG15'], 'domain': 'translation.unvalidated',
         'outcome': 'notVerified', 'method': 'translationValidation', 'sourceInputs': sources, 'modelInputs': models,
         'scope': 'WG15 behavior outside the explicitly validated finite normalized projection',
         'reason': validation['limits']}]
    outputs = [ref(OUTPUT / path) for path in ['bounded-validation.json', 'bounded-vectors.json', 'bounded-model-compile.txt', 'bounded-model-run.txt', 'bounded-native-run.txt', 'bounded-workflow.txt']]
    receipt = save(receipt_path, {'schemaVersion': 2, 'activity': 'correspondenceCheck', 'command': command,
        'executed': True, 'exitCode': result.returncode, 'inputs': list(inputs.values()), 'outputs': outputs, 'claims': claims})
manifest_path = BASE / 'Project/runs/model/manifest.json'
manifest = json.loads((ROOT / manifest_path).read_text())
manifest['receipts'].append(receipt)
manifest['requirements'][0]['correspondence'] = {'claims': ['wg15-bounded-correspondence', 'wg15-broader-correspondence-gap'],
    'reason': 'The declared finite normalized projection is validated; broader WG15 source/model preservation remains unproved.'}
save(manifest_path, manifest)
builder_path = ROOT / SPEC_BASE / 'project_report.py'
module_spec = importlib.util.spec_from_file_location('builder', builder_path)
builder = importlib.util.module_from_spec(module_spec)
module_spec.loader.exec_module(builder)
document = builder.build(ROOT, manifest)
report = BASE / 'Project/Report.json'
save(report, document)
print(json.dumps({'manifest': str(manifest_path), 'report': str(report)}))
sys.exit({'passed': 0, 'failed': 5, 'incomplete': 6}[document['metadata']['verificationReport']['outcome']])
