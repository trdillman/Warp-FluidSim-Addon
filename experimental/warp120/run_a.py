"""Question A: stage timing and kernel timing. usage: run_a.py SUFFIX CLASS"""
import sys

from bl import run

suffix, cls = sys.argv[1], sys.argv[2]
for demo in ("dam_break", "crown_splash"):
    for block, version in enumerate(("1.20", "1.19", "1.19", "1.20")):
        run(f"A-stages-{demo}-{version}-{block}{suffix}", version, demo, "stages", reps=5, cls=cls)
    for version in ("1.20", "1.19"):
        run(f"A-kernels-{demo}-{version}{suffix}", version, demo, "kernels", reps=3, cls=cls)
    run(f"A-host-{demo}-1.20{suffix}", "1.20", demo, "hostprofile", cls=cls)
print("done")
