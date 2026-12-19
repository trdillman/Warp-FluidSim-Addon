"""Release entry point: journey evidence, then the existing full production gate.

Does not publish or override owner holds. Pins come from the caller's frozen
candidate/contract, never from the submitted report itself.
The legacy gate exercises the current source checkout. Passing both stages does
not establish installed package/source equivalence; that evidence must be checked
separately before any candidate-specific release claim.
"""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results', required=True, type=Path)
    parser.add_argument('--contract', type=Path, default=ROOT / 'docs/product-contract.json')
    parser.add_argument('--contract-sha256', required=True)
    parser.add_argument('--candidate-sha256', required=True)
    args = parser.parse_args()
    checked = subprocess.run([sys.executable, str(ROOT / 'tools/gate/check_blender_contract.py'),
        str(args.contract), str(args.results), '--contract-sha256', args.contract_sha256,
        '--candidate-sha256', args.candidate_sha256], cwd=ROOT)
    if checked.returncode:
        return checked.returncode
    return subprocess.run([sys.executable, str(ROOT / 'tools/run_production_gate.py'), '--include-gui'], cwd=ROOT).returncode


if __name__ == '__main__':
    raise SystemExit(main())
