"""CPU regressions for preserved evidence and independently checked claims."""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest
from test_performance_budget import _campaign

from tools import benchmark_versions as bench
from tools import run_production_gate as gate
from tools.performance_budget import evaluate_budget

TRIAL_MARKER = 'DEMO-PERFORMANCE-TRIAL-PASS'
EXTRACT_MARKER = 'DEMO-SETTINGS-EXTRACT-PASS'


@pytest.fixture
def native_trial_python():
    """Use a direct Windows executable with a distinct image from any redirector child."""
    base = Path(sys._base_executable)
    if base.samefile(sys.executable):
        return str(base)
    return str(base.with_name('pythonw.exe'))


def test_equal_but_shortened_duration_cannot_override_authored_settings():
    runs = _campaign()
    for run in runs:
        run['effectiveSettings'].update(time_scale=1.0, frame_rate=24)
        for record in run['records']:
            for field in ('frameDt', 'simTimeBefore', 'simTimeAfter'):
                record[field] *= .01
    assert not evaluate_budget(runs)['passed']


@pytest.mark.parametrize('mutation', ['missing', 'zero_p2g', 'device'])
def test_incomplete_stage_or_device_evidence_cannot_pass(mutation):
    runs = _campaign()
    if mutation == 'missing':
        runs[0]['records'][4]['timers'].pop('compute_pressure')
    elif mutation == 'zero_p2g':
        for run in runs:
            for record in run['records']:
                record['timers']['compute_p2g'] = 0
    else:
        runs[1]['device'] = 'cuda:9'
    assert not evaluate_budget(runs)['passed']


@pytest.mark.parametrize('mutation', ['missing', 'zero'])
def test_mandatory_pressure_stage_cannot_disappear_from_entire_campaign(mutation):
    runs = _campaign()
    for run in runs:
        for record in run['records']:
            if mutation == 'missing':
                record['timers'].pop('compute_pressure')
            else:
                record['timers']['compute_pressure'] = 0
    assert not evaluate_budget(runs)['passed']


def test_timeout_keeps_captured_child_output(monkeypatch, tmp_path):
    def timeout(*args, **kwargs):
        raise subprocess.TimeoutExpired('child', 900, output=b'partial stdout', stderr=b'partial stderr')
    monkeypatch.setattr(bench.subprocess, 'run', timeout)
    out = tmp_path / 'trial.json'
    with pytest.raises(subprocess.TimeoutExpired):
        bench._run_trial(['child'], out)
    assert out.with_suffix('.log').read_text() == 'partial stdoutpartial stderr'


@pytest.mark.parametrize('mutation', ['status', 'demos', 'referenceCommits'])
def test_gate_rejects_altered_stored_summary(monkeypatch, tmp_path, mutation):
    from qualification_fixtures import context
    report = _bound_report(tmp_path)
    monkeypatch.setattr(gate, '_QUALIFICATION', context(tmp_path))
    report[mutation] = 'altered'
    path = tmp_path / 'artifacts/performance_budget/summary.json'
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(report))
    monkeypatch.setattr(gate, 'ROOT', tmp_path)
    monkeypatch.setattr(gate, '_git_text', lambda *args: 'a' * 40)
    with pytest.raises(RuntimeError):
        gate._validate_performance_evidence()


