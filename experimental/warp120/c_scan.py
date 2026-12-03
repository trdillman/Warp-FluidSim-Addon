"""Question C: wp.utils.array_scan cost, default vs reusable temp_storage, and dot determinism.

Run by harness.py (mode "hook"); the simulation itself is not used beyond loading Warp.
"""
import statistics
import time


def run(ctx):
    wp, np_mod, result, device = ctx["wp"], __import__("numpy"), ctx["result"], ctx["device"]
    reps = int(ctx["cfg"].get("reps", 15))
    batch = 100
    has_temp = hasattr(wp.utils, "array_scan_temp_storage_size")
    rows = []

    def sync():
        wp.synchronize_device(device)

    def measure(fn, calls):
        for _ in range(3):
            fn()
        sync()
        samples = []
        for _ in range(reps):
            sync()
            begin = time.perf_counter()
            fn()
            sync()
            samples.append((time.perf_counter() - begin) * 1e6 / calls)
        return statistics.median(samples)

    @wp.kernel
    def countdown(remaining: wp.array(dtype=wp.int32)):
        remaining[0] -= 1

    for n in (1_024, 16_384, 65_536, 256_000, 672_768, 1_048_576, 2_097_152):
        src = wp.array(np_mod.random.default_rng(1).integers(0, 2, n), dtype=wp.int32,
                       device=device)
        out = wp.zeros(n, dtype=wp.int32, device=device)
        variants = {"default": None}
        row = {"n": n}
        if has_temp:
            size = wp.utils.array_scan_temp_storage_size(n, wp.int32, device)
            row["temp_bytes"] = int(size)
            variants["temp_storage"] = wp.empty(max(int(size), 1), dtype=wp.uint8, device=device)
        for name, temp in variants.items():
            kwargs = {} if temp is None else {"temp_storage": temp}

            def eager(kwargs=kwargs):
                for _ in range(batch):
                    wp.utils.array_scan(src, out, inclusive=False, **kwargs)

            def eager_synced(kwargs=kwargs):
                for _ in range(20):
                    wp.utils.array_scan(src, out, inclusive=False, **kwargs)
                    sync()

            row[f"{name}_eager_us"] = measure(eager, batch)
            row[f"{name}_eager_synced_us"] = measure(eager_synced, 20)
            try:
                with wp.ScopedCapture(device=device) as capture:
                    for _ in range(batch):
                        wp.utils.array_scan(src, out, inclusive=False, **kwargs)
                row[f"{name}_graph_us"] = measure(lambda: wp.capture_launch(capture.graph), batch)
            except Exception as exc:  # noqa: BLE001
                row[f"{name}_graph_error"] = f"{type(exc).__name__}: {exc}"[:300]
            try:
                remaining = wp.zeros(1, dtype=wp.int32, device=device)

                def body(kwargs=kwargs, remaining=remaining):
                    wp.utils.array_scan(src, out, inclusive=False, **kwargs)
                    wp.launch(countdown, dim=1, inputs=[remaining], device=device)

                with wp.ScopedCapture(device=device) as loop:
                    wp.capture_while(remaining, body)

                def run_loop(remaining=remaining, loop=loop):
                    remaining.fill_(batch)
                    wp.capture_launch(loop.graph)

                row[f"{name}_while_us"] = measure(run_loop, batch)
            except Exception as exc:  # noqa: BLE001
                row[f"{name}_while_error"] = f"{type(exc).__name__}: {exc}"[:300]
        rows.append(row)
        print("C-ROW", {k: (round(v, 1) if isinstance(v, float) else v) for k, v in row.items()},
              flush=True)
    result["scan"] = rows

    # Dot products: are array_inner and TiledDot bitwise repeatable on the same input?
    dots = []
    try:
        from warp._src.optim.linear import TiledDot
    except ImportError:
        TiledDot = None
    rng = np_mod.random.default_rng(2)
    for n in (65_536, 667_648, 2_097_152):
        a = wp.array(rng.standard_normal(n).astype("float32"), dtype=wp.float32, device=device)
        b = wp.array(rng.standard_normal(n).astype("float32"), dtype=wp.float32, device=device)
        exact = float((a.numpy().astype("float64") * b.numpy().astype("float64")).sum())
        out = wp.zeros(1, dtype=wp.float32, device=device)
        row = {"n": n, "exact_float64": exact}
        values = set()
        for _ in range(30):
            wp.utils.array_inner(a, b, out=out)
            values.add(float(out.numpy()[0]))
        row["array_inner"] = {"distinct_values": len(values), "value": next(iter(values)),
                              "us": measure(lambda: [wp.utils.array_inner(a, b, out=out)
                                                     for _ in range(batch)], batch)}
        if TiledDot is not None:
            tiled = TiledDot(max_length=n, scalar_type=wp.float32, device=wp.get_device(device))
            values = set()
            for _ in range(30):
                tiled.compute(a, b)
                values.add(float(tiled.col(0).numpy().ravel()[0]))
            row["tiled_dot"] = {"distinct_values": len(values), "value": next(iter(values)),
                                "us": measure(lambda: [tiled.compute(a, b)
                                                       for _ in range(batch)], batch)}
            try:
                with wp.ScopedCapture(device=device) as capture:
                    tiled.compute(a, b)
                row["tiled_dot"]["capturable"] = True
            except Exception as exc:  # noqa: BLE001
                row["tiled_dot"]["capture_error"] = str(exc)[:200]
        try:
            with wp.ScopedCapture(device=device) as capture:
                wp.utils.array_inner(a, b, out=out)
            wp.capture_launch(capture.graph)
            sync()
            row["array_inner"]["capturable"] = True
        except Exception as exc:  # noqa: BLE001
            row["array_inner"]["capture_error"] = str(exc)[:300]
        fns = {"array_inner": lambda: wp.utils.array_inner(a, b, out=out)}
        if TiledDot is not None:
            fns["tiled_dot"] = lambda: tiled.compute(a, b)
        for name, fn in fns.items():
            try:
                remaining = wp.ones(1, dtype=wp.int32, device=device)

                def body(fn=fn, remaining=remaining):
                    fn()
                    wp.launch(countdown, dim=1, inputs=[remaining], device=device)

                with wp.ScopedCapture(device=device) as loop:
                    wp.capture_while(remaining, body)
                wp.capture_launch(loop.graph)
                sync()
                row[name]["in_capture_while"] = True
            except Exception as exc:  # noqa: BLE001
                row[name]["in_capture_while"] = f"{type(exc).__name__}: {exc}"[:200]
        try:
            cuda = __import__(ctx["pkg"] + ".sim.cuda_reduction", fromlist=["x"])
            row["native_dot_api"] = [x for x in dir(cuda) if "Dot" in x]
        except Exception as exc:  # noqa: BLE001
            row["native_dot_api"] = str(exc)
        dots.append(row)
        print("C-DOT", row, flush=True)
    result["dots"] = dots
