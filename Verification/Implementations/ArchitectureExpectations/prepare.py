"""Prepare the original native routing assessment as an admitted checker tool."""
import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output', type=Path)
parser.add_argument('--refresh-config', action='store_true', help='Refresh the local replay configuration tool path/digest after rebuilding; use a fresh replay worktree')
parser.add_argument('--compiler', type=Path, default=Path.home() / 'Library/Developer/Toolchains/swift-6.4.1-RELEASE.xctoolchain/usr/bin/swiftc')
parser.add_argument('--sdk', type=Path, default=Path('/Applications/Xcode.app/Contents/Developer/Platforms/MacOSX.platform/Developer/SDKs/MacOSX.sdk'))
args = parser.parse_args()
output = (args.output or Path(tempfile.mkdtemp(prefix='invar-routing-checker-'))).resolve()
output.mkdir(parents=True, exist_ok=True)
sources = [ROOT / path for path in [
    'Sources/VerificationCore/Assessment/ProjectArchitectureAssessment.swift',
    'Sources/VerificationCore/Assessment/ProjectReportAssessment.swift',
    'Sources/VerificationCore/Assessment/ProjectWorkflowAssessment.swift',
    'Sources/VerificationCore/Domain/Canonical.swift', 'Sources/VerificationCore/Domain/InvarError.swift',
    'Verification/Implementations/ArchitectureExpectations/RoutingChecker.swift']]

def digest(path):
    value = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1048576), b''):
            value.update(chunk)
    return value.hexdigest()

inputs = [{'path': str(path.relative_to(ROOT)), 'sha256': digest(path)} for path in sources]
version = subprocess.run([str(args.compiler), '--version'], capture_output=True, text=True, timeout=10, check=True).stdout
assert 'Swift version 6.4.1' in version, version
binary = output / 'routing-checker'
command = [str(args.compiler), '-sdk', str(args.sdk.resolve()), '-whole-module-optimization', '-parse-as-library', *map(str, sources), '-o', str(binary)]
result = subprocess.run(command, capture_output=True, text=True, timeout=180)
assert result.returncode == 0, result.stdout + result.stderr
for reference in inputs:
    assert digest(ROOT / reference['path']) == reference['sha256'], 'Source changed during preparation'
lean = json.loads((ROOT / 'Verification/Specifications/ArchitectureTrace/tools.json').read_text())['lean']
provenance = {'schemaVersion': 1, 'command': command, 'exitCode': result.returncode,
              'compilerVersion': version.strip(), 'compilerSHA256': digest(args.compiler),
              'frontendSHA256': digest(args.compiler.parent / 'swift-frontend'), 'inputs': inputs,
              'binary': str(binary), 'binarySHA256': digest(binary)}
(BASE / 'native-provenance.json').write_text(json.dumps(provenance, indent=2) + '\n')
(BASE / 'tools.json').write_text(json.dumps({'native': str(binary), 'nativeSHA256': provenance['binarySHA256'],
                                          'lean': lean, 'leanSHA256': digest(lean)}, indent=2) + '\n')
if args.refresh_config:
    configuration_path = BASE / 'invar.json'
    configuration = json.loads(configuration_path.read_text())
    project = configuration['project']
    project['toolDigests'] = {path: identity for path, identity in project['toolDigests'].items()
                              if Path(path).name != 'routing-checker'}
    project['toolDigests'][str(binary)] = provenance['binarySHA256']
    builder = ROOT / 'Verification/Specifications/ArchitectureTrace/project_report.py'
    project['toolDigests'] = {path: identity for path, identity in project['toolDigests'].items()
                              if Path(path).name not in ['project_report.py', 'lean']}
    project['toolDigests'][str(builder)] = digest(builder)
    project['toolDigests'][lean] = digest(lean)
    project['reportBuilder'] = str(builder)
    configuration_path.write_text(json.dumps(configuration, indent=2) + '\n')
print(json.dumps({'native': str(binary), 'sha256': provenance['binarySHA256']}))
