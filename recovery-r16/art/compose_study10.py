#!/usr/bin/env python3
"""Independent draft Study10 on exact Study09 integrated pack."""
import argparse
from pathlib import Path
from architecture_study10 import STUDY10
from compose_study09 import clear
from compose_study05 import compose
BASE='df5560380883c7c551d23bcbf6c4714d198585f619c6e44cd4c4b7333e8a8860'
FEATURES={'fantasy_apothecary_hall':'apothecary_halls','fantasy_canyon_station':'canyon_stations','fantasy_crystal_choir':'crystal_choirs'}
DESIGNS={k:clear(v) for k,v in STUDY10.items()}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('source','output','proof'):p.add_argument(key,type=Path)
    a=p.parse_args();compose(a.source,a.output,a.proof,base=BASE,designs=DESIGNS,features=FEATURES,study='10')
