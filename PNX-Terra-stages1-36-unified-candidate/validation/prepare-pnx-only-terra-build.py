#!/usr/bin/env python3
"""Select only the Terra distribution consumed by PNX on the pinned disposable CI checkout.

All common addon projects, their compile/install tasks and the real Bukkit-common platform stay in
this graph. Optional Fabric/Forge/native Java server platforms are not part of the Bedrock package.
"""
import argparse
from pathlib import Path
import subprocess

PIN='016961c19c41c2501737599175937ae40699beb1'


def subst(s, old, new):
    if s.count(old)!=1: raise ValueError(f'Unexpected Terra build graph; required unique anchor: {old.strip()}')
    return s.replace(old,new)


def prepare(root):
    if subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()!=PIN:
        raise ValueError('unexpected Terra revision')
    settings=root/'settings.gradle.kts'; build=root/'build.gradle.kts'; src=settings.read_text(); b=build.read_text()
    marker='project(":platforms:bukkit").buildFileName = "pnx-aggregate-only.gradle.kts"'
    if marker in src:
        if 'include(":platforms:bukkit:common")' not in src or 'project(":platforms:minestom:example").configureDistribution()' in b:
            raise ValueError('partially configured platform selection')
        return
    src=subst(src,'includeImmediateChildren(file("platforms"), "platform")','// PNX selects only the Bukkit-common distribution.')
    src=subst(src,'includeImmediateChildren(file("platforms/bukkit/nms"), "Bukkit NMS")','// No optional Java NMS platform is included.')
    src=subst(src,'include(":platforms:minestom:example")',marker)
    b=subst(b,'    forImmediateSubProjects(":platforms") {\n        configureDistribution()\n    }\n','')
    b=subst(b,'    project(":platforms:minestom:example").configureDistribution()\n','')
    for key in ('includeImmediateChildren(file("common/addons"), "addon")','include(":platforms:bukkit:common")'):
        if key not in src: raise ValueError(f'missing required {key}')
    if 'project(":platforms:bukkit:common").configureDistribution()' not in b: raise ValueError('missing selected distribution')
    settings.write_text(src);build.write_text(b)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('terra',type=Path);args=p.parse_args();prepare(args.terra)
