"""Prepare the source-bound native predicate as a pinned project checker tool."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[3]
BASE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output', type=Path)
parser.add_argument('--compiler', type=Path, default=Path.home() / 'Library/Developer/Toolchains/swift-6.4.1-RELEASE.xctoolchain/usr/bin/swiftc')
parser.add_argument('--sdk', type=Path, default=Path('/Applications/Xcode.app/Contents/Developer/Platforms/MacOSX.platform/Developer/SDKs/MacOSX.sdk'))
args = parser.parse_args()
output = (args.output or Path(tempfile.mkdtemp(prefix='invar-bounded-checker-'))).resolve()
output.mkdir(parents=True, exist_ok=True)
compiler, sdk = args.compiler, args.sdk.resolve()
sources = [ROOT / path for path in [
    'Sources/VerificationCore/Assessment/ProjectArchitectureAssessment.swift',
    'Sources/VerificationCore/Assessment/ProjectReportAssessment.swift',
    'Sources/VerificationCore/Assessment/ProjectWorkflowAssessment.swift',
    'Sources/VerificationCore/Domain/Canonical.swift',
    'Sources/VerificationCore/Domain/InvarError.swift',
    'Verification/Implementations/ArchitectureTrace/DifferentialMain.swift']]

def digest(path):
    value = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1048576), b''):
            value.update(chunk)
    return value.hexdigest()

identities = [{'path': str(path.relative_to(ROOT)), 'sha256': digest(path)} for path in sources]
frontend = compiler.parent / 'swift-frontend'
frontend_digest = digest(frontend)
version = subprocess.run([str(compiler), '--version'], capture_output=True, text=True, timeout=10, check=True).stdout
assert 'Swift version 6.4.1' in version, version
binary = output / 'native-check'
command = [str(compiler), '-sdk', str(sdk), '-whole-module-optimization', '-parse-as-library', *map(str, sources), '-o', str(binary)]
compiled = subprocess.run(command, capture_output=True, text=True, timeout=180)
log = BASE / 'observations/native-tool-compile.txt'
log.write_text(compiled.stdout + compiled.stderr)
assert compiled.returncode == 0, compiled.stderr
assert digest(frontend) == frontend_digest, 'Compiler dependency changed during preparation'
for identity in identities:
    assert digest(ROOT / identity['path']) == identity['sha256'], 'Source changed during preparation'
provenance = {'schemaVersion': 1, 'kind': 'preparedNativePredicate', 'command': command,
    'exitCode': compiled.returncode, 'compiler': str(compiler), 'compilerSHA256': digest(compiler),
    'compilerFrontend': str(frontend), 'compilerFrontendSHA256': frontend_digest,
    'compilerVersion': version.strip(), 'sdk': str(sdk), 'inputs': identities,
    'binary': str(binary), 'binarySHA256': digest(binary),
    'scope': 'Unmodified production architecture predicate and its original supporting helpers, linked with the finite-vector entry point; prepared before Invar admission.'}
(BASE / 'native-tool-provenance.json').write_text(json.dumps(provenance, indent=2) + '\n')
tools_path = BASE / 'bounded-tools.json'
tools = json.loads(tools_path.read_text())
tools.update(nativeValidator=str(binary), nativeValidatorSHA256=provenance['binarySHA256'])
tools_path.write_text(json.dumps(tools, indent=2) + '\n')
config_path = BASE / 'invar.json'
configuration = json.loads(config_path.read_text())
configuration['project']['toolDigests'][str(binary)] = provenance['binarySHA256']
for name in ['prepare-native.py', 'native-tool-provenance.json', 'observations/native-tool-compile.txt']:
    path = str((BASE / name).relative_to(ROOT))
    if path not in configuration['project']['contracts']:
        configuration['project']['contracts'].append(path)
config_path.write_text(json.dumps(configuration, indent=2) + '\n')
print(json.dumps({'binary': str(binary), 'sha256': provenance['binarySHA256']}))
