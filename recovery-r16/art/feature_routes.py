"""Restore four missing direct biome feature routes without changing terrain, locators or scripts."""
from pathlib import Path
import copy
import re
import yaml

# Verified native provider witnesses exist for all four destination biome IDs.
# Retain the original padded-grid frequencies and salts. No global BASE routes.
ROUTES = {
    'biomes/land/temperate/oceanic/mountain/densely_wooded_highlands.yml': ('DENSELY_WOODED_HIGHLANDS', 'FANTASY_HUNTING_LODGES', 'FANTASY_CHARCOAL_KILNS'),
    'biomes/land/temperate/oceanic/fantasy/crystal_highlands.yml': ('CRYSTAL_HIGHLANDS', 'FANTASY_CRYSTAL_CATHEDRALS', 'FANTASY_CLIFFSIDE_LIBRARIES'),
    'biomes/land/temperate/oceanic/fantasy/whispering_valleys.yml': ('FANTASY_WHISPERING_VALLEYS', 'FANTASY_LAKESIDE_SANCTUARIES', 'FANTASY_PILGRIM_HOSPICES'),
    'biomes/land/temperate/oceanic/forest/oak_forest.yml': ('OAK_FOREST', 'FANTASY_SAWMILLS', 'FANTASY_ROYAL_ARCHIVES'),
}

def inventory(pack):
    features=set(); links={}
    for path in (pack/'features').rglob('*.yml'):
        data=yaml.safe_load(path.read_bytes())
        if isinstance(data,dict) and data.get('type')=='FEATURE' and str(data.get('id','')).startswith('FANTASY_'):
            if data['id'] in features:raise ValueError('duplicate fantasy feature '+data['id'])
            features.add(data['id'])
    for path in (pack/'biomes').rglob('*.yml'):
        data=yaml.safe_load(path.read_bytes())
        if not isinstance(data,dict) or data.get('type')!='BIOME' or data.get('abstract') or 'id' not in data:continue
        if data['id'] in links:raise ValueError('duplicate concrete biome '+data['id'])
        links[data['id']]={v for vs in (data.get('features') or {}).values() if isinstance(vs,list) for v in vs if isinstance(v,str) and v.startswith('FANTASY_')}
    return features,links

def insert_route(text,biome,anchor,feature):
    original=yaml.safe_load(text)
    if original['id']!=biome or original.get('abstract') or anchor not in original['features']['structures'] or feature in original['features']['structures']:raise ValueError('unexpected biome route source '+biome)
    pattern=re.compile(r'(?m)^([ \t]*)- '+re.escape(anchor)+r'(?=\r?$)')
    found=list(pattern.finditer(text))
    if len(found)!=1:raise ValueError('expected precisely one route anchor '+anchor)
    match=found[0];newline='\r\n' if '\r\n' in text else '\n'
    result=text[:match.end()]+newline+match[1]+'- '+feature+text[match.end():]
    desired=copy.deepcopy(original);values=desired['features']['structures'];values.insert(values.index(anchor)+1,feature)
    if yaml.safe_load(result)!=desired:raise ValueError('route insertion changed unrelated YAML '+biome)
    return result

def apply_routes(pack):
    features,links=inventory(pack);used=set.union(set(),*links.values());missing={route[2] for route in ROUTES.values()}
    if features-used!=missing or used-features:raise ValueError('unexpected route gap; audit before composition')
    # Validate all edits before touching any output file.
    edits={}
    for rel,(biome,anchor,feature) in ROUTES.items():edits[rel]=insert_route((pack/rel).read_bytes().decode('utf-8'),biome,anchor,feature)
    for rel,text in edits.items():(pack/rel).write_bytes(text.encode('utf-8'))
    after,new_links=inventory(pack)
    expected={k:set(v) for k,v in links.items()}
    for biome,_,feature in ROUTES.values():expected[biome].add(feature)
    if after!=features or new_links!=expected or set.union(set(),*new_links.values())!=features:raise AssertionError('route repair not exact')
    return edits.keys()

# Exact IDs and versions from the 37-member pinned 016961c19 adapter bundle.
ADDON_VERSIONS = {
    "biome-provider-pipeline-v2": "1.0.1-BETA+016961c19",
    "biome-provider-single": "1.0.0-BETA+016961c19",
    "biome-provider-extrusion": "1.0.0-BETA+016961c19",
    "chunk-generator-noise-3d": "1.2.1-BETA+016961c19",
    "config-biome": "1.0.0-BETA+016961c19",
    "config-flora": "1.0.1-BETA+016961c19",
    "config-noise-function": "1.2.0-BETA+016961c19",
    "config-ore": "1.1.1-BETA+016961c19",
    "config-palette": "1.0.0-BETA+016961c19",
    "config-distributors": "1.0.1-BETA+016961c19",
    "config-locators": "1.1.1-BETA+016961c19",
    "config-feature": "1.0.0-BETA+016961c19",
    "config-number-predicate": "1.0.0-BETA+016961c19",
    "structure-terrascript-loader": "1.2.0-BETA+016961c19",
    "structure-sponge-loader": "1.0.0-BETA+016961c19",
    "language-yaml": "1.0.0-BETA+016961c19",
    "generation-stage-feature": "1.1.0-BETA+016961c19",
    "structure-function-check-noise-3d": "1.0.1-BETA+016961c19",
    "palette-block-shortcut": "1.0.0-BETA+016961c19",
    "structure-block-shortcut": "1.0.0-BETA+016961c19",
    "terrascript-function-sampler": "1.0.0-BETA+016961c19",
    "locator-slant-noise-3d": "1.0.0-BETA+016961c19"
}

def pin_addons(pack):
    p=pack/'pack.yml'; text=p.read_bytes().decode('utf-8'); original=yaml.safe_load(text)
    if original['addons']!={k:'1.+' for k in ADDON_VERSIONS}:raise ValueError('unexpected previous addon constraints')
    result=text
    for k,v in ADDON_VERSIONS.items():
        pattern=re.compile(r'(?m)^  '+re.escape(k)+r': "1\.\+"(?=\r?$)')
        if len(pattern.findall(result))!=1:raise ValueError('unexpected addon entry '+k)
        result=pattern.sub('  '+k+': "'+v+'"',result)
    target=copy.deepcopy(original);target['addons']=ADDON_VERSIONS
    if yaml.safe_load(result)!=target:raise ValueError('pin changed unexpected pack configuration')
    p.write_bytes(result.encode('utf-8'))
    return 'pack.yml'
