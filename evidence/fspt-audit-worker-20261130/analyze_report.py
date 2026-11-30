"""Summarize raw functional observations; this does not grade performance."""
import json
import statistics
import sys
from pathlib import Path

report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
frames = report.get("frames", [])
times = [row["presented_at_observer"] for row in frames]
gaps = [b - a for a, b in zip(times, times[1:])]
ages = [row["solver_state_to_draw_seconds"] for row in frames]
soak = report.get("soak", {})
summary = {key: report.get(key) for key in (
    "status", "stage", "error", "elapsed_seconds", "audit_mode", "capture_audit_count",
    "audit_worker_drops", "audit_worker_reserved_bytes", "verifier_sha256")}
summary.update(initial_frames=len(frames),
               distinct_initial_geometry=len({row["geometry_sha256"] for row in frames}),
               distinct_initial_images=len({row["image_sha256"] for row in frames}),
               initial_maximum_gap_seconds=max(gaps, default=None),
               initial_median_gap_seconds=statistics.median(gaps) if gaps else None,
               initial_worst_solver_to_draw_seconds=max(ages, default=None),
               initial_median_solver_to_draw_seconds=statistics.median(ages) if ages else None,
               initial_retained_images=sum(row["presentation_status"] == "RETAINED" for row in frames),
               soak={key: soak.get(key) for key in (
                   "status", "new_states", "changed_images", "elapsed_seconds", "maximum_image_capacity")},
               diagnostic_scope="functional image progress; no matched performance or quality qualification")
print(json.dumps(summary, indent=2))
