#!/usr/bin/env python3
"""Separate civic/industrial architecture study; does not activate in full integrated pack."""
import argparse
from pathlib import Path
from architecture_study06 import STUDY06
from compose_study05 import compose
BASE='a3bd07ca880323b2d6b2325801d5e14833bedaacbf9ee78887865d0ef9bcbdef'
FEATURES={'fantasy_windmill':'windmills','fantasy_forge':'forges','fantasy_grain_market':'grain_markets','fantasy_hanging_garden':'hanging_gardens','fantasy_ruined_watchtower':'ruined_watchtowers'}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('source','output','proof'):p.add_argument(n,type=Path)
    a=p.parse_args();compose(a.source,a.output,a.proof,base=BASE,designs=STUDY06,features=FEATURES,study='06')
