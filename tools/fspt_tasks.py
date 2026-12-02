#!/usr/bin/env python3
"""Portable FSPT task catalogue, remote claims and evidence submissions.

Uses Python's standard library and Git. Does not run product commands, download
models, start Blender, acquire GPU leases, or interpret images. The checks here
validate coordination and evidence structure; a reviewer establishes the claim.
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import uuid

BASE = "docs/fspt/execution"
CATALOGUE = BASE + "/catalogue.json"
LEDGER = BASE + "/ledger.json"
DEFAULT_BRANCH = "planning/fspt-task-queue-20261202"
NATIVE = {"WIN_GPU", "WIN_GUI_GPU", "LINUX_GPU"}


class TaskError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise TaskError(message)


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def encoded(value):
    return (json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True) + "\n").encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def file_digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def validate_catalogue(catalogue, ledger):
    require(catalogue.get("schema_version") == ledger.get("schema_version") == 1,
            "Unsupported catalogue or ledger schema")
    require(catalogue.get("catalogue_id") == ledger.get("catalogue_id"), "Catalogue/ledger mismatch")
    tasks = {t["id"]: t for t in catalogue["tasks"]}
    require(len(tasks) == len(catalogue["tasks"]), "Duplicate task IDs")
    require(set(tasks) == set(ledger["tasks"]), "Ledger task inventory differs from catalogue")
    for task in tasks.values():
        require(re.fullmatch(r"FSPT-\d{3,}", task["id"]), "Invalid stable task ID")
        require(task.get("gate") and task.get("model") and task.get("reviewer_model"),
                "Task lacks a gate or model profile: " + task["id"])
        require(set(task["depends_on"]) <= set(tasks), "Unknown dependency: " + task["id"])
        require(set(task.get("conditional_instances", [])) <= set(tasks),
                "Unknown conditional instance: " + task["id"])
        require(task.get("cleanup_mode") in {None, "acquired", "delegated", "process"},
                "Unknown runtime ownership mode: " + task["id"])
        require(not (task["environment"] in NATIVE and task.get("cleanup_mode") == "process"),
                "GPU task cannot use process-only cleanup")
    visiting, visited = set(), set()

    def visit(key):
        require(key not in visiting, "Dependency cycle at " + key)
        if key in visited:
            return
        visiting.add(key)
        for dependency in tasks[key]["depends_on"]:
            visit(dependency)
        visiting.remove(key)
        visited.add(key)

    for key in tasks:
        visit(key)
    return tasks


def selection(raw, tasks):
    result = []
    for piece in raw.split(","):
        piece = piece.strip().upper().replace("FSPT-", "")
        require(re.fullmatch(r"\d+(?:-\d+)?", piece), "Use a task number, range, or comma-separated selection")
        bounds = [int(x) for x in piece.split("-")]
        first, last = bounds[0], bounds[-1]
        require(0 < first <= last and last - first < 5000, "Invalid task range")
        for n in range(first, last + 1):
            key = f"FSPT-{n:03d}"
            require(key in tasks, "Unknown task " + key)
            if key not in result:
                result.append(key)
    return result


def dependency_bindings(task, ledger, selected_instances=()):
    result = {}
    for key in dict.fromkeys([*task["depends_on"], *selected_instances]):
        row = ledger["tasks"][key]
        require(row["status"] == "ACCEPTED", "Unaccepted dependency " + key)
        result[key] = row["submission"]["sha256"]
    return result


def owns_runtime(task):
    return task["environment"] in NATIVE or bool(task.get("cleanup_mode"))


def cleanup_complete(record, task=None):
    cleanup = record.get("cleanup", {})
    if task and task.get("cleanup_mode") == "process":
        return all(cleanup.get(k) is True for k in
                   ("owned_jobs_drained", "owned_resources_retired", "owned_private_profiles_retired"))
    if task and task.get("cleanup_mode") == "delegated":
        keys = ("owned_jobs_drained", "delegated_work_settled", "owned_listener_retired",
                "owned_resources_retired", "owner_lease_unchanged", "owner_lease_healthy",
                "owned_private_profiles_retired")
        return (all(cleanup.get(k) is True for k in keys)
                and cleanup.get("owner_release_attempted") is False
                and cleanup.get("lease_retired") is not True)
    return all(cleanup.get(k) is True for k in
               ("owned_jobs_drained", "lease_retired", "lease_clean", "private_profile_retired"))


def verify_cleanup_evidence(record, paths):
    refs = record.get("cleanup", {}).get("evidence", [])
    require(refs and set(refs) <= paths,
            "Clean retirement requires correlated original cleanup evidence")


def verify_artifacts(record, root):
    require(root, "An evidence root is required")
    root = Path(root).resolve(strict=True)
    artifacts = record.get("artifacts", [])
    require(artifacts, "No evidence artifacts supplied")
    paths = set()
    for entry in artifacts:
        name = entry.get("path", "")
        require(name and "\\" not in name and not Path(name).is_absolute()
                and ".." not in Path(name).parts and ":" not in name,
                "Artifact path must be a relative path within evidence root")
        require(name not in paths, "Duplicate artifact path")
        paths.add(name)
        path = (root / name).resolve(strict=True)
        require(path.is_file() and path.is_relative_to(root), "Artifact escapes evidence root")
        require(entry.get("durable_uri"), "Artifact requires a durable locator")
        require(re.fullmatch(r"[a-f0-9]{64}", entry.get("sha256", "")), "Invalid artifact hash")
        require(file_digest(path) == entry["sha256"], "Evidence hash mismatch: " + name)
    return paths


def validate_gates(task, record, artifact_paths=None):
    rows = record.get("gate_results", [])
    expected = set(range(1, len(task["gate"]) + 1))
    require(len(rows) == len(expected) and {r.get("gate") for r in rows} == expected,
            "Every task gate needs exactly one result")
    for row in rows:
        require(row.get("result") == "PASS" and row.get("observation"), "Gate is not supported by a passing observation")
        if artifact_paths is not None:
            require(row.get("evidence") and set(row["evidence"]) <= artifact_paths,
                    "Gate references missing evidence")
    instances = task.get("matrix_instances", [])
    if instances:
        required = {x["key"] for x in instances if x.get("required", True)}
        found = record.get("instance_results", [])
        require(len(found) == len({x.get("key") for x in found}), "Duplicate matrix instance")
        require(required <= {x.get("key") for x in found if x.get("result") == "PASS"},
                "Every required matrix instance must pass separately")
        if artifact_paths is not None:
            for row in found:
                require(row.get("evidence") and set(row["evidence"]) <= artifact_paths,
                        "Matrix instance lacks its own evidence")


class GitQueue:
    """Normal fast-forward pushes serialize writes without touching the worktree."""

    def __init__(self, repo, remote, branch):
        self.repo = Path(repo).resolve()
        self.remote, self.branch = remote, branch
        require(re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", remote), "Use a configured Git remote name")
        self.git("check-ref-format", "refs/heads/" + branch)
        self.ref = "refs/fspt-task-queue/" + uuid.uuid4().hex

    def git(self, *args, data=None, env=None, check=True):
        process = subprocess.run(["git", "-C", str(self.repo), *args], input=data,
                                 capture_output=True, env=env, timeout=90)
        if check and process.returncode:
            # Never echo remote stderr: a misconfigured URL might contain credentials.
            raise TaskError("Git operation failed: " + args[0] + "; inspect your configured access locally")
        return process

    def fetch(self):
        self.git("fetch", "--no-tags", self.remote, "refs/heads/" + self.branch + ":" + self.ref)
        return self.git("rev-parse", self.ref).stdout.decode().strip()

    def blob(self, sha, path):
        return self.git("show", sha + ":" + path).stdout

    def snapshot(self, offline=False):
        if offline:
            return None, read_json(self.repo / CATALOGUE), read_json(self.repo / LEDGER)
        head = self.fetch()
        return head, json.loads(self.blob(head, CATALOGUE)), json.loads(self.blob(head, LEDGER))

    def transact(self, operation, message):
        for _ in range(4):
            head, catalogue, ledger = self.snapshot()
            tasks = validate_catalogue(catalogue, ledger)
            old = encoded(ledger)
            additions, result = operation(tasks, catalogue, ledger, head)
            if old == encoded(ledger) and not additions:
                return {"remote_head": head, "idempotent": True, **result}
            files = {LEDGER: encoded(ledger), **{k: encoded(v) for k, v in additions.items()}}
            with tempfile.TemporaryDirectory(prefix="fspt-task-index-") as temp:
                env = os.environ.copy()
                env["GIT_INDEX_FILE"] = str(Path(temp) / "index")
                self.git("read-tree", head, env=env)
                for path, body in files.items():
                    require(path.startswith(BASE + "/") and ".." not in Path(path).parts,
                            "Coordination write outside task namespace")
                    blob = self.git("hash-object", "-w", "--stdin", data=body).stdout.decode().strip()
                    self.git("update-index", "--add", "--cacheinfo", "100644", blob, path, env=env)
                tree = self.git("write-tree", env=env).stdout.decode().strip()
                commit = self.git("commit-tree", tree, "-p", head, data=(message + "\n").encode()).stdout.decode().strip()
                pushed = self.git("push", self.remote, commit + ":refs/heads/" + self.branch, check=False)
                if pushed.returncode == 0:
                    # A second writer may already have appended; ancestry still proves our write survived.
                    observed = self.fetch()
                    require(self.git("merge-base", "--is-ancestor", commit, observed, check=False).returncode == 0,
                            "Published write could not be confirmed; do not repeat blindly")
                    return {"remote_commit": commit, "remote_head": observed, **result}
                # Resolve a lost push response before retrying. No force push is ever used.
                observed = self.fetch()
                if self.git("merge-base", "--is-ancestor", commit, observed, check=False).returncode == 0:
                    return {"remote_commit": commit, "remote_head": observed, "reconciled": True, **result}
                if observed == head:
                    raise TaskError("Push rejected without a competing update; inspect repository access")
        raise TaskError("Queue changed repeatedly; retry after reading its current state")

    def close(self):
        self.git("update-ref", "-d", self.ref, check=False)


def task_prompt(task, row, catalogue):
    lines = [f"# {task['id']} — {task['title']}", "",
             f"Status: {row['status']} | Model: {task['model']} | Independent reviewer: {task['reviewer_model']}",
             f"Environment: {task['environment']} | Dependencies: {', '.join(task['depends_on']) or 'none'}", "",
             "Read docs/fspt/execution/RUN_TASK.md and the repository AGENTS.md. Claim this task in the remote queue before editing. A requested range is a selection, not permission to skip dependencies or run native jobs concurrently.", ""]
    if task.get("conditional_on"):
        lines += ["Conditional (" + task.get("condition_type", "authorization") + "): "
                  + task["conditional_on"], ""]
    if task.get("expansion_required"):
        lines += ["Inventory expansion required: publish the finite child tasks and independent expansion/no-child review before claiming this coverage parent. See docs/fspt/execution/EXPAND_INVENTORY.md.", ""]
    if task.get("parameters"):
        lines += ["Exact instance parameters:", "```json",
                  json.dumps(task["parameters"], indent=2), "```", ""]
    if task.get("model_characterization"):
        lines += ["Recommended capability: " + task["model_characterization"],
                  "Assignment reason: " + task.get("reason", "See model profiles."), ""]
    if task.get("cleanup_mode"):
        lines += ["Native cleanup mode: " + task["cleanup_mode"], ""]
    for title, key in [("Inputs", "inputs"), ("Owned files", "files"), ("Steps", "steps"),
                       ("Pass gate", "gate"), ("Outputs", "outputs"), ("Evidence", "evidence"),
                       ("Requirement sources", "requirement_refs"),
                       ("Required instance tasks", "required_instances"),
                       ("Conditional instance tasks", "conditional_instances")]:
        if key.endswith("instances") and not task.get(key):
            continue
        lines += ["## " + title, ""]
        lines += [f"{n}. {value}" for n, value in enumerate(task.get(key, []), 1)] or ["See runbook."]
        lines.append("")
    lines += ["Negative control: " + task.get("negative_control", "See task contract."), "",
              "Failure action: " + task.get("failure_action", "Retain the failed attempt and block dependent work."), "",
              "Submit hashes and original evidence. Do not self-accept, weaken a gate, merge to the primary branch, release, or change runtime policy."]
    return "\n".join(lines)


def actor_check(args):
    for value in (args.actor, args.session):
        require(re.fullmatch(r"[A-Za-z0-9_.:@/-]{1,100}", value or ""), "Use a nonsecret actor/session identifier")


def mutate(args, queue):
    actor_check(args)
    require(not args.offline, "Offline snapshots cannot publish claims or completion")
    supplied = read_json(args.record) if getattr(args, "record", None) else None
    condition = read_json(args.condition_record) if getattr(args, "condition_record", None) else None

    def operation(tasks, catalogue, ledger, head):
        keys = selection(args.selection, tasks)
        require(len(keys) == 1, "Mutations claim or submit ONE task at a time; use show for ranges")
        key = keys[0]
        task, row = tasks[key], ledger["tasks"][key]
        additions = {}
        timestamp = now()
        if args.action == "claim":
            require(not task.get("expansion_required"),
                    "Inventory expansion and its independent plan review must publish the finite child tasks first")
            require(re.fullmatch(r"[0-9a-f]{40}", args.candidate or ""), "Candidate must be a full source commit SHA")
            if row["status"] == "CLAIMED" and row.get("claim", {}).get("actor") == args.actor and row["claim"].get("session") == args.session:
                require(row["claim"]["candidate_sha"] == args.candidate, "Retry changed candidate")
                return {}, {"task": key, "status": "CLAIMED", "attempt_id": row["claim"]["attempt_id"]}
            require(row["status"] in {"PLANNED", "FAILED", "BLOCKED"}, "Task already claimed, submitted or accepted")
            require(not row.get("holds_locks"), "Prior ownership is unresolved; no automatic claim stealing")
            selected = (condition or {}).get("selected_instances", [])
            require(isinstance(selected, list) and all(isinstance(k, str) for k in selected)
                    and len(selected) == len(set(selected)), "Selected instances must be unique task IDs")
            require(set(selected) <= set(task.get("conditional_instances", [])),
                    "Selection includes an unrelated conditional instance")
            if task.get("conditional_on") and task.get("conditional_instances"):
                require(selected, "Conditional matrix review requires its selected instance task IDs")
            if selected:
                require(condition.get("evidence_ref") or condition.get("owner_authorization_ref"),
                        "Selected instance scope requires its existing decision evidence")
            deps = dependency_bindings(task, ledger, selected)
            if task.get("conditional_on"):
                require(condition and condition.get("condition") == task["conditional_on"],
                        "Conditional task requires its matching condition record")
                if task.get("condition_type") == "evidence":
                    require(condition.get("decision") == "SATISFIED" and condition.get("evidence_ref"),
                            "Evidence condition requires SATISFIED and its existing evidence reference")
                else:
                    require(condition.get("decision") == "APPROVED" and condition.get("owner_authorization_ref"),
                            "Conditional adoption requires its existing authorization reference")
            locks = set(task.get("resource_locks", []))
            for other_key, other in ledger["tasks"].items():
                if other_key != key and other.get("holds_locks"):
                    conflict = locks & set(tasks[other_key].get("resource_locks", []))
                    require(not conflict, f"Resource lock held by {other_key}: {', '.join(sorted(conflict))}")
            claim = {"actor": args.actor, "session": args.session, "attempt_id": uuid.uuid4().hex,
                     "candidate_sha": args.candidate, "claimed_at": timestamp,
                     "task_definition_sha256": digest(encoded(task)), "dependency_bindings": deps,
                     "selected_instances": selected}
            if condition:
                claim["condition_record"] = condition
            row.update(status="CLAIMED", claim=claim, holds_locks=True)
            row.pop("submission", None)
            row.pop("review", None)
            result = {"task": key, "status": "CLAIMED", "attempt_id": claim["attempt_id"]}
        elif args.action in {"submit", "block"}:
            claim = row.get("claim", {})
            require(row["status"] in {"CLAIMED", "BLOCKED"} and claim.get("actor") == args.actor
                    and claim.get("session") == args.session, "Task is not owned by this actor/session")
            require(row.get("holds_locks"), "Retired attempt cannot resume; obtain a new confirmed claim")
            require(supplied, "A record is required")
            record = copy.deepcopy(supplied)
            require(record.get("task_id") == key and record.get("attempt_id") == claim["attempt_id"],
                    "Record task/attempt mismatch")
            require(record.get("base_candidate_sha") == claim["candidate_sha"],
                    "Record base candidate mismatch or missing explicit binding")
            require(re.fullmatch(r"[a-f0-9]{40}", record.get("candidate_sha", "")),
                    "Record must bind an exact output candidate")
            if args.action == "block":
                require(record.get("reason"), "Blocked work needs a concrete reason")
                retired = cleanup_complete(record, task) if owns_runtime(task) else record.get("ownership_retired") is True
                if retired:
                    paths = verify_artifacts(record, args.evidence_root)
                    if owns_runtime(task):
                        verify_cleanup_evidence(record, paths)
                    else:
                        refs = record.get("ownership_evidence", [])
                        require(refs and set(refs) <= paths,
                                "Source retirement requires original ownership evidence")
                row.update(status="BLOCKED", holds_locks=not retired)
                suffix = "blocked"
            else:
                require(record.get("result") == "PASS" and record.get("summary") and record.get("model")
                        and record.get("harness"), "Passing submission needs a bounded summary and actual model/harness")
                require(claim["task_definition_sha256"] == digest(encoded(task)), "Task definition changed during execution")
                require(claim["dependency_bindings"] == dependency_bindings(task, ledger, claim.get("selected_instances", [])), "Dependency evidence changed during execution")
                paths = verify_artifacts(record, args.evidence_root)
                validate_gates(task, record, paths)
                require(record.get("negative_control"), "Report the negative control or justified N/A")
                commands = record.get("commands", [])
                require(commands or task["environment"] in {"DOC", "REVIEW"}, "Execution tasks need their actual commands and logs")
                for command in commands:
                    require(command.get("command") and command.get("log_artifact") in paths,
                            "Command lacks its original log")
                    require(command.get("exit_code") == command.get("expected_exit_code", 0), "Unexpected command exit code")
                if owns_runtime(task):
                    require(cleanup_complete(record, task), "Native success requires mode-correct ownership/profile cleanup")
                    verify_cleanup_evidence(record, paths)
                    runtime = record.get("runtime", {})
                    require(all(runtime.get(k) in paths for k in ("manifest_artifact", "admission_artifact")),
                            "Native success requires original runtime and admission evidence")
                row.update(status="SUBMITTED", holds_locks=False)
                suffix = "submission"
            record.update(actor=args.actor, session=args.session, recorded_at=timestamp,
                          task_definition_sha256=digest(encoded(task)), dependency_bindings=claim["dependency_bindings"])
            path = f"{BASE}/submissions/{key}/{claim['attempt_id']}-{suffix}-{uuid.uuid4().hex[:8]}.json"
            additions[path] = record
            if args.action == "submit":
                row["submission"] = {"path": path, "sha256": digest(encoded(record)), "candidate_sha": record["candidate_sha"]}
            result = {"task": key, "status": row["status"], "record": path, "holds_locks": row["holds_locks"]}
        else:
            require(row["status"] == "SUBMITTED", "Only submitted work can be reviewed")
            claim, submission = row["claim"], row["submission"]
            require(args.actor != claim["actor"] and args.session != claim["session"], "Independent actor and session required; workers cannot accept their own work")
            record = copy.deepcopy(supplied or {})
            require(record.get("task_id") == key and record.get("submission_sha256") == submission["sha256"]
                    and record.get("candidate_sha") == submission["candidate_sha"], "Review must bind the exact submitted evidence/candidate")
            require(record.get("decision") in {"ACCEPT", "REJECT"} and record.get("model") and record.get("summary"), "Review needs decision, actual model and summary")
            if record["decision"] == "ACCEPT":
                require(claim["task_definition_sha256"] == digest(encoded(task)), "Task definition changed before review")
                require(claim["dependency_bindings"] == dependency_bindings(task, ledger, claim.get("selected_instances", [])), "Dependency evidence changed before review")
                original = queue.blob(head, submission["path"])
                require(digest(original) == submission["sha256"], "Submitted evidence record changed")
                verify_artifacts(json.loads(original), args.evidence_root)
                validate_gates(task, record)
                require(all(record.get(k) is True for k in ("evidence_checked", "candidate_checked",
                            "dependency_bindings_checked", "negative_control_checked")), "Reviewer must explicitly confirm all four review checks")
                require(not record.get("findings"), "Unresolved review findings prevent acceptance")
                row["status"] = "ACCEPTED"
            else:
                require(record.get("findings"), "Rejection needs actionable findings")
                row["status"] = "FAILED"
            record.update(actor=args.actor, session=args.session, recorded_at=timestamp)
            path = f"{BASE}/reviews/{key}/{claim['attempt_id']}-{uuid.uuid4().hex[:8]}.json"
            additions[path] = record
            row["review"] = {"path": path, "sha256": digest(encoded(record))}
            result = {"task": key, "status": row["status"], "record": path}
        row.setdefault("history", []).append({"action": args.action, "actor": args.actor,
            "session": args.session, "at": timestamp, "status": row["status"],
            "attempt_id": row.get("claim", {}).get("attempt_id"), "record": result.get("record")})
        ledger["updated_at"] = timestamp
        return additions, result

    return queue.transact(operation, f"fspt tasks: {args.action} {args.selection} ({args.actor})")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=str(Path(__file__).resolve().parents[1]))
    parser.add_argument("--remote", default="origin")
    parser.add_argument("--branch", default=DEFAULT_BRANCH)
    parser.add_argument("--offline", action="store_true", help="Read a local snapshot; never publish writes")
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("validate")
    sub.add_parser("ready")
    sub.add_parser("status")
    sub.add_parser("show").add_argument("selection")
    for command in ("claim", "submit", "block", "review"):
        p = sub.add_parser(command)
        p.add_argument("selection")
        p.add_argument("--actor", required=True)
        p.add_argument("--session", required=True)
        if command == "claim":
            p.add_argument("--candidate", required=True)
            p.add_argument("--condition-record")
        else:
            p.add_argument("--record", required=True)
            p.add_argument("--evidence-root")
    args = parser.parse_args(argv)
    queue = None
    try:
        queue = GitQueue(args.repo, args.remote, args.branch)
        if args.action in {"claim", "submit", "block", "review"}:
            print(json.dumps(mutate(args, queue), indent=2))
            return 0
        head, catalogue, ledger = queue.snapshot(offline=args.offline)
        tasks = validate_catalogue(catalogue, ledger)
        if args.action == "show":
            for key in selection(args.selection, tasks):
                print(task_prompt(tasks[key], ledger["tasks"][key], catalogue))
                print()
        elif args.action == "ready":
            for key, task in tasks.items():
                row = ledger["tasks"][key]
                if row["status"] not in {"PLANNED", "FAILED", "BLOCKED"} or row.get("holds_locks"):
                    continue
                try:
                    dependency_bindings(task, ledger)
                except TaskError:
                    continue
                conflicts = [other for other, value in ledger["tasks"].items() if value.get("holds_locks")
                             and set(tasks[other].get("resource_locks", [])) & set(task.get("resource_locks", []))]
                if not conflicts:
                    condition = (" [INVENTORY EXPANSION REQUIRED]" if task.get("expansion_required") else
                                 " [CONDITION RECORD REQUIRED]" if task.get("conditional_on") else "")
                    print(f"{key}\t{task['model']}\t{task['environment']}\t{task['title']}{condition}")
        else:
            counts = {}
            for row in ledger["tasks"].values():
                counts[row["status"]] = counts.get(row["status"], 0) + 1
            print(json.dumps({"catalogue_id": catalogue["catalogue_id"], "tasks": len(tasks),
                              "status": counts, "remote_head": head,
                              "scope": "LOCAL SNAPSHOT ONLY" if args.offline else "REMOTE QUEUE",
                              "qualification": "Task metadata validation is not product acceptance"}, indent=2))
        return 0
    except (TaskError, OSError, ValueError, KeyError, subprocess.TimeoutExpired) as exc:
        print("FSPT TASK ERROR: " + str(exc), file=sys.stderr)
        return 2
    finally:
        if queue is not None:
            try:
                queue.close()
            except (TaskError, OSError, subprocess.TimeoutExpired):
                pass


if __name__ == "__main__":
    raise SystemExit(main())
