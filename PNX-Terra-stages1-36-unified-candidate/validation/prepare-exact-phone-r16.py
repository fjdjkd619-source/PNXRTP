#!/usr/bin/env python3
"""Generate and validate the catalog for the identified phone ZIP, without modifying an existing checkout."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tempfile
import zipfile

ZIP_SHA = '90df084b0c5b7dd83de68cf047bcdbf88dd2eb1028f7e9808970d813f7cd05b5'
TREE_SHA = '8c5ba0a2dc72a7b1e5078095abf6d5372678b4a78e56437c37e231ed48501e06'
CORE = '94366754702c88cdeea4a2f6316a6785c1099251'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--zip', type=Path, required=True)
    p.add_argument('--pnx-root', type=Path, required=True, help='standalone Core checkout at the supported pin')
    p.add_argument('--output', type=Path, required=True, help='new directory; existing results are never overwritten')
    a = p.parse_args()
    root = Path(__file__).resolve().parent
    with a.zip.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != ZIP_SHA:
            p.error('unexpected archive SHA-256; no catalog or reach may be reused')
    if a.output.exists():
        p.error('output already exists')
    # The source-identified ZIP is never modified, and independent builds use private scratch trees.
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=a.output.parent) as temp:
        scratch = Path(temp); pack = scratch / 'pack'; output = scratch / 'results'
        pack.mkdir(); output.mkdir()
        with zipfile.ZipFile(a.zip) as z:
            if len(z.infolist()) > 4096 or sum(e.file_size for e in z.infolist()) > 8 << 20:
                raise ValueError('input is outside the expected size envelope')
            for e in z.infolist():
                path = PurePosixPath(e.filename)
                if path.is_absolute() or '..' in path.parts or '\\' in e.filename or (e.external_attr >> 16) & 0xf000 == 0xa000:
                    raise ValueError(f'not a regular pack path: {e.filename}')
                if e.is_dir(): continue
                dest = pack / path; dest.parent.mkdir(parents=True, exist_ok=True)
                with dest.open('xb') as f: f.write(z.read(e))
        inv = output / 'inventory.json'; catalog = output / 'OrigenBoundsCatalog.java'
        subprocess.run([sys.executable, str(root/'audit-terra-pack.py'), '--root', str(pack),
                        '--expected-tree-sha256', TREE_SHA, '--pnx-root', str(a.pnx_root.resolve()),
                        '--pnx-expected-head', CORE, '--output', str(inv)], check=True)
        proc = subprocess.run([sys.executable, str(root.parent/'tools/generate_bounds_profiles.py'),
                        '--inventory', str(inv), '--source-root', str(pack), '--minimum-roots', '391',
                        '--output', str(catalog)], check=True, text=True, capture_output=True)
        meta = json.loads(proc.stdout); profiles = set(re.findall(r'Map\.entry\("([^"]+)", profile', catalog.read_text()))
        fantasy = {file.stem for file in (pack/'structures/fantasy').glob('*.tesf')}
        if len(profiles) != 391 or len(fantasy) != 169 or not fantasy <= profiles:
            raise ValueError('exact pack does not have complete catalog coverage')
        meta.update(source_zip_sha256=ZIP_SHA, source_tree_sha256=TREE_SHA, core_pin=CORE,
                    output=catalog.name, catalog_sha256=hashlib.sha256(catalog.read_bytes()).hexdigest(),
                    covered_fantasy_script_ids=len(fantasy), narrowed_reach_certified=False)
        (output/'catalog-report.json').write_text(json.dumps(meta, indent=2)+'\n')
        # Generation alone is not certification of a shortened write reach, or a production registration.
        output.rename(a.output)
    print(f'Generated {len(profiles)} profiles: {a.output}; prior Fantasy reach certificate NOT reused.')


if __name__ == '__main__': main()
