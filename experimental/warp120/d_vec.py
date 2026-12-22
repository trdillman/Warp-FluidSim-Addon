"""Question D micro-benchmark: vec3 vs vec4 element traffic, with wide access on or off.

Run by harness.py (mode "hook"); cfg["wide"] sets wp.config.enable_wide_array_access first.
"""
import statistics
import time

from validation import require, positive


def run(ctx):
    wp, result, device = ctx["wp"], ctx["result"], ctx["device"]
    np = __import__("numpy")
    reps = int(ctx["cfg"].get("reps", 15))

    @wp.kernel
    def gather3(src: wp.array(dtype=wp.vec3), index: wp.array(dtype=wp.int32),
                dst: wp.array(dtype=wp.vec3)):
        i = wp.tid()
        dst[i] = src[index[i]]

    @wp.kernel
    def gather4(src: wp.array(dtype=wp.vec4), index: wp.array(dtype=wp.int32),
                dst: wp.array(dtype=wp.vec4)):
        i = wp.tid()
        dst[i] = src[index[i]]

    @wp.kernel
    def neighbours3(pos: wp.array(dtype=wp.vec3), index: wp.array(dtype=wp.int32),
                    out: wp.array(dtype=float)):
        i = wp.tid()
        p = pos[i]
        total = 0.0
        for k in range(16):
            total += wp.length(p - pos[index[(i + k * 7) % index.shape[0]]])
        out[i] = total

    @wp.kernel
    def neighbours4(pos: wp.array(dtype=wp.vec4), index: wp.array(dtype=wp.int32),
                    out: wp.array(dtype=float)):
        i = wp.tid()
        q = pos[i]
        p = wp.vec3(q[0], q[1], q[2])
        total = 0.0
        for k in range(16):
            r = pos[index[(i + k * 7) % index.shape[0]]]
            total += wp.length(p - wp.vec3(r[0], r[1], r[2]))
        out[i] = total

    def measure(fn):
        for _ in range(3):
            fn()
        wp.synchronize_device(device)
        samples = []
        for _ in range(reps):
            wp.synchronize_device(device)
            begin = time.perf_counter()
            for _ in range(20):
                fn()
            wp.synchronize_device(device)
            samples.append((time.perf_counter() - begin) * 1000 / 20)
        require(all(positive(x) for x in samples), "invalid vector timings")
        return statistics.median(samples)

    rows = []
    for n in (256_000, 1_048_576):
        rng = np.random.default_rng(3)
        data = rng.random((n, 3)).astype("float32")
        orders = {"coherent": np.arange(n), "random": rng.permutation(n)}
        for order, index_np in orders.items():
            index = wp.array(index_np.astype("int32"), dtype=wp.int32, device=device)
            row = {"n": n, "order": order}
            expected = np.zeros(n, dtype="float32")
            for k in range(16):
                expected += np.linalg.norm(data - data[index_np[(np.arange(n) + k * 7) % n]], axis=1)
            for width, dtype, gather, neighbours in (
                    (3, wp.vec3, gather3, neighbours3), (4, wp.vec4, gather4, neighbours4)):
                padded = np.zeros((n, width), "float32")
                padded[:, :3] = data
                src = wp.array(padded, dtype=dtype, device=device)
                dst = wp.zeros(n, dtype=dtype, device=device)
                out = wp.zeros(n, dtype=float, device=device)
                dst.fill_(dtype(float("nan")))
                out.fill_(float("nan"))
                wp.launch(gather, dim=n, inputs=[src, index, dst], device=device)
                wp.launch(neighbours, dim=n, inputs=[src, index, out], device=device)
                wp.synchronize_device(device)
                require(np.array_equal(dst.numpy(), padded[index_np]), "incorrect gather output")
                require(np.allclose(out.numpy(), expected, rtol=2e-6, atol=2e-6),
                        "incorrect neighbour output")
                row[f"gather_vec{width}_ms"] = measure(
                    lambda: wp.launch(gather, dim=n, inputs=[src, index, dst], device=device))
                row[f"neighbours_vec{width}_ms"] = measure(
                    lambda: wp.launch(neighbours, dim=n, inputs=[src, index, out], device=device))
            row["verified"] = True
            rows.append(row)
            print("D-ROW", {k: (round(v, 4) if isinstance(v, float) else v)
                            for k, v in row.items()}, flush=True)
    result["vec"] = rows
