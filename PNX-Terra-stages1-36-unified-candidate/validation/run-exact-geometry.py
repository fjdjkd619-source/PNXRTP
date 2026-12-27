#!/usr/bin/env python3
"""Run the actual Terra scripts on a synthetic bounded recording world; never confers visual/play acceptance."""
import argparse, csv, hashlib, json, shutil, subprocess, sys, tempfile, zipfile
from collections import Counter, defaultdict
from pathlib import Path
HERE=Path(__file__).resolve().parent
def run(args):
    pack,core,adapter,out=map(lambda p:p.resolve(),(args.pack,args.core,args.adapter,args.output))
    if out.exists():raise ValueError('output must be new')
    subprocess.run([sys.executable,HERE/'validate-exact-r16-input.py',str(pack),'--adapter',str(adapter)],check=True)
    subprocess.run([sys.executable,HERE/'verify-pinned-addon-bundle.py',str(adapter)],check=True)
    ids=sorted(p.stem for p in (pack/'structures/fantasy').glob('*.tesf'))
    if len(ids)!=169 or len(set(ids))!=169:raise ValueError('incorrect root set')
    out.mkdir(parents=True)
    with tempfile.TemporaryDirectory(prefix='r16-geometry-') as tmp:
        work=Path(tmp);(work/'terra/packs').mkdir(parents=True)
        shutil.copytree(pack,work/'terra/packs/OVERWORLD');classes=work/'classes';classes.mkdir()
        with zipfile.ZipFile(adapter) as z:
            for n in z.namelist():
                if n.startswith('addons/') and n.endswith('.jar'):
                    if Path(n).is_absolute() or '..' in Path(n).parts:raise ValueError(n)
                    p=work/'terra'/n;p.parent.mkdir(parents=True,exist_ok=True)
                    p.write_bytes(z.read(n))
        ids_path=work/'ids.txt';ids_path.write_text('\n'.join(ids)+'\n')
        subprocess.run(['javac','-J-XX:ActiveProcessorCount=1','-proc:none','-d',str(classes),'-cp',str(core)+':'+str(adapter),str(HERE/'ExactGeometryProbe.java'),str(HERE/'ExactBiomeProviderProbe.java')],check=True)
        summary={'scope':'real compiled scripts; flat synthetic fixture, not natural placement, artistry or production','inputs':{},'runs':{}}
        for artifact,name in ((core,'core'),(adapter,'adapter')):
            with artifact.open('rb') as f:summary['inputs'][name]=hashlib.file_digest(f,'sha256').hexdigest()
        for seed in ([] if args.biome_only else args.seed):
            target=out/f'{seed}.tsv';log=out/f'{seed}.log'
            with log.open('wb') as stream:
                subprocess.run(['java','-XX:ActiveProcessorCount=1','-Xmx840m','-XX:+UseG1GC','-cp',':'.join(map(str,(classes,core,adapter))),
                    'org.powernukkitx.terra.ExactGeometryProbe',str(seed),str(ids_path),str(target)],cwd=work,stdout=stream,stderr=subprocess.STDOUT,check=True,timeout=140)
            text=log.read_text(errors='replace')
            if 'GEOMETRY_PROBE_COMPLETE' not in text or any(s in text for s in ('Failed to place block at location','Failed to generate structure at')):
                raise ValueError(f'partial structure execution at seed {seed}')
            with target.open() as f:rows=list(csv.DictReader(f,delimiter='\t'))
            if [x['id'] for x in rows]!=ids:raise ValueError('incomplete root audit')
            groups=defaultdict(list)
            for x in rows:
                if x['script_result']=='true' and x['recording_error']=='none' and int(x['occupied_nonair'])>0:groups[x['material_blind_d4']].append(x['id'])
            summary['runs'][seed]={'returned_true_nonempty_no_recording_error':sum(map(len,groups.values())),
                 'distinct_occupied_shapes':len(groups),'material_blind_collision_groups':[ns for ns in groups.values() if len(ns)>1]}
        if args.biome_panel or args.biome_only:
            scope=json.loads((HERE/'exact-r16-v2.biome-scope.json').read_text())
            scope_path=work/'scope.tsv';scope_path.write_text(''.join(i+'\t'+c+'\n' for c in ('ordinary','rare') for i in scope[c]))
            with (out/'biome-panel.log').open('wb') as stream:
                subprocess.run(['java','-XX:ActiveProcessorCount=1','-Xmx840m','-XX:+UseG1GC','-cp',':'.join(map(str,(classes,core,adapter))),
                    'org.powernukkitx.terra.ExactBiomeProviderProbe',str(scope_path),str(out/'biomes.tsv'),*map(str,args.seed)],
                    cwd=work,stdout=stream,stderr=subprocess.STDOUT,check=True,timeout=min(900,90+25*len(args.seed)))
            with (out/'biomes.tsv').open() as panel:
                rows=list(csv.DictReader(panel,delimiter='\t'))
            witnesses={}
            for row in rows:
                if row['category'] in ('ordinary','rare') and int(row['whole_panel_hits'])>0:
                    witnesses.setdefault(row['biome'],{'category':row['category'],'seed':int(row['seed']),'xyz':list(map(int,row['first_observed_xyz'].split(',')))})
            summary['biomes']={'scope':'real biome provider selections; not rendered biome or frequency acceptance',
                'actual_provider_queries':sum(int(r['whole_panel_hits']) for r in rows),
                'declared_scope_counts':{k:len(scope[k]) for k in ('ordinary','rare')},
                'observed_count':len(witnesses),'missing':{k:sorted(set(scope[k])-witnesses.keys()) for k in ('ordinary','rare')},
                'first_witnesses':dict(sorted(witnesses.items()))}
        (out/'summary.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
        print(json.dumps({s:(v['returned_true_nonempty_no_recording_error'],v['distinct_occupied_shapes']) for s,v in summary['runs'].items()}))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('pack','core','adapter','output'):p.add_argument('--'+name,required=True,type=Path)
    p.add_argument('--biome-only',action='store_true',help='sample only the real provider across seed list, without re-running all geometry')
    p.add_argument('--biome-panel',action='store_true',help='Also inventory the real provider across a stratified coordinate/elevation panel')
    p.add_argument('--seed',type=int,nargs='+',default=[20261227,20261228]);run(p.parse_args())
