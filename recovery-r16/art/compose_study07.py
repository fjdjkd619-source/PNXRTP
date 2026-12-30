#!/usr/bin/env python3
"""One independent art draft on exact Study06. Does not select it in production."""
import argparse
from pathlib import Path
from architecture_study07 import STUDY07
from compose_study05 import compose
BASE='3e6d70e2f8034db5385a1be30dfe430301750e220b0523f4c7e6a4c4a634b08b'
FEATURES={'fantasy_moon_pavilion':'moon_pavilions'}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('source','output','proof'):p.add_argument(key,type=Path)
    a=p.parse_args();compose(a.source,a.output,a.proof,base=BASE,designs=STUDY07,features=FEATURES,study='07')
