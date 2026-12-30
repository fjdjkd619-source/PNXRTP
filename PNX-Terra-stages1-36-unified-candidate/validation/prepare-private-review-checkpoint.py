#!/usr/bin/env python3
"""Save one private candidate and per-root evidence separately; never change either input or publish it."""
import argparse,csv,hashlib,importlib.util,json,zipfile
from pathlib import Path
here=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--composition',required=True,type=Path);p.add_argument('--corrected-catalog',required=True,type=Path);p.add_argument('--geometry',required=True,type=Path);p.add_argument('--guarded-origins',required=True,type=Path);p.add_argument('--evidence-output',required=True,type=Path);p.add_argument('--out',required=True,type=Path);a=p.parse_args()
spec=importlib.util.spec_from_file_location('audit',here/'audit-terra-pack.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def tsv(path):
 with path.open() as f:return {r['id']:r for r in csv.DictReader(f,delimiter='\t')}
f=a.composition.resolve();pck=f/'OVERWORLD';report=json.loads((f/'composition.json').read_text());decisions=json.loads((f/'per-root-matrix.json').read_text());nat=set(json.loads((here/'evidence/exact-r16-geometry/architectural-vs-natural-identity.json').read_text())['naturalExcluded']);tree=mod.archive_tree_sha256(pck)
if tree!=report['candidateTree'] or report['selectionQualityAccepted']!=0:raise ValueError('input or acceptance mismatch')
catalog=a.corrected_catalog.read_text()
if 'archive-sha256:'+tree not in catalog or catalog.count('closed scoped pure-block interval proof')!=146:raise ValueError('corrected candidate147 catalog required')
if a.evidence_output.exists() or a.out.exists():raise ValueError('refuse overwrite')
rows={r['id']:{**r,'kind':'natural; excluded' if r['id'] in nat else 'architectural candidate','measured':{}} for r in decisions}
assess={}
for seed in ('20261227','20261228'):
 flat=tsv(a.geometry/(seed+'.tsv'));pos=tsv(a.guarded_origins/(seed+'.tsv'));base=tsv(here/'evidence/exact-r16-geometry'/(seed+'.tsv'))
 if set(flat)!=rows.keys() or {i for i,r in flat.items() if r['script_result']!='true'}!=pos.keys():raise ValueError('conditional witness coverage mismatch')
 hashes={};nonempty={}
 for i,r in flat.items():
  b=base[i];chosen=pos.get(i,r);h=chosen['material_blind_d4']
  if r['recording_error']!='none' or int(chosen['occupied_nonair'])<=0 or h=='-':raise ValueError('missing authentic measurement')
  hashes[i]=h;nonempty[i]=r['script_result']=='true' and int(r['occupied_nonair'])>0
  rows[i]['measured'][seed]={'inputPhoneNonAir':int(b['occupied_nonair']),'candidateFlatNonAir':int(r['occupied_nonair']),'candidateGuardedAnchorNonAir':int(chosen['occupied_nonair']),'surfacePreconditionTested':i in pos,'normalizedNonAirShape':h,
   'scope':'unrotated relative occupied shape only; not quality, collision, natural distribution, durability or client'}
 dup={}
 for i,h in hashes.items():
  if i not in nat:dup.setdefault(h,[]).append(i)
 assess[seed]={'sameOriginNonemptyAll':sum(nonempty.values()),'mixedOriginsNonemptyAll':len(hashes),'sameOriginNonemptyArchitecture':sum(b for i,b in nonempty.items() if i not in nat),'sameOriginDistinctArchitecture':len({hashes[i] for i,b in nonempty.items() if b and i not in nat}),'mixedOriginsArchitecture':sum(i not in nat for i in rows),'mixedOriginsDistinctArchitecture':len(dup),'mixedOriginsCoincidentGroups':sorted(v for v in dup.values() if len(v)>1)}
 for v in dup.values():
  if len(v)>1:
   for i in v:rows[i]['designReview']='Same occupied shape under D4/material removal: '+', '.join(v)+'; compare functional layout and redesign or restore distinct candidate.'
for r in rows.values():
 if 'designReview' in r:continue
 if r['id']=='fantasy_bandit_den':r['designReview']='Phone retained: historical source has unpaired single red_bed cells; need paired facing/colour NBT and headroom on actual Bedrock, not AIR/white substitution.'
 elif r['id'] in ('fantasy_floating_island','fantasy_floating_island_giant','fantasy_elder_tree'):r['designReview']='Phone retained; verify true scale in rich alternative and prove safe bounds/sampler budget before integration.'
 elif r['id']=='fantasy_ancient_city':r['designReview']='Large rich layout measured, but repeated buildings/limited supports/44 disconnected walk cells in flat proxy; require actual slope checks and routes.'
 elif r['measured']['20261227']['candidateGuardedAnchorNonAir'] < r['measured']['20261227']['inputPhoneNonAir']/2:r['designReview']='Significantly fewer occupied cells; compare both plans/interiors/proportions before choosing. Size alone is not quality.'
 else:r['designReview']='Pending actual terrain, functional zones/access, collisions and independent quality; source selection is provisional.'
archive_files=sorted(x for x in pck.rglob('*') if x.is_file())
if any(x.is_symlink() for x in archive_files):raise ValueError('symbolic link in pack')
with zipfile.ZipFile(a.out,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for x in archive_files:
  info=zipfile.ZipInfo(x.relative_to(pck).as_posix(),(2026,12,27,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16
  z.writestr(info,x.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
with zipfile.ZipFile(a.out) as z:
 if len(z.infolist())!=len(archive_files) or z.testzip() is not None:raise ValueError('zip invalid')
 for x in archive_files:
  if x.read_bytes()!=z.read(x.relative_to(pck).as_posix()):raise ValueError('member not bit-identical')
audit={'status':'PRIVATE LABORATORY CANDIDATE. НЕ ФИНАЛЬНЫЙ ПАК. Do not deploy in an existing world or upload to public GitHub. Requires matched engine catalog; reach256, no production certificate.','sourceTree':tree,'sourceCommit':report['privateGitCommit'],'originalPhoneTree':report['baseTree'],'packSHA256':digest(a.out),'archivedFiles':len(archive_files),'changedScripts':report['changedPrivateScripts'],'pairedDistributors':report['pairedPrivateFeatures'],'phoneBiomesRetained':report['phoneBiomeCorrectionsRetained'],'materialRepair':report['materialRepairs'],'correctedEngineCatalogSHA256':digest(a.corrected_catalog),'subgroup_counts':assess,'acceptedStructures':0,'acceptedBiomes':0,'rows':list(rows.values())}
with a.evidence_output.open('x') as out:json.dump(audit,out,ensure_ascii=False,indent=2);out.write('\n')
print(json.dumps({k:v for k,v in audit.items() if k not in ('rows','materialRepair')},indent=2,ensure_ascii=False))
