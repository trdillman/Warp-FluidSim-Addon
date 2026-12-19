"""Project-local Blender Delivery Kit command line. Python 3.10+, standard library."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

import check_blender_contract as contract_checker


PACKAGE = Path(__file__).resolve().parents[1]
PROJECT = PACKAGE.parent


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(path):
    return contract_checker.load(path)


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + "." + str(os.getpid()) + ".tmp")
    temporary.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def resolve(project, value):
    path = Path(value)
    return (project / path).resolve() if not path.is_absolute() else path.resolve()


def reference(project, path):
    path = path.resolve()
    return path.relative_to(project).as_posix() if path.is_relative_to(project) else str(path)


def record(project, path):
    require(path.is_file(), "Missing input file: " + str(path))
    return {"path": reference(project, path), "sha256": digest(path)}


def checked_file(project, item):
    require(isinstance(item, dict), "Invalid file receipt")
    path = resolve(project, item["path"])
    require(path.is_file() and digest(path) == item["sha256"], "Changed or missing frozen file: " + str(path))
    return path


def config(project):
    data = load(project / ".blender-delivery/project.json")
    require(data.get("schema_version") == 1, "Unsupported project configuration schema")
    return data


def contract_path(project, args):
    return resolve(project, args.contract or config(project)["contract"])


def validate_plan(contract):
    result = contract_checker.validate_plan(contract)
    require(contract.get("delivery_scope") in ("pilot", "release"), "Contract requires delivery_scope pilot or release")
    for journey in contract["journeys"]:
        identifiers = journey.get("assertion_ids")
        require(isinstance(identifiers, list) and identifiers and
                all(isinstance(value, str) and value.strip() for value in identifiers),
                journey["id"] + ": requires named semantic assertion_ids")
        require(len(identifiers) == len(set(identifiers)), journey["id"] + ": duplicate assertion_ids")
    return result


def state_command(project, args):
    command = [sys.executable, str(PACKAGE / "bin/delivery_workflow.py"), args.action,
               "--project", str(project)]
    for field in ("goal", "role", "progress", "next", "evidence", "finding", "decision"):
        value = getattr(args, field, None)
        if value:
            command.extend(["--" + field, str(value)])
    return subprocess.run(command, check=False).returncode


def initialize(project, args):
    require(project.is_dir(), "Project directory does not exist")
    path = project / ".blender-delivery/project.json"
    require(not (project / ".agent/delivery/state.json").exists(),
            "Existing delivery state. Run bdk.py resume. If the handoff is missing, inspect bdk.py status and create a handoff.")
    require(args.goal and args.goal.strip(), "Owner vision is required")
    existing = path.exists()
    if existing:
        data = config(project)
        for field in ("contract", "acceptance"):
            value = data.get(field)
            require(isinstance(value, str) and value.strip(), "Project configuration requires " + field)
            require(resolve(project, value).is_relative_to(project), field + " must be inside the project")
        checks = data.get("release_checks")
        require(isinstance(checks, list), "Project configuration release_checks must be a list")
        for command in checks:
            require(isinstance(command, list) and command and all(isinstance(value, str) for value in command),
                    "Project configuration release_checks must contain argument arrays")
        if args.contract:
            require(resolve(project, args.contract) == resolve(project, data["contract"]),
                    "--contract conflicts with the existing project configuration. Deliberately reconcile the configuration before initialization.")
    else:
        contract = args.contract or "docs/product-contract.json"
        target = resolve(project, contract)
        require(target.is_relative_to(project), "Contract must be inside the project")
        data = {"schema_version": 1, "contract": reference(project, target),
                "acceptance": "docs/delivery-acceptance.json", "release_checks": []}
    code = state_command(project, args)
    if code == 0:
        if existing:
            print("BDK_INITIALIZED. Existing project configuration preserved. Inspect the current contract and continue discovery.")
        else:
            write_json(path, data)
            print("BDK_INITIALIZED. Derive project requirements before creating the contract.")
    return code


def freeze(project, args):
    contract = contract_path(project, args)
    validate_plan(load(contract))
    inputs = [resolve(project, value) for value in args.inputs]
    require(inputs, "Freeze requires the actual acceptance scripts or other validation inputs")
    candidate = resolve(project, args.candidate)
    output = resolve(project, args.output or ".agent/delivery/freeze.json")
    require(output != candidate and output != contract and output not in inputs, "Freeze output overlaps its input")
    require(not output.exists(), "Freeze exists. Use a new --output to retain previous evidence.")
    data = {"schema_version": 1, "candidate": record(project, candidate),
            "contract": record(project, contract), "inputs": [record(project, item) for item in inputs]}
    write_json(output, data)
    print(json.dumps({"status": "FROZEN", "manifest": str(output), **data}))
    return 0


def verified_results(project, args):
    manifest = load(resolve(project, args.freeze))
    require(manifest.get("schema_version") == 1, "Unsupported freeze schema")
    candidate = checked_file(project, manifest["candidate"])
    contract = checked_file(project, manifest["contract"])
    require(isinstance(manifest.get("inputs"), list) and manifest["inputs"], "No frozen validation inputs")
    for item in manifest["inputs"]:
        checked_file(project, item)
    results_path = resolve(project, args.results)
    results = load(results_path)
    product_contract = load(contract)
    validate_plan(product_contract)
    result = contract_checker.validate(product_contract, results, results_path.parent,
                                       digest(candidate), digest(contract))
    rows = {row["id"]: row for row in results["results"]}
    for journey in product_contract["journeys"]:
        row = rows[journey["id"]]
        receipt = runtime_receipt(results_path.parent, row.get("run", results.get("run")),
                                  digest(candidate), journey)
        expected = journey["assertion_ids"]
        actual = row.get("assertion_ids")
        require(isinstance(actual, list) and len(actual) == len(expected) and set(actual) == set(expected),
                journey["id"] + ": result assertion mapping mismatch")
        require(all(receipt["assertions"].get(key) is True for key in expected),
                journey["id"] + ": missing semantic assertion")
    return result, manifest, results_path


def runtime_receipt(root, run, candidate_hash, journey):
    require(isinstance(run, dict), "Missing actual runtime identity")
    for key in ("gate_job_id", "node", "os", "gpu", "blender", "addon_module"):
        require(isinstance(run.get(key), str) and bool(run[key].strip()), "Runtime identity missing " + key)
    require(run.get("installed_candidate_sha256") == candidate_hash, "Installed candidate identity mismatch")
    proof = run.get("receipt", {})
    receipt_path = resolve(root, proof["path"])
    require(receipt_path.is_relative_to(root), "Runtime receipt escapes results directory")
    require(digest(receipt_path) == proof["sha256"], "Runtime receipt hash mismatch")
    receipt = load(receipt_path)
    require(receipt.get("candidate_sha256") == candidate_hash, "Runtime receipt candidate mismatch")
    require(receipt.get("surface") == journey["surface"], journey["id"] + ": runtime receipt surface mismatch")
    require(receipt.get("environment") == journey["environment"], journey["id"] + ": runtime receipt environment mismatch")
    assertions = receipt.get("assertions")
    require(isinstance(assertions, dict) and assertions, "Runtime receipt has no semantic assertions")
    require(all(value is True for value in assertions.values()), "Runtime assertion failed")
    require(assertions.get("installed_candidate_identity") is True, "Missing installed candidate identity assertion")
    return receipt


def qualify(project, args):
    result, manifest, results_path = verified_results(project, args)
    require(load(checked_file(project, manifest["contract"])).get("delivery_scope") == "release",
            "Frozen pilot contract cannot qualify a release")
    data = config(project)
    acceptance_path = resolve(project, args.acceptance or data["acceptance"])
    acceptance = load(acceptance_path)
    fixed = [resolve(project, args.freeze), results_path, acceptance_path]
    initial_hashes = {path: digest(path) for path in fixed}
    require(acceptance.get("schema_version") == 1, "Unsupported acceptance schema")
    require(acceptance.get("acceptance_mode") == "release", "Qualification requires explicit release acceptance mode")
    require(acceptance.get("candidate_sha256") == manifest["candidate"]["sha256"], "Acceptance candidate mismatch")
    require(acceptance.get("contract_sha256") == manifest["contract"]["sha256"], "Acceptance contract mismatch")
    require(bool(acceptance.get("scope")), "Acceptance needs the bounded outcome that was checked")
    require(bool(acceptance.get("reviewer")), "Acceptance needs an accountable reviewer")
    require(acceptance.get("intent_review") == "PASS", "Intent coverage review did not pass")
    for field in ("discovery", "tutorial"):
        checked_file(project, acceptance[field])
    findings = acceptance.get("findings")
    require(isinstance(findings, list), "Acceptance needs explicit findings dispositions")
    for finding in findings:
        require(isinstance(finding, dict) and finding.get("id") and finding.get("rationale"), "Invalid finding disposition")
        require(finding.get("status") in ("resolved", "outside_scope", "owner_accepted"),
                "Open in-scope finding: " + str(finding.get("id")))
        if finding["status"] == "resolved":
            checked_file(project, finding["evidence"])
        if finding["status"] == "owner_accepted":
            checked_file(project, finding["owner_authorization"])
    checks = data.get("release_checks")
    require(isinstance(checks, list) and checks, "Qualification requires configured project release checks")
    receipts = []
    for command in checks:
        require(isinstance(command, list) and command and all(isinstance(v, str) for v in command),
                "release_checks must contain argument arrays")
        completed = subprocess.run(command, cwd=project, check=False)
        require(completed.returncode == 0, "Project release check failed: " + repr(command))
        receipts.append({"command": command, "exit_code": completed.returncode})
    # A project release check must not change the candidate or checking inputs.
    for path, pin in initial_hashes.items():
        require(digest(path) == pin, "Release check changed verification data: " + str(path))
    for field in ("discovery", "tutorial"):
        checked_file(project, acceptance[field])
    verified_results(project, args)
    report = {"status": "DELIVERY_SCOPE_VERIFIED", "scope": acceptance["scope"],
              "candidate_sha256": manifest["candidate"]["sha256"],
              "contract_sha256": manifest["contract"]["sha256"],
              "results_sha256": digest(results_path), "acceptance_sha256": digest(acceptance_path),
              "release_checks": receipts,
              "limit": "Applies to the declared journeys and environments. Publishing requires owner authority."}
    if args.output:
        output = resolve(project, args.output)
        forbidden = {results_path, acceptance_path, resolve(project, args.freeze)}
        forbidden.update(checked_file(project, item) for item in
                         [manifest["candidate"], manifest["contract"], *manifest["inputs"]])
        require(output not in forbidden, "Report output overlaps checking inputs")
        write_json(output, report)
    print(json.dumps(report))
    return 0


def collections(project):
    folder = project / ".blender-delivery"
    registry = load(folder / "collection.json")
    require(registry.get("schema_version") == 1, "Unsupported collection schema")
    require(registry.get("version") and registry.get("name"), "Collection identity missing")
    entries = list(registry["collections"])
    for path in sorted((folder / "collections").glob("*.json")):
        extension = load(path)
        require(extension.get("schema_version") == 1, "Unsupported extension schema: " + str(path))
        entries.extend(extension["collections"])
    return registry, sorted(entries, key=lambda entry: (entry.get("priority", 100), entry["id"]))


def check_package(project):
    registry, entries = collections(project)
    seen = set()
    skills_seen = set()
    names_seen = set()
    for collection in entries:
        require(collection["id"] not in seen, "Duplicate collection")
        seen.add(collection["id"])
        require(isinstance(collection.get("priority", 100), int), "Collection priority must be an integer")
        for location in collection.get("skills", []):
            require(location not in skills_seen, "Conflicting skill registration: " + location)
            skills_seen.add(location)
            path = resolve(project, location)
            require(path.is_relative_to(project / ".agents/skills"), "Skill path escapes project skills")
            text = (path / "SKILL.md").read_text(encoding="utf-8")
            require(text.startswith("---\n") and "\nname: " in text and "\ndescription: " in text,
                    "Missing skill frontmatter: " + str(path))
            name = re.search(r"^name: ([a-z0-9-]+)$", text.split("---", 2)[1], flags=re.MULTILINE)
            require(name is not None and name.group(1) == path.name, "Skill name must match its folder: " + location)
            require(name.group(1) not in names_seen, "Conflicting skill name: " + name.group(1))
            names_seen.add(name.group(1))
        for location in collection.get("references", []):
            path = resolve(project, location)
            require(path.is_relative_to(project) and path.is_file(), "Missing or external reference: " + location)
    print(json.dumps({"status": "PACKAGE_VALID", "name": registry["name"], "version": registry["version"],
                      "collections": len(seen)}))
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["init", "status", "update", "handoff", "resume", "plan", "freeze", "verify", "qualify", "check-package", "collections"])
    parser.add_argument("--project", type=Path, default=PROJECT)
    parser.add_argument("--contract")
    parser.add_argument("--goal")
    parser.add_argument("--role", choices=["MA", "OA"], default="MA")
    for field in ("progress", "next", "evidence", "finding", "decision", "candidate", "results", "output", "acceptance"):
        parser.add_argument("--" + field)
    parser.add_argument("--inputs", nargs="+", default=[])
    parser.add_argument("--freeze", default=".agent/delivery/freeze.json")
    args = parser.parse_args()
    project = args.project.resolve()
    try:
        if args.action == "check-package":
            return check_package(project)
        if args.action == "collections":
            check_package(project)
            print(json.dumps(collections(project)[1], indent=2))
            return 0
        if args.action == "init":
            return initialize(project, args)
        if args.action in ("status", "update", "handoff", "resume"):
            return state_command(project, args)
        if args.action == "plan":
            print(json.dumps(validate_plan(load(contract_path(project, args)))))
            return 0
        if args.action == "freeze":
            require(args.candidate, "--candidate is required")
            return freeze(project, args)
        require(args.results, "--results is required")
        if args.action == "verify":
            print(json.dumps(verified_results(project, args)[0]))
            return 0
        return qualify(project, args)
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as error:
        print(json.dumps({"status": "REJECTED", "reason": str(error)}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
