#!/usr/bin/env python3
"""Stage613: overlay the exact Stage352 plugin after the ordinary workflow copy.
No kernel or adapter edits; no deployment. Default plugin still idle."""
from pathlib import Path
import hashlib, sys, shutil
if len(sys.argv)!=2:
    raise SystemExit("usage: apply.py plugin-source/PNXRTP")
root=Path(sys.argv[1]).resolve()
here=Path(__file__).resolve().parent
main=root/'src/main/java/ru/leshaxarisha/pnxrtp'
tests=root/'src/test/java/ru/leshaxarisha/pnxrtp'
def blob(p):
    b=p.read_bytes()
    return hashlib.sha1(("blob %d\0"%len(b)).encode()+b).hexdigest()
pins={
    main/'PNXRTP.java':'3cccbbacbf6a7acf2c07048205c74ca744bc0a78',
    main/'PrefetchPlanner.java':'7d885724e4530114e5c5a7e0107fdcf05ebae841',
    tests/'PrefetchContracts.java':'d287e772714020e02432f4c02ea7aeef641ceac6',
}
for p,sha in pins.items():
    if blob(p)!=sha:
        raise SystemExit("Stage613 wrong exact Stage352 preimage: "+str(p))
for p in (main/'PrefetchAdmission.java',tests/'PrefetchAdmissionContracts.java'):
    if p.exists():
        raise SystemExit("Stage613 unexpected prior overlay: "+str(p))
for src,dst in (
    ('PNXRTP.java', main/'PNXRTP.java'),
    ('PrefetchAdmission.java', main/'PrefetchAdmission.java'),
    ('PrefetchContracts.java', tests/'PrefetchContracts.java'),
    ('PrefetchAdmissionContracts.java', tests/'PrefetchAdmissionContracts.java'),
):
    shutil.copyfile(here/src,dst)
print("STAGE613_PLUGIN_OVERLAY_APPLIED exact352 parent pins")
