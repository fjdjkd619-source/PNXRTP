#!/usr/bin/env python3
"""Exercise the actual assembled Core registry and PNXWorldHandle. Not a chunk or geometry test."""
import argparse
import hashlib
import re
import json
import os
from pathlib import Path
import subprocess
import tempfile

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--inventory', required=True, type=Path, help='JSON from audit-terra-pack.py')
p.add_argument('--core', required=True, type=Path)
p.add_argument('--adapter', required=True, type=Path)
p.add_argument('--private-composition', type=Path, help='Private laboratory only: directory produced by compose-private-r16-source-candidate.py. The exact-input gate remains the default.')

a = p.parse_args()
data = json.loads(a.inventory.read_text())
audit = data['block_mapping_audit']
if audit['missing_block_identifiers'] or audit['dynamic_block_unknown_identifiers']:
    p.exit(1, 'Inventory has unknown block identifiers: cannot certify conversion coverage\n')
pinned_tree = json.loads(Path(__file__).with_name('exact-r16-v2.acceptance.json').read_text())['tree_sha256']
if a.private_composition:
    comp = a.private_composition.resolve(strict=True)
    facts = json.loads((comp/'composition.json').read_text())
    if (a.inventory.resolve(strict=True) != comp/'inventory.json' or facts['baseTree'] != pinned_tree
            or facts['privateGitCommit'] != '44acd2934ee3543b63805b70124fcc678bbf3204'
            or facts['candidateTree'] == pinned_tree or not re.fullmatch('[0-9a-f]{64}', facts['candidateTree'])
            or facts['catalogSHA256'] != hashlib.sha256((comp/'OrigenBoundsCatalog.java').read_bytes()).hexdigest()
            or facts['narrowedReachCertified'] is not False):
        p.exit(1, 'Invalid private source-composition provenance\n')
    pinned_tree = facts['candidateTree']
if data['summary']['config_pack_tree_sha256'] != pinned_tree:
    p.exit(1, 'Expected inventory for the pinned exact R16 tree\n')
states = set().union(*(audit[key] for key in ('exact_or_normalized_matches', 'property_order_only_matches',
    'property_subset_compatible_states', 'unmatched_property_variants')))
for schematic in data['schematics']:
    states.update(schematic['palette_states'])
if not states:
    p.exit(1, 'No block states in supplied inventory\n')
cp = os.pathsep.join(str(j.resolve(strict=True)) for j in (a.core, a.adapter))
source = Path(__file__).with_name('VerifyPackBlockStates.java').resolve()
with tempfile.TemporaryDirectory(prefix='pnx-registered-states-') as name:
    path = Path(name)
    (path/'states.txt').write_text('\n'.join(sorted(states))+'\n')
    subprocess.run(['javac', '-cp', cp, '-d', name, str(source)], cwd=path, check=True)
    subprocess.run(['java', '-Xmx1g', '-cp', name+os.pathsep+cp, 'VerifyPackBlockStates', 'states.txt'], cwd=path, check=True)