def _stub_campaign(monkeypatch, tmp_path):
    source = tmp_path / 'source'
    for directory in ('fluidSim_warp_blender51', 'tools', 'demos'):
        (source / directory).mkdir(parents=True)
    (source / 'fluidSim_warp_blender51/version.py').write_text('VERSION_STRING = "2.0.0"')
    for demo in ('crown_splash', 'dam_break', 'paddle_stir', 'chromatic_vortex'):
        (source / f'demos/{demo}.blend').write_bytes(b'saved demo')
    for name in ('repo_addon_loader.py', 'benchmark_demo_trial.py', 'benchmark_versions.py',
                 'performance_budget.py', 'run_production_gate.py'):
        (source / f'tools/{name}').write_text('# source')
    monkeypatch.setattr(bench.subprocess, 'check_output', lambda *a, **kw: 'a' * 40)
    from qualification_fixtures import stub_measurement
    binding = stub_measurement(monkeypatch, bench, source)
    import io
    import tarfile
    def archive(command, **kwargs):
        data = b'VERSION_STRING = "3.2.1"'
        member = tarfile.TarInfo('fluidSim_warp_blender51/version.py')
        member.size = len(data)
        with tarfile.open(command[-2].split('=', 1)[1], 'w') as bundle:
            bundle.addfile(member, io.BytesIO(data))
    monkeypatch.setattr(bench.subprocess, 'run', archive)
    runs = iter(_campaign())
    def child(command, out, **kwargs):
        args = command[command.index('--') + 1:]
        if args[0] == '--extract':
            Path(out).write_text('{}')
            return {}
        root = Path(args[0])
        row = next(runs)
        row.update(warp=binding['observed_environment']['warp_version'],
                   observed_environment=binding['observed_environment'],
                   environment_fingerprint=binding['environment_fingerprint'])
        row.update(root=str(root), addon=str(root / 'fluidSim_warp_blender51/__init__.py'),
                   rootInventorySha256=bench._inventory(root), processId=123,
                   version=args[4] if row['label'] == 'baseline' else '2.0.0')
        return row
    return source, child


def test_interruption_preserves_completed_trial_metadata(monkeypatch, tmp_path):
    source, child = _stub_campaign(monkeypatch, tmp_path)
    timed = 0
    def interrupted(command, out, **kwargs):
        nonlocal timed
        if command[command.index('--') + 1] != '--extract':
            timed += 1
            if timed == 2:
                raise KeyboardInterrupt()
        return child(command, out, **kwargs)
    monkeypatch.setattr(bench, '_run_trial', interrupted)
    out = tmp_path / 'evidence'
    with pytest.raises(KeyboardInterrupt):
        bench.demo_budget_main(['--blender', 'fake', '--candidate-root', str(source), '--out-dir', str(out)])
    report = json.loads((out / 'summary.json').read_text())
    assert report['passed'] is False and len(report['runs']) == 1
    assert report['runs'][0]['slot'] == 0


@pytest.mark.parametrize('mutation', ['root', 'addon', 'inventory'])
def test_runner_rejects_wrong_observed_child_identity(monkeypatch, tmp_path, mutation):
    source, child = _stub_campaign(monkeypatch, tmp_path)
    def wrong(command, out, **kwargs):
        row = child(command, out, **kwargs)
        if row:
            row[{'root': 'root', 'addon': 'addon', 'inventory': 'rootInventorySha256'}[mutation]] = 'wrong'
        return row
    monkeypatch.setattr(bench, '_run_trial', wrong)
    out = tmp_path / 'evidence'
    assert bench.demo_budget_main(['--blender', 'fake', '--candidate-root', str(source), '--out-dir', str(out)]) == 1
    assert json.loads((out / 'summary.json').read_text())['passed'] is False


def test_trial_rejects_wrong_actual_process_id(monkeypatch, tmp_path):
    from tools.gate import windows_trial_process

    out = tmp_path / 'trial.json'
    class Process:
        pid = 123
        returncode = 0
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return None
        def communicate(self, timeout=None):
            out.write_text(json.dumps({'processId': 999}))
            return 'DEMO-PERFORMANCE-TRIAL-PASS', ''
    monkeypatch.setattr(bench, '_launch_demo_trial', lambda *args, **kwargs: Process())
    monkeypatch.setattr(windows_trial_process, 'observe_executable', lambda child, _: child.pid)
    monkeypatch.setattr(windows_trial_process, 'terminate_executable_children', lambda *args: None)
    with pytest.raises(RuntimeError, match='process'):
        bench._run_trial(['child'], out, expect_marker=TRIAL_MARKER)


