"""Coverage adjunct to check_evidence.py; never certifies runtime correctness."""
import argparse
import hashlib
import json
from pathlib import Path

CATEGORIES = {'installation', 'authoring', 'host-integration', 'usability',
              'long-operations', 'data-integrity', 'correctness-performance', 'delivery'}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(items, label):
    require(isinstance(items, list) and items, label + ': empty inventory')
    result = {}
    for item in items:
        require(isinstance(item, dict), label + ': item must be an object')
        key = item.get('id')
        require(isinstance(key, str) and key.strip() and key not in result,
                label + ': missing/duplicate id')
        result[key] = item
    return result


def validate_plan(contract):
    require(isinstance(contract, dict), 'contract must be an object')
    baseline = contract.get('baseline', {})
    require(isinstance(baseline, dict), 'baseline must be an object')
    require(set(baseline) == CATEGORIES, 'baseline category omitted or unknown')
    for category, item in baseline.items():
        require(isinstance(item, dict), category + ': disposition must be an object')
        require(item.get('status') in ('applicable', 'not_applicable'), category + ': disposition missing')
        if item['status'] == 'not_applicable':
            require(bool(str(item.get('reason', '')).strip()), category + ': N/A requires rationale')
    requirements = unique(contract.get('requirements'), 'requirements')
    journeys = unique(contract.get('journeys'), 'journeys')
    covered = set()
    for key, journey in journeys.items():
        refs = journey.get('requirements', [])
        require(bool(refs) and set(refs) <= set(requirements), key + ': invalid requirement mapping')
        covered.update(refs)
        for field in ('steps', 'assertion', 'command', 'environment'):
            require(bool(journey.get(field)), key + ': missing ' + field)
        require(journey.get('surface') in ('gui', 'operator', 'headless'), key + ': invalid surface')
    require(covered == set(requirements), 'requirement has no journey')
    for key, requirement in requirements.items():
        require(requirement.get('category') in CATEGORIES, key + ': invalid category')
        require(baseline[requirement['category']]['status'] == 'applicable', key + ': requirement contradicts N/A')
        require(requirement.get('origin') in ('explicit', 'derived', 'host-required'), key + ': missing origin')
        for field in ('statement', 'rationale', 'owner'):
            require(bool(str(requirement.get(field, '')).strip()), key + ': missing ' + field)
    for category, item in baseline.items():
        if item['status'] == 'applicable':
            require(any(r['category'] == category for r in requirements.values()), category + ': no requirements')
    return {'status': 'PLAN_VALID', 'requirements': len(requirements), 'journeys': len(journeys),
            'limit': 'Structure and mappings only; completeness and behavior require review and runtime evidence.'}


def validate(contract, results, root, candidate_hash, contract_hash):
    plan = validate_plan(contract)
    require(isinstance(results, dict), 'results must be an object')
    require(results.get('contract_sha256') == contract_hash, 'stale contract results')
    require(results.get('candidate_sha256') == candidate_hash, 'stale candidate')
    require(len(candidate_hash) == 64 and all(c in '0123456789abcdef' for c in candidate_hash), 'invalid candidate pin')
    journeys = unique(contract.get('journeys'), 'journeys')
    rows = unique(results.get('results'), 'results')
    require(set(rows) == set(journeys), 'missing or unknown journey result')
    for key, journey in journeys.items():
        row = rows[key]
        require(row.get('environment') == journey['environment'], key + ': environment mismatch')
        require(row.get('status') == 'PASS', key + ': mandatory journey did not pass')
        require(row.get('surface') == journey['surface'], key + ': surface mismatch')
        require(bool(row.get('observed')), key + ': missing observed assertion')
        proofs = row.get('evidence', [])
        require(bool(proofs), key + ': missing evidence')
        for proof in proofs:
            p = (root / proof['path']).resolve()
            require(p.is_relative_to(root.resolve()) and p.is_file(), key + ': invalid evidence path')
            require(p.stat().st_size > 0 and digest(p) == proof['sha256'], key + ': evidence hash mismatch')
    return {'status': 'COVERAGE_EVIDENCE_COMPLETE', 'requirements': plan['requirements'], 'journeys': len(journeys),
            'limit': 'Structure and hashes only; runtime, intent coverage and owner acceptance remain separate.'}


def load(path):
    def pairs(items):
        result = {}
        for k, v in items:
            require(k not in result, 'duplicate JSON key: ' + k)
            result[k] = v
        return result
    return json.loads(Path(path).read_text(encoding='utf-8-sig'), object_pairs_hook=pairs)


def status_report(contract, results=None):
    """Summarize declarations; this does not qualify their evidence."""
    validate_plan(contract)
    journeys = contract['journeys']
    require(results is None or isinstance(results, dict), 'results must be an object')
    entries = results.get('results', []) if results is not None else []
    require(isinstance(entries, list), 'results must be a list')
    rows = unique(entries, 'results') if entries else {}
    lines = ['Product status (declared; runtime evidence is unverified)']
    for requirement in contract['requirements']:
        matches = [journey for journey in journeys if requirement['id'] in journey['requirements']]
        states = [rows.get(journey['id'], {}).get('status', 'NOT_RUN') for journey in matches]
        lines.append(f"- {requirement['statement']} [{requirement['id']}] — " +
                     ', '.join(f"{journey['id']}: {state}" for journey, state in zip(matches, states)))
    blockers = []
    for journey in journeys:
        row = rows.get(journey['id'], {})
        if row.get('status') != 'PASS':
            blockers.append(f"{journey['id']}: {row.get('status', 'NOT_RUN')}" +
                            (f" — {row['reason']}" if row.get('reason') else ''))
    lines.append('Blockers and pending journeys: ' + ('; '.join(blockers) if blockers else
                 'none declared; all results remain unverified until qualified'))
    return '\n'.join(lines)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('contract', type=Path, nargs='?')
    p.add_argument('results', type=Path, nargs='?')
    p.add_argument('--plan', type=Path, help='Validate a contract before collecting results')
    p.add_argument('--status', type=Path, help='Summarize a contract and optional declared results')
    p.add_argument('--status-results', type=Path, help='Optional unverified result declarations for --status')
    p.add_argument('--contract-sha256')
    p.add_argument('--candidate-sha256')
    p.add_argument('--candidate-file', type=Path,
                   help='Actual release artifact to compare with the independently supplied candidate pin')
    args = p.parse_args()
    try:
        if args.status:
            require(not any((args.plan, args.contract, args.results, args.contract_sha256,
                             args.candidate_sha256, args.candidate_file)),
                    '--status cannot be combined with plan or qualification arguments')
            print(status_report(load(args.status), load(args.status_results) if args.status_results else None))
            return 0
        require(not args.status_results, '--status-results requires --status')
        if args.plan:
            require(not any((args.contract, args.results, args.contract_sha256, args.candidate_sha256, args.candidate_file)),
                    '--plan cannot be combined with qualification arguments')
            print(json.dumps(validate_plan(load(args.plan))))
            return 0
        require(all((args.contract, args.results, args.contract_sha256, args.candidate_sha256, args.candidate_file)),
                'qualification requires contract, results, contract and candidate pins, and candidate file')
        require(digest(args.contract) == args.contract_sha256, 'contract pin mismatch')
        require(digest(args.candidate_file) == args.candidate_sha256, 'candidate file pin mismatch')
        result = validate(load(args.contract), load(args.results), args.results.parent, args.candidate_sha256, args.contract_sha256)
        print(json.dumps(result))
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as exc:
        print(json.dumps({'status': 'REJECTED', 'reason': str(exc)}))
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
