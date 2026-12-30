#!/usr/bin/env python3
"""Regional landmark drafts on the exact Study07 baseline."""
import argparse
from pathlib import Path
from architecture_study08 import STUDY08
from compose_study05 import compose
BASE='b7dfccdd5990d4008576878a46c09aacbdf2c03410e6076ee52908dc2fbda07f'
FEATURES={'fantasy_coastal_beacon':'coastal_beacons','fantasy_frost_throne':'frost_thrones','fantasy_glasswind_wayhouse':'glasswind_wayhouses','fantasy_gatehouse':'gatehouses','fantasy_bell_tower':'bell_towers'}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('source','output','proof'):p.add_argument(key,type=Path)
    a=p.parse_args();compose(a.source,a.output,a.proof,base=BASE,designs=STUDY08,features=FEATURES,study='08')
