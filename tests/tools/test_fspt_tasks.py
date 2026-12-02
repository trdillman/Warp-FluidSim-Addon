"""Black-box controls for task coordination, using disposable real Git remotes."""
import concurrent.futures
import hashlib
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

TOOL = pathlib.Path(__file__).resolve().parents[2] / "tools" / "fspt_tasks.py"
BASE = "docs/fspt/execution"


def run(*args, cwd=None):
    return subprocess.run(args, cwd=cwd, text=True, capture_output=True)


class TaskQueueTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)
        self.remote = self.root / "remote.git"
        self.repo = self.root / "worker"
        for args in [("git", "init", "--bare", str(self.remote)),
                     ("git", "init", "-b", "tasks", str(self.repo))]:
            self.assertEqual(run(*args).returncode, 0)
        for args in [("config", "user.name", "Queue Test"),
                     ("config", "user.email", "queue-test@example.invalid"),
                     ("remote", "add", "origin", str(self.remote))]:
            self.git(*args)
        tasks = []
        for number, deps, locks, env in [(1, [], ["source:a"], "HOST"),
                                          (2, ["FSPT-001"], [], "HOST"),
                                          (3, [], ["source:a"], "HOST"),
                                          (4, [], [], "HOST"),
                                          (5, [], ["native:gpu"], "WIN_GUI_GPU")]:
            tasks.append({"id": f"FSPT-{number:03}", "title": f"Task {number}",
                          "model": "MB", "reviewer_model": "FB", "depends_on": deps,
                          "resource_locks": locks, "environment": env, "required": True,
                          "conditional_on": None, "gate": ["Expected output is observed"],
                          "steps": ["Inspect", "Implement", "Verify"], "files": [],
                          "evidence": ["result.json"], "inputs": [], "outputs": [],
                          "requirement_refs": [], "negative_control": "Known bad input rejected"})
        self.catalogue = {"schema_version": 1, "catalogue_id": "fixture-v1",
                          "queue_branch": "tasks", "tasks": tasks}
        self.path = self.repo / BASE
        self.path.mkdir(parents=True)
        (self.path / "catalogue.json").write_text(json.dumps(self.catalogue))
        (self.path / "ledger.json").write_text(json.dumps({"schema_version": 1,
            "catalogue_id": "fixture-v1", "tasks": {t["id"]: {"status": "PLANNED", "history": []}
                                                       for t in tasks}}))
        self.git("add", ".")
        self.git("commit", "-m", "fixture")
        self.git("push", "-u", "origin", "tasks")
        self.head = self.git("rev-parse", "HEAD").stdout.strip()
        self.evidence = self.root / "evidence"
        self.evidence.mkdir()
        (self.evidence / "result.json").write_text('{"actual":"observed"}\n')
        self.artifact_sha = hashlib.sha256((self.evidence / "result.json").read_bytes()).hexdigest()

    def git(self, *args):
        p = run("git", "-C", str(self.repo), *args)
        self.assertEqual(p.returncode, 0, p.stderr)
        return p

    def cli(self, *args, ok=None):
        p = run(sys.executable, str(TOOL), "--repo", str(self.repo), "--branch", "tasks", *args)
        if ok is True:
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        elif ok is False:
            self.assertNotEqual(p.returncode, 0, p.stdout + p.stderr)
        return p

    def ledger(self):
        p = run("git", "--git-dir", str(self.remote), "show", f"tasks:{BASE}/ledger.json")
        self.assertEqual(p.returncode, 0, p.stderr)
        return json.loads(p.stdout)

    def claim(self, task="1", actor="worker-a", session="session-a", ok=True):
        return self.cli("claim", task, "--actor", actor, "--session", session,
                        "--candidate", self.head, ok=ok)

    def submission(self, task="FSPT-001", **changes):
        attempt = self.ledger()["tasks"][task]["claim"]["attempt_id"]
        record = {"schema_version": 1, "task_id": task, "attempt_id": attempt,
                  "base_candidate_sha": self.head, "candidate_sha": self.head,
                  "result": "PASS", "summary": "Observed correct output",
                  "model": "test-model", "harness": "test-harness",
                  "commands": [{"command": "test-owned-command", "exit_code": 0,
                  "log_artifact": "result.json"}], "gate_results": [{"gate": 1, "result": "PASS",
                  "evidence": ["result.json"], "observation": "Observed expected behavior"}],
                  "artifacts": [{"path": "result.json", "sha256": self.artifact_sha,
                  "durable_uri": "evidence://fixture/result.json"}],
                  "limitations": [], "negative_control": "Known bad fixture rejected",
                  "runtime": {"manifest_artifact": "result.json", "admission_artifact": "result.json"},
                  "cleanup": {"owned_jobs_drained": True, "lease_retired": True,
                              "lease_clean": True, "private_profile_retired": True,
                              "evidence": ["result.json"]}}
        record.update(changes)
        out = self.root / (task + "-submission.json")
        out.write_text(json.dumps(record))
        return out

    def block_record(self, task="FSPT-005", **changes):
        claim = self.ledger()["tasks"][task]["claim"]
        record = {"schema_version": 1, "task_id": task,
                  "attempt_id": claim["attempt_id"], "base_candidate_sha": claim["candidate_sha"],
                  "candidate_sha": self.head, "reason": "Focused task prerequisite remains unavailable",
                  "artifacts": [{"path": "result.json", "sha256": self.artifact_sha,
                                 "durable_uri": "evidence://fixture/result.json"}],
                  "ownership_retired": True, "ownership_evidence": ["result.json"],
                  "cleanup": {"owned_jobs_drained": True, "lease_retired": True,
                              "lease_clean": True, "private_profile_retired": True,
                              "evidence": ["result.json"]}}
        record.update(changes)
        out = self.root / (task + "-blocked.json")
        out.write_text(json.dumps(record))
        return out

    def submit(self, path=None, task="1", ok=True):
        path = path or self.submission()
        return self.cli("submit", task, "--actor", "worker-a", "--session", "session-a",
                        "--record", str(path), "--evidence-root", str(self.evidence), ok=ok)

    def review_record(self, task="FSPT-001"):
        sub = self.ledger()["tasks"][task]["submission"]
        out = self.root / "review.json"
        out.write_text(json.dumps({"schema_version": 1, "task_id": task,
            "submission_sha256": sub["sha256"], "candidate_sha": self.head,
            "decision": "ACCEPT", "model": "independent-test-model",
            "gate_results": [{"gate": 1, "result": "PASS", "observation": "Independently checked"}],
            "evidence_checked": True, "candidate_checked": True,
            "dependency_bindings_checked": True, "negative_control_checked": True,
            "findings": [], "summary": "Bounded claim supported"}))
        return out

    def test_tool_exists(self):
        self.assertTrue(TOOL.is_file(), "portable task tool has not been implemented")

    def test_range_prompt_never_executes_product_commands(self):
        p = self.cli("show", "1-3", ok=True)
        self.assertIn("FSPT-001", p.stdout)
        self.assertIn("FSPT-003", p.stdout)
        self.assertEqual(self.ledger()["tasks"]["FSPT-001"]["status"], "PLANNED")

    def test_dependency_blocks_claim(self):
        p = self.claim("2", ok=False)
        self.assertIn("depend", p.stderr.lower())

    def test_simultaneous_claim_has_one_winner(self):
        with concurrent.futures.ThreadPoolExecutor() as pool:
            futures = [pool.submit(self.claim, "1", "worker-" + name, "session-" + name, None)
                       for name in ("a", "b")]
            results = [f.result() for f in futures]
        self.assertEqual(sorted(p.returncode for p in results), [0, 2],
                         "\n".join(p.stdout + p.stderr for p in results))
        row = self.ledger()["tasks"]["FSPT-001"]
        self.assertEqual(row["status"], "CLAIMED")
        self.assertEqual(len([x for x in row["history"] if x["action"] == "claim"]), 1)

    def test_claim_reserves_source_lock_but_allows_disjoint_work(self):
        self.claim()
        p = self.claim("3", "worker-b", "session-b", False)
        self.assertIn("lock", p.stderr.lower())
        self.claim("4", "worker-b", "session-b", True)

    def test_claim_does_not_modify_worktree_or_index(self):
        (self.repo / "unrelated.txt").write_text("preserve me")
        before = self.git("status", "--porcelain").stdout
        self.claim()
        self.assertEqual(self.git("status", "--porcelain").stdout, before)
        self.assertEqual(self.git("rev-parse", "HEAD").stdout.strip(), self.head)

    def test_missing_gate_is_not_a_submission(self):
        self.claim()
        self.submit(self.submission(gate_results=[]), ok=False)
        self.assertEqual(self.ledger()["tasks"]["FSPT-001"]["status"], "CLAIMED")

    def test_submission_requires_explicit_base_candidate_and_harness(self):
        self.claim()
        for field in ("base_candidate_sha", "harness"):
            with self.subTest(field=field):
                path = self.submission()
                record = json.loads(path.read_text())
                del record[field]
                path.write_text(json.dumps(record))
                self.submit(path, ok=False)
                row = self.ledger()["tasks"]["FSPT-001"]
                self.assertEqual(row["status"], "CLAIMED")
                self.assertTrue(row["holds_locks"])

    def test_wrong_evidence_hash_rejected(self):
        self.claim()
        record = self.submission()
        (self.evidence / "result.json").write_text("tampered")
        self.submit(record, ok=False)

    def test_artifact_path_escape_rejected(self):
        self.claim()
        record = self.submission(artifacts=[{"path": "../secret.json", "sha256": "0" * 64,
                                            "durable_uri": "evidence://invalid"}])
        self.submit(record, ok=False)

    def test_worker_cannot_accept_own_work(self):
        self.claim()
        self.submit()
        self.cli("review", "1", "--actor", "worker-a", "--session", "different-session",
                 "--record", str(self.review_record()), "--evidence-root", str(self.evidence), ok=False)
        self.assertEqual(self.ledger()["tasks"]["FSPT-001"]["status"], "SUBMITTED")

    def test_acceptance_unblocks_dependency(self):
        self.claim()
        self.submit()
        self.cli("review", "1", "--actor", "reviewer-b", "--session", "review-b",
                 "--record", str(self.review_record()), "--evidence-root", str(self.evidence), ok=True)
        self.claim("2", "worker-c", "session-c", True)

    def test_native_success_requires_cleanup(self):
        self.claim("5")
        record = self.submission(task="FSPT-005", cleanup={"owned_jobs_drained": False})
        self.submit(record, task="5", ok=False)

    def test_native_submission_requires_correlated_runtime_and_cleanup_artifacts(self):
        self.claim("5")
        for section, field in (("runtime", "manifest_artifact"),
                               ("runtime", "admission_artifact"), ("cleanup", "evidence")):
            for absent in (True, False):
                with self.subTest(section=section, field=field, absent=absent):
                    path = self.submission(task="FSPT-005")
                    record = json.loads(path.read_text())
                    if absent:
                        del record[section][field]
                    else:
                        record[section][field] = ["unhashed-cleanup.json"] if field == "evidence" else "unhashed-runtime.json"
                    path.write_text(json.dumps(record))
                    self.submit(path, task="5", ok=False)
                    row = self.ledger()["tasks"]["FSPT-005"]
                    self.assertEqual(row["status"], "CLAIMED")
                    self.assertTrue(row["holds_locks"])

    def test_review_rechecks_original_bytes(self):
        self.claim()
        self.submit()
        review = self.review_record()
        (self.evidence / "result.json").write_text("tampered after submission")
        self.cli("review", "1", "--actor", "reviewer-b", "--session", "review-b",
                 "--record", str(review), "--evidence-root", str(self.evidence), ok=False)

    def test_blocked_native_task_keeps_lock_until_cleanup(self):
        self.claim("5")
        record = self.block_record(reason="Owned child not yet retired", cleanup={})
        self.cli("block", "5", "--actor", "worker-a", "--session", "session-a",
                 "--record", str(record), ok=True)
        row = self.ledger()["tasks"]["FSPT-005"]
        self.assertEqual(row["status"], "BLOCKED")
        self.assertTrue(row["holds_locks"])

    def test_mismatched_native_block_cannot_release_current_claim(self):
        self.claim("5")
        for field, value in (("task_id", "FSPT-004"), ("attempt_id", "old-unrelated-attempt"),
                             ("base_candidate_sha", "f" * 40), ("candidate_sha", "short-sha")):
            with self.subTest(field=field):
                record = self.block_record(**{field: value})
                self.cli("block", "5", "--actor", "worker-a", "--session", "session-a",
                         "--record", str(record), "--evidence-root", str(self.evidence), ok=False)
                row = self.ledger()["tasks"]["FSPT-005"]
                self.assertEqual(row["status"], "CLAIMED")
                self.assertTrue(row["holds_locks"])

    def test_stale_cleanup_receipt_cannot_release_reclaimed_native_attempt(self):
        self.claim("5")
        old_attempt = self.ledger()["tasks"]["FSPT-005"]["claim"]["attempt_id"]
        record = self.block_record()
        self.cli("block", "5", "--actor", "worker-a", "--session", "session-a",
                 "--record", str(record), "--evidence-root", str(self.evidence), ok=True)
        self.assertFalse(self.ledger()["tasks"]["FSPT-005"]["holds_locks"])
        self.claim("5")
        new_attempt = self.ledger()["tasks"]["FSPT-005"]["claim"]["attempt_id"]
        self.assertNotEqual(old_attempt, new_attempt)
        self.cli("block", "5", "--actor", "worker-a", "--session", "session-a",
                 "--record", str(record), "--evidence-root", str(self.evidence), ok=False)
        row = self.ledger()["tasks"]["FSPT-005"]
        self.assertEqual(row["claim"]["attempt_id"], new_attempt)
        self.assertEqual(row["status"], "CLAIMED")
        self.assertTrue(row["holds_locks"])

    def test_native_retirement_needs_hashed_correlated_cleanup_evidence(self):
        self.claim("5")
        for evidence in (None, [], ["unhashed-cleanup.json"]):
            with self.subTest(evidence=evidence):
                record = self.block_record()
                body = json.loads(record.read_text())
                if evidence is None:
                    del body["cleanup"]["evidence"]
                else:
                    body["cleanup"]["evidence"] = evidence
                record.write_text(json.dumps(body))
                self.cli("block", "5", "--actor", "worker-a", "--session", "session-a",
                         "--record", str(record), "--evidence-root", str(self.evidence), ok=False)
                self.assertTrue(self.ledger()["tasks"]["FSPT-005"]["holds_locks"])
        record = self.block_record()
        (self.evidence / "result.json").write_text("tampered cleanup proof")
        self.cli("block", "5", "--actor", "worker-a", "--session", "session-a",
                 "--record", str(record), "--evidence-root", str(self.evidence), ok=False)
        self.assertTrue(self.ledger()["tasks"]["FSPT-005"]["holds_locks"])

    def test_source_retirement_requires_hashed_ownership_evidence(self):
        self.claim("1")
        record = self.block_record(task="FSPT-001", ownership_evidence=[])
        self.cli("block", "1", "--actor", "worker-a", "--session", "session-a",
                 "--record", str(record), "--evidence-root", str(self.evidence), ok=False)
        self.assertTrue(self.ledger()["tasks"]["FSPT-001"]["holds_locks"])
        record = self.block_record(task="FSPT-001")
        self.cli("block", "1", "--actor", "worker-a", "--session", "session-a",
                 "--record", str(record), "--evidence-root", str(self.evidence), ok=True)
        self.assertFalse(self.ledger()["tasks"]["FSPT-001"]["holds_locks"])

    def test_retired_attempt_cannot_submit_or_reblock_without_new_claim(self):
        self.claim("5")
        blocked = self.block_record()
        self.cli("block", "5", "--actor", "worker-a", "--session", "session-a",
                 "--record", str(blocked), "--evidence-root", str(self.evidence), ok=True)
        old_attempt = self.ledger()["tasks"]["FSPT-005"]["claim"]["attempt_id"]
        self.submit(self.submission(task="FSPT-005"), task="5", ok=False)
        blocked = self.block_record(cleanup={})
        self.cli("block", "5", "--actor", "worker-a", "--session", "session-a",
                 "--record", str(blocked), ok=False)
        row = self.ledger()["tasks"]["FSPT-005"]
        self.assertEqual(row["status"], "BLOCKED")
        self.assertEqual(row["claim"]["attempt_id"], old_attempt)
        self.assertFalse(row["holds_locks"])

    def delegated_native_task(self):
        self.catalogue["tasks"][4]["cleanup_mode"] = "delegated"
        (self.path / "catalogue.json").write_text(json.dumps(self.catalogue))
        self.git("add", BASE + "/catalogue.json")
        self.git("commit", "-m", "use delegated native ownership")
        self.git("push", "origin", "tasks")
        self.claim("5")
        return {"owned_jobs_drained": True, "delegated_work_settled": True,
                "owned_listener_retired": True, "owned_resources_retired": True,
                "owner_lease_unchanged": True, "owner_lease_healthy": True,
                "owned_private_profiles_retired": True, "owner_release_attempted": False,
                "lease_retired": False, "evidence": ["result.json"]}

    def test_delegated_native_cleanup_preserves_owner_lease(self):
        cleanup = self.delegated_native_task()
        self.submit(self.submission(task="FSPT-005", cleanup=cleanup), task="5", ok=True)
        row = self.ledger()["tasks"]["FSPT-005"]
        self.assertEqual(row["status"], "SUBMITTED")
        self.assertFalse(row["holds_locks"])

    def test_delegated_cleanup_rejects_owner_release_or_unhealthy_owner(self):
        cleanup = self.delegated_native_task()
        for field, value in (("owner_release_attempted", True), ("lease_retired", True),
                             ("owner_lease_healthy", False)):
            with self.subTest(field=field):
                bad_cleanup = dict(cleanup, **{field: value})
                self.submit(self.submission(task="FSPT-005", cleanup=bad_cleanup), task="5", ok=False)
                row = self.ledger()["tasks"]["FSPT-005"]
                self.assertEqual(row["status"], "CLAIMED")
                self.assertTrue(row["holds_locks"])

    def owned_runtime_task(self, environment, cleanup_mode):
        self.catalogue["tasks"][4].update(environment=environment, cleanup_mode=cleanup_mode)
        (self.path / "catalogue.json").write_text(json.dumps(self.catalogue))
        self.git("add", BASE + "/catalogue.json")
        self.git("commit", "-m", "declare explicit owned runtime cleanup")
        self.git("push", "origin", "tasks")
        self.claim("5")

    def test_host_acquired_cleanup_enforces_runtime_and_cleanup_artifacts(self):
        self.owned_runtime_task("HOST", "acquired")
        for section, field in (("runtime", "manifest_artifact"),
                               ("runtime", "admission_artifact"), ("cleanup", "evidence")):
            with self.subTest(section=section, field=field):
                record = self.submission(task="FSPT-005")
                body = json.loads(record.read_text())
                del body[section][field]
                record.write_text(json.dumps(body))
                self.submit(record, task="5", ok=False)
                row = self.ledger()["tasks"]["FSPT-005"]
                self.assertEqual(row["status"], "CLAIMED")
                self.assertTrue(row["holds_locks"])
        self.submit(self.submission(task="FSPT-005"), task="5", ok=True)
        self.assertEqual(self.ledger()["tasks"]["FSPT-005"]["status"], "SUBMITTED")

    def test_host_acquired_block_cannot_use_source_retirement_to_release(self):
        self.owned_runtime_task("HOST", "acquired")
        record = self.block_record(cleanup={})
        self.cli("block", "5", "--actor", "worker-a", "--session", "session-a",
                 "--record", str(record), ok=True)
        row = self.ledger()["tasks"]["FSPT-005"]
        self.assertEqual(row["status"], "BLOCKED")
        self.assertTrue(row["holds_locks"], "Source ownership_retired cannot release an explicit native reservation")
        record = self.block_record()
        body = json.loads(record.read_text())
        del body["cleanup"]["evidence"]
        record.write_text(json.dumps(body))
        self.cli("block", "5", "--actor", "worker-a", "--session", "session-a",
                 "--record", str(record), "--evidence-root", str(self.evidence), ok=False)
        self.assertTrue(self.ledger()["tasks"]["FSPT-005"]["holds_locks"])

    @staticmethod
    def process_cleanup():
        return {"owned_jobs_drained": True, "owned_resources_retired": True,
                "owned_private_profiles_retired": True, "evidence": ["result.json"]}

    def test_process_runtime_submission_needs_no_gpu_lease_fields(self):
        self.owned_runtime_task("WIN_HOST", "process")
        cleanup = self.process_cleanup()
        self.assertNotIn("lease_retired", cleanup)
        self.assertNotIn("lease_clean", cleanup)
        self.submit(self.submission(task="FSPT-005", cleanup=cleanup), task="5", ok=True)
        row = self.ledger()["tasks"]["FSPT-005"]
        self.assertEqual(row["status"], "SUBMITTED")
        self.assertFalse(row["holds_locks"])

    def test_process_runtime_submission_rejects_missing_owned_launch_proof(self):
        self.owned_runtime_task("WIN_HOST", "process")
        for section, field in (("runtime", "manifest_artifact"),
                               ("runtime", "admission_artifact"),
                               ("cleanup", "owned_jobs_drained"),
                               ("cleanup", "owned_resources_retired"),
                               ("cleanup", "owned_private_profiles_retired"),
                               ("cleanup", "evidence")):
            with self.subTest(section=section, field=field):
                record = self.submission(task="FSPT-005", cleanup=self.process_cleanup())
                body = json.loads(record.read_text())
                del body[section][field]
                record.write_text(json.dumps(body))
                self.submit(record, task="5", ok=False)
                row = self.ledger()["tasks"]["FSPT-005"]
                self.assertEqual(row["status"], "CLAIMED")
                self.assertTrue(row["holds_locks"])

    def test_process_block_requires_hashed_proof_without_lease_fields(self):
        self.owned_runtime_task("WIN_HOST", "process")
        cleanup = self.process_cleanup()
        cleanup["evidence"] = ["unhashed-process-retirement.json"]
        record = self.block_record(cleanup=cleanup)
        self.cli("block", "5", "--actor", "worker-a", "--session", "session-a",
                 "--record", str(record), "--evidence-root", str(self.evidence), ok=False)
        self.assertTrue(self.ledger()["tasks"]["FSPT-005"]["holds_locks"])
        record = self.block_record(cleanup=self.process_cleanup())
        self.cli("block", "5", "--actor", "worker-a", "--session", "session-a",
                 "--record", str(record), "--evidence-root", str(self.evidence), ok=True)
        self.assertFalse(self.ledger()["tasks"]["FSPT-005"]["holds_locks"])

    def test_evidence_condition_does_not_require_owner_authorization(self):
        task = self.catalogue["tasks"][3]
        task.update(conditional_on="Inventory demonstrates this required scene family exists",
                    condition_type="evidence")
        (self.path / "catalogue.json").write_text(json.dumps(self.catalogue))
        self.git("add", BASE + "/catalogue.json")
        self.git("commit", "-m", "add evidence condition")
        self.git("push", "origin", "tasks")
        condition = self.root / "condition.json"
        condition.write_text(json.dumps({"decision": "SATISFIED", "condition": task["conditional_on"],
                                         "evidence_ref": "evidence://fixture/inventory.json"}))
        self.cli("claim", "4", "--actor", "worker-a", "--session", "session-a",
                 "--candidate", self.head, "--condition-record", str(condition), ok=True)
        row = self.ledger()["tasks"]["FSPT-004"]
        self.assertEqual(row["status"], "CLAIMED")
        self.assertNotIn("owner_authorization_ref", row["claim"]["condition_record"])

    def test_authorization_condition_cannot_be_satisfied_by_inventory_only(self):
        task = self.catalogue["tasks"][3]
        task.update(conditional_on="Owner selects a new backend", condition_type="authorization")
        (self.path / "catalogue.json").write_text(json.dumps(self.catalogue))
        self.git("add", BASE + "/catalogue.json")
        self.git("commit", "-m", "add authorization condition")
        self.git("push", "origin", "tasks")
        condition = self.root / "condition.json"
        condition.write_text(json.dumps({"decision": "SATISFIED", "condition": task["conditional_on"],
                                         "evidence_ref": "evidence://fixture/inventory.json"}))
        args = ("claim", "4", "--actor", "worker-a", "--session", "session-a",
                "--candidate", self.head, "--condition-record", str(condition))
        self.cli(*args, ok=False)
        condition.write_text(json.dumps({"decision": "APPROVED", "condition": task["conditional_on"],
                                         "owner_authorization_ref": "evidence://fixture/owner-decision.json"}))
        self.cli(*args, ok=True)

    def configure_matrix_task(self, conditional=True):
        task = self.catalogue["tasks"][3]
        task.update(kind="matrix_review", environment="REVIEW",
                    conditional_instances=["FSPT-001", "FSPT-003"], required_instances=[],
                    conditional_on="At least one optional route is selected" if conditional else None,
                    condition_type="evidence" if conditional else None,
                    required=not conditional)
        (self.path / "catalogue.json").write_text(json.dumps(self.catalogue))
        self.git("add", BASE + "/catalogue.json")
        self.git("commit", "-m", "declare selected matrix instances")
        self.git("push", "origin", "tasks")
        return task

    def claim_matrix(self, selected=None, *, omit_selection=False, ok=None):
        condition = {"decision": "SATISFIED",
                     "condition": self.catalogue["tasks"][3]["conditional_on"],
                     "evidence_ref": "evidence://fixture/selected-route-decision.json"}
        if not omit_selection:
            condition["selected_instances"] = [] if selected is None else selected
        path = self.root / "matrix-condition.json"
        path.write_text(json.dumps(condition))
        return self.cli("claim", "4", "--actor", "worker-a", "--session", "session-a",
                        "--candidate", self.head, "--condition-record", str(path), ok=ok)

    def replace_remote_submission_hash(self, task, sha):
        # Simulate a separately reviewed ledger-maintenance invalidation on this
        # disposable remote; never change the helper or a user's checkout.
        self.git("fetch", "origin", "tasks")
        self.git("switch", "--detach", "FETCH_HEAD")
        path = self.repo / BASE / "ledger.json"
        ledger = json.loads(path.read_text())
        ledger["tasks"][task]["submission"]["sha256"] = sha
        path.write_text(json.dumps(ledger))
        self.git("add", BASE + "/ledger.json")
        self.git("commit", "-m", "replace selected dependency evidence binding")
        self.git("push", "origin", "HEAD:tasks")

    def test_conditional_matrix_cannot_claim_without_accepted_selected_children(self):
        self.configure_matrix_task()
        self.claim_matrix(omit_selection=True, ok=False)
        self.claim_matrix([], ok=False)
        self.claim_matrix(["FSPT-001"], ok=False)
        self.claim("1")
        self.claim_matrix(["FSPT-001"], ok=False)
        self.assertEqual(self.ledger()["tasks"]["FSPT-004"]["status"], "PLANNED")

    def test_matrix_binds_selected_child_and_rechecks_submit_and_review(self):
        self.configure_matrix_task()
        self.claim("1")
        self.submit()
        self.cli("review", "1", "--actor", "reviewer-b", "--session", "review-b",
                 "--record", str(self.review_record()), "--evidence-root", str(self.evidence), ok=True)
        child_sha = self.ledger()["tasks"]["FSPT-001"]["submission"]["sha256"]
        self.claim_matrix(["FSPT-001"], ok=True)
        row = self.ledger()["tasks"]["FSPT-004"]
        self.assertEqual(row["claim"]["dependency_bindings"], {"FSPT-001": child_sha})
        record = self.submission(task="FSPT-004")
        self.replace_remote_submission_hash("FSPT-001", "f" * 64)
        self.submit(record, task="4", ok=False)
        self.assertEqual(self.ledger()["tasks"]["FSPT-004"]["status"], "CLAIMED")
        self.replace_remote_submission_hash("FSPT-001", child_sha)
        self.submit(record, task="4", ok=True)
        review = self.review_record(task="FSPT-004")
        self.replace_remote_submission_hash("FSPT-001", "f" * 64)
        self.cli("review", "4", "--actor", "reviewer-b", "--session", "matrix-review-b",
                 "--record", str(review), "--evidence-root", str(self.evidence), ok=False)
        self.assertEqual(self.ledger()["tasks"]["FSPT-004"]["status"], "SUBMITTED")

    def test_matrix_rejects_unrelated_or_duplicate_ids_and_allows_empty_baseline(self):
        self.configure_matrix_task()
        for selected in (["FSPT-005"], ["FSPT-001", "FSPT-001"]):
            with self.subTest(selected=selected):
                result = self.claim_matrix(selected, ok=False)
                self.assertRegex(result.stderr.lower(), r"select|conditional|duplicate")
                self.assertEqual(self.ledger()["tasks"]["FSPT-004"]["status"], "PLANNED")
        self.configure_matrix_task(conditional=False)
        self.claim_matrix([], ok=True)
        row = self.ledger()["tasks"]["FSPT-004"]
        self.assertEqual(row["status"], "CLAIMED")
        self.assertEqual(row["claim"]["dependency_bindings"], {})


if __name__ == "__main__":
    unittest.main()
