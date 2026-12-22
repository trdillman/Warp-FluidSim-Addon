"""Whole-frame A/B of array_scan with and without a reused temp_storage buffer (Warp 1.20).

Run by harness.py (mode "hook"). Alternates off/on playbacks in one process (AB BA ...), so
drift and background load fall on both sides. No add-on code is edited: the module-level
wp.utils.array_scan is swapped for the "on" runs.
"""
import statistics


def run(ctx):
    wp, result, device = ctx["wp"], ctx["result"], ctx["device"]
    pairs = int(ctx["cfg"].get("reps", 12))
    original = wp.utils.array_scan
    buffers = {"temp": None, "calls": 0}

    def reusing(in_array, out_array, inclusive=True, temp_storage=None):
        if temp_storage is None:
            size = wp.utils.array_scan_temp_storage_size(int(in_array.size), in_array.dtype, device)
            if buffers["temp"] is None or buffers["temp"].size < size:
                buffers["temp"] = wp.empty(max(int(size), 1), dtype=wp.uint8, device=device)
                result["temp_bytes"] = int(size)
            temp_storage = buffers["temp"]
            buffers["calls"] += 1
        return original(in_array, out_array, inclusive, temp_storage=temp_storage)

    ctx["start"]()
    ctx["play"]()
    rows = []
    for pair in range(pairs):
        row = {}
        for mode in (("off", "on") if pair % 2 == 0 else ("on", "off")):
            wp.utils.array_scan = reusing if mode == "on" else original
            try:
                ctx["start"]()
                before = buffers["calls"]
                frame_ms, final = ctx["play"]()
            finally:
                wp.utils.array_scan = original
            if mode == "on":
                row["patched_calls"] = buffers["calls"] - before
            row[mode] = sum(frame_ms) / len(frame_ms)
            row[f"{mode}_hash"] = final["hash"]
        rows.append(row)
        print("G-ROW", pair, row, flush=True)
    deltas = [r["on"] - r["off"] for r in rows]
    result["pairs"] = rows
    result["patched_calls"] = buffers["calls"]
    result["off_ms_median"] = statistics.median(r["off"] for r in rows)
    result["on_ms_median"] = statistics.median(r["on"] for r in rows)
    result["paired_delta_ms_median"] = statistics.median(deltas)
    result["paired_delta_ms_range"] = (min(deltas), max(deltas))
    result["pairs_where_on_faster"] = sum(d < 0 for d in deltas)
    result["same_output"] = len({r[k] for r in rows for k in ("off_hash", "on_hash")}) == 1
