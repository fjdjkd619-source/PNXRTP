#!/usr/bin/env python3
"""Check every expected addon in a shaded PNX-Terra plugin, before server launch."""
import argparse
import collections
import hashlib
import io
from pathlib import Path
import re
import zipfile
import yaml

PIN = '016961c19'
PATHSET_SHA = '897bf0c8814d1d4271b43847e4c7f86287589e2bb308242280cfdaf5e611d56d'
SIGNATURE = re.compile(r'Terra-(.+)-(\d+\.\d+\.\d+-BETA\+016961c19)-all\.jar')
CHECK = {
    'structure-sponge-loader': ('sponge/SpongeSchematicAddon', b'BlockEntities entry is not a compound'),
    'generation-stage-feature': ('generation/feature/FeatureGenerationStage', b'generateFeatureStructure'),
    'structure-terrascript-loader': ('terrascript/script/functions/StructureFunction', b'abort'),
}


def verify(path, require_author_compactor=False, require_full_author_compiler=False):
    with zipfile.ZipFile(path) as plugin:
        names = collections.Counter(plugin.namelist())
        if names['resources.yml'] != 1: raise ValueError('missing or duplicate resources.yml')
        manifest = yaml.safe_load(plugin.read('resources.yml'))
        expected = [group + '/' + name for group in ('addons/bootstrap', 'addons') for name in manifest[group]]
        fingerprint = hashlib.sha256(('\n'.join(sorted(expected))+'\n').encode()).hexdigest()
        if len(set(expected)) != 37 or len(expected) != 37 or fingerprint != PATHSET_SHA:
            raise ValueError('registered addons differ from the 37 pinned paths for ' + PIN)
        actual = {name for name in names if name.startswith('addons/') and name.endswith('.jar')}
        if actual != set(expected):
            raise ValueError(f'embedded vs registered addons differ: missing={len(set(expected)-actual)}, '
                             f'extra={len(actual-set(expected))}; example missing={min(set(expected)-actual,default=None)}')
        for entry in expected:
            if names[entry] != 1: raise ValueError('duplicate packaged addon ' + entry)
            ident, version = SIGNATURE.fullmatch(entry.rsplit('/',1)[1]).groups()
            with zipfile.ZipFile(io.BytesIO(plugin.read(entry))) as addon:
                if entry.startswith('addons/bootstrap/'):
                    mf = addon.read('META-INF/MANIFEST.MF').decode().replace('\r\n ', '')
                    endpoint = re.search(r'(?m)^Terra-Bootstrap-Addon-Entry-Point:\s*([\w.]+)',mf)
                    if not endpoint or endpoint[1].replace('.','/')+'.class' not in addon.namelist():
                        raise ValueError('missing bootstrap entry point in ' + entry)
                else:
                    inner = yaml.safe_load(addon.read('terra.addon.yml'))
                    # This single upstream module name differs from its declared Terra addon ID.
                    # Confirmed in pinned common/addons/terrascript-function-check-noise-3d/src/main/resources/terra.addon.yml.
                    expected_id = 'structure-function-check-noise-3d' if ident == 'terrascript-function-check-noise-3d' else ident
                    if (inner.get('id'), inner.get('version')) != (expected_id,version):
                        raise ValueError(f'addon filename {ident} {version} does not match internal id/version: '
                                         f'{inner.get("id")} {inner.get("version")}')
                if ident in CHECK:
                    name, marker = CHECK[ident]
                    if marker not in addon.read('com/dfsek/terra/addons/'+name+'.class'):
                        raise ValueError('missing patched bytecode in '+ident)
                if (require_author_compactor or require_full_author_compiler) and ident == 'structure-terrascript-loader':
                    base='com/dfsek/terra/addons/terrascript/script/'
                    compactor=addon.read(base+'AuthorGuardCompactor.class')
                    structure=addon.read(base+'StructureScript.class')
                    if b'pnxR16PrivateGuardMaterialIn' not in compactor or b'AuthorGuardCompactor' not in structure:
                        raise ValueError('missing exact native author guard compiler optimization')
                    if require_full_author_compiler:
                        for cls,marker in (('AuthorCuboidCompactor',b'pnxR16PrivateWriteCuboids'),('AuthorNativePreflight',b'pnxR16PrivatePreflight')):
                            if marker not in addon.read(base+cls+'.class') or cls.encode() not in structure:
                                raise ValueError('missing exact authored compiler '+cls)
    print('37/37 pinned addons present; 35 internal addon manifests, 2 bootstrap entrypoints and 3 patched classes verified')


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('jar',type=Path);p.add_argument('--require-author-compactor',action='store_true');p.add_argument('--require-full-author-compiler',action='store_true');args=p.parse_args()
    try: verify(args.jar,args.require_author_compactor,args.require_full_author_compiler)
    except (ValueError, KeyError, zipfile.BadZipFile) as exc: p.exit(1,f'Invalid compiled adapter bundle: {exc}\n')