@pytest.mark.skipif(sys.platform != 'win32', reason='requires real Windows process ancestry')
@pytest.mark.parametrize('wrapped, report_pid, marker', [
    (False, 'child', TRIAL_MARKER), (True, 'child', TRIAL_MARKER),
    (True, 'launcher', TRIAL_MARKER), (True, 'foreign', TRIAL_MARKER),
    (True, 'none', EXTRACT_MARKER),
])
def test_windows_trial_binds_live_executable_to_launcher(
        monkeypatch, tmp_path, native_trial_python, wrapped, report_pid, marker):
    from tools.gate import windows_trial_process
    out = tmp_path / 'trial.json'
    script = tmp_path / 'trial.py'
    pid_expression = {'child': 'os.getpid()', 'launcher': 'os.getppid()',
                      'foreign': str(os.getpid()), 'none': 'None'}[report_pid]
    script.write_text(
        'import json, os, pathlib, time\n'
        'time.sleep(0.8)\n'
        f'pid = {pid_expression}\n'
        'report = {} if pid is None else {"processId": pid}\n'
        f'pathlib.Path({str(out)!r}).write_text(json.dumps(report))\n'
        f'print({marker!r})\n',
        encoding='utf-8',
    )
    command = [native_trial_python, str(script)]
    if wrapped:
        wrapper = tmp_path / 'launch.cmd'
        wrapper.write_text(f'@"{native_trial_python}" "{script}"\n', encoding='utf-8')
        def launch(args, **kwargs):
            assert args == command
            return windows_trial_process.launch_trial(
                [os.environ['COMSPEC'], '/d', '/c', str(wrapper)], **kwargs)

        monkeypatch.setattr(bench, '_launch_demo_trial', launch)
    if report_pid == 'child':
        assert bench._run_trial(command, out, expect_marker=marker)['processId'] != os.getpid()
    elif report_pid == 'none':
        assert bench._run_trial(command, out, expect_marker=marker) == {}
    else:
        with pytest.raises(RuntimeError, match='reported child process identity'):
            bench._run_trial(command, out, expect_marker=marker)
        assert marker in out.with_suffix('.log').read_text()


def test_cancelled_trial_kills_only_owned_child_and_keeps_output(monkeypatch, tmp_path):
    from tools.gate import windows_trial_process

    out = tmp_path / 'trial.json'
    class Process:
        pid = 123
        killed = False
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return None
        def communicate(self, timeout=None):
            if not self.killed:
                raise KeyboardInterrupt()
            assert timeout == 5
            return 'interrupted stdout', 'interrupted stderr'
        def kill(self):
            self.killed = True
    child = Process()
    monkeypatch.setattr(bench, '_launch_demo_trial', lambda *args, **kwargs: child)
    monkeypatch.setattr(windows_trial_process, 'observe_executable', lambda child, _: child.pid)
    monkeypatch.setattr(windows_trial_process, 'terminate_executable_children', lambda *args: None)
    with pytest.raises(KeyboardInterrupt):
        bench._run_trial(['child'], out, expect_marker='DEMO-PERFORMANCE-TRIAL-PASS')
    assert child.killed
    assert out.with_suffix('.log').read_text() == 'interrupted stdoutinterrupted stderr'


def test_trial_failure_drain_is_bounded_when_inherited_pipe_remains(monkeypatch, tmp_path):
    from tools.gate import windows_trial_process

    class Process:
        pid = 123
        killed = False

        def kill(self):
            self.killed = True

        def communicate(self, timeout=None):
            assert self.killed and timeout == 5
            raise subprocess.TimeoutExpired('child', timeout, output=b'partial stdout',
                                            stderr=b'partial stderr')

    def cancelled(*args):
        raise KeyboardInterrupt()

    monkeypatch.setattr(bench, '_launch_demo_trial', lambda *args, **kwargs: Process())
    monkeypatch.setattr(bench, '_communicate_demo_trial', cancelled)
    monkeypatch.setattr(windows_trial_process, 'terminate_executable_children', lambda *args: None)
    out = tmp_path / 'trial.json'
    with pytest.raises(KeyboardInterrupt) as raised:
        bench._run_trial(['child'], out, expect_marker=TRIAL_MARKER)
    assert 'output drain exceeded' in ' '.join(raised.value.__notes__)
    assert out.with_suffix('.log').read_text() == 'partial stdoutpartial stderr'


