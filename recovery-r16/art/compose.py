#!/usr/bin/env python3
"""Build the exact art candidate without touching original 1557-file R16 or a server."""
import argparse, gzip, hashlib, json, re, shutil, tempfile
from pathlib import Path
import yaml
import numpy as np
from architecture import DESIGNS as STUDY01_02, write_script, metrics
from architecture_study03 import STUDY03
from architecture_study04 import STUDY04
from architecture_study05 import STUDY05
from architecture_study06 import STUDY06
from architecture_study07 import STUDY07
from architecture_study08 import STUDY08
from architecture_study09 import STUDY09
from architecture_study10 import STUDY10
from architecture_study11 import STUDY11

BASE_DESIGNS={**STUDY01_02, **STUDY03, **STUDY04, **STUDY05, **STUDY06, **STUDY07, **STUDY08}
DESIGNS={**BASE_DESIGNS,**STUDY09,**STUDY10,**STUDY11}
from preview import route_audit
from feature_routes import apply_routes, pin_addons
from biomes.biome_art_recipe import build as build_biomes,apply as apply_biomes,tree
from biomes.compose_provider_recovery import compose as recover_provider
from terrain_clearance import clear_supported_paths

BASE='d70b6d4215a2f84853dd272beeb94317d36b9f8ded775bb491b882614cb4d2d0'
HERE=Path(__file__).resolve().parent
FEATURES={'fantasy_star_dome':'star_domes','fantasy_astral_gate':'astral_gates','fantasy_ancient_sanctuary':'ancient_sanctuaries','fantasy_ancient_city':'ancient_cities','fantasy_ashen_sky_observatory':'ashen_sky_observatories','fantasy_cliffside_library':'cliffside_libraries','fantasy_aspen_moot_hall':'aspen_moot_halls','fantasy_aqueduct':'aqueducts','fantasy_sky_burial':'sky_burials','fantasy_silk_prison':'silk_prisons','fantasy_castle_keep':'castle_keeps','fantasy_royal_archive':'royal_archives','fantasy_pilgrim_hospice':'pilgrim_hospices','fantasy_charcoal_kiln':'charcoal_kilns','fantasy_alpine_chapel':'alpine_chapels','fantasy_crystal_cathedral':'crystal_cathedrals','fantasy_amphitheatre':'amphitheatres','fantasy_caravanserai':'caravanserais','fantasy_ancient_rib_vault':'ancient_rib_vaults','fantasy_glasshouse':'glasshouses','fantasy_dark_citadel':'dark_citadels','fantasy_mountain_viaduct':'mountain_viaducts','fantasy_high_pass_monastery':'high_pass_monasteries','fantasy_harbor_guildhall':'harbor_guildhalls','fantasy_echo_labyrinth':'echo_labyrinths','fantasy_windmill':'windmills','fantasy_forge':'forges','fantasy_grain_market':'grain_markets','fantasy_hanging_garden':'hanging_gardens','fantasy_ruined_watchtower':'ruined_watchtowers','fantasy_moon_pavilion':'moon_pavilions','fantasy_coastal_beacon':'coastal_beacons','fantasy_frost_throne':'frost_thrones','fantasy_glasswind_wayhouse':'glasswind_wayhouses','fantasy_gatehouse':'gatehouses','fantasy_bell_tower':'bell_towers'}

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def full_bounds(v):
    yy,zz,xx=np.where(v.a!=0);return [int(xx.min()-v.radius),int(yy.min()+v.low),int(zz.min()-v.radius),int(xx.max()-v.radius),int(yy.max()+v.low),int(zz.max()-v.radius)]

