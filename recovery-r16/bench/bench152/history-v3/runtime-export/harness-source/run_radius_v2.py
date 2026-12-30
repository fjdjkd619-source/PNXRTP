"""Actual bounded PNXRTP r100, drain/checkpoint/reload; fail-fast runtime checks."""
from pathlib import Path
import hashlib
import json
import shutil
import tarfile
import time
from safe_harness import Server

root = Path("/workspace/srv152history2")
out = Path("/workspace/bench152/history-v2")
assert not (out / "run-result.json").exists()
inputs = json.loads((out / "installed-inputs.json").read_text())
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
assert sha(root / "powernukkitx.jar") == inputs["core_sha256"]
assert sha(root / "plugins/PNX-Terra-1.0.0-BENCH-ONLY.jar") == inputs["bench_adapter_sha256"]
server = Server(root, out)
checkpoint = root / "plugins/PNXRTP/rtpgen-progress.txt"
result = dict(success=False)
radius_finished = "RTPGen reached configured radius."

def telemetry(phase):
    path = out / f"telemetry-{phase}.tsv"
    if not path.exists():
        return ""
    assert path.stat().st_size < 16*1024*1024
    return path.read_text()

def archive(name):
    with tarfile.open(out / name, "w:gz") as tf:
        tf.add(root / "worlds/world", arcname="world")

def snapshot(phase):
    signal = f"PROBE snapshot {phase} valid="
    server.send(f"psnap {phase} 0 0 6")
    server.wait(lambda: server.log.seen(signal), 300, f"canonical snapshot {phase}")
    map_signal = "PROBE map map_world_0_0_6.png"
    server.send("pmap 0 0 6")
    server.wait(lambda: server.log.seen(map_signal), 180, f"surface map {phase}")
    server.send("psave")
    server.wait(lambda: server.log.seen("PROBE save result=true"), 60, f"save {phase}")

def copy_snapshot(phase):
    shutil.copy2(root / f"snapshots/{phase}.tsv", out / f"{phase}.tsv")
    shutil.copy2(root / "map_world_0_0_6.png", out / f"surface-{phase}.png")

try:
    server.start("interrupted", [])
    for command in ["pmonitor interrupted", "rtpgen status", "rtpgen start"]:
        server.send(command)
    server.wait(lambda: "\tsubmit\t" in telemetry("interrupted"), 90, "first owned COMPLETE request")
    for command in ["rtpgen stop", "rtpgen radius 200", "rtpgen region square 0 0",
                    "rtpgen reset", "rtpgen world world"]:
        server.send(command)
    time.sleep(1)
    shutil.copy2(checkpoint, out / "checkpoint-before-shutdown.txt")
    result["interrupted_pending_checkpoint"] = checkpoint.read_text()
    server.stop()
    shutil.copy2(checkpoint, out / "checkpoint-after-shutdown.txt")
    archive("world-interrupted.tar.gz")

    server.start("generation", [radius_finished, "PROBE snapshot before valid=",
                               "PROBE map map_world_0_0_6.png", "PROBE save result=true",
                               "PROBE journal before saved"])
    for command in ["pmonitor generation", "rtpgen status", "rtpgen start"]:
        server.send(command)
    server.wait(lambda: "\tsubmit\t" in telemetry("generation"), 90, "revisited pending checkpoint")
    server.send("rtpgen stop")
    server.send("rtpgen radius 200")
    server.wait(lambda: "\tcomplete\t" in telemetry("generation"), 1800, "stopped COMPLETE request drains")
    time.sleep(3)
    result["stopped_phase_telemetry"] = telemetry("generation")
    server.send("rtpgen status")
    server.wait(lambda: "generating=false pending=0" in telemetry("generation"),
                30, "status reconciles drained request")
    shutil.copy2(checkpoint, out / "checkpoint-after-drain.txt")
    server.record("drain-verified", submissions=telemetry("generation").count("\tsubmit\t"))
    server.send("rtpgen start")
    server.wait(lambda: server.log.seen(radius_finished), 4800, "real r100 traversal and final future drain")
    server.send("rtpgen status")
    server.wait(lambda: "generating=false pending=0" in telemetry("generation").splitlines()[-1],
                30, "final stopped queue")
    snapshot("before")
    server.send("pjournal before world")
    server.wait(lambda: server.log.seen("PROBE journal before saved"), 300,
                "existing journal pre-stop stats/digest/ack and known record")
    server.stop()
    archive("world-before-restart.tar.gz")
    shutil.copy2(checkpoint, out / "checkpoint-radius-finished.txt")
    copy_snapshot("before")

    server.start("readback", ["PROBE snapshot after valid=", "PROBE map map_world_0_0_6.png",
                             "PROBE save result=true"])
    server.send("rtpgen status")
    snapshot("after")
    server.stop()
    archive("world-after-restart.tar.gz")
    copy_snapshot("after")
    result["success"] = True
except BaseException as error:
    result["error"] = repr(error)
    server.record("failure", error=repr(error))
    try:
        server.stop()
    except BaseException as stop_error:
        result["stop_error"] = repr(stop_error)
finally:
    result["last_jvm_exit"] = server.proc.poll() if server.proc else None
    result["active_java"] = server.proc is not None and server.proc.poll() is None
    (out / "run-result.json").write_text(json.dumps(result, indent=2) + "\n")
    server.close()
    print(json.dumps(result), flush=True)
if not result["success"]:
    assert not result["active_java"], "Do not archive live primary data"
    archive("world-aborted.tar.gz")
    if checkpoint.exists():
        shutil.copy2(checkpoint, out / "checkpoint-aborted.txt")
with tarfile.open(out / ("journal-final.tar.gz" if result["success"] else "journal-aborted.tar.gz"), "w:gz") as tf:
    journal = root / "plugins/PNX-Terra/journal"
    if journal.exists():
        tf.add(journal, arcname="journal")
if not result["success"]:
    raise SystemExit(1)
