"""Timing runs for B, C, D. usage: run_bcd.py SUFFIX CLASS"""
import sys
from pathlib import Path

from bl import run

suffix, cls = sys.argv[1], sys.argv[2]
HERE = Path(__file__).resolve().parent.as_posix()
hook = lambda name: f"{HERE}/{name}.py"

for version in ("1.20", "1.19"):
    run(f"B-{version}{suffix}", version, "dam_break", "hook", hook=hook("b_krylov"), reps=12, cls=cls)
    run(f"C-{version}{suffix}", version, "dam_break", "hook", hook=hook("c_scan"), frames=2,
        reps=15, cls=cls)
# D: wide access on/off, alternated, each setting with its own kernel cache.
for demo in ("dam_break", "crown_splash"):
    for block, wide in enumerate((True, False, False, True)):
        run(f"D-kernels-{demo}-wide{int(wide)}-{block}{suffix}", "1.20", demo, "kernels", reps=5,
            wide=wide, cache_suffix=f"-wide{int(wide)}", cls=cls)
for wide in (True, False):
    run(f"D-vec-wide{int(wide)}{suffix}", "1.20", "dam_break", "hook", hook=hook("d_vec"),
        frames=2, wide=wide, cache_suffix=f"-wide{int(wide)}", cls=cls)
print("done")
