"""Replay the isolated saved-world proof. Never run in a live server directory."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
import tarfile
import time

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--artifacts", type=Path, default=Path(__file__).resolve().parent)
    p.add_argument("--jdk", type=Path, required=True)
    p.add_argument("--destination", type=Path, required=True, help="New, empty scratch directory")
    p.add_argument("--check-only", action="store_true")
    args = p.parse_args()
    src = args.artifacts.resolve()
    required = ["powernukkitx.jar", "PNX-Terra-1.0.0-BENCH-ONLY.jar", "Probe.jar",
                "PNXRTP-1.5.1.jar", "R16StructureRegistry.jar", "runtime-support.tar.gz",
                "OVERWORLD-r16-fixed.zip", "world-final.tar.gz"]
    for name in required:
        if not (src / name).is_file():
            raise SystemExit(f"Missing {name}; restore the complete results directory.")
    version = subprocess.run([str(args.jdk / "bin/java"), "-version"], capture_output=True, text=True, check=True)
    if 'version "25.' not in version.stderr:
        raise SystemExit("Use JDK 25 (the recorded runtime is Temurin 25.0.5.1+2).")
    if args.destination.exists():
        raise SystemExit("Destination already exists; choose a NEW scratch directory, never a live server.")
    if not re.search(r"(?m)^  ip: 127\.0\.0\.1$", (src / "pnx.yml").read_text()):
        raise SystemExit("Refusing non-loopback settings. Restore the recorded pnx.yml.")
    expected = json.loads((src / "replay-input-sha256.json").read_text())
    for name in required:
        actual = hashlib.sha256((src / name).read_bytes()).hexdigest()
        if actual != expected[name]:
            raise SystemExit(f"Checksum mismatch: {name}; restore the recorded artifact.")
    print("PASS prerequisites: pinned inputs, JDK 25, loopback, new destination.", flush=True)
    if args.check_only:
        return
    dst = args.destination.resolve()
    dst.mkdir(parents=True)
    for name in ["powernukkitx.jar", "server.properties", "pnx.yml"]:
        shutil.copy2(src / name, dst / name)
    (dst / "plugins").mkdir()
    for name in ["PNX-Terra-1.0.0-BENCH-ONLY.jar", "Probe.jar", "PNXRTP-1.5.1.jar", "R16StructureRegistry.jar"]:
        shutil.copy2(src / name, dst / "plugins" / name)
    with tarfile.open(src / "runtime-support.tar.gz") as tf:
        tf.extractall(dst, filter="data")
    (dst / "worlds").mkdir(exist_ok=True)
    with tarfile.open(src / "world-final.tar.gz") as tf:
        tf.extractall(dst / "worlds", filter="data")
    # Configuration and addons are pinned; the separate pack archive is authoritative.
    import zipfile
    pack = dst / "plugins/PNX-Terra/packs/OVERWORLD"
    pack.mkdir(parents=True)
    with zipfile.ZipFile(src / "OVERWORLD-r16-fixed.zip") as z:
        z.extractall(pack)
    log_path = dst / "replay.log"
    with log_path.open("w") as log:
        proc = subprocess.Popen([
            str(args.jdk / "bin/java"), "-Xmx8g",
            "-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true",
            "-jar", "powernukkitx.jar",
        ], cwd=dst, stdin=subprocess.PIPE, stdout=log, stderr=subprocess.STDOUT, text=True)
        try:
            deadline = time.monotonic() + 90
            while "Done (" not in log_path.read_text(errors="replace"):
                if proc.poll() is not None or time.monotonic() > deadline:
                    raise RuntimeError(f"Startup failed/timed out. Read {log_path}.")
                time.sleep(0.2)
            proc.stdin.write("psnap replay 0 0 1\npmap 0 0 1\n")
            proc.stdin.flush()
            snapshot = dst / "snapshots/replay.tsv"
            while not snapshot.exists():
                if proc.poll() is not None or time.monotonic() > deadline:
                    raise RuntimeError(f"Snapshot failed/timed out. Read {log_path}.")
                time.sleep(0.2)
            time.sleep(1)
        finally:
            if proc.poll() is None:
                proc.stdin.write("stop\n"); proc.stdin.flush()
                try:
                    proc.wait(timeout=30)
                except subprocess.TimeoutExpired:
                    proc.terminate()
                    proc.wait(timeout=15)
    with (src / "snapshots/canonical-after.tsv").open() as f:
        expected_rows = list(csv.DictReader(f, delimiter="\t"))
    with (dst / "snapshots/replay.tsv").open() as f:
        actual_rows = list(csv.DictReader(f, delimiter="\t"))
    assert len(actual_rows) == len(expected_rows) == 9
    for a, b in zip(actual_rows, expected_rows):
        assert a["finalization"] == b["finalization"] == "DONE"
        assert int(a["nonAir"]) > 0
        assert all(a[k] == b[k] for k in a if k != "state"), f"Mismatch at {a['x']},{a['z']}"
    text = log_path.read_text(errors="replace")
    assert "PROBE gen start" not in text
    assert "Anchor population durably completed" not in text
    assert "Opening server on 127.0.0.1:27052" in re.sub(r"\x1b\[[0-9;]*m", "", text)
    result = {"passed": True, "saved_targets": 9, "canonical_block_and_biome_matches": 9,
              "no_regeneration": True, "server_stopped": proc.poll() is not None}
    (dst / "replay-result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
