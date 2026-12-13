#!/usr/bin/env python3
"""Verify the released files and reproduce Section 7 without overwriting them."""
import hashlib
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import argparse

ROOT = Path(__file__).resolve().parent
PAPER_SHA256 = '9e3a2f3b7c7029a2d10031ec9dfceedd86e1ca8070b0946c97a66157c2f0354b'
EXPECTED_FILES = {
    '.gitattributes', 'README.md', 'VALIDATION.md', 'reproduce.py', 'verify.py',
    'results/exact-results.csv', 'results/table-1-and-figure-15.csv',
    'results/validation.json',
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(condition, message):
    if not condition:
        raise SystemExit(f'FAIL: {message}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--paper', type=Path, help='optionally verify the matching white paper PDF')
    args = parser.parse_args()
    records = {}
    for line in (ROOT / 'SHA256SUMS').read_text(encoding='utf-8').splitlines():
        match = re.fullmatch(r'([0-9a-f]{64})  (.+)', line)
        check(match is not None, 'invalid manifest line')
        sha, name = match.groups()
        check(name in EXPECTED_FILES and name not in records, 'unexpected or duplicate manifest entry')
        records[name] = sha
    check(set(records) == EXPECTED_FILES, 'incomplete manifest')
    for name, sha in records.items():
        p = ROOT / name
        check(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(ROOT), 'unsafe or missing file: ' + name)
        check(digest(p) == sha, 'hash mismatch: ' + name)
    print(f'PAYLOAD_SHA256=PASS ({len(records)} files)', flush=True)
    if args.paper is not None:
        check(args.paper.is_file() and digest(args.paper) == PAPER_SHA256, 'white paper SHA-256 mismatch')
        print('WHITE_PAPER_SHA256=PASS', flush=True)
    with tempfile.TemporaryDirectory(prefix='metaxy-section7-') as tmp:
        output = Path(tmp) / 'results'
        subprocess.run([sys.executable, '-I', str(ROOT / 'reproduce.py'), '--out', str(output)], check=True)
        expected = {name.split('/', 1)[1] for name in records if name.startswith('results/')}
        check({p.name for p in output.iterdir()} == expected, 'output file set mismatch')
        for name in sorted(expected):
            check((output / name).read_bytes() == (ROOT / 'results' / name).read_bytes(), 'reproduced bytes differ: ' + name)
        print(f'REPRODUCED_OUTPUTS=PASS ({len(expected)} byte-identical files)')
    print('SECTION_7_VERIFICATION=PASS')


if __name__ == '__main__':
    main()
