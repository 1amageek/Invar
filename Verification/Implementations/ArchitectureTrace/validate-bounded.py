"""Validate the bounded normalized source/model relation with an executable proved-equivalent Lean evaluator."""
import copy
import os
import sys

sys.dont_write_bytecode = True
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[3]
BASE = Path(__file__).resolve().parent
SOURCES = [ROOT / path for path in [
    'Sources/VerificationCore/Assessment/ProjectArchitectureAssessment.swift',
    'Sources/VerificationCore/Assessment/ProjectReportAssessment.swift',
    'Sources/VerificationCore/Assessment/ProjectWorkflowAssessment.swift',
    'Sources/VerificationCore/Domain/Canonical.swift',
    'Sources/VerificationCore/Domain/InvarError.swift']]
PYTHON = ROOT / 'Sources/InvarSkills/skills/invar/scripts/project_report.py'
spec = importlib.util.spec_from_file_location('builder', PYTHON)
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)
def tool_digest(path):
    value = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1048576), b''):
            value.update(chunk)
    return value.hexdigest()

FLAGS = ['workspace', 'snapshot', 'owned', 'dependencies', 'typedOrDirected',
         'nonemptyRequirements', 'scopedRequirements', 'boundLocation',
         'positiveLine', 'subjectCoverage', 'requirementCoverage']
