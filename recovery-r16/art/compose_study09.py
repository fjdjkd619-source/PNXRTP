#!/usr/bin/env python3
"""Five independently authored architecture candidates on exact clearance staging."""
import argparse
from pathlib import Path
from architecture_study09 import STUDY09
from terrain_clearance import clear_supported_paths
from compose_study05 import compose
BASE='89532ff46c596ec56da6dcbc4b5ca8e0c597b9026e54b23494c17246249cd2b1'
FEATURES={'fantasy_glacial_spire_sanctuary':'glacial_spire_sanctuaries','fantasy_orchid_cloister':'orchid_cloisters','fantasy_stepped_ziggurat':'stepped_ziggurats','fantasy_rune_library':'rune_librarys','fantasy_village':'villages'}
def clear(fn):
    def build():
        v=fn();result=clear_supported_paths(v)
        if not result['applied']:raise AssertionError(result)
        return v
    return build
DESIGNS={k:clear(v) for k,v in STUDY09.items()}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('source','output','proof'):p.add_argument(key,type=Path)
    a=p.parse_args();compose(a.source,a.output,a.proof,base=BASE,designs=DESIGNS,features=FEATURES,study='09')
