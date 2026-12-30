#!/usr/bin/env python3
"""Prepare the exact embedded Terra addon/config inputs for a disposable receipt fixture.
The two bootstrap JARs are deliberately nested, as in Terra's resource manifest.
Validate the complete inventory before any destination writes; no overwrite/extraction
of arbitrary ZIP members is permitted.
"""
import argparse
import re
import stat
import zipfile
from pathlib import Path, PurePosixPath
import yaml

class UniqueLoader(yaml.SafeLoader):
    pass

def unique_mapping(loader, node, deep=False):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in result:
            raise ValueError(f'duplicate manifest key {key!r}')
        result[key] = loader.construct_object(value_node, deep=deep)
    return result

UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping)


def prepare(jar: Path, root: Path):
    root = root.absolute()
    if root.resolve(strict=True) != root or not root.is_dir():
        raise ValueError('canonical existing fixture directory required')
    if any((root / p).exists() or (root / p).is_symlink() for p in ('addons', 'config.yml')):
        raise ValueError('fresh addon/config destinations required')
    with zipfile.ZipFile(jar) as z:
        manifest = yaml.load(z.read('resources.yml'), Loader=UniqueLoader)
        if not isinstance(manifest, dict) or set(manifest) != {'addons', 'addons/bootstrap'}:
            raise ValueError('unexpected resources manifest directories')
        declared = []
        for directory, expected in (('addons', 35), ('addons/bootstrap', 2)):
            names = manifest[directory]
            if not isinstance(names, list) or len(names) != expected or any(
                not isinstance(name, str) or not re.fullmatch(r'Terra-[A-Za-z0-9._+\-]+\.jar', name) for name in names
            ):
                raise ValueError(f'unexpected resources manifest inventory in {directory}')
            declared.extend(f'{directory}/{name}' for name in names)
        members = [i.filename for i in z.infolist() if i.filename.startswith('addons/') and not i.is_dir()]
        if len(set(declared)) != 37 or len(members) != 37 or set(members) != set(declared):
            raise ValueError('addon inventory differs from manifest')
        exact = declared + ['terra_default_config.yml']
        if any(z.namelist().count(n) != 1 for n in exact):
            raise ValueError('duplicate archived input')
        for name in exact:
            info = z.getinfo(name)
            if PurePosixPath(name).is_absolute() or '..' in PurePosixPath(name).parts or stat.S_ISLNK(info.external_attr >> 16) or not 1 <= info.file_size <= 64 * 1024 * 1024:
                raise ValueError(f'unsafe embedded input {name}')
        if sum(z.getinfo(n).file_size for n in exact) > 160 * 1024 * 1024:
            raise ValueError('embedded input budget exceeded')
        data = {n: z.read(n) for n in exact}
    (root/'addons').mkdir()
    (root/'addons/bootstrap').mkdir()
    for name in declared:
        with (root/name).open('xb') as f:
            f.write(data[name])
    with (root/'config.yml').open('xb') as f:
        f.write(data['terra_default_config.yml'])
    print('BOUND_ADDON_FIXTURE_PREPARED root=35 bootstrap=2 config=1')

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('jar', type=Path); p.add_argument('root', type=Path)
    a = p.parse_args(); prepare(a.jar, a.root)