with tempfile.TemporaryDirectory(prefix='invar-trace-differential-') as temporary:
    work = Path(temporary).resolve()
    source = work / 'Source.swift'
    source.write_text('struct Source {}\n')
    reference = {'path': 'Source.swift', 'sha256': hashlib.sha256(source.read_bytes()).hexdigest()}
    trace_reference = {'path': 'review.trace', 'sha256': 'a' * 64}
    cases, expected, python_results, vectors = [], [], [], []
    for kind in ['runtime', 'resource', 'relationship']:
        for bits in itertools.product([False, True], repeat=len(FLAGS)):
            flags = dict(zip(FLAGS, bits))
            vectors.append({'kind': ['runtime', 'resource', 'relationship'].index(kind), 'flags': list(bits)})
            subject = {'id': 'subject', 'kind': kind, 'owned': ['owned'], 'dependencies': ['dependency'],
                       'citations': [{'path': reference['path'], 'digest': reference['sha256'], 'line': 1}]}
            if kind == 'runtime':
                subject.update(entryID='entry', entry={'id': 'entry', 'path': reference['path'],
                    'digest': reference['sha256'], 'startByte': 0, 'endByte': source.stat().st_size})
            if kind == 'relationship':
                subject.update(source='source', target='target')
            row = {'id': subject['id'], 'requirements': ['R01', 'R02'] if flags['requirementCoverage'] else ['R01'],
                   'owned': ['owned'] if flags['owned'] else [],
                   'dependencies': ['dependency'] if flags['dependencies'] else [],
                   'location': {**reference, 'line': 1 if flags['positiveLine'] else 0}}
            for field in ['entryID', 'source', 'target']:
                if field in subject:
                    row[field] = subject[field]
            if not flags['typedOrDirected']:
                row['source' if kind == 'relationship' else 'entryID'] = 'wrong'
            if not flags['scopedRequirements']:
                row['requirements'] = ['unknown']
            if not flags['nonemptyRequirements']:
                row['requirements'] = []
            index = {'workspaceID': 'workspace', 'snapshotID': 'snapshot', 'subjects': [subject]}
            trace = {'workspaceID': 'workspace' if flags['workspace'] else 'other',
                     'snapshotID': 'snapshot' if flags['snapshot'] else 'stale',
                     'observations': [row] if flags['subjectCoverage'] else []}
            inputs = [trace_reference] + ([reference] if flags['boundLocation'] else [])
            review = {'stage': 'integration', 'decision': 'passed', 'bindingComplete': True,
                      'requirements': ['R01', 'R02'], 'inputs': inputs,
                      'architectureTrace': trace, 'architectureTraceReference': trace_reference,
                      'validatedSubjectIDs': ['subject'] if flags['subjectCoverage'] else []}
            observed = builder.trace_observations(work, review, index, {'subject': subject},
                                                  {builder.key(item) for item in inputs})
            traced = set(row['requirements']) if observed else set()
            python_result = observed == {'subject'} and traced == {'R01', 'R02'}
            cases.append({'index': index, 'reviews': [review], 'requirements': ['R01', 'R02']})
            expected.append(all(bits))
            python_results.append(python_result)
    case_file = work / 'cases.json'
    case_file.write_text(json.dumps(cases))
    tools = json.loads((BASE / 'bounded-tools.json').read_text())
    provenance = json.loads((BASE / 'native-tool-provenance.json').read_text())
    for identity in provenance['inputs']:
        assert tool_digest(ROOT / identity['path']) == identity['sha256'], 'Prepared native source differs from captured input'
    compiler = provenance['compiler']
    version = provenance['compilerVersion']
    binary = Path(tools['nativeValidator'])
    assert tool_digest(binary) == tools['nativeValidatorSHA256'] == provenance['binarySHA256'], 'Prepared checker identity changed'
    command = provenance['command']
    result = subprocess.run([str(binary), str(case_file)], capture_output=True, text=True, timeout=30, check=True)
    native_results = json.loads(result.stdout)
    vector_file = work / 'vectors.json'
    vector_file.write_text(json.dumps(vectors))
    environment = os.environ | {'LEAN_PATH': str(work), 'PYTHONDONTWRITEBYTECODE': '1'}
    model_command = [tools['lean'], '-o', str(work / 'ImplementationTrace.olean'), str(BASE / 'ImplementationTrace.lean')]
    model_compile = subprocess.run(model_command, capture_output=True, text=True, timeout=60, env=environment)
    assert model_compile.returncode == 0 and 'sorryAx' not in model_compile.stdout, model_compile.stdout + model_compile.stderr
    validator_command = [tools['lean'], '--run', str(BASE / 'FiniteEligibility.lean'), str(vector_file)]
    model_run = subprocess.run(validator_command, capture_output=True, text=True, timeout=60, env=environment)
    assert model_run.returncode == 0 and 'sorryAx' not in model_run.stdout, model_run.stdout + model_run.stderr
    assert 'FiniteEligibility.evaluatorMatchesModel' in model_run.stdout, model_run.stdout[:1000]
    model_results = json.loads(model_run.stdout.strip().splitlines()[-1])
    observations = BASE / 'observations'
    observations.mkdir(parents=True, exist_ok=True)
    (observations / 'bounded-vectors.json').write_text(json.dumps(vectors))
    (observations / 'bounded-model-compile.txt').write_text(model_compile.stdout + model_compile.stderr)
    (observations / 'bounded-model-run.txt').write_text(model_run.stdout + model_run.stderr)
    (observations / 'bounded-native-run.txt').write_text(result.stdout + result.stderr)
    mismatches = [index for index, values in enumerate(zip(expected, python_results, native_results, model_results)) if len(set(values)) != 1]
    observation = {'schemaVersion': 1, 'caseCount': len(cases), 'kindCount': 3, 'booleanDimensions': FLAGS,
        'mismatchCount': len(mismatches), 'mismatchIndexes': mismatches[:20],
        'passingCases': sum(expected), 'compiler': compiler, 'compilerFrontendSHA256': tools['frontendSHA256'], 'compilerVersion': version.strip(),
        'compileCommand': command, 'compileExitCode': provenance['exitCode'], 'compileOwner': 'reviewed preparation before Invar admission', 'nativeValidator': str(binary), 'nativeValidatorSHA256': provenance['binarySHA256'], 'modelCompileCommand': model_command, 'modelRunCommand': validator_command, 'modelRunExitCode': model_run.returncode, 'modelEquivalenceTheorem': 'FiniteEligibility.evaluatorMatchesModel',
        'inputs': [{'path': str(path.relative_to(ROOT)), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()} for path in [PYTHON, *SOURCES, BASE / 'DifferentialMain.swift', BASE / 'ImplementationTrace.lean', BASE / 'FiniteEligibility.lean', BASE / 'bounded-tools.json', BASE / 'native-tool-provenance.json', BASE / 'prepare-native.py', Path(__file__).resolve()]],
        'scope': 'All 6144 normalized one-subject vectors are evaluated by the actual Python guard, unmodified native predicate, and an executable Lean evaluator machine-proved equivalent to the source-derived model. Exact finite projection only.',
        'limits': 'Correspondence is established only for the declared 6144-vector projection: normalized well-formed single-subject records, trusted source/citation and sealed-reference preprocessing held valid, exact fixture bytes and independent boolean guard variations. Arbitrary JSON/string/list shapes, multi-review aggregation, parser/hash/line implementation, source capture and UI navigation remain outside this claim.'}
    output = BASE / 'observations/bounded-validation.json'
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(observation, indent=2) + '\n')
    print(json.dumps({key: observation[key] for key in ['caseCount', 'mismatchCount', 'passingCases']}))
    assert not mismatches, observation