def compose(source,output,proof,provider_recovery=True,route_clearance=True,study09=True,study10=True,study11=True):
    if tree(source)!=(BASE,1557):raise ValueError('wrong restored benchmark source tree')
    if output.exists() or proof.exists():raise ValueError('destination already exists')
    with tempfile.TemporaryDirectory() as t:
        t=Path(t); build_biomes(source,t/'biomes')
        if (t/'biomes/manifest.json').read_bytes()!=(HERE/'biomes/manifest.json').read_bytes():raise ValueError('biome recipe drift')
        apply_biomes(source,t/'biomes',output)
    proof.mkdir(parents=True)
    result={'scope':'real authored candidate, NOT natural placement, Bedrock client or production acceptance','base_tree_sha256':BASE,'structures':{},'files':{}}
    for id,design in BASE_DESIGNS.items():
        v=design();bounds=full_bounds(v);info=metrics(v);info['bounds_all_writes']=bounds;info['cuboids']=write_script(v,output/'structures/fantasy'/f'{id}.tesf')
        info['routes']=route_audit(v)
        if not all(row['reachable'] for row in info['routes']['goals']):raise ValueError('unreachable authored route '+id)
        limit=319-bounds[4]
        if not 64<=limit<=319:raise ValueError('feature exceeds world height')
        feature_rel=f'features/fantasy/{FEATURES[id]}.yml';feature=output/feature_rel
        text=feature.read_text()
        if id in ('fantasy_silk_prison','fantasy_echo_labyrinth','fantasy_frost_throne'):
            # Existing cave-floor distribution: do not widen its original ocean-level-12 maximum.
            old_min='      min: ${meta.yml:bottom-y} + 8';old_max='      max: ${meta.yml:ocean-level} - 12'
            if text.count(old_min)!=1 or text.count(old_max)!=1:raise ValueError('unexpected cave locator')
            clearance=max(8,-bounds[1]);text=text.replace(old_min,'      min: ${meta.yml:bottom-y} + '+str(clearance))
            cap=50
            if cap>limit:raise ValueError('cave roof exceeds world height')
            info['minimum_origin_y']=-64+clearance
        elif id=='fantasy_coastal_beacon':
            # The preceding shoreline locator is more restrictive than the
            # world ceiling. Preserve it; do not broaden coastal distribution.
            expr='        max: ${meta.yml:ocean-level} + 18'
            if text.count(expr)!=1:raise ValueError('unexpected coastal locator')
            sea=yaml.safe_load((output/'meta.yml').read_text())['ocean-level']
            cap=sea+18
            if cap>limit:raise ValueError('coastal lighthouse exceeds height cap')
        else:
            matches=re.findall(r'(?m)^        max: (.+)$',text)
            if len(matches)!=1:raise ValueError('unexpected height locator '+feature_rel)
            old=matches[0];cap=min(int(old),limit) if old.isdigit() else limit
            text=re.sub(r'(?m)^        max: .+$',f'        max: {cap}',text)
        feature.write_text(text)
        info['maximum_origin_y']=cap;info['script_sha256']=sha(output/'structures/fantasy'/f'{id}.tesf')
        result['structures'][id]=info
        for rel in (f'structures/fantasy/{id}.tesf',feature_rel):
            result['files'][rel]={'before':sha(source/rel),'after':sha(output/rel)}
        # Full exact source cells for actual Terra compiled-recorder verification.
        with gzip.open(proof/f'{id}.tsv.gz','wt',encoding='utf-8',newline='\n') as f:
            for x,y,z,m in sorted(v.entries()):f.write(f'{x}\t{y}\t{z}\tminecraft:{m}\n')
        print(id,info['dimensions'],info['occupied_nonair'],info['explicit_cells'],cap)
    for rel,rec in json.loads((HERE/'biomes/manifest.json').read_text())['files'].items():result['files'][rel]=rec
    for rel in [*apply_routes(output),pin_addons(output)]:
        result['files'][rel]={'before':sha(source/rel),'after':sha(output/rel)}
    if provider_recovery:
        # Only the exact Study08 tree can receive the previous provider repairs.
        # The independently composed candidate has precisely four changed files.
        with tempfile.TemporaryDirectory() as t:
            recovered=Path(t)/'provider'
            route_proof=recover_provider(output,recovered)
            for rel,expected_sha in route_proof['changed'].items():
                if sha(recovered/rel)!=expected_sha:raise AssertionError('provider source checksum')
                shutil.copyfile(recovered/rel,output/rel)
                result['files'][rel]={'before':sha(source/rel),'after':sha(output/rel)}
        if tree(output)[0]!=route_proof['candidate']:raise AssertionError('provider recovery composition mismatch')
    if route_clearance and provider_recovery:
        if tree(output)[0]!='d3ab7b2901b8b768e118d6307e48ecda07f21add8b912e4a25cc2cb68043824f':raise AssertionError('unknown provider-recovered baseline')
        for sid,design in STUDY08.items():
            v=design();r=clear_supported_paths(v)
            if not r['applied']:raise AssertionError('missing authored support path '+sid)
            if not r['added']:continue
            info=result['structures'][sid];before=info['occupied_nonair'];bounds=full_bounds(v)
            info.update(metrics(v))
            if info['occupied_nonair']!=before or bounds!=info['bounds_all_writes']:raise AssertionError('clearance changes original geometry')
            rel=f'structures/fantasy/{sid}.tesf';p=output/rel
            info['cuboids']=write_script(v,p);info['script_sha256']=sha(p);info['routes']=route_audit(v);info['terrain_clearance']=r
            if not all(g['reachable'] for g in info['routes']['goals']):raise AssertionError('route regression')
            result['files'][rel]['after']=sha(p)
            with gzip.open(proof/f'{sid}.tsv.gz','wt',encoding='utf-8',newline='\n') as f:
                for x,y,z,m in sorted(v.entries()):f.write(f'{x}\t{y}\t{z}\tminecraft:{m}\n')
        if tree(output)[0]!='89532ff46c596ec56da6dcbc4b5ca8e0c597b9026e54b23494c17246249cd2b1':raise AssertionError('clearance draft composition mismatch')
    if study09 and route_clearance and provider_recovery:
        # Preserve the exact published clearance composition, then merge the
        # independently verified five-model Study09 draft, not a resampling.
        from compose_study09 import BASE as STUDY09_BASE, DESIGNS as STUDY09_CLEAR, FEATURES as STUDY09_FEATURES
        from compose_study05 import compose as compose_extra
        if tree(output)[0]!=STUDY09_BASE:raise AssertionError('wrong Study09 previous candidate')
        with tempfile.TemporaryDirectory() as t:
            t=Path(t);draft=t/'pack';draftproof=t/'proof'
            compose_extra(output,draft,draftproof,base=STUDY09_BASE,designs=STUDY09_CLEAR,features=STUDY09_FEATURES,study='09',render_previews=False)
            m=json.loads((draftproof/'manifest.json').read_text())
            if m['candidate_tree_sha256']!='df5560380883c7c551d23bcbf6c4714d198585f619c6e44cd4c4b7333e8a8860':raise AssertionError('Study09 draft drift')
            for rel,delta in m['files'].items():
                if sha(output/rel)!=delta['before'] or sha(draft/rel)!=delta['after']:raise AssertionError('Study09 input mismatch')
                if delta['before']!=delta['after']:shutil.copyfile(draft/rel,output/rel)
                result['files'][rel]={'before':sha(source/rel),'after':sha(output/rel)}
            for sid,info in m['structures'].items():
                # Unit regression replays the original authored shape plus the
                # same explicit non-destructive path clearance stage.
                v=STUDY09[sid]();info['terrain_clearance']=clear_supported_paths(v)
                if metrics(v)['voxel_sha256']!=info['voxel_sha256']:raise AssertionError('Study09 clear path drift')
                result['structures'][sid]=info
                shutil.copyfile(draftproof/f'{sid}.tsv.gz',proof/f'{sid}.tsv.gz')
        if tree(output)[0]!=m['candidate_tree_sha256']:raise AssertionError('Study09 merged tree mismatch')
    if study10 and study09 and route_clearance and provider_recovery:
        from compose_study10 import BASE as STUDY10_BASE, DESIGNS as STUDY10_CLEAR, FEATURES as STUDY10_FEATURES
        from compose_study05 import compose as compose_extra
        if tree(output)[0]!=STUDY10_BASE:raise AssertionError('wrong Study10 previous candidate')
        with tempfile.TemporaryDirectory() as t:
            t=Path(t);draft=t/'pack';draftproof=t/'proof'
            compose_extra(output,draft,draftproof,base=STUDY10_BASE,designs=STUDY10_CLEAR,features=STUDY10_FEATURES,study='10',render_previews=False)
            m=json.loads((draftproof/'manifest.json').read_text())
            if m['candidate_tree_sha256']!='8b48b53a28df4ca069df7c4320924ab3b8976353b093f524f2f1de4ab7072141':raise AssertionError('Study10 draft drift')
            for rel,delta in m['files'].items():
                if sha(output/rel)!=delta['before'] or sha(draft/rel)!=delta['after']:raise AssertionError('Study10 input mismatch')
                if delta['before']!=delta['after']:shutil.copyfile(draft/rel,output/rel)
                result['files'][rel]={'before':sha(source/rel),'after':sha(output/rel)}
            for sid,info in m['structures'].items():
                v=STUDY10[sid]();info['terrain_clearance']=clear_supported_paths(v)
                if metrics(v)['voxel_sha256']!=info['voxel_sha256']:raise AssertionError('Study10 clear path drift')
                result['structures'][sid]=info
                shutil.copyfile(draftproof/f'{sid}.tsv.gz',proof/f'{sid}.tsv.gz')
        if tree(output)[0]!=m['candidate_tree_sha256']:raise AssertionError('Study10 merged tree mismatch')
    if study11 and study10 and study09 and route_clearance and provider_recovery:
        from compose_study11 import BASE as STUDY11_BASE, compose as compose11
        if tree(output)[0]!=STUDY11_BASE:raise AssertionError('wrong Study11 previous candidate')
        with tempfile.TemporaryDirectory() as t:
            t=Path(t);draft=t/'pack';draftproof=t/'proof'
            compose11(output,draft,draftproof,render_previews=False)
            m=json.loads((draftproof/'manifest.json').read_text())
            if m['candidate_tree_sha256']!='74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8':raise AssertionError('Study11 draft drift')
            for rel,delta in m['files'].items():
                if sha(output/rel)!=delta['before'] or sha(draft/rel)!=delta['after']:raise AssertionError('Study11 input mismatch')
                shutil.copyfile(draft/rel,output/rel)
                result['files'][rel]={'before':sha(source/rel),'after':sha(output/rel)}
            for sid,info in m['structures'].items():
                v=STUDY11[sid]();info['terrain_clearance']=clear_supported_paths(v)
                if metrics(v)['voxel_sha256']!=info['voxel_sha256']:raise AssertionError('Study11 clear path drift')
                result['structures'][sid]=info
                shutil.copyfile(draftproof/f'{sid}.tsv.gz',proof/f'{sid}.tsv.gz')
        if tree(output)[0]!=m['candidate_tree_sha256']:raise AssertionError('Study11 merged tree mismatch')
    actual={p.relative_to(source).as_posix():sha(p) for p in source.rglob('*') if p.is_file()}
    new={p.relative_to(output).as_posix():sha(p) for p in output.rglob('*') if p.is_file()}
    delta={k:{'before':actual.get(k),'after':new.get(k)} for k in actual.keys()|new.keys() if actual.get(k)!=new.get(k)}
    expected={k:v for k,v in result['files'].items() if v['before']!=v['after']}
    if delta!=expected:raise AssertionError('unexpected pack delta')
    for path in output.rglob('*.yml'):yaml.safe_load(path.read_text(encoding='utf-8'))
    result['candidate_tree_sha256'],result['candidate_files']=tree(output)
    result['changed_or_new_paths']=len(delta);result['base_unchanged_files']=sum(actual.get(k)==new.get(k) for k in actual)
    (proof/'manifest.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    with (proof/'profiles.tsv').open('w') as f:
        for sid,info in result['structures'].items():f.write(sid+'\t'+'\t'.join(map(str,info['bounds_all_writes']))+'\t'+str(info['explicit_cells'])+'\n')
    print('tree', result['candidate_tree_sha256'],result['candidate_files'],'delta',len(delta))
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('output',type=Path);p.add_argument('proof',type=Path);p.add_argument('--legacy-study08',action='store_true');p.add_argument('--without-clearance',action='store_true');p.add_argument('--without-study09',action='store_true');p.add_argument('--without-study10',action='store_true');p.add_argument('--without-study11',action='store_true');a=p.parse_args();compose(a.source,a.output,a.proof,provider_recovery=not a.legacy_study08,route_clearance=not a.without_clearance,study09=not a.without_study09,study10=not a.without_study10,study11=not a.without_study11)
if __name__=='__main__':main()