@pytest.mark.skipif(sys.platform != 'win32', reason='Windows stdio handle inheritance')
@pytest.mark.parametrize('failure', ['cancel', 'timeout'])
def test_windows_failed_trial_retains_output_while_writer_handles_stay_open(
        monkeypatch, tmp_path, native_trial_python, failure):
    import _winapi

    script, ready, out = (tmp_path / name for name in ('trial.py', 'ready', 'trial.json'))
    script.write_text(
        'import os, pathlib, time\n'
        'os.write(1, b"flushed stdout\\n")\n'
        'os.write(2, b"flushed stderr\\n")\n'
        f'pathlib.Path({str(ready)!r}).touch()\n'
        'time.sleep(30)\n',
        encoding='utf-8',
    )
    get_handles = subprocess.Popen._get_handles
    parent = _winapi.GetCurrentProcess()
    writers = []

    def retain_writers(child, stdin, stdout, stderr):
        handles = get_handles(child, stdin, stdout, stderr)
        for writer in (handles[3], handles[5]):
            writers.append(_winapi.DuplicateHandle(
                parent, writer, parent, 0, False, _winapi.DUPLICATE_SAME_ACCESS))
        return handles

    def interrupt_after_flush(child, command, timeout):
        deadline = time.monotonic() + 5
        while not ready.exists() and time.monotonic() < deadline:
            time.sleep(.01)
        assert ready.exists()
        if failure == 'cancel':
            raise KeyboardInterrupt('cancel after output')
        raise subprocess.TimeoutExpired(command, timeout)

    monkeypatch.setattr(subprocess.Popen, '_get_handles', retain_writers)
    monkeypatch.setattr(bench, '_communicate_demo_trial', interrupt_after_flush)
    try:
        original_error = KeyboardInterrupt if failure == 'cancel' else subprocess.TimeoutExpired
        with pytest.raises(original_error) as raised:
            bench._run_trial([native_trial_python, str(script)], out, expect_marker=TRIAL_MARKER)
        if failure == 'cancel':
            assert str(raised.value) == 'cancel after output'
        else:
            assert raised.value.timeout == 900
        assert out.with_suffix('.log').read_text() == 'flushed stdout\nflushed stderr\n'
    finally:
        for writer in writers:
            _winapi.CloseHandle(writer)


@pytest.mark.skipif(sys.platform != 'win32', reason='Windows launcher and Job membership')
def test_windows_trial_waits_for_output_after_early_launcher_exit(
        monkeypatch, tmp_path, native_trial_python):
    script, wrapper, out = (tmp_path / name for name in ('trial.py', 'launch.cmd', 'trial.json'))
    script.write_text(
        'import json, os, pathlib, time\n'
        'time.sleep(1)\n'
        f'pathlib.Path({str(out)!r}).write_text(json.dumps({{"processId": os.getpid()}}))\n'
        f'print({TRIAL_MARKER!r})\n',
        encoding='utf-8',
    )
    wrapper.write_text(f'@start "" /b "{native_trial_python}" "{script}"\n', encoding='utf-8')
    launch = bench._launch_demo_trial

    def launch_and_exit(command, **kwargs):
        return launch([os.environ['COMSPEC'], '/d', '/c', str(wrapper)], **kwargs)

    monkeypatch.setattr(bench, '_launch_demo_trial', launch_and_exit)
    report = bench._run_trial([native_trial_python, str(script)], out, expect_marker=TRIAL_MARKER)
    assert report['processId'] > 0
    assert TRIAL_MARKER in out.with_suffix('.log').read_text()


