"""One public-constructor process per fresh primary copy, measured before validation."""
from pathlib import Path
import argparse
import csv
import gzip
import hashlib
import json
import os
import selectors
import shutil
import subprocess
import tarfile
import time

parser = argparse.ArgumentParser()
parser.add_argument("--fixture", action="store_true", help="Synthetic harness self-test only, not radius acceptance")
args = parser.parse_args()
base = Path("/workspace/bench152/history-v3")
server = Path("/workspace/srv152history3")
source = Path("/workspace/bench152/recovery-selftest") if args.fixture else base
out = source / "recovery-public"
scratch = Path("/workspace/recovery-selftest-copy" if args.fixture else "/workspace/history3-recovery-copy")
assert not out.exists() and not scratch.exists()
out.mkdir()
scratch.mkdir()
if args.fixture:
    original = source / "fixture.wal"
else:
    assert json.loads((base / "run-result.json").read_text())["success"] is True
    assert json.loads((base / "verification.json").read_text())["passed"] is True
    originals = list((server / "plugins/PNX-Terra/journal").glob("*.pnxterra.wal"))
    assert len(originals) == 1
    original = originals[0]
expected = source / "journal-proof-before.properties"
known = source / "known-placement.checkpoint"
assert expected.exists() and known.exists()
wal = scratch / "journal.wal"
checkpoint = Path(str(wal) + ".checkpoint")

def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for data in iter(lambda: stream.read(1024*1024), b""):
            digest.update(data)
    return digest.hexdigest()

shutil.copy2(original, wal)
original_checkpoint = Path(str(original)+".checkpoint")
if original_checkpoint.exists():
    shutil.copy2(original_checkpoint, checkpoint)
initial_files = sorted(p.name for p in scratch.iterdir())
assert initial_files in [["journal.wal"], ["journal.wal", "journal.wal.checkpoint"]]
initial_hashes = {p.name: sha(p) for p in scratch.iterdir()}
with tarfile.open(out / "primary-only-input.tar.gz", "w:gz") as archive:
    for path in scratch.iterdir():
        archive.add(path, arcname=path.name)
(out / "primary-input.json").write_text(json.dumps(dict(
    source=str(original), initial_copied_files=initial_files, no_derived_indexes_copied=True,
    initial_sha256=initial_hashes, wal_bytes=wal.stat().st_size,
    checkpoint_bytes=checkpoint.stat().st_size if checkpoint.exists() else 0,
    core_sha256=sha(server / "powernukkitx.jar"),
    bench_adapter_sha256=sha(base / "PNX-Terra-1.0.0-BENCH-ONLY-PAGED-V3.jar"),
), indent=2) + "\n")
java = ["/workspace/jdk/bin/java", "-Xmx8g",
        "-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true", "-cp",
        str(base / "recovery-classes") + ":" +
        str(base / "PNX-Terra-1.0.0-BENCH-ONLY-PAGED-V3.jar") + ":" +
        str(server / "powernukkitx.jar")]
audit_command = java + ["org.powernukkitx.terra.crosschunk.journal.PrimaryIdentityAudit",
                        str(wal), str(out / "primary-identities.tsv")]
with (out / "primary-audit.json").open("w") as stdout, (out / "primary-audit.stderr").open("w") as stderr:
    audit = subprocess.run(audit_command, stdout=stdout, stderr=stderr, timeout=300)
assert audit.returncode == 0
primary_stats = json.loads((out / "primary-audit.json").read_text())
assert args.fixture or primary_stats["events"] > 450000

def sorted_identities(path):
    destination = path.with_suffix(".sorted")
    with destination.open("wb") as stdout:
        subprocess.run(["sort", "-u", "-S", "64M", "-T", str(out), str(path)],
                       stdout=stdout, check=True, timeout=300, env={**os.environ, "LC_ALL": "C"})
    count = 0
    previous = None
    with destination.open() as stream:
        for line in stream:
            identity = line.split("\t", 1)[0]
            assert identity != previous, "Same stable identity has different canonical event bytes"
            previous = identity
            count += 1
    return destination, count, sha(destination)

primary_sorted, primary_count, primary_digest = sorted_identities(out / "primary-identities.tsv")
assert primary_count == primary_stats["placement_events"], "Primary contains unexpected duplicate identities or incomplete identity export"
command = java + ["org.powernukkitx.terra.crosschunk.journal.RecoveryPublic",
                  str(wal), str(expected), str(known), str(out)]
result = dict(
    public_constructor_recovery_passed=False, synthetic_self_test=args.fixture,
    command=command, constructor_deadline_seconds=1800,
    validation_deadline_seconds=900, no_experimental_or_grouped_recovery_flags=True,
    primary_events=primary_stats["events"], primary_unique_identities=primary_count,
    primary_sorted_identity_digest=primary_digest,
    identity_digest_format="SHA256(sorted unique stableId TAB SHA256(JournalCheckpoint.writeEvent) LF)",
)

def proc_values(pid):
    values = {}
    for name in ["status", "io"]:
        try:
            lines = Path(f"/proc/{pid}/{name}").read_text().splitlines()
        except FileNotFoundError:
            continue
        for line in lines:
            key, separator, value = line.partition(":")
            if separator and value.strip():
                values[key] = value.strip().split()[0]
    return values

def io_delta(before, after):
    return {key: int(after.get(key, 0))-int(before.get(key, 0)) for key in
            ["rchar", "wchar", "syscr", "syscw", "read_bytes", "write_bytes", "cancelled_write_bytes"]}

