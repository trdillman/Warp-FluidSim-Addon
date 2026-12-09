import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / 'bin'))
from bdk import digest


class PortableDelivery(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.project = Path(self.temporary.name) / 'project with spaces'
        shutil.copytree(PACKAGE.parent, self.project,
                        ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        self.script = self.project / '.blender-delivery/bin/bdk.py'
        self.run_cli('init', '--goal', 'An artist creates an authored result')
        self.contract_path = self.project / 'docs/product-contract.json'
        self.contract_path.parent.mkdir(exist_ok=True)
        self.contract = json.loads((PACKAGE / 'templates/contract.example.json').read_text())
        self.contract['scope'] = 'Adapter test only'
        self.contract['journeys'][0]['environment'] = 'Test Blender environment'
        self.save(self.contract_path, self.contract)
        self.candidate = self.project / 'addon.zip'
        self.candidate.write_bytes(b'candidate identity test fixture')
        self.harness = self.project / 'adapter.py'
        self.harness.write_text('# Frozen validation input\n')
        self.run_cli('freeze', '--candidate', 'addon.zip', '--inputs', 'adapter.py')
        self.evidence = self.project / 'evidence'
        self.evidence.mkdir()
        self.receipt = {'candidate_sha256': digest(self.candidate), 'surface': 'gui',
                        'environment': 'Test Blender environment', 'assertions': {
            'installed_candidate_identity': True, 'created_result': True, 'restored_authored_state': True}}
        self.receipt_path = self.evidence / 'receipt.json'
        self.save(self.receipt_path, self.receipt)
        self.results = {'candidate_sha256': digest(self.candidate),
                        'contract_sha256': digest(self.contract_path),
                        'run': {'gate_job_id': 'fixture-job', 'node': 'fixture-node', 'os': 'fixture-os',
                                'gpu': 'CPU-only', 'blender': 'fixture-version', 'addon_module': 'fixture-module',
                                'installed_candidate_sha256': digest(self.candidate),
                                'receipt': {'path': 'receipt.json', 'sha256': digest(self.receipt_path)}},
                        'results': [{'id': 'first-journey', 'status': 'PASS', 'surface': 'gui',
                                     'environment': 'Test Blender environment', 'observed': 'Fixture assertions matched',
                                     'assertion_ids': ['created_result', 'restored_authored_state'],
                                     'evidence': [{'path': 'receipt.json', 'sha256': digest(self.receipt_path)}]}]}
        self.results_path = self.evidence / 'results.json'
        self.save(self.results_path, self.results)

    def save(self, path, data):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2), encoding='utf-8')

    def run_cli(self, *arguments, expected=0):
        completed = subprocess.run([sys.executable, str(self.script), *arguments],
                                   cwd=self.project, text=True, capture_output=True)
        self.assertEqual(completed.returncode, expected, completed.stdout + completed.stderr)
        return completed.stdout

    def verify(self, expected=0):
        return self.run_cli('verify', '--results', 'evidence/results.json', expected=expected)

    def refresh_receipt(self):
        self.save(self.receipt_path, self.receipt)
        proof = {'path': 'receipt.json', 'sha256': digest(self.receipt_path)}
        self.results['run']['receipt'] = proof
        self.results['results'][0]['evidence'] = [proof]
        self.save(self.results_path, self.results)

    def test_portable_positive_lifecycle(self):
        self.assertIn('COVERAGE_EVIDENCE_COMPLETE', self.verify())
        self.run_cli('update', '--progress', 'Fixture complete', '--next', 'Review output',
                     '--evidence', 'evidence/results.json')
        self.run_cli('handoff')
        moved = self.project.with_name('relocated project')
        self.project.rename(moved)
        self.project = moved
        self.script = moved / '.blender-delivery/bin/bdk.py'
        self.run_cli('resume')
        self.assertIn('COVERAGE_EVIDENCE_COMPLETE', self.verify())

    def clone_without_state(self):
        clone = self.project.with_name('fresh clone')
        shutil.copytree(self.project, clone, ignore=shutil.ignore_patterns('.agent', '__pycache__', '*.pyc'))
        self.project = clone
        self.script = clone / '.blender-delivery/bin/bdk.py'
        self.assertFalse((clone / '.agent/delivery/state.json').exists())

    def test_init_fresh_clone_preserves_project_configuration_and_existing_state(self):
        path = self.project / '.blender-delivery/project.json'
        configuration = json.loads(path.read_text())
        configuration.update(contract='docs/camera-contract.json', acceptance='docs/camera-acceptance.json',
                             release_checks=[[sys.executable, '-c', 'print("camera release check")']],
                             product_owner='Camera authoring team')
        self.save(path, configuration)
        shutil.copyfile(self.contract_path, self.project / 'docs/camera-contract.json')
        original_config = path.read_bytes()
        self.clone_without_state()
        self.run_cli('init', '--goal', 'Restore camera authoring workflow', '--contract', 'docs/camera-contract.json')
        self.assertEqual((self.project / '.blender-delivery/project.json').read_bytes(), original_config)
        state = self.project / '.agent/delivery/state.json'
        original_state = state.read_bytes()
        self.assertEqual(json.loads(original_state)['goal'], 'Restore camera authoring workflow')
        self.run_cli('plan')
        self.run_cli('handoff')
        self.assertIn('Restore camera authoring workflow', self.run_cli('resume'))
        self.assertIn('Existing delivery state', self.run_cli('init', '--goal', 'Overwrite state', expected=1))
        self.assertEqual(state.read_bytes(), original_state)
        self.assertEqual((self.project / '.blender-delivery/project.json').read_bytes(), original_config)

    def test_clone_init_rejects_conflicting_or_invalid_configuration_without_writes(self):
        self.clone_without_state()
        path = self.project / '.blender-delivery/project.json'
        original_config = path.read_bytes()
        self.assertIn('--contract conflicts', self.run_cli(
            'init', '--goal', 'Restore workflow', '--contract', 'docs/conflicting-contract.json', expected=1))
        self.assertFalse((self.project / '.agent/delivery/state.json').exists())
        self.assertEqual(path.read_bytes(), original_config)
        configuration = json.loads(original_config)
        configuration['release_checks'] = 'invalid command shape'
        self.save(path, configuration)
        invalid_config = path.read_bytes()
        self.assertIn('release_checks must be a list', self.run_cli('init', '--goal', 'Restore workflow', expected=1))
        self.assertFalse((self.project / '.agent/delivery/state.json').exists())
        self.assertEqual(path.read_bytes(), invalid_config)

    def test_changed_candidate_and_changed_harness_reject(self):
        self.candidate.write_bytes(b'changed candidate')
        self.assertIn('Changed or missing frozen file', self.verify(expected=1))
        self.candidate.write_bytes(b'candidate identity test fixture')
        self.harness.write_text('# modified validation\n')
        self.assertIn('Changed or missing frozen file', self.verify(expected=1))

    def test_empty_unrelated_and_false_semantic_assertions_reject(self):
        for assertions, error in [({}, 'no semantic assertions'),
                                  ({'installed_candidate_identity': True}, 'missing semantic assertion'),
                                  ({'installed_candidate_identity': True, 'created_result': True,
                                    'restored_authored_state': False}, 'Runtime assertion failed')]:
            with self.subTest(assertions=assertions):
                self.receipt['assertions'] = assertions
                self.refresh_receipt()
                self.assertIn(error, self.verify(expected=1))

    def test_missing_result_surface_and_assertion_mapping_reject(self):
        original = copy.deepcopy(self.results)
        mutations = [lambda: self.results.update(results=[]),
                     lambda: self.results['results'][0].update(surface='headless'),
                     lambda: self.results['results'][0].update(assertion_ids=['created_result'])]
        for mutate in mutations:
            self.results = copy.deepcopy(original)
            mutate()
            self.save(self.results_path, self.results)
            self.verify(expected=1)

    def test_actual_receipt_surface_and_environment_must_match(self):
        self.receipt['surface'] = 'headless'
        self.refresh_receipt()
        self.assertIn('runtime receipt surface mismatch', self.verify(expected=1))
        self.receipt['surface'] = 'gui'
        self.receipt['environment'] = 'Another Blender platform'
        self.refresh_receipt()
        self.assertIn('runtime receipt environment mismatch', self.verify(expected=1))

    def test_multiple_runtime_receipts_for_distinct_journeys(self):
        additional = copy.deepcopy(self.contract['journeys'][0])
        additional.update(id='headless-case', surface='headless', environment='Other test environment')
        self.contract['journeys'].append(additional)
        self.save(self.contract_path, self.contract)
        self.results['contract_sha256'] = digest(self.contract_path)
        receipt = dict(self.receipt, surface='headless', environment='Other test environment')
        receipt_path = self.evidence / 'headless.json'
        self.save(receipt_path, receipt)
        row = copy.deepcopy(self.results['results'][0])
        row.update(id='headless-case', surface='headless', environment='Other test environment')
        row['run'] = copy.deepcopy(self.results['run'])
        row['run']['receipt'] = {'path': 'headless.json', 'sha256': digest(receipt_path)}
        row['evidence'] = [row['run']['receipt']]
        self.results['results'].append(row)
        self.save(self.results_path, self.results)
        self.run_cli('freeze', '--candidate', 'addon.zip', '--inputs', 'adapter.py',
                     '--output', '.agent/delivery/matrix.json')
        self.run_cli('verify', '--freeze', '.agent/delivery/matrix.json', '--results', 'evidence/results.json')

    def test_extensions_add_reference_without_editing_core_and_reject_conflict(self):
        core_skill = self.project / '.agents/skills/bdk-delivery/SKILL.md'
        before = digest(core_skill)
        extension = {'schema_version': 1, 'collections': [{
            'id': 'test-material', 'version': '1.0.0', 'priority': 100,
            'applies_to': ['material editing'], 'skills': [],
            'references': ['.blender-delivery/references/material.md']}]}
        (self.project / '.blender-delivery/references/material.md').write_text('Material ownership requirements')
        target = self.project / '.blender-delivery/collections/material.json'
        self.save(target, extension)
        self.assertIn('test-material', self.run_cli('collections'))
        self.assertEqual(digest(core_skill), before)
        extension['collections'][0]['id'] = 'bdk-core'
        self.save(target, extension)
        self.assertIn('Duplicate collection', self.run_cli('check-package', expected=1))

    def test_ambiguous_skill_name_rejects(self):
        alternative = self.project / '.agents/skills/alternate'
        alternative.mkdir()
        (alternative / 'SKILL.md').write_text('---\nname: bdk-delivery\ndescription: Duplicate\n---\n')
        self.save(self.project / '.blender-delivery/collections/duplicate.json', {
            'schema_version': 1, 'collections': [{'id': 'duplicate', 'skills': ['.agents/skills/alternate']}]})
        self.assertIn('Skill name must match', self.run_cli('check-package', expected=1))

    def acceptance(self):
        discovery = self.project / 'docs/discovery.md'
        tutorial = self.project / 'docs/ARTIST_TUTORIAL.md'
        discovery.write_text('Fixture discovery scope')
        tutorial.write_text('Fixture tutorial evidence')
        return {'schema_version': 1, 'acceptance_mode': 'release', 'scope': 'Fixture only',
                'reviewer': 'Fixture reviewer', 'candidate_sha256': digest(self.candidate),
                'contract_sha256': digest(self.contract_path), 'intent_review': 'PASS', 'findings': [],
                'discovery': {'path': 'docs/discovery.md', 'sha256': digest(discovery)},
                'tutorial': {'path': 'docs/ARTIST_TUTORIAL.md', 'sha256': digest(tutorial)}}

    def test_pilot_cannot_be_promoted_by_acceptance_mode(self):
        self.save(self.project / 'docs/delivery-acceptance.json', self.acceptance())
        self.assertIn('Frozen pilot contract', self.run_cli('qualify', '--results', 'evidence/results.json', expected=1))

    def release_contract(self):
        self.contract['delivery_scope'] = 'release'
        self.save(self.contract_path, self.contract)
        self.results['contract_sha256'] = digest(self.contract_path)
        self.save(self.results_path, self.results)
        self.run_cli('freeze', '--candidate', 'addon.zip', '--inputs', 'adapter.py',
                     '--output', '.agent/delivery/release-freeze.json')
        self.save(self.project / 'docs/delivery-acceptance.json', self.acceptance())

    def qualify(self, expected=0):
        return self.run_cli('qualify', '--freeze', '.agent/delivery/release-freeze.json',
                            '--results', 'evidence/results.json', expected=expected)

    def test_release_checks_required_propagated_and_output_cannot_replace_input(self):
        self.release_contract()
        self.assertIn('requires configured project release checks', self.qualify(expected=1))
        path = self.project / '.blender-delivery/project.json'
        configuration = json.loads(path.read_text())
        configuration['release_checks'] = [[sys.executable, '-c', 'raise SystemExit(9)']]
        self.save(path, configuration)
        self.assertIn('Project release check failed', self.qualify(expected=1))
        configuration['release_checks'] = [[sys.executable, '-c', 'raise SystemExit(0)']]
        self.save(path, configuration)
        self.assertIn('DELIVERY_SCOPE_VERIFIED', self.qualify())
        self.assertIn('overlaps checking inputs', self.run_cli(
            'qualify', '--freeze', '.agent/delivery/release-freeze.json', '--results',
            'evidence/results.json', '--output', 'addon.zip', expected=1))


if __name__ == '__main__':
    unittest.main()
