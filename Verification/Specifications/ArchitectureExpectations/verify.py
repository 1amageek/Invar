"""Check WG16-WG19 independently inside an Invar project attempt."""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess

ROOT = Path.cwd()
BASE = Path("Verification/Specifications/ArchitectureExpectations")
SHARED = Path("Verification/Specifications/ArchitectureTrace")
SPEC = Path("Sources/InvarSkills/SPEC.md")
OUTPUT = BASE / "observations"
RUN = BASE / "Project/runs/expectations"
PROOF = BASE / "Expectations.lean"
OBLIGATIONS = {
    "WG16": ["missingBaselineReturnsRequirements", "readyRequiresIndependentComparisons",
             "everyExpectedEdgeIsExact", "missingExpectedEdgeReturnsRequirements",
             "validIndependentInputsCanPass", "omittedSendWitness"],
    "WG17": ["wrongOperationAnchorReturnsRequirements", "everyExpectedEdgeIsExact",
             "unrelatedOperationAtValidAnchorWitness"],
    "WG18": ["wrongObservedPairReturnsIntegration", "readyRequiresIndependentComparisons", "wrongPairWitness"],
    "WG19": ["missingSubordinateSpecificationReturnsRequirements", "sourceFreeSpecificationUnaffected",
             "omittedSubordinateSpecificationWitness"],
}


def ref(path):
    return {"path": str(path), "sha256": hashlib.sha256((ROOT / path).read_bytes()).hexdigest()}


def write(path, value):
    (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / path).write_text(json.dumps(value, indent=2) + "\n")


OUTPUT.mkdir(parents=True, exist_ok=True)
RUN.mkdir(parents=True, exist_ok=True)
receipt_path = OUTPUT / "lean-receipt.json"
if (ROOT / receipt_path).exists():
    receipt = json.loads((ROOT / receipt_path).read_text())
    for value in receipt["inputs"] + receipt["outputs"]:
        assert ref(value["path"]) == value, "Retained checker evidence changed"
else:
    tools = json.loads((ROOT / SHARED / "tools.json").read_text())
    command = [tools["lean"], "-DwarningAsError=true", str(PROOF)]
    result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, timeout=60)
    log = OUTPUT / "lean.txt"
    (ROOT / log).write_text(result.stdout)
    names = {name for values in OBLIGATIONS.values() for name in values}
    success = result.returncode == 0 and "sorryAx" not in result.stdout and all(
        "Expectations." + name in result.stdout for name in names)
    claims = []
    for requirement, names in OBLIGATIONS.items():
        claim = {"id": requirement.lower() + "-lean", "requirements": [requirement],
                 "domain": "specification.independentExpectations", "method": "proof",
                 "scope": "Independent finite comparison contract; actual parser, capture and source correspondence remain unverified",
                 "outcome": "passed" if success else "notVerified",
                 "obligations": [{**ref(PROOF), "selector": name} for name in names]}
        if not success:
            claim["reason"] = "Lean did not establish every required named theorem; inspect the original checker output"
        claims.append(claim)
    write(receipt_path, {"schemaVersion": 2, "activity": "specificationCheck",
                         "command": command, "executed": True, "exitCode": result.returncode,
                         "inputs": [ref(PROOF), ref(SPEC), ref(BASE / "OBLIGATIONS.md")],
                         "outputs": [ref(log)], "claims": claims})

reviews = [BASE / "requirements-review.json"]
if (ROOT / BASE / "specification-review.json").exists():
    reviews.append(BASE / "specification-review.json")
manifest = {"schemaVersion": 2, "title": "Independent architecture expectation specification",
            "inventory": {"source": ref(SPEC), "sections": [{"heading": "### Independent architecture expectations", "kind": "table"}]},
            "productionInputs": [], "architectureInputs": [ref("ARCHITECTURE.dsl")],
            "governingDocuments": [ref("SPEC.md"), ref(BASE / "OBLIGATIONS.md")],
            "requirements": [{"id": requirement,
                              "specification": {"claims": [requirement.lower() + "-lean"]},
                              "implementation": {"claims": [], "reason": "Pre-implementation gate; actual implementation checks are due after implementation"},
                              "correspondence": {"claims": [], "reason": "Requirements models do not establish source correspondence"}}
                             for requirement in OBLIGATIONS],
            "reviews": [ref(path) for path in reviews], "receipts": [ref(receipt_path)]}
write(RUN / "manifest.json", manifest)
builder_spec = importlib.util.spec_from_file_location("project_report", ROOT / SHARED / "project_report.py")
builder = importlib.util.module_from_spec(builder_spec)
builder_spec.loader.exec_module(builder)
document = builder.build(ROOT, manifest)
write(BASE / "Project/Report.json", document)
print(json.dumps({"manifest": str(RUN / "manifest.json"), "report": str(BASE / "Project/Report.json")}))
raise SystemExit({"passed": 0, "failed": 5, "incomplete": 6}[document["metadata"]["verificationReport"]["outcome"]])
