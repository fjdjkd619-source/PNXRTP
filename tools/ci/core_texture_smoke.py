#!/usr/bin/env python3
"""Fresh standalone server, two resource packs separately, save/restart, no external traffic."""
import json, os, pathlib, re, shutil, socket, subprocess, sys, time, zipfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
JAR = pathlib.Path(sys.argv[1]).resolve()
OUT = pathlib.Path(sys.argv[2]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
WORLD = OUT / "server"
if WORLD.exists(): raise SystemExit("refusing existing server directory")
WORLD.mkdir()
PACKS = tuple(sorted((ROOT / "resource_packs").glob("*.mcpack"))) + tuple(sorted((ROOT / "optional_resource_packs").glob("*.mcpack")))
assert len(PACKS) == 2
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
(WORLD / "pnx.yml").write_text(f"settings:\n  ip: 127.0.0.1\n  port: {port}\n  defaultLevelName: world\n  language: eng\n  allowList: true\n  xboxAuth: true\n  maxPlayers: 2\n")
active = WORLD / "resource_packs"
active.mkdir()
def probe_network():
    # Current Core uses NetherNet TCP signalling plus UDP GameSpy Query, not RakNet.
    with socket.create_connection(("127.0.0.1", port), timeout=5):
        pass
    session = bytes.fromhex("01020304")
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.settimeout(5)
        s.sendto(b"\xfe\xfd\x09" + session, ("127.0.0.1", port))
        reply, _ = s.recvfrom(65535)
        assert reply[:5] == b"\x09" + session, reply
        token = int(reply[5:].split(b"\x00", 1)[0])
        s.sendto(b"\xfe\xfd\x00" + session + token.to_bytes(4, "big", signed=True),
                 ("127.0.0.1", port))
        stats, _ = s.recvfrom(65535)
        assert stats[:5] == b"\x00" + session and b"PowerNukkitX Server" in stats, stats
        return {"nethernet_tcp_listener": True, "udp_query": stats[5:].hex()}
def readlog(f): return f.read_text(errors="replace")
def run(pack, label):
    for p in active.glob("*.mcpack"): p.unlink()
    with zipfile.ZipFile(pack) as z:
        assert z.testzip() is None
        m=json.loads(z.read("manifest.json"))
        assert m["modules"][0]["type"]=="resources"
    shutil.copy2(pack,active / pack.name)
    log=OUT/f"{label}.log"
    with log.open("wb") as stream:
        p = subprocess.Popen([os.environ.get("JAVA","java"),"-XX:ActiveProcessorCount=3","-Xms512m","-Xmx2560m","-jar",str(JAR),"--disable-ansi"],cwd=WORLD,stdin=subprocess.PIPE,stdout=stream,stderr=subprocess.STDOUT)
        try:
            deadline=time.monotonic()+210
            while time.monotonic()<deadline and p.poll() is None:
                t=readlog(log)
                if re.search(r"Done \([0-9.]+s\)!",t): break
                time.sleep(1)
            else: raise RuntimeError(f"{label}: startup failed: {p.poll()}\n{readlog(log)[-8000:]}")
            t=readlog(log); assert f'Resource pack loaded successfully: "{pack.name}"' in t,t[-8000:]
            config=json.loads((WORLD / "worlds/world/config.json").read_text())
            assert config["generators"]["0"]["name"] == "normal",config
            advert=probe_network()
            p.stdin.write(b"save-all\n"); p.stdin.flush(); time.sleep(3)
            p.stdin.write(b"stop\n"); p.stdin.flush()
            assert p.wait(timeout=90)==0,readlog(log)[-8000:]
            db=sorted(str(x.relative_to(WORLD)) for x in (WORLD/"worlds/world").rglob("*") if x.is_file() and (x.name.endswith((".ldb",".log")) or x.name=="CURRENT"))
            assert db, "no LevelDB files"
            return {"pack":pack.name,"pack_uuid":m["header"]["uuid"],"overworld":"normal","ready":True,"network":advert,"exit_code":0,"database_files":db}
        finally:
            if p.poll() is None: p.terminate(); p.wait(timeout=30)
results=[run(PACKS[0],"01-luminara-fresh"),run(PACKS[1],"02-hearthglass-restart")]
(OUT/"result.json").write_text(json.dumps(results,indent=2))
print(json.dumps(results,indent=2))
