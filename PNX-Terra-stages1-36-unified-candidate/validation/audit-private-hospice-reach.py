#!/usr/bin/env python3
"""Provenance and source-write analysis on ONE private diagnostic pack; does not activate a scheduler radius."""
import argparse,collections,contextlib,hashlib,importlib.util,io,json,math,re,sys
from pathlib import Path
import yaml
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'tools'))
import generate_bounds_profiles as g
import scoped_block_proof as scoped
def mod(name,file):
 spec=importlib.util.spec_from_file_location(name,HERE/file);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
v2=mod('v2_reach','verify-exact-r16-reach.py');delta=v2.delta
TREE='efeb3ca48dc62d84fd2c36fd9787cc70fbb02156fabf9e17975873c6cdafd170'
CATALOG='cc3e76817bdcc3658f89df7e0c1e6476a0569a97d06c56300b7b9310293f6c48'
GUARDED={'fantasy_'+s for s in ('cliffside_library','harbor_guildhall','orchard_estate','pilgrim_hospice','royal_archive')}
def req(ok,why):
 if not ok:raise ValueError(why)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def program(rows,tree):
 return {l.split('"')[1]:l.strip().replace(tree,'<PACK>') for l in rows.splitlines() if 'Map.entry("' in l}
def audit(base,phone,pcat,rich,rcat):
 req(sha(rcat)==CATALOG,'catalog identity')
 with contextlib.redirect_stdout(io.StringIO()):
  v2.verify(base,phone,pcat)
 A,at=delta.all_resources(phone);B,bt=delta.all_resources(rich)
 req(at==v2.TREE and bt==TREE and set(A)==set(B) and len(A)==1545,'pack identity/key set')
 changed={p for p in A if sha(A[p])!=sha(B[p])};sr={p for p in changed if p.startswith('structures/fantasy/') and p.endswith('.tesf')};fr={p for p in changed if p.startswith('features/fantasy/') and p.endswith('.yml')}
 req(len(sr)==147 and len(fr)==125 and changed-sr-fr=={'biome-distribution/stages/climate/elevation.yml'},'unreviewed data or function dependency')
 # Changes in PADDED_GRID select points; neither structure ID, feature stage, locator nor offset changed.
 for f in fr:
  a=yaml.safe_load(A[f].read_bytes());b=yaml.safe_load(B[f].read_bytes())
  req(a['distributor']['type']==b['distributor']['type']=='PADDED_GRID','different placement type '+f)
  old=a['distributor'].pop('padding');new=b['distributor'].pop('padding')
  req(a==b and old!=new,'different feature origin contract '+f)
 # Re-run the exact 182-program transitive traversal, not a root-ID guess. Any new child is a refusal.
 with contextlib.redirect_stdout(io.StringIO()):
  ad,ast,ap,ae=delta.analyze(phone,pcat);bd,bst,bp,be=delta.analyze(rich,rcat)
 req(ad.keys()==bd.keys() and len(ad)==115 and not any(k.startswith('fantasy_') for k in ad),'unknown dynamic closure')
 req(ap==bp and len(bp)==182 and ae==be,'changed transitive dynamic program/native effects')
 oldProfiles=program(pcat.read_text(),at);newProfiles=program(rcat.read_text(),bt)
 req(oldProfiles.keys()==newProfiles.keys() and len(newProfiles)==391,'unknown root catalogue')
 nonfantasy={k for k in ad.keys()|bst.keys() if not k.startswith('fantasy_')}
 req(len(nonfantasy)==222 and all(oldProfiles[k]==newProfiles[k] for k in nonfantasy),'changed policy on inherited nonfantasy root')
 chosen={};unchanged=[];reproved=[];small='fantasy_floating_island_small'
 for path in sorted(p for p in A if p.startswith('structures/fantasy/') and p.endswith('.tesf')):
  sid=Path(path).stem;text=B[path].read_text()
  if path not in sr:
   unchanged.append(sid)
   if oldProfiles[sid]==newProfiles[sid]:continue
   p=scoped.analyze(text,sid,g)
   for i,j in ((p.writes.x,'x'),(p.writes.z,'z')):
    req(max(abs(i.low),abs(i.high))<=bst[sid],'retained closed root outside catalogue '+sid+' '+j)
   reproved.append(sid);continue
  if sid in GUARDED:
   front,rest=text.split('\n',1)
   affine=r'check\(-?\d+,-1,-?\d+\) != "LAND"'
   req(re.fullmatch(r'if \('+affine+r'(?: \|\| '+affine+r'){3}\) fail;',front) is not None,'non-read-only early return '+sid)
   # Condition calls ONLY pinned noise check (never a write). Returning or executing the rest is included.
   text=rest
  if sid==small:
   compact=re.sub(r'\s+','',g.strip_comments(text))
   req(compact.startswith('for(numx=-37;x<=37;x=x+1){for(numz=-37;z<=37;z=z+1){'),'small-island loop origin')
   req(re.findall(r'(?:num)?[xz]=[^=]',compact)==['numx=-','x=x','numz=-','z=z'],'coordinate reassignment')
   calls=re.findall(r'block\(([^()]*)\)',compact)
   req(len(calls)==compact.count('block(')==6 and all(re.fullmatch(r'x,y(?:\+1)?,z,"minecraft:[a-z0-9_]+",true',s) for s in calls),'unreviewed small-island write')
   req(set(re.findall(r'\b([A-Za-z_]\w*)\s*\(',g.strip_comments(text)))<={'if','for','block','sampler'},'small-island hidden effect')
   chosen[sid]=37;continue
  p=scoped.analyze(text,sid,g)
  reach=math.ceil(max(abs(v) for i in [p.writes.x,p.writes.z] for v in (i.low,i.high)))
  req(reach<=bst[sid],'catalog underbounds closed source '+sid+': '+str((reach,bst[sid])))
  chosen[sid]=reach
 req(len(chosen)==147 and len(unchanged)==22 and len(bst)==276 and set(reproved)=={'fantasy_'+s for s in ('basalt_furnace','charcoal_kiln','forge','timber_stockade','village')},'source classification')
 req(max(chosen.values())==85 and max(bst.values())==85,'unexpected highest physical write bound')
 # FeatureStage origins always within their actual source chunk; 16 blocks kept as extra envelope,
 # not permission to clip effects. Reach does not constrain reads or resolve generation ordering.
 return {'pack':TREE,'catalogJava':CATALOG,'runtimeRadiusActivated':False,'inputs':1545,'changedPrograms':len(chosen),'pairedDistributorsChangedOnlyPadding':125,'oneClimateSelectorChanged':True,'inheritedDynamicRoots':115,'unchangedDynamicTransitiveProgramHashes':182,'identicalDynamicEffects':be,'inheritedDynamicReachUpperBound':64,'nonfallbackStaticRoots':276,'highestPhysicalBound':85,'highestRoots':sorted(k for k,v in chosen.items() if v==85),'unchangedNonFantasyGuardRows':222,'unchangedFantasyRootPrograms':unchanged,'unchangedFantasySourceWithChangedGuardReproved':reproved,'changedFantasyRootWriteBounds':dict(sorted(chosen.items())),'candidateTestOnlyEnvelopeWith16BlockSlack':16*math.ceil((85+16)/16),'scope':'Physical writes only at exact pinned root/addon/corpus. No radius granted by this audit; no read-order, operation budget, terrain fit, visual/host, newer natural island or live-world claim. Runtime and deliberate corruption/identity controls required separately.'}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('legacy','phone','phone_catalog','rich','rich_catalog'):p.add_argument(n,type=Path)
 a=p.parse_args();print(json.dumps(audit(*[getattr(a,n) for n in ('legacy','phone','phone_catalog','rich','rich_catalog')]),indent=2,sort_keys=True))
