"""CPU-only evidence rejection regressions: python -m unittest discover -s experimental/warp120."""
import copy
import unittest

from validation import (validate_instrumented_solver, validate_particle_snapshot,
                        validate_receipts, validate_playback, validate_result)


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.cfg = {"run_id": "fresh", "demo": "dam_break", "mode": "kernels",
                    "warp_full_version": "1.20.0", "lease_label": "unique", "reps": 1}
        self.child = {"ok": True, "run_id": "fresh", "demo": "dam_break", "mode": "kernels",
                      "warp": "1.20.0", "device": "cuda:0", "lease_id": "lease"}
        self.lease = {"id": "lease", "label": "unique", "cls": "exclusive", "state": "released",
                      "verdict": "clean", "exit_code": 0, "gpu_samples": 3}

    def test_clean(self):
        validate_receipts(self.cfg, 0, self.child, self.lease)

    def test_instrumented_run_rejects_a_replaced_solver(self):
        solver = object()
        validate_instrumented_solver(solver, solver)
        validate_instrumented_solver(None, solver)
        with self.assertRaisesRegex(RuntimeError, "solver was replaced"):
            validate_instrumented_solver(solver, object())

    def test_false_positive_receipts(self):
        for side, key, value in (
            ("child", "ok", 1), ("child", "run_id", "stale"), ("child", "warp", "1.19.1"),
            ("child", "device", "cpu"), ("child", "lease_id", "other"),
            ("lease", "verdict", "unsampled"), ("lease", "verdict", "contaminated"),
            ("lease", "state", "killed"), ("lease", "exit_code", 1),
            ("lease", "gpu_samples", 0), ("lease", "label", "old"),
            ("lease", "monitor_errors", ["lost sampler"]),
        ):
            with self.subTest(side=side, key=key, value=value):
                child, lease = copy.copy(self.child), copy.copy(self.lease)
                (child if side == "child" else lease)[key] = value
                with self.assertRaises(RuntimeError):
                    validate_receipts(self.cfg, 0, child, lease)
        for code, child, lease in ((1, self.child, self.lease), (0, None, self.lease),
                                   (0, self.child, None)):
            with self.assertRaises(RuntimeError):
                validate_receipts(self.cfg, code, child, lease)

    def test_playback(self):
        validate_playback(1, 2, [1.2, 2.3], [2, 3], ["a", "b"])
        for times, states, hashes in (([1, 1], [1, 1], ["a", "b"]),
                                      ([1, 1], [2, 3], ["a", "a"]),
                                      ([1, float("nan")], [2, 3], ["a", "b"]),
                                      ([1], [2, 3], ["a", "b"])):
            with self.assertRaises(RuntimeError):
                validate_playback(1, 2, times, states, hashes)

    def test_only_the_initial_particle_snapshot_may_be_empty(self):
        validate_particle_snapshot(0, True, initial=True)
        validate_particle_snapshot(3, True)
        for count, finite, initial in ((0, True, False), (3, False, True), (3, False, False)):
            with self.assertRaisesRegex(RuntimeError, "empty or nonfinite particle state"):
                validate_particle_snapshot(count, finite, initial=initial)

    def test_empty_kernel_trace(self):
        with self.assertRaises(RuntimeError):
            validate_result(self.cfg, {"runs": [{"kernel_calls_per_frame": {},
                                               "kernel_ms_per_frame": {}}]})

    def test_missing_hook_work(self):
        cfg = dict(self.cfg, mode="hook", hook_name="b_krylov", version="1.20")
        with self.assertRaises(RuntimeError):
            validate_result(cfg, {"runs": [], "solves": []})
        cfg["hook_name"] = "g_scan_ab"
        with self.assertRaises(RuntimeError):
            validate_result(cfg, {"runs": [], "pairs": [{"off": 1, "on": 1,
                            "patched_calls": 0}], "same_output": True, "patched_calls": 0})


if __name__ == "__main__":
    unittest.main()
