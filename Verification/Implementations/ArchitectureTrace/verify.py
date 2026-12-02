"""Check the scoped manually source-derived model in an Invar-owned attempt."""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path.cwd()
BASE = Path('Verification/Implementations/ArchitectureTrace')
SPEC_BASE = Path('Verification/Specifications/ArchitectureTrace')
RUN = BASE / 'Project/runs/model'
OUTPUT = BASE / 'observations'
MODEL = BASE / 'ImplementationTrace.lean'
SPEC = Path('Sources/InvarSkills/SPEC.md')
SOURCES = [Path('Sources/InvarSkills/skills/invar/scripts/project_report.py'), Path('Sources/VerificationCore/Assessment/ProjectArchitectureAssessment.swift'), Path('Sources/VerificationCore/Assessment/ProjectWorkflowAssessment.swift'), Path('Sources/VerificationBackends/Project/ProjectBackend.swift')]
PROPERTIES = ['everyIndexedSubjectCovered', 'staleReviewCannotContribute', 'mismatchedWorkspaceCannotContribute', 'runtimeRequiresResolvedEntry', 'dependencyCannotBecomeOwnership', 'relationshipRequiresDirectionAndImplementation', 'missingSubjectPreventsIntegration', 'everyGoverningRequirementObserved', 'unsealedTraceCannotContribute']
TOOLS = json.loads((ROOT / SPEC_BASE / 'tools.json').read_text())
BUILDER = ROOT / SPEC_BASE / 'project_report.py'

def ref(path):
    return {'path': str(path), 'sha256': hashlib.sha256((ROOT / path).read_bytes()).hexdigest()}

def save(path, value):
    (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / path).write_text(json.dumps(value, indent=2) + '\n')
    return ref(path)

RUN.mkdir(parents=True, exist_ok=True)
OUTPUT.mkdir(parents=True, exist_ok=True)
receipt_path = OUTPUT / 'lean-current-receipt.json'
if (ROOT / receipt_path).exists():
    original = json.loads((ROOT / receipt_path).read_text())
    for reference in original['inputs'] + original['outputs']:
        assert ref(reference['path']) == reference, 'Retained source-model checker evidence changed'
    receipt = ref(receipt_path)
else:
    command = [TOOLS['lean'], '-DwarningAsError=true', str(MODEL)]
    result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=60)
    log = OUTPUT / 'lean-current.txt'
    (ROOT / log).write_text(result.stdout)
    passed = result.returncode == 0 and 'sorryAx' not in result.stdout and all('ImplementationTrace.' + name in result.stdout for name in PROPERTIES)
    claim = {'id': 'wg15-implementation-lean', 'requirements': ['WG15'], 'domain': 'generatedModel.lean.architectureEligibility', 'outcome': 'passed' if passed else 'notVerified', 'scope': 'Manually source-derived normalized Python/native architecture-integration eligibility guards; input decoding, owner truthfulness, navigation and semantic translation validation are outside this model', 'method': 'proof', 'sourceInputs': [ref(path) for path in SOURCES], 'modelInputs': [ref(MODEL)], 'obligations': [{**ref(MODEL), 'selector': name} for name in PROPERTIES]}
    if not passed:
        claim['reason'] = 'Lean did not establish all named model obligations; inspect retained diagnostic output'
    receipt = save(OUTPUT / 'lean-current-receipt.json', {'schemaVersion': 2, 'activity': 'implementationCheck', 'command': command, 'executed': True, 'exitCode': result.returncode, 'inputs': [ref(MODEL), ref(SPEC), ref(BASE / 'OBLIGATIONS.md'), *[ref(path) for path in SOURCES]], 'outputs': [ref(log)], 'claims': [claim]})
manifest = {'schemaVersion': 2, 'title': 'WG15 scoped implementation model', 'inventory': {'source': ref(SPEC), 'sections': [{'heading': '### Architecture trace coverage', 'kind': 'table'}]}, 'productionInputs': [ref(path) for path in SOURCES], 'architectureInputs': [ref('ARCHITECTURE.dsl')], 'governingDocuments': [ref('SPEC.md'), ref(SPEC_BASE / 'OBLIGATIONS.md')], 'requirements': [{'id': 'WG15', 'specification': {'claims': ['wg15-tlc', 'wg15-lean']}, 'implementation': {'claims': ['wg15-implementation-lean']}, 'correspondence': {'claims': [], 'reason': 'The manually source-derived guard model does not prove semantic preservation of JSON parsing, exact file/hash/line operations, source-owner indexing or navigation. Source-to-Model Validation remains incomplete.'}}], 'receipts': [ref(SPEC_BASE / 'observations/tlc-receipt.json'), ref(SPEC_BASE / 'observations/lean-receipt.json'), receipt, ref(BASE / 'observations/differential-receipt.json')], 'reviews': [ref(SPEC_BASE / 'requirements-review.json'), ref(SPEC_BASE / 'specification-review.json'), ref(BASE / 'implementation-review.json'), ref(BASE / 'correspondence-review.json')]}
save(RUN / 'manifest.json', manifest)
module_spec = importlib.util.spec_from_file_location('builder', BUILDER)
builder = importlib.util.module_from_spec(module_spec)
module_spec.loader.exec_module(builder)
document = builder.build(ROOT, manifest)
report = BASE / 'Project/Report.json'
save(report, document)
print(json.dumps({'manifest': str(RUN / 'manifest.json'), 'report': str(report)}))
sys.exit({'passed': 0, 'failed': 5, 'incomplete': 6}[document['metadata']['verificationReport']['outcome']])
