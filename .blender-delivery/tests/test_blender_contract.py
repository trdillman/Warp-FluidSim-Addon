import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
SCRIPTS = Path(__file__).resolve().parents[1] / 'bin'
sys.path.insert(0, str(SCRIPTS))
from check_blender_contract import CATEGORIES, digest, validate


class ContractControls(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / 'proof.log').write_text('observed authored domain and persisted property')
        self.pin = 'a' * 64
        self.contract = {'baseline': {c: {'status': 'applicable'} for c in CATEGORIES},
                         'requirements': [], 'journeys': []}
        self.results = {'candidate_sha256': self.pin, 'contract_sha256': 'b' * 64, 'results': []}
        for c in sorted(CATEGORIES):
            self.contract['requirements'].append({'id': c, 'category': c, 'origin': 'derived',
                'statement': 'User outcome for ' + c, 'rationale': 'Required by promised journey', 'owner': 'OA'})
            self.contract['journeys'].append({'id': c, 'requirements': [c], 'steps': ['public step'],
                'assertion': 'observable output', 'command': ['adapter'], 'environment': 'Blender 5.2', 'surface': 'gui'})
            self.results['results'].append({'id': c, 'status': 'PASS', 'surface': 'gui', 'environment': 'Blender 5.2',
                'observed': 'state matched', 'evidence': [{'path': 'proof.log', 'sha256': digest(self.root / 'proof.log')}]})

    def check(self):
        return validate(self.contract, self.results, self.root, self.pin, 'b' * 64)

    def test_positive(self):
        self.assertEqual(self.check()['status'], 'COVERAGE_EVIDENCE_COMPLETE')

    def test_negative_controls(self):
        original_c, original_r = copy.deepcopy(self.contract), copy.deepcopy(self.results)
        cases = [
            ('category omitted', lambda: self.contract['baseline'].pop('authoring'), 'baseline category'),
            ('unmapped requirement', lambda: self.contract['requirements'].append(dict(self.contract['requirements'][0], id='extra')), 'no journey'),
            ('missing result', lambda: self.results['results'].pop(), 'journey result'),
            ('skip', lambda: self.results['results'][0].update(status='SKIPPED'), 'did not pass'),
            ('stale artifact', lambda: self.results.update(candidate_sha256='b' * 64), 'stale candidate'),
            ('stale contract', lambda: self.results.update(contract_sha256='c' * 64), 'stale contract'),
            ('wrong platform', lambda: self.results['results'][0].update(environment='Linux Blender 5.3'), 'environment mismatch'),
            ('headless UI proxy', lambda: self.results['results'][0].update(surface='headless'), 'surface mismatch'),
            ('N/A without reason', lambda: self.contract['baseline']['authoring'].update(status='not_applicable'), 'rationale'),
            ('duplicate requirement', lambda: self.contract['requirements'].append(self.contract['requirements'][0]), 'duplicate id'),
            ('tampered proof', lambda: self.results['results'][0]['evidence'][0].update(sha256='0' * 64), 'hash mismatch'),
        ]
        for label, mutate, error in cases:
            with self.subTest(label=label):
                self.contract, self.results = copy.deepcopy(original_c), copy.deepcopy(original_r)
                mutate()
                with self.assertRaisesRegex(ValueError, error): self.check()

    def test_cli_checks_actual_candidate_bytes(self):
        contract = self.root / 'contract.json'
        results = self.root / 'results.json'
        candidate = self.root / 'candidate.zip'
        candidate.write_bytes(b'first build')
        contract.write_text(json.dumps(self.contract), encoding='utf-8')
        self.results['contract_sha256'] = digest(contract)
        self.results['candidate_sha256'] = digest(candidate)
        results.write_text(json.dumps(self.results), encoding='utf-8')
        command = [sys.executable, str(SCRIPTS / 'check_blender_contract.py'),
                   str(contract), str(results), '--contract-sha256', digest(contract),
                   '--candidate-sha256', digest(candidate), '--candidate-file', str(candidate)]
        good = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
        candidate.write_bytes(b'different build')
        stale = subprocess.run(command, capture_output=True, text=True)
        self.assertNotEqual(stale.returncode, 0)
        self.assertIn('candidate file pin mismatch', stale.stdout)

    def test_plan_cli_accepts_complete_plan_and_rejects_missing_journey(self):
        contract = self.root / 'contract.json'
        command = [sys.executable, str(SCRIPTS / 'check_blender_contract.py'),
                   '--plan', str(contract)]
        contract.write_text(json.dumps(self.contract), encoding='utf-8')
        good = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
        self.assertEqual(json.loads(good.stdout)['status'], 'PLAN_VALID')
        self.contract['journeys'].pop()
        contract.write_text(json.dumps(self.contract), encoding='utf-8')
        bad = subprocess.run(command, capture_output=True, text=True)
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn('no journey', bad.stdout)

    def test_status_reports_unverified_and_pending(self):
        contract = self.root / 'contract.json'
        results = self.root / 'results.json'
        contract.write_text(json.dumps(self.contract), encoding='utf-8')
        self.results['results'][0].update(status='BLOCKED', reason='no GPU')
        results.write_text(json.dumps(self.results), encoding='utf-8')
        command = [sys.executable, str(SCRIPTS / 'check_blender_contract.py'),
                   '--status', str(contract), '--status-results', str(results)]
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('runtime evidence is unverified', result.stdout)
        self.assertIn('BLOCKED — no GPU', result.stdout)
        self.assertIn('User outcome', result.stdout)


if __name__ == '__main__': unittest.main()
