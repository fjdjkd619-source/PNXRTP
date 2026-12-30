#!/usr/bin/env python3
"""Exact R16 static input/edge gate. It does not certify geometric quality or in-game reachability."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import zipfile
import yaml

ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r16_pack_audit',ROOT/'audit-terra-pack.py')
audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)


def require(test,msg):
    if not test: raise ValueError(msg)


STUDY10_ART_TREE = "8b48b53a28df4ca069df7c4320924ab3b8976353b093f524f2f1de4ab7072141"
STUDY11_ART_TREE = "74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8"
AUTHOR95_ART_TREE = "a68ed4fcb36eeba06fb8acf530f639710d57c0b747f7172b9f4fbd153ebe7d6a"
AUTHOR117_ART_TREE = "86542d4e4ee1546dca3f51d147151b724866c5e8519127b93e863e7534f08f53"
AUTHOR151_ART_TREE = "aea2b0fbba260ba40b44a5194c1679d79203570ebe33e91f7182b716196e3dbb"
AUTHOR151_QUALITY_ART_TREE = "94763ca9a669baef56423694eba601411af384575b6015e0e4acb093b8b590e9"
AUTHOR151_ALIAS_ART_TREE = "c782806b19d278dbf43c57df15d5ba074872e4ed5a0190b4de870c9ffed938a9"
AUTHOR151_NEXT_ART_TREE = "137642f6c24a8a4c551092b05d15e4f1d5012b829f267b398d0dbcff5f01345b"
AUTHOR151_QUALITY62_ART_TREE = "1374fd73cb00a24bd7a009d51a3ecea3476252362379d8a4a855fbee56da7b8b"
AUTHOR151_PASS30_ART_TREE = "20d29e1e49faa0dc68cf03548d55ff9193dba173df7442e633d5f4769dd3ba33"
AUTHOR151_PASS40_ART_TREE = "c801fc8190eea8f995e1c153e8184e69b454eb36fbd82a573240810a2c4a53e9"
AUTHOR151_PASS50_ART_TREE = "e1a1fd40dc406d0e5b75150c77d2dcab657402d3aefdd40944ffaa59f735a0bb"
AUTHOR151_PASS65_ART_TREE = "293b53fbdc941c923f95e3d66be77c87cb801ebae6b4a5950b602a20de9e3bf6"
AUTHOR151_PASS82_ART_TREE = "0180fb5c798dbd56b00f11e07a46ddc4baa78a29c7fe87b48e9846f54df044cf"
AUTHOR151_PASS87_ART_TREE = "35764f68836a6574772d26ff28961c85e0564e35e12c946106d15b0b00272980"
AUTHOR151_PASS121_ART_TREE = "08801fd46d99a554dcaa07d09dfb874010b915490cbb566f66963675be84d6ed"
STUDY09_ART_TREE = "df5560380883c7c551d23bcbf6c4714d198585f619c6e44cd4c4b7333e8a8860"
CLEARANCE_ART_TREE = "89532ff46c596ec56da6dcbc4b5ca8e0c597b9026e54b23494c17246249cd2b1"
PROVIDER_RECOVERY_ART_TREE = "d3ab7b2901b8b768e118d6307e48ecda07f21add8b912e4a25cc2cb68043824f"
STUDY08_ART_TREE = "d4607f34ccc5cfb75152c027779505e995041294d6f68ea29911fd175acdd9d0"
STUDY07_ART_TREE = "b7dfccdd5990d4008576878a46c09aacbdf2c03410e6076ee52908dc2fbda07f"
STUDY06_ART_TREE = "3e6d70e2f8034db5385a1be30dfe430301750e220b0523f4c7e6a4c4a634b08b"
STUDY05_ART_TREE = "a3bd07ca880323b2d6b2325801d5e14833bedaacbf9ee78887865d0ef9bcbdef"
STUDY04_ART_TREE = "c0137703b8f87ffe0780d5573cc5c364471ac697633e19dbd7dda659687c296c"
STUDY03_ART_TREE = "0938753d0232ffe77f6ffcf92600a8b9adc01613f7dfd656118df2ccdc54ba6e"
ART_ROUTED_TREE = "1c321b925ce9796fc46eb5bcfc1bb224752f5b6ada6a0d54b8522c351dc7ad63"

def validate(pack, jar=None, private_wide_147=False, hospice_diagnostic=False, routed_art=False):
    contract=json.loads((ROOT/'exact-r16-v2.acceptance.json').read_text())
    tree=audit.archive_tree_sha256(pack)
    if sum(map(bool, (hospice_diagnostic, private_wide_147, routed_art)))>1: raise ValueError('select one exact input profile')
    if hospice_diagnostic:
        require(tree=='efeb3ca48dc62d84fd2c36fd9787cc70fbb02156fabf9e17975873c6cdafd170','wrong private rich/flat tree')
        if jar:
            with jar.open('rb') as f:require(hashlib.file_digest(f,'sha256').hexdigest()=='dc3d14043db538bf1df7ed77d6fdb431a36a7ccc1b8f62040d967d23689b65a4','wrong experimentally matched private rich adapter')
    elif private_wide_147:
        # Fixed disposable diagnostic pair. Normal exact-phone v2 remains strictly pinned.
        require(tree=='982d48a86c653c073d89dff6a94877920034f778273d8c7894f6a2f0f67a281a','wrong private wide-147 tree')
        if jar:
            with jar.open('rb') as f:require(hashlib.file_digest(f,'sha256').hexdigest()=='96e271c41e6d56481c898c7763d33900906fcc00d8e585b1db631862d4bf64df','wrong corrected wide-147 adapter')
    elif routed_art:
        require(tree in (ART_ROUTED_TREE, STUDY03_ART_TREE, STUDY04_ART_TREE, STUDY05_ART_TREE, STUDY06_ART_TREE, STUDY07_ART_TREE, STUDY08_ART_TREE, PROVIDER_RECOVERY_ART_TREE, CLEARANCE_ART_TREE, STUDY09_ART_TREE, STUDY10_ART_TREE, STUDY11_ART_TREE, AUTHOR95_ART_TREE, AUTHOR117_ART_TREE, AUTHOR151_ART_TREE, AUTHOR151_QUALITY_ART_TREE, AUTHOR151_ALIAS_ART_TREE, AUTHOR151_NEXT_ART_TREE, AUTHOR151_QUALITY62_ART_TREE, AUTHOR151_PASS30_ART_TREE, AUTHOR151_PASS40_ART_TREE, AUTHOR151_PASS50_ART_TREE, AUTHOR151_PASS65_ART_TREE, AUTHOR151_PASS82_ART_TREE, AUTHOR151_PASS87_ART_TREE, AUTHOR151_PASS121_ART_TREE),'wrong routed R16 art tree')
    else:
        require(tree==contract['tree_sha256'],'exact R16 content hash mismatch; historical rules cannot substitute')
    conf=yaml.safe_load((pack/'pack.yml').read_bytes())
    require((conf['id'],conf['version'])==(contract['pack_id'],contract['pack_version']),'wrong pack identity')
    require(conf['generator']=='NOISE_3D' and len(conf['stages'])==contract['generation_stages'],'wrong generator/stages')
    require(len(conf['addons'])==contract['pinned_addons'] and all(s.endswith('+016961c19') for s in conf['addons'].values()),'wrong addon pins')
    if jar:
        with zipfile.ZipFile(jar) as plugin:
            bytecode=plugin.read('org/powernukkitx/terra/crosschunk/bounds/OrigenBoundsCatalog.class')
            require(('archive-sha256:'+tree).encode() in bytecode,'supplied adapter catalog is not for this exact pack')
    kinds={}
    for sub,kind in [('biomes','BIOME'),('features','FEATURE')]:
        kinds[kind]={}
        for path in (pack/sub).rglob('*.yml'):
            data=yaml.safe_load(path.read_bytes());
            if not isinstance(data,dict) or data.get('type')!=kind or 'id' not in data:continue
            k=data['id'];require(k not in kinds[kind],f'duplicate {kind} {k}');kinds[kind][k]=data
    features={k for k in kinds['FEATURE'] if k.startswith('FANTASY_')}
    links={k:{v for vs in (o.get('features') or {}).values() if isinstance(vs,list) for v in vs if isinstance(v,str) and v.startswith('FANTASY_')} for k,o in kinds['BIOME'].items() if not o.get('abstract')}
    used=set.union(set(),*links.values()); require(used==features,'missing or unreachable direct fantasy feature links')
    require(len(used)==contract['literal_fantasy_features'],'wrong number of referenced fantasy features')
    linked=sum(bool(v) for v in links.values()); require(linked==contract['concrete_biomes_with_direct_fantasy_features'],'wrong direct biome linkage count')
    require(set(contract['crystal_highlands_required_features'])<=links['CRYSTAL_HIGHLANDS'],'missing crystal highlands identity')
    require(sum('FANTASY_RUINED_WATCHTOWERS' in v for v in links.values())==contract['watchtower_route_count'],'missing watchtower coverage')
    fantasy_scripts={p.stem for p in (pack/'structures/fantasy').glob('*.tesf')}
    scripts=len(fantasy_scripts)
    if routed_art and tree in (AUTHOR95_ART_TREE,AUTHOR117_ART_TREE,AUTHOR151_ART_TREE,AUTHOR151_QUALITY_ART_TREE,AUTHOR151_ALIAS_ART_TREE, AUTHOR151_NEXT_ART_TREE, AUTHOR151_QUALITY62_ART_TREE, AUTHOR151_PASS30_ART_TREE, AUTHOR151_PASS40_ART_TREE, AUTHOR151_PASS50_ART_TREE, AUTHOR151_PASS65_ART_TREE, AUTHOR151_PASS82_ART_TREE, AUTHOR151_PASS87_ART_TREE, AUTHOR151_PASS121_ART_TREE):
        expected_authors,expected_natural={AUTHOR95_ART_TREE:(95,43),AUTHOR117_ART_TREE:(117,43),AUTHOR151_ART_TREE:(151,58),AUTHOR151_QUALITY_ART_TREE:(151,58),AUTHOR151_ALIAS_ART_TREE:(151,58),AUTHOR151_NEXT_ART_TREE:(151,58),AUTHOR151_QUALITY62_ART_TREE:(151,58),AUTHOR151_PASS30_ART_TREE:(151,58),AUTHOR151_PASS40_ART_TREE:(151,58),AUTHOR151_PASS50_ART_TREE:(151,58),AUTHOR151_PASS65_ART_TREE:(151,58),AUTHOR151_PASS82_ART_TREE:(151,58),AUTHOR151_PASS87_ART_TREE:(151,58),AUTHOR151_PASS121_ART_TREE:(151,58)}[tree]
        # Exact additional source tree, never reduce the historical 169 roots.
        aliases={k for k in kinds['FEATURE'] if k.startswith('R16_AUTHOR_')}
        author_scripts={k for k in fantasy_scripts if k.startswith('fantasy_r16_author_')}
        require(len(aliases)==len(author_scripts)==expected_authors,'wrong exact author inventory')
        require({kinds['FEATURE'][k]['structures']['structures'] for k in aliases}==author_scripts,
                'authored features must have distinct exact script roots')
        author_links={k:{v for vs in (o.get('features') or {}).values() if isinstance(vs,list) for v in vs if isinstance(v,str) and v.startswith('R16_AUTHOR_')} for k,o in kinds['BIOME'].items() if not o.get('abstract')}
        natural=set.union(set(),*author_links.values())
        require(natural<=aliases and len(natural)==expected_natural and sum(map(len,author_links.values()))==expected_natural,
                'invalid natural/lab author routing')
        require(scripts==contract['fantasy_scripts']+expected_authors,'wrong combined fantasy script inventory')
    else:
        require(scripts==contract['fantasy_scripts'],'wrong fantasy script inventory')
    return len(features),linked,scripts


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('pack',type=Path);p.add_argument('--adapter',type=Path);p.add_argument('--diagnostic-private-wide-147',action='store_true')
    p.add_argument('--diagnostic-private-hospice',action='store_true'); p.add_argument('--routed-art',action='store_true'); a=p.parse_args()
    try: print(*validate(a.pack,a.adapter,a.diagnostic_private_wide_147,a.diagnostic_private_hospice,a.routed_art))
    except (ValueError, KeyError, zipfile.BadZipFile) as exc: p.exit(1,f'Invalid exact R16 input: {exc}\n')