@pytest.mark.skipif(sys.platform != 'win32', reason='Windows Job finalization')
@pytest.mark.parametrize('fail_log', [False, True])
@pytest.mark.parametrize('report', ['valid', 'malformed', 'absent'])
def test_windows_finalization_preserves_cleanup_and_failure_identity(
        monkeypatch, tmp_path, fail_log, report):
    from tools.gate import windows_trial_process

    child = type('Child', (), {'pid': 123, 'returncode': 0})()
    out = tmp_path / 'trial.json'
    report_text = {'valid': '{"processId": 456}', 'malformed': '{"processId":'}.get(report)
    cleanup = []

    def capture(*_args):
        if report_text is not None:
            out.write_text(report_text, encoding='utf-8')
        return TRIAL_MARKER, '', 456

    def finalize(process, executable):
        cleanup.append((process, executable))
        raise RuntimeError('containment cleanup failed')

    if fail_log:
        out.with_suffix('.log').mkdir()
    monkeypatch.setattr(bench, '_launch_demo_trial', lambda *_args, **_kwargs: child)
    monkeypatch.setattr(bench, '_communicate_demo_trial', capture)
    monkeypatch.setattr(windows_trial_process, 'terminate_executable_children', finalize)
    monkeypatch.setattr(windows_trial_process, 'process_identity',
                        lambda _child: {'launcher_pid': child.pid, 'identities': []})
    expected_error = OSError if fail_log else RuntimeError
    with pytest.raises(expected_error) as failure:
        bench._run_trial(['child'], out, expect_marker=TRIAL_MARKER)
    assert cleanup == [(child, 'child')]
    if fail_log:
        assert 'containment cleanup failed' in ' '.join(failure.value.__notes__)
    else:
        assert str(failure.value) == 'containment cleanup failed'
    identity = json.loads(out.with_suffix('.identity.json').read_text(encoding='utf-8'))
    assert identity['observed_pid'] == 456
    assert identity['reported_pid'] == (456 if report == 'valid' else None)


@pytest.mark.skipif(sys.platform != 'win32', reason='requires real Windows process ancestry')
@pytest.mark.parametrize('interruption', ['timeout', 'cancel'])
@pytest.mark.parametrize('marker', [TRIAL_MARKER, EXTRACT_MARKER])
def test_windows_wrapped_trial_stops_owned_child_and_preserves_foreign_process(
        monkeypatch, tmp_path, native_trial_python, interruption, marker):
    from ctypes import wintypes

    from tools.gate import windows_trial_process

    ready, completed = tmp_path / 'ready.json', tmp_path / 'completed'
    script = tmp_path / 'trial.py'
    script.write_text(
        'import json, os, pathlib, time\n'
        "print('owned child ready', flush=True)\n"
        f'ready = pathlib.Path({str(ready)!r})\n'
        'pending = ready.with_suffix(".tmp")\n'
        'pending.write_text(json.dumps(os.getpid()))\n'
        'pending.replace(ready)\n'
        'time.sleep(10)\n'
        f'pathlib.Path({str(completed)!r}).write_text("must not complete")\n',
        encoding='utf-8',
    )
    wrapper = tmp_path / 'launch.cmd'
    wrapper.write_text(f'@"{native_trial_python}" "{script}"\n', encoding='utf-8')
    command = [native_trial_python, str(script)]
    popen = subprocess.Popen
    foreign = popen([native_trial_python, '-c', 'import time; time.sleep(30)'])
    handles, launchers = [], []
    api = windows_trial_process._kernel()
    api.WaitForSingleObject.argtypes = wintypes.HANDLE, wintypes.DWORD
    api.WaitForSingleObject.restype = wintypes.DWORD

    def launch(args, **kwargs):
        assert args == command
        child = windows_trial_process.launch_trial(
            [os.environ['COMSPEC'], '/d', '/c', str(wrapper)], **kwargs)
        launchers.append(child)
        return child

    def interrupt_live_trial(child, args, timeout):
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            pid = windows_trial_process.observe_executable(child, args[0])
            if pid is not None and ready.exists():
                try:
                    recorded_pid = ready.read_text()
                except PermissionError:
                    # Windows can briefly deny reads while publishing the ready file.
                    time.sleep(.01)
                    continue
                assert json.loads(recorded_pid) == pid
                handle = api.OpenProcess(0x100000 | 0x1000 | 1, False, pid)
                assert handle
                handles.append(handle)
                break
            time.sleep(.01)
        else:
            pytest.fail('Real wrapped executable did not become ready')
        if interruption == 'timeout':
            raise subprocess.TimeoutExpired(args, timeout)
        raise KeyboardInterrupt()

    monkeypatch.setattr(bench, '_launch_demo_trial', launch)
    monkeypatch.setattr(bench, '_communicate_demo_trial', interrupt_live_trial)
    out = tmp_path / 'trial.json'
    try:
        error = subprocess.TimeoutExpired if interruption == 'timeout' else KeyboardInterrupt
        with pytest.raises(error):
            bench._run_trial(command, out, expect_marker=marker)
        assert len(handles) == 1
        assert api.WaitForSingleObject(handles[0], 0) == 0, 'Owned child survived cancellation'
        assert launchers[0].poll() is not None
        assert foreign.poll() is None, 'Unrelated same-executable process was stopped'
        assert not completed.exists()
        assert 'owned child ready' in out.with_suffix('.log').read_text()
    finally:
        for handle in handles:
            if api.WaitForSingleObject(handle, 0) != 0:
                api.TerminateProcess(handle, 1)
                api.WaitForSingleObject(handle, 5000)
            api.CloseHandle(handle)
        for child in launchers + [foreign]:
            if child.poll() is None:
                child.kill()
            child.wait(timeout=5)


