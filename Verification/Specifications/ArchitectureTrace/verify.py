"""Execute independent WG15 checkers inside an Invar project attempt."""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path.cwd()
BASE = Path("Verification/Specifications/ArchitectureTrace")
OUTPUT = BASE / "observations"
PROJECT = BASE / "Project"
RUN = PROJECT / "runs" / "wg15"
SPEC = Path("Sources/InvarSkills/SPEC.md")
TOOLS = json.loads((ROOT / BASE / "tools.json").read_text())
BUILDER = ROOT / BASE / "project_report.py"


def ref(path):
    return {"path": str(path), "sha256": hashlib.sha256((ROOT / path).read_bytes()).hexdigest()}


def write(path, value):
    (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / path).write_text(json.dumps(value, indent=2) + "\n")


def execute(name, command, inputs, properties, method, bounds=None):
    receipt_path = OUTPUT / (name + "-receipt.json")
    if (ROOT / receipt_path).exists():
        receipt = json.loads((ROOT / receipt_path).read_text())
        for value in receipt["inputs"] + receipt["outputs"]:
            assert ref(value["path"]) == value, "Retained evidence changed"
        return receipt_path
    result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, timeout=60)
    log = OUTPUT / (name + ".txt")
    (ROOT / log).write_text(result.stdout)
    success = result.returncode == 0
    if name == "tlc":
        success = success and "Model checking completed. No error has been found." in result.stdout
    if name == "lean":
        success = success and all("ArchitectureTrace." + p in result.stdout for p in properties)
        success = success and "sorryAx" not in result.stdout
    claim = {"id": "wg15-" + name, "requirements": ["WG15"],
             "domain": "specification.architectureTrace", "outcome": "passed" if success else "notVerified",
             "scope": "WG15 independent architecture coverage contract; concrete source correspondence is not claimed",
             "method": method,
             "obligations": [{**ref(inputs[0]), "selector": p} for p in properties]}
    if bounds:
        claim["bounds"] = bounds
    if not success:
        claim["reason"] = "Checker did not establish the named obligations; inspect retained output"
    write(receipt_path, {"schemaVersion": 2, "activity": "specificationCheck", "command": command,
                         "executed": True, "exitCode": result.returncode,
                         "inputs": [ref(p) for p in inputs] + [ref(SPEC), ref(BASE / "OBLIGATIONS.md")],
                         "outputs": [ref(log)], "claims": [claim]})
    return receipt_path


OUTPUT.mkdir(parents=True, exist_ok=True)
RUN.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory(prefix="wg15-", dir=ROOT / BASE) as temporary:
    scratch = Path(temporary)
    tla = BASE / "ArchitectureTrace.tla"
    cfg = BASE / "ArchitectureTrace.cfg"
    lean = BASE / "ArchitectureTrace.lean"
    tlc_command = [TOOLS["java"], "-Xmx512m", "-Djava.io.tmpdir=" + str(scratch),
                   "-cp", TOOLS["tlc"], "tlc2.TLC", "-workers", "1", "-metadir", str(scratch / "states"),
                   "-config", str(ROOT / cfg), str(ROOT / tla)]
    receipts = [execute("tlc", tlc_command, [tla, cfg],
                        ["NoUncoveredIntegration", "NoPlannedIntegration", "CurrentReviewOnly"], "modelCheck",
                        "3 declared items; 5 binding statuses; all review subsets; 2 snapshots; absent/present implementation; exhaustive state exploration; no fairness or pruning"),
                execute("lean", [TOOLS["lean"], "-DwarningAsError=true", str(lean)], [lean],
                        ["everyDeclaredItemCovered", "staleBindingCannotPass", "runtimeEntryMustBeUnique",
                         "dependencyCannotMasqueradeAsOwnership", "sourceFreeCannotPassIntegration"], "proof")]
    if not (ROOT / OUTPUT / "vacuity.txt").exists():
        results = []
        for invariant in ["NeverSpecificationPass", "NeverIntegrationPass"]:
            probe = scratch / (invariant + ".cfg")
            probe.write_text("CONSTANT Items = {runtime, boundary, relationship}\nSPECIFICATION Spec\nINVARIANT " + invariant + "\nCHECK_DEADLOCK FALSE\n")
            command = tlc_command.copy()
            command[command.index("-config") + 1] = str(probe)
            command[command.index("-metadir") + 1] = str(scratch / invariant)
            result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=60)
            assert result.returncode != 0 and "Invariant " + invariant + " is violated" in result.stdout, result.stdout
            results.append(result.stdout)
        mutant = scratch / "ArchitectureTrace.tla"
        mutant.write_text((ROOT / tla).read_text().replace("                   /\\ \\A item \\in Items: bindings[item] = \"valid\" /\\ item \\in reviewed\n", ""))
        command = tlc_command.copy()
        command[-1] = str(mutant)
        command[command.index("-metadir") + 1] = str(scratch / "mutant")
        result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=60)
        assert result.returncode != 0 and "Invariant NoUncoveredIntegration is violated" in result.stdout, result.stdout
        results.append(result.stdout)
        (ROOT / OUTPUT / "vacuity.txt").write_text("\n".join(results))

reviews = [BASE / "requirements-review.json"]
if (ROOT / BASE / "specification-review.json").exists():
    reviews.append(BASE / "specification-review.json")
manifest = {"schemaVersion": 2, "title": "WG15 architecture trace specification",
            "inventory": {"source": ref(SPEC), "sections": [{"heading": "### Architecture trace coverage", "kind": "table"}]},
            "productionInputs": [], "architectureInputs": [ref("ARCHITECTURE.dsl")],
            "governingDocuments": [ref("SPEC.md"), ref(BASE / "OBLIGATIONS.md")],
            "requirements": [{"id": "WG15", "specification": {"claims": ["wg15-tlc", "wg15-lean"]},
                              "implementation": {"claims": [], "reason": "Pre-implementation specification gate; production model checking remains due after implementation"},
                              "correspondence": {"claims": [], "reason": "Independent requirement models do not establish source correspondence"}}],
            "reviews": [ref(p) for p in reviews], "receipts": [ref(p) for p in receipts]}
write(RUN / "manifest.json", manifest)
module_spec = importlib.util.spec_from_file_location("project_report", BUILDER)
builder = importlib.util.module_from_spec(module_spec)
module_spec.loader.exec_module(builder)
document = builder.build(ROOT, manifest)
write(PROJECT / "Report.json", document)
print(json.dumps({"manifest": str(RUN / "manifest.json"), "report": str(PROJECT / "Report.json")}))
raise SystemExit({"passed": 0, "failed": 5, "incomplete": 6}[document["metadata"]["verificationReport"]["outcome"]])