process = None
phase = "startup"
deadline = time.monotonic()+120
constructor_started = None
last_sample = 0
stdout_buffer = b""
constructor_before = {}
constructor_after = {}
try:
    with (out / "official-constructor.stderr").open("wb") as stderr, (
        out / "official-constructor.stdout"
    ).open("wb") as stdout, (out / "resources.tsv").open("w") as resource_file:
        writer = csv.writer(resource_file, delimiter="\t")
        writer.writerow(["time_ms", "phase", "rss_kib", "hwm_kib", "rchar", "wchar",
                         "read_bytes", "write_bytes", "available_memory_kib", "free_disk_bytes"])
        process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   stderr=stderr, bufsize=0)
        (out / "java.pid").write_text(str(process.pid))
        selector = selectors.DefaultSelector()
        selector.register(process.stdout, selectors.EVENT_READ)
        while True:
            current = time.monotonic()
            if current >= deadline:
                result.update(status="timeout", timeout_phase=phase, actual_jvm_exit=None)
                process.kill()
                process.wait(timeout=10)
                result["actual_jvm_exit"] = process.returncode
                raise TimeoutError(f"Fixed deadline exceeded in {phase}")
            if current-last_sample >= 1:
                last_sample = current
                values = proc_values(process.pid)
                memory = dict(line.split(":",1) for line in Path("/proc/meminfo").read_text().splitlines())
                available = int(memory["MemAvailable"].split()[0])
                fs = os.statvfs(scratch)
                free = fs.f_bavail*fs.f_frsize
                writer.writerow([int(time.time()*1000), phase, values.get("VmRSS",0),
                                 values.get("VmHWM",0), values.get("rchar",0), values.get("wchar",0),
                                 values.get("read_bytes",0), values.get("write_bytes",0), available, free])
                resource_file.flush()
                if int(values.get("VmRSS",0)) >= 12*1024*1024 or available < 2*1024*1024 or free < 1024**3:
                    raise RuntimeError("Resource fail-fast: RSS>=12GiB or available RAM<2GiB or disk<1GiB")
            for key, _ in selector.select(timeout=.1):
                data = os.read(key.fd, 64*1024)
                if not data:
                    selector.unregister(key.fileobj)
                    continue
                stdout.write(data)
                stdout.flush()
                stdout_buffer += data
                assert len(stdout_buffer) < 1024*1024, "Unexpected constructor stdout flood"
                while b"\n" in stdout_buffer:
                    line, stdout_buffer = stdout_buffer.split(b"\n",1)
                    text = line.decode(errors="replace")
                    if text == "CONSTRUCTOR_READY":
                        constructor_before = proc_values(process.pid)
                        constructor_started = time.monotonic()
                        phase, deadline = "constructor", time.monotonic()+1800
                        process.stdin.write(b"GO\n")
                        process.stdin.flush()
                    elif text.startswith("CONSTRUCTOR_DONE\t"):
                        constructor_after = proc_values(process.pid)
                        result.update(
                            public_constructor_completed=True,
                            constructor_wall_seconds=time.monotonic()-constructor_started,
                            constructor_native_nanos=int(text.split("\t",2)[1]),
                            constructor_hwm_kib=int(constructor_after.get("VmHWM",0)),
                            constructor_rss_at_return_kib=int(constructor_after.get("VmRSS",0)),
                            constructor_io_delta=io_delta(constructor_before,constructor_after),
                        )
                        (out / "constructor-measurement.json").write_text(json.dumps(result,indent=2)+"\n")
                        phase, deadline = "validation", time.monotonic()+900
                        process.stdin.write(b"VALIDATE\n")
                        process.stdin.flush()
            if process.poll() is not None and not selector.get_map():
                break
        result["actual_jvm_exit"] = process.returncode
        if process.returncode != 0:
            result["status"] = phase + "_native_failure"
        assert process.returncode == 0, "Native constructor/validation failure; see distinct stderr"
    validation = json.loads((out / "official-recovery-validation.json").read_text())
    backend_sorted, backend_count, backend_digest = sorted_identities(out / "backend-identities.tsv")
    assert backend_count == primary_count and backend_digest == primary_digest
    assert backend_count == validation["backend_identity_count"]
    final_hashes = {name: sha(scratch/name) for name in initial_hashes}
    assert final_hashes == initial_hashes, "Clean primary bytes changed on recover/idempotent append/close"
    result.update(
        public_constructor_recovery_passed=True, status="passed",
        backend_unique_identities=backend_count, backend_sorted_identity_digest=backend_digest,
        full_backend_identities_match_authoritative_primary=True,
        primary_bytes_unchanged=True, validation=validation,
        scope="Synthetic harness self-test, NOT radius acceptance" if args.fixture else "Actual r100 journal primary-only recovery",
    )
    for path in [primary_sorted, backend_sorted]:
        with path.open("rb") as raw, gzip.open(str(path)+".gz","wb",compresslevel=1) as compressed:
            shutil.copyfileobj(raw,compressed,length=1024*1024)
except BaseException as error:
    result["error"] = repr(error)
    result.setdefault("status", phase + "_validation_or_harness_error")
    if process is not None and process.poll() is None:
        process.kill()
        process.wait(timeout=10)
        result["actual_jvm_exit"] = process.returncode
finally:
    (out / "recovery-result.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2),flush=True)
assert result["public_constructor_recovery_passed"]