def _bound_report(root):
    runs = _campaign()
    inventory = bench._inventory(root)
    for run in runs:
        selected = Path(run['root'])
        run.update(addon=str(selected / 'fluidSim_warp_blender51/__init__.py'), processId=123,
                   rootInventorySha256=inventory if run['label'] == 'candidate' else 'b' * 64,
                   gitHead='a' * 40 if run['label'] == 'candidate' else bench.REFERENCE_COMMITS[run['referenceVersion']],
                   candidateInventorySha256=inventory)
    report = evaluate_budget(runs)
    report.update(runs=runs, gitHead='a' * 40, candidateInventorySha256=inventory,
                  referenceCommits=bench.REFERENCE_COMMITS, frames=48, trials=8)
    from qualification_fixtures import bind_report
    bind_report(report, root)
    return report


@pytest.mark.parametrize('field,value', [('gitHead', 'wrong'), ('candidateInventorySha256', 'wrong'),
                                       ('rootInventorySha256', 'wrong'), ('processId', 0), ('addon', 'wrong')])
def test_gate_rejects_unbound_trial_provenance(monkeypatch, tmp_path, field, value):
    from qualification_fixtures import context, retain
    monkeypatch.setattr(gate, '_QUALIFICATION', context(tmp_path))
    report = _bound_report(tmp_path)
    candidate = next(run for run in report['runs'] if run['label'] == 'candidate')
    candidate[field] = value
    retain(candidate)
    path = tmp_path / 'artifacts/performance_budget/summary.json'
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(report))
    monkeypatch.setattr(gate, 'ROOT', tmp_path)
    monkeypatch.setattr(gate, '_git_text', lambda *args: 'a' * 40)
    with pytest.raises(RuntimeError):
        gate._validate_performance_evidence()


