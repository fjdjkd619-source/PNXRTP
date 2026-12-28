"""Bounded log scanning and fail-fast runtime checks shared by future benches."""
from pathlib import Path
from collections import Counter
import csv
import json
import os
import re
import subprocess
import time

ANSI = re.compile(r"\x1b\[[0-9;]*m")
FATAL = re.compile(
    r"WAL retained-index capacity reached|Generation diagnostic severity=ERROR|"
    r"\[\s*ERROR\s*\]|PROBE failed|SPAWNCHECK failed|OutOfMemoryError|"
    r"DuplicateEntryException|Placement scopes must close LIFO|"
    r"structure=fantasy_spawn_village.*placement skipped|"
    r"java\.lang\.(?:NoSuchMethodError|NoClassDefFoundError|LinkageError)"
)

class BoundedLog:
    """No whole-file read, even if a server produces a multi-GiB error flood."""
    def __init__(self, path, needles=()):
        self.path = Path(path)
        self.file = self.path.open("rb")
        self.needles = tuple(needles)
        self.counts = Counter()
        self.fatal_lines = []
        self.bytes_read = 0
        self.partial = b""

    def scan(self, fatal=True):
        consumed = 0
        for _ in range(256):
            new = self.file.readline(1024*1024 + 1)
            if not new:
                return
            self.bytes_read += len(new)
            consumed += len(new)
            line = self.partial + new
            self.partial = b""
            if len(line) > 1024*1024:
                raise RuntimeError("Single log line exceeds the 1 MiB harness limit")
            if not line.endswith(b"\n"):
                self.partial = line
                return
            text = ANSI.sub("", line.decode(errors="replace"))
            for needle in self.needles:
                if needle in text:
                    self.counts[needle] += 1
            if FATAL.search(text):
                if len(self.fatal_lines) < 16:
                    self.fatal_lines.append(text[:4096].rstrip())
                if fatal:
                    raise RuntimeError("Runtime fail-fast: " + text[:4096].rstrip())
            if consumed >= 1024*1024:
                return

    def seen(self, needle):
        return self.counts[needle] > 0

    def close(self):
        self.file.close()

def process_status(pid):
    try:
        lines = Path(f"/proc/{pid}/status").read_text().splitlines()
    except FileNotFoundError:
        return {}
    return {key: value.strip().split()[0] for key, _, value
            in (line.partition(":") for line in lines) if value.strip()}

def directory_bytes(directory):
    total = 0
    for path in directory.rglob("*"):
        try:
            if path.is_file():
                total += path.stat().st_size
        except FileNotFoundError:
            pass
    return total

class Server:
    def __init__(self, root, out):
        self.root, self.out = Path(root), Path(out)
        assert "  ip: 127.0.0.1" in (self.root / "pnx.yml").read_text()
        self.proc = self.log = self.output = None
        self.phase = ""
        self.next_sample = 0
        self.transcript = (self.out / "commands.jsonl").open("w")
        self.resources = (self.out / "resources.tsv").open("w")
        self.writer = csv.writer(self.resources, delimiter="\t")
        self.writer.writerow([
            "time_ms", "java_pid", "rss_kib", "hwm_kib", "threads",
            "harness_rss_kib", "harness_hwm_kib", "journal_bytes", "world_bytes",
            "free_disk_bytes", "available_memory_kib",
        ])

    def record(self, event, **data):
        row = dict(time=time.time(), event=event, **data)
        self.transcript.write(json.dumps(row) + "\n")
        self.transcript.flush()
        print(json.dumps(row), flush=True)

    def sample(self, enforce=True):
        if time.monotonic() < self.next_sample:
            return
        self.next_sample = time.monotonic() + 5
        java = process_status(self.proc.pid) if self.proc else {}
        harness = process_status(os.getpid())
        memory = dict(line.split(":", 1) for line in Path("/proc/meminfo").read_text().splitlines())
        available = int(memory["MemAvailable"].split()[0])
        fs = os.statvfs(self.root)
        free = fs.f_bavail * fs.f_frsize
        self.writer.writerow([
            int(time.time()*1000), self.proc.pid if self.proc else 0,
            java.get("VmRSS", 0), java.get("VmHWM", 0), java.get("Threads", 0),
            harness.get("VmRSS", 0), harness.get("VmHWM", 0),
            directory_bytes(self.root / "plugins/PNX-Terra/journal"),
            directory_bytes(self.root / "worlds/world"), free, available,
        ])
        self.resources.flush()
        if enforce:
            if int(java.get("VmRSS", 0)) >= 12*1024*1024:
                raise RuntimeError("Java RSS >= 12 GiB; resource fail-fast")
            if available < 2*1024*1024 or free < 1024**3:
                raise RuntimeError("Available memory < 2 GiB or free disk < 1 GiB")

    def wait(self, test, timeout, label):
        deadline = time.monotonic() + timeout
        while True:
            self.log.scan()
            self.sample()
            if test():
                self.record("observed", label=label)
                return
            if self.proc.poll() is not None:
                raise RuntimeError(f"JVM exited waiting for {label}: {self.proc.returncode}")
            if time.monotonic() >= deadline:
                raise RuntimeError(f"Deadline waiting for {label}")
            time.sleep(.1)

    def start(self, phase, needles):
        self.phase = phase
        self.output = (self.out / f"{phase}.log").open("wb")
        self.proc = subprocess.Popen([
            "/workspace/jdk/bin/java", "-Xmx8g",
            "-Dpnxterra.journal.heap.testOnlyAllowHeapOnly=true",
            "-jar", "powernukkitx.jar",
        ], cwd=self.root, stdin=subprocess.PIPE, stdout=self.output,
            stderr=subprocess.STDOUT, text=True)
        (self.out / "active-java.pid").write_text(str(self.proc.pid))
        self.log = BoundedLog(self.out / f"{phase}.log", ["Done (", *needles])
        self.record("started", phase=phase, jvm_pid=self.proc.pid)
        self.wait(lambda: self.log.seen("Done ("), 120, "server ready")

    def send(self, text):
        self.record("command", phase=self.phase, text=text)
        self.proc.stdin.write(text + "\n")
        self.proc.stdin.flush()

    def stop(self):
        if self.proc is None or self.proc.poll() is not None:
            return
        self.send("stop")
        deadline = time.monotonic() + 45
        while self.proc.poll() is None and time.monotonic() < deadline:
            self.log.scan(fatal=False)
            self.sample(enforce=False)
            time.sleep(.1)
        forced = []
        if self.proc.poll() is None:
            with (self.out / f"{self.phase}-stop-timeout-threads.txt").open("wb") as dump:
                try:
                    subprocess.run(["/workspace/jdk/bin/jcmd", str(self.proc.pid), "Thread.print", "-l"],
                                   stdout=dump, stderr=subprocess.STDOUT, timeout=10)
                except subprocess.TimeoutExpired:
                    pass
            self.proc.terminate()
            forced.append("SIGTERM")
            try:
                self.proc.wait(timeout=30)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                forced.append("SIGKILL")
                self.proc.wait()
        self.output.close()
        self.log.close()
        self.record("stopped", phase=self.phase, exit_code=self.proc.returncode, forced=forced)
        if self.proc.returncode != 0 or forced:
            raise RuntimeError(f"JVM not cleanly stopped: {self.proc.returncode}, {forced}")

    def close(self):
        self.transcript.close()
        self.resources.close()
