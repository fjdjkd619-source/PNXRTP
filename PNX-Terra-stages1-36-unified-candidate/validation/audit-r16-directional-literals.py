#!/usr/bin/env python3
"""Read-only directional-state inventory. A literal without rotation handling
is a review candidate only: absolute world orientation can be intentional,
and nested calls/features may restrict rotations. Never mass-rewrite scripts."""
import argparse,collections,json,re
from pathlib import Path
BLOCK=re.compile(r'"(minecraft:[a-z0-9_]+)\[([^"\]]+)\]',re.I)
CARDINAL=set(('north','south','east','west'))
DIRECTION={'facing','minecraft:cardinal_direction','minecraft:facing_direction','lever_direction','direction','facing_direction','weirdo_direction','torch_facing_direction','ground_sign_direction'}
AXIS={'axis','pillar_axis','portal_axis'}
ROTATION=re.compile(r'\brotation(?:Degrees)?\s*\(')
def audit(root):
    scripts=sorted(root.rglob('*.tesf'));rows=[]
    for f in scripts:
        t=f.read_text()
        # Comments do not constitute a native directional write.
        # This conservative simple pass keeps quoted string contents intact.
        occurrences=[]
        for i,line in enumerate(t.splitlines(),1):
            if line.lstrip().startswith('//'):continue
            for b in BLOCK.finditer(line):
                for pair in b.group(2).split(','):
                    if '=' not in pair:continue
                    key,value=map(str.strip,pair.split('=',1))
                    if (key in DIRECTION and (value in CARDINAL or value.isdecimal() or value in ('up_x','up_z','down_x','down_z'))) or (key in AXIS and value in ('x','z')):
                        occurrences.append({'line':i,'block':b.group(1),'property':key,'value':value})
        if occurrences:
            rows.append({'script':f.relative_to(root).as_posix(),'explicit_rotation_reference':bool(ROTATION.search(t)),'literal_occurrences':len(occurrences),'occurrences':occurrences})
    return {'scope':'static potential orientation review; not a defect count, no changes','scripts':len(scripts),'scripts_with_literals':len(rows),'scripts_without_explicit_rotation_reference':sum(not r['explicit_rotation_reference'] for r in rows),'literal_occurrences':sum(r['literal_occurrences'] for r in rows),'fantasy_scripts_with_literals':sum(r['script'].startswith('fantasy/') for r in rows),'row_details':rows}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('structures',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    assert a.structures.is_dir() and not a.output.exists()
    result=audit(a.structures);a.output.write_text(json.dumps(result,indent=2)+'\n')
    print({k:v for k,v in result.items() if k!='row_details'})