def test_runner_measures_only_selected_demos_and_carries_the_rest(monkeypatch, tmp_path):
    import re
    source, _ = _stub_campaign(monkeypatch, tmp_path)
    fixtures = _campaign()
    measured = []
    def child(command, out, **kwargs):
        args = command[command.index('--') + 1:]
        if args[0] == '--extract':
            Path(out).write_text('{}')
            return {}
        root, blend, _, _frames, reference, _payload = args
        demo = Path(blend).stem
        measured.append(demo)
        block, slot = map(int, re.search(r'_b(\d+)_s(\d+)_', Path(out).stem).groups())
        row = next(dict(run) for run in fixtures
                   if run['workload'] == demo and run['round'] == block and run['slot'] == slot)
        from qualification_fixtures import context
        binding = context(source)
        row.update(warp=binding['observed_environment']['warp_version'],
                   observed_environment=binding['observed_environment'],
                   environment_fingerprint=binding['environment_fingerprint'])
        row.update(root=root, addon=str(Path(root) / 'fluidSim_warp_blender51/__init__.py'),
                   rootInventorySha256=bench._inventory(Path(root)), processId=123,
                   version=reference if row['label'] == 'baseline' else '2.0.0')
        return row
    monkeypatch.setattr(bench, '_run_trial', child)
    prior = _bound_report(source)
    prior['gitHead'] = 'c' * 40
    for run in prior['runs']:
        if run['label'] == 'candidate':
            run['gitHead'] = 'c' * 40
    from qualification_fixtures import retain
    for run in prior['runs']:
        retain(run)
    carried = tmp_path / 'carried.json'
    carried.write_text(json.dumps(prior))
    out = tmp_path / 'evidence'
    assert bench.demo_budget_main(['--blender', 'fake', '--candidate-root', str(source),
                                   '--out-dir', str(out), '--demos', 'paddle_stir',
                                   '--carry-summary', str(carried)]) == 0
    report = json.loads((out / 'summary.json').read_text())
    assert set(measured) == {'paddle_stir'}
    assert len(report['runs']) == 64 and report['passed'] is True
    assert report['demoMeasuredAt'] == {'crown_splash': 'c' * 40, 'dam_break': 'c' * 40,
                                        'paddle_stir': 'a' * 40, 'chromatic_vortex': 'c' * 40}
    assert report['demoInventory']['paddle_stir'] == bench._inventory(source)
    assert report['demoInventory']['dam_break'] == prior['candidateInventorySha256']


def test_runner_refuses_a_demo_subset_without_carried_evidence(tmp_path):
    with pytest.raises(SystemExit):
        bench.demo_budget_main(['--blender', 'fake', '--out-dir', str(tmp_path),
                                '--demos', 'paddle_stir'])


@pytest.mark.parametrize('mutation,reason', [('dirty', 'dirty measurement'),
    ('legacy', 'missing qualification provenance'), ('environment', 'environment_fingerprint'),
    ('verifier', 'verifier_fingerprint'), ('raw_missing', 'retained trial report'),
    ('reverted_solver', 'source_fingerprint')])
def test_qualification_rejects_review_counterexamples(monkeypatch, tmp_path, mutation, reason):
    from qualification_fixtures import context
    report = _bound_report(tmp_path)
    monkeypatch.setattr(gate, 'ROOT', tmp_path)
    monkeypatch.setattr(gate, '_QUALIFICATION', context(tmp_path))
    monkeypatch.setattr(gate, '_git_text', lambda *args: 'a' * 40 if args[0] == 'rev-parse' else '')
    if mutation == 'dirty':
        report['gitStatus'] = [' M fluidSim_warp_blender51/sim/solver.py']
    elif mutation == 'legacy':
        report.pop('run_id')
    elif mutation in ('environment', 'verifier'):
        current = dict(context(tmp_path), **{mutation + '_fingerprint': 'c' * 64})
        monkeypatch.setattr(gate, '_QUALIFICATION', current)
    elif mutation == 'raw_missing':
        Path(report['runs'][0]['trial_artifact']).unlink()
    else:
        # Same HEAD, clean worktree, but the saved measurement used different code.
        for run in report['runs']:
            run['source_fingerprint'] = 'c' * 64
    path = tmp_path / 'artifacts/performance_budget/summary.json'
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(report))
    with pytest.raises(RuntimeError, match=reason):
        gate._validate_performance_evidence(reuse=True)
    reusable = gate._reusable_budget_demos()
    if mutation == 'raw_missing':
        assert report['runs'][0]['workload'] not in reusable
    else:
        assert reusable == frozenset()


def test_interrupted_campaign_with_complete_raw_rows_cannot_be_promoted(monkeypatch, tmp_path):
    from qualification_fixtures import context
    report = _bound_report(tmp_path)
    report.update(passed=False, status='incomplete')
    path = tmp_path / 'artifacts/performance_budget/summary.json'
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(report))
    monkeypatch.setattr(gate, 'ROOT', tmp_path)
    monkeypatch.setattr(gate, '_QUALIFICATION', context(tmp_path))
    monkeypatch.setattr(gate, '_git_text', lambda *args: 'a' * 40 if args[0] == 'rev-parse' else '')
    assert gate._reusable_budget_demos() == frozenset()
