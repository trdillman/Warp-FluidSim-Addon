"""Question B: warp.optim.linear.KrylovSolve against PressureSolver.solve_pcg, same system.

Run by harness.py (mode "hook") inside Blender. At the first pressure solve of the chosen
frames both solve the captured right-hand side; then the add-on's own solve runs once more
so the simulation continues exactly as it would have.
"""
import math
import statistics
import sys
import time

from validation import require, positive


def run(ctx):
    wp, result, device = ctx["wp"], ctx["result"], ctx["device"]
    pressure = sys.modules[ctx["pkg"] + ".sim.pressure"]
    targets = ctx["cfg"].get("targets", [10, 40, 80])
    reps = int(ctx["cfg"].get("reps", 12))
    has_krylov = True
    try:
        from warp.optim.linear import KrylovSolve, LinearOperator
    except ImportError:
        has_krylov = False

    @wp.kernel
    def gather_rhs(rhs: wp.array(dtype=float), indices: wp.array(dtype=wp.int32),
                   count: wp.array(dtype=wp.int32), out: wp.array(dtype=float)):
        i = wp.tid()
        if i < count[0]:
            out[indices[i]] = rhs[indices[i]]

    @wp.kernel
    def axpby(v: wp.array(dtype=float), y: wp.array(dtype=float), z: wp.array(dtype=float),
              alpha: float, beta: float):
        i = wp.tid()
        if beta == 0.0:
            z[i] = alpha * v[i]
        else:
            z[i] = alpha * v[i] + beta * y[i]

    @wp.kernel
    def jacobi(inv_diag: wp.array(dtype=float), x: wp.array(dtype=float),
               y: wp.array(dtype=float), z: wp.array(dtype=float), alpha: float, beta: float):
        i = wp.tid()
        value = alpha * inv_diag[i] * x[i]
        if beta != 0.0:
            value += beta * y[i]
        z[i] = value

    @wp.kernel
    def masked_residual_sq(b: wp.array(dtype=float), ax: wp.array(dtype=float),
                           indices: wp.array(dtype=wp.int32), count: wp.array(dtype=wp.int32),
                           out: wp.array(dtype=wp.float64)):
        i = wp.tid()
        if i < count[0]:
            j = indices[i]
            d = wp.float64(b[j]) - wp.float64(ax[j])
            wp.atomic_add(out, 0, d * d)

    @wp.kernel
    def scatter(v: wp.array(dtype=float), indices: wp.array(dtype=wp.int32),
                count: wp.array(dtype=wp.int32), out: wp.array(dtype=float)):
        i = wp.tid()
        if i < count[0]:
            out[indices[i]] = v[i]

    @wp.kernel
    def gather(v: wp.array(dtype=float), indices: wp.array(dtype=wp.int32),
               count: wp.array(dtype=wp.int32), out: wp.array(dtype=float)):
        i = wp.tid()
        if i < count[0]:
            out[i] = v[indices[i]]
        else:
            out[i] = 0.0

    def sync():
        wp.synchronize_device(device)

    def replay(entry, solve, out):
        """Capture one prepared solve into a CUDA graph and time replaying it."""
        try:
            with wp.ScopedCapture(device=device) as capture:
                solve()
            solve()
            sync()
            eager = out.numpy().tobytes()
            for _ in range(3):
                wp.capture_launch(capture.graph)
            solutions, times = [], []
            for _ in range(reps):
                out.fill_(float("nan"))
                times.append(timed(lambda: wp.capture_launch(capture.graph)))
                solutions.append(out.numpy().tobytes())
            entry["graph_replay_ms"] = statistics.median(times)
            entry["graph_replay_range"] = (min(times), max(times))
            entry["graph_replay_repeatable"] = len(set(solutions)) == 1
            require(all(x == eager for x in solutions), "graph replay differs from fresh eager solve")
            entry["graph_replay_verified"] = True
        except Exception as exc:  # noqa: BLE001
            for key in ("graph_replay_ms", "graph_replay_range", "graph_replay_repeatable", "graph_replay_verified"):
                entry.pop(key, None)
            entry["graph_replay_error"] = f"{type(exc).__name__}: {exc}"[:300]

    def timed(fn):
        sync()
        begin = time.perf_counter()
        fn()
        sync()
        elapsed = (time.perf_counter() - begin) * 1000
        require(positive(elapsed), "invalid pressure timing")
        return elapsed

    def experiment(ps, original, voxel_type, max_iterations, tolerance, frame):
        original(voxel_type, max_iterations, tolerance)  # prepares index, commands, graphs
        n = ps._dim()
        count = ps.last_pressure_count if hasattr(ps, "last_pressure_count") else None
        count = int(ps._pressure_count.numpy()[0])
        require(0 < count <= n, "invalid pressure unknown count")
        work_n = min(n, 1 << (count - 1).bit_length())
        kind = ps._pcg_kind()
        scale = pressure.MG_TOLERANCE_SCALE if kind == pressure.PRECONDITIONER_MULTIGRID else 1.0
        atol = tolerance * scale * math.sqrt(max(1, n))
        row = {"frame": frame, "full_n": n, "unknowns": count, "work_n": work_n,
               "preconditioner": str(kind), "tolerance": tolerance, "atol_l2": atol,
               "max_iterations": max_iterations, "variants": {}}

        b = wp.zeros(n, dtype=float, device=device)
        wp.launch(gather_rhs, dim=work_n,
                  inputs=[ps.rhs, ps.pressure_indices, ps._pressure_count, b], device=device)
        row["rhs_l2"] = float(math.sqrt((b.numpy().astype("float64") ** 2).sum()))
        res = wp.zeros(1, dtype=wp.float64, device=device)
        ax_check = wp.zeros(n, dtype=float, device=device)
        compact_a = wp.zeros(work_n, dtype=float, device=device)
        compact_b = wp.zeros(work_n, dtype=float, device=device)

        def apply(x, out):
            wp.launch(pressure.k_apply_matrix, dim=work_n,
                      inputs=[x, ps.pressure_indices, ps._pressure_count, voxel_type,
                              ps.inv_diag, *ps._stencil_args(), out, compact_a, compact_b],
                      device=device)

        def true_residual(x):
            ax_check.zero_()
            apply(x, ax_check)
            res.zero_()
            wp.launch(masked_residual_sq, dim=work_n,
                      inputs=[b, ax_check, ps.pressure_indices, ps._pressure_count, res],
                      device=device)
            return math.sqrt(float(res.numpy()[0]))

        # ---- the add-on's solver, as shipped
        def addon():
            original(voxel_type, max_iterations, tolerance)

        solutions, times = [], []
        for _ in range(3):
            addon()
        for _ in range(reps):
            times.append(timed(addon))
            solutions.append(ps.pressure[:n].numpy().tobytes())
        index_ms = statistics.median(
            timed(lambda: ps._build_pressure_index(voxel_type)) for _ in range(reps))
        row["variants"]["addon_solve_pcg"] = {
            "ms_median": statistics.median(times), "ms_min": min(times), "ms_max": max(times),
            "iterations": int(ps.last_iterations), "true_residual_l2": true_residual(ps.pressure),
            "reported_residual_l2": float(ps.last_residual), "status": str(ps.last_status),
            "mode": ps.last_pcg_execution_mode, "check_every": int(ps.last_pcg_check_every),
            "bitwise_repeatable": len(set(solutions)) == 1, "index_build_ms": index_ms}
        reference = ps.pressure[:n].numpy().copy()

        if has_krylov:
            ax = wp.zeros(n, dtype=float, device=device)
            z_mg = wp.zeros(n, dtype=float, device=device)

            def matvec(x, y, z, alpha, beta):
                apply(x, ax)
                wp.launch(axpby, dim=n, inputs=[ax, y, z, alpha, beta], device=device)

            def mg_matvec(x, y, z, alpha, beta):
                ps._apply_mg_vcycle(x, z_mg)
                wp.launch(axpby, dim=n, inputs=[z_mg, y, z, alpha, beta], device=device)

            def jacobi_matvec(x, y, z, alpha, beta):
                wp.launch(jacobi, dim=n, inputs=[ps.inv_diag, x, y, z, alpha, beta],
                          device=device)

            operator = LinearOperator((n, n), wp.float32, wp.get_device(device), matvec)
            preconditioners = {"krylov_jacobi": jacobi_matvec}
            if kind == pressure.PRECONDITIONER_MULTIGRID:
                preconditioners["krylov_multigrid"] = mg_matvec
            for name, fn in preconditioners.items():
                entry = {}
                row["variants"][name] = entry
                try:
                    sync()
                    before = wp.get_mempool_used_mem_current(device)
                    out = wp.zeros(n, dtype=float, device=device)
                    begin = time.perf_counter()
                    precond = LinearOperator((n, n), wp.float32, wp.get_device(device), fn)
                    action = KrylovSolve(operator, method="cg", M=precond, tol=0.0, atol=atol,
                                         maxiter=max_iterations)
                    action.solve(b, out, diagnostics=False)
                    sync()
                    entry["prepare_and_first_solve_ms"] = (time.perf_counter() - begin) * 1000
                    entry["extra_bytes"] = int(wp.get_mempool_used_mem_current(device) - before)

                    def solve(action=action, out=out):
                        out.zero_()
                        action.solve(b, out, diagnostics=False)

                    for _ in range(3):
                        solve()
                    solutions, times = [], []
                    for _ in range(reps):
                        times.append(timed(solve))
                        solutions.append(out.numpy().tobytes())
                    iterations = action.solve(b, out, diagnostics=False)[0]
                    sync()
                    x = out.numpy()
                    entry.update({
                        "ms_median": statistics.median(times), "ms_min": min(times),
                        "ms_max": max(times), "iterations": int(iterations.numpy().ravel()[0]),
                        "true_residual_l2": true_residual(out),
                        "bitwise_repeatable": len(set(solutions)) == 1,
                        "max_abs_diff_vs_addon": float(abs(x - reference).max()),
                        "addon_max_abs": float(abs(reference).max())})
                    replay(entry, solve, out)
                except Exception as exc:  # noqa: BLE001 - a blocker is a finding
                    import traceback

                    entry["error"] = f"{type(exc).__name__}: {exc}"
                    entry["traceback"] = traceback.format_exc()[-2500:]
        if has_krylov and kind == pressure.PRECONDITIONER_MULTIGRID:
            # Fair variant: Krylov vectors are the compact unknown list (length work_n), as
            # the add-on's own PCG uses; only the operator and V-cycle see the full layout.
            entry = {}
            row["variants"]["krylov_multigrid_compact"] = entry
            try:
                x_full = wp.zeros(n, dtype=float, device=device)
                ax_full = wp.zeros(n, dtype=float, device=device)
                r_full = wp.zeros(n, dtype=float, device=device)
                z_full = wp.zeros(n, dtype=float, device=device)
                c_ax = wp.zeros(work_n, dtype=float, device=device)
                c_x = wp.zeros(work_n, dtype=float, device=device)
                c_z = wp.zeros(work_n, dtype=float, device=device)
                index_args = [ps.pressure_indices, ps._pressure_count]

                def matvec_c(x, y, z, alpha, beta):
                    wp.launch(scatter, dim=work_n, inputs=[x, *index_args, x_full], device=device)
                    wp.launch(pressure.k_apply_matrix, dim=work_n,
                              inputs=[x_full, *index_args, voxel_type, ps.inv_diag,
                                      *ps._stencil_args(), ax_full, c_x, c_ax], device=device)
                    wp.launch(axpby, dim=work_n, inputs=[c_ax, y, z, alpha, beta], device=device)

                def mg_c(x, y, z, alpha, beta):
                    wp.launch(scatter, dim=work_n, inputs=[x, *index_args, r_full], device=device)
                    ps._apply_mg_vcycle(r_full, z_full)
                    wp.launch(gather, dim=work_n, inputs=[z_full, *index_args, c_z],
                              device=device)
                    wp.launch(axpby, dim=work_n, inputs=[c_z, y, z, alpha, beta], device=device)

                b_c = wp.zeros(work_n, dtype=float, device=device)
                wp.launch(gather, dim=work_n, inputs=[b, *index_args, b_c], device=device)
                sync()
                before = wp.get_mempool_used_mem_current(device)
                out = wp.zeros(work_n, dtype=float, device=device)
                shape = (work_n, work_n)
                action = KrylovSolve(
                    LinearOperator(shape, wp.float32, wp.get_device(device), matvec_c),
                    method="cg", M=LinearOperator(shape, wp.float32, wp.get_device(device), mg_c),
                    tol=0.0, atol=atol, maxiter=max_iterations)
                action.solve(b_c, out, diagnostics=False)
                sync()
                entry["extra_bytes"] = int(wp.get_mempool_used_mem_current(device) - before)

                def solve_c():
                    out.zero_()
                    action.solve(b_c, out, diagnostics=False)

                for _ in range(3):
                    solve_c()
                solutions, times = [], []
                for _ in range(reps):
                    times.append(timed(solve_c))
                    solutions.append(out.numpy().tobytes())
                iterations = action.solve(b_c, out, diagnostics=False)[0]
                sync()
                full = wp.zeros(n, dtype=float, device=device)
                wp.launch(scatter, dim=work_n, inputs=[out, *index_args, full], device=device)
                entry.update({
                    "ms_median": statistics.median(times), "ms_min": min(times),
                    "ms_max": max(times), "iterations": int(iterations.numpy().ravel()[0]),
                    "true_residual_l2": true_residual(full),
                    "bitwise_repeatable": len(set(solutions)) == 1,
                    "max_abs_diff_vs_addon": float(abs(full.numpy() - reference).max())})
                replay(entry, solve_c, out)

                # Same work the add-on's solve_pcg does around its graph: rebuild the
                # unknown list, gather the right-hand side, zero and write the full pressure
                # field, and read iteration count and residual back to the host.
                with wp.ScopedCapture(device=device) as capture:
                    out.zero_()
                    status = action.solve(b_c, out, diagnostics=False)
                full_out = wp.zeros(n, dtype=float, device=device)

                def integrated():
                    ps._build_pressure_index(voxel_type)
                    wp.launch(gather, dim=work_n, inputs=[ps.rhs, *index_args, b_c],
                              device=device)
                    wp.capture_launch(capture.graph)
                    full_out.zero_()
                    wp.launch(scatter, dim=work_n, inputs=[out, *index_args, full_out],
                              device=device)
                    return [a.numpy() for a in status]

                for _ in range(3):
                    integrated()
                ab = {"addon": [], "krylov": []}
                for i in range(reps * 2):
                    order = ("addon", "krylov") if i % 2 == 0 else ("krylov", "addon")
                    for name in order:
                        ab[name].append(timed(addon if name == "addon" else integrated))
                iterations, residual_sq, tol_sq = integrated()
                entry["integrated_ms"] = statistics.median(ab["krylov"])
                entry["integrated_range"] = (min(ab["krylov"]), max(ab["krylov"]))
                entry["addon_alternated_ms"] = statistics.median(ab["addon"])
                entry["addon_alternated_range"] = (min(ab["addon"]), max(ab["addon"]))
                entry["integrated_iterations"] = int(iterations.ravel()[0])
                entry["integrated_reported_residual_l2"] = float(abs(residual_sq.ravel()[0]) ** 0.5)
                entry["integrated_residual_l2"] = true_residual(full_out)
                require(entry["integrated_residual_l2"] <= atol, "integrated solve exceeds tolerance")
                entry["integrated_diff_vs_addon"] = float(
                    abs(full_out.numpy() - reference).max())
            except Exception as exc:  # noqa: BLE001
                import traceback

                entry["error"] = f"{type(exc).__name__}: {exc}"
                entry["traceback"] = traceback.format_exc()[-2500:]
        result.setdefault("solves", []).append(row)
        print("B-ROW", frame, {k: (v.get("ms_median"), v.get("iterations"), v.get("error"))
                               for k, v in row["variants"].items()}, flush=True)

    ctx["start"]()
    solver = ctx["session"]().solver
    ps = solver.pressure_solver
    original = ps.solve_pcg
    current = {"frame": 0, "done": set()}

    def hooked(voxel_type, max_iterations, tolerance, *args, **kwargs):
        frame = current["frame"]
        if frame in targets and frame not in current["done"]:
            current["done"].add(frame)
            experiment(ps, original, voxel_type, max_iterations, tolerance, frame)
        return original(voxel_type, max_iterations, tolerance, *args, **kwargs)

    ps.solve_pcg = hooked
    _, final = ctx["play"](lambda frame: current.__setitem__("frame", frame),
                           instrumented_solver=solver)
    result["final"] = final
