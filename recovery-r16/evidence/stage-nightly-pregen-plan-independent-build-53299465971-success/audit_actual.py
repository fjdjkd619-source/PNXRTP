#!/usr/bin/env python3
"""Replay exact build-only artifact bytes; no extraction or source execution."""
import hashlib
import pathlib
import sys
import zipfile

PINS = {
    "nightly_plan.py": "0d399c4c3178e0712e09a5d559078495c2bbe800",
    "test_nightly_plan.py": "dd622e129595621898420e888a880bc1cbbb5031",
    "README.md": "c14d83175ed1f8b230feee25fda5eb02232281fb",
}
ZIP_SHA = "edcd9ddd87d2d6036fda74cadf7415585435bcc7d5425e18c4801a2678b8dee3"

def main(path):
    data = pathlib.Path(path).read_bytes()
    assert len(data) == 7762 and hashlib.sha256(data).hexdigest() == ZIP_SHA
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        assert len(names) == 5 and set(names) == set(PINS) | {"SHA256SUMS", "synthetic-contract.log"}
        for n, pin in PINS.items():
            b = z.read(n)
            assert hashlib.sha1(("blob %d\0" % len(b)).encode() + b).hexdigest() == pin
        lines = z.read("SHA256SUMS").decode().splitlines()
        assert len(lines) == 4
        seen = set()
        for line in lines:
            sha, name = line.split("  ")
            assert name not in seen; seen.add(name)
            assert hashlib.sha256(z.read(name)).hexdigest() == sha
        assert seen == set(PINS) | {"synthetic-contract.log"}
        log = z.read("synthetic-contract.log").decode()
        assert log.count(" ... ok\n") == 13
        assert "Ran 13 tests in 0.075s\n\nOK\n" in log
        assert "FAILED" not in log and "ERROR" not in log
    print("exact actual ZIP, source Git blobs, all 4 manifest entries, 13/13 test status")

if __name__ == "__main__":
    main(sys.argv[1])
