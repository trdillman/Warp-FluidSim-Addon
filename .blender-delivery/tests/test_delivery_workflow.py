import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'bin/delivery_workflow.py'

class Lifecycle(unittest.TestCase):
    def test_fresh_process_handoff_resume_and_stale_controls(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            evidence = root / 'observed.txt'
            evidence.write_text('native journey passed')
            findings = root / 'findings.json'
            findings.write_text('{"unverified":"animated input timing"}')
            def run(action, *extra, expected=0):
                result = subprocess.run([sys.executable, str(SCRIPT), action, '--project', folder, *extra], capture_output=True, text=True)
                self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
                return result.stdout
            run('init', '--goal', 'Artist creates and edits a simulation')
            run('init', '--goal', 'overwrite', expected=1)
            run('update', '--role', 'OA', '--progress', 'Installed authoring journey observed', '--next', 'Verify undo and reopen', '--evidence', str(evidence), '--finding', str(findings), '--decision', 'Retain unverified timing obligation for runtime acceptance')
            run('handoff')
            text = run('resume')
            self.assertIn('Verify undo and reopen', text)
            run('update', '--role', 'MA', '--progress', 'New decision recorded', '--next', 'Check changed journey')
            self.assertIn('Stale handoff', run('resume', expected=1))
            run('handoff')
            run('resume')
            evidence.write_text('tampered evidence')
            self.assertIn('Changed evidence', run('resume', expected=1))

if __name__ == '__main__': unittest.main()
