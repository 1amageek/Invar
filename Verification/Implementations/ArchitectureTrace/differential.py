"""Compare actual Python/Swift normalized eligibility over a finite concrete domain."""
import copy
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
FLAGS = ['workspace', 'snapshot', 'owned', 'dependencies', 'typedOrDirected',
         'nonemptyRequirements', 'scopedRequirements', 'boundLocation',
         'positiveLine', 'subjectCoverage', 'requirementCoverage']
with tempfile.TemporaryDirectory(prefix='invar-trace-differential-') as temporary:
    work = Path(temporary).resolve()
    source = work / 'Source.swift'
    source.write_text('struct Source {}\n')
    reference = {'path': 'Source.swift', 'sha256': hashlib.sha256(source.read_bytes()).hexdigest()}
    trace_reference = {'path': 'review.trace', 'sha256': 'a' * 64}
    cases, expected, python_results = [], [], []
    for kind in ['runtime', 'resource', 'relationship']:
        for bits in itertools.product([False, True], repeat=len(FLAGS)):
            flags = dict(zip(FLAGS, bits))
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
    compiler = str(Path.home() / 'Library/Developer/Toolchains/swift-6.4.1-RELEASE.xctoolchain/usr/bin/swiftc')
    assert Path(compiler).is_file(), 'The pinned Swift 6.4.1 toolchain is unavailable'
    version = subprocess.run([compiler, '--version'], capture_output=True, text=True, timeout=10, check=True).stdout
    assert 'Swift version 6.4.1' in version, version
    binary = work / 'native-check'
    sdk = Path('/Applications/Xcode.app/Contents/Developer/Platforms/MacOSX.platform/Developer/SDKs/MacOSX.sdk').resolve()
    assert sdk.is_dir(), 'The native macOS SDK is unavailable'
    command = [compiler, '-sdk', str(sdk), '-parse-as-library', *map(str, SOURCES), str(BASE / 'DifferentialMain.swift'), '-o', str(binary)]
    compiled = subprocess.run(command, capture_output=True, text=True, timeout=60)
    assert compiled.returncode == 0, compiled.stderr
    result = subprocess.run([str(binary), str(case_file)], capture_output=True, text=True, timeout=30, check=True)
    native_results = json.loads(result.stdout)
    mismatches = [index for index, values in enumerate(zip(expected, python_results, native_results)) if len(set(values)) != 1]
    observation = {'schemaVersion': 1, 'caseCount': len(cases), 'kindCount': 3, 'booleanDimensions': FLAGS,
        'mismatchCount': len(mismatches), 'mismatchIndexes': mismatches[:20],
        'passingCases': sum(expected), 'compiler': compiler, 'compilerVersion': version.strip(),
        'compileCommand': command, 'compileExitCode': compiled.returncode,
        'inputs': [{'path': str(path.relative_to(ROOT)), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()} for path in [PYTHON, *SOURCES, BASE / 'DifferentialMain.swift', Path(__file__).resolve()]],
        'scope': 'Exhaustive combinations of eleven independent guard variations over three concrete one-subject normalized record shapes; actual Python function and unmodified Swift production source are executed.',
        'limits': 'This is finite differential regression evidence, not a semantic translation certificate. Arbitrary strings/JSON shapes, multi-review aggregation, hashing attacks, source capture and UI navigation are outside this comparison.'}
    output = BASE / 'observations/differential.json'
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(observation, indent=2) + '\n')
    print(json.dumps({key: observation[key] for key in ['caseCount', 'mismatchCount', 'passingCases']}))
    assert not mismatches, observation
