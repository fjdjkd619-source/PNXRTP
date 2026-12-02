#!/usr/bin/env python3
"""BDS runtime smoke test with machine-readable, fail-closed evidence."""
from __future__ import annotations
import argparse, json, re, shutil, subprocess, sys, time
from pathlib import Path
from typing import Any

STARTUP_RE = re.compile(r"Server started|IPv4 supported", re.I)
OK_RE = re.compile(r"Object successfully summoned", re.I)
BAD_RE = re.compile(r"Unable to summon object|Failed to summon|Could not summon|Syntax error", re.I)
TESTFOR_RE = re.compile(r"Found\s+.+|No entities(?: were)? found", re.I)


def parse_entity_count(output: str) -> int | None:
    for line in output.splitlines():
        if re.search(r"No entities(?: were)? found", line, re.I):
            return 0
        match = re.search(r"\bFound\s+(.+?)\s*$", line, re.I)
        if match:
            payload = match.group(1).strip().rstrip(".")
            numeric = re.fullmatch(r"(\d+)\s+entities?", payload, re.I)
            if numeric:
                return int(numeric.group(1))
            names = [part.strip() for part in payload.split(",") if part.strip()]
            return len(names) if names else None
    return None


def classify_entity_status(results: list[dict[str, Any]], count: int | None) -> str:
    if count is not None and count != 2:
        return "FAIL"
    if any(item.get("status") == "FAIL" for item in results):
        return "FAIL"
    if len(results) == 2 and all(x.get("status") == "PASS" for x in results) and count == 2:
        return "PASS"
    if any(x.get("status") == "PASS" for x in results) or count == 2:
        return "PARTIAL"
    return "INCONCLUSIVE"


def classify_overall(startup: str, entities: str) -> str:
    if startup == "FAIL" or entities == "FAIL":
        return "FAIL"
    if startup == "INCONCLUSIVE":
        return "INCONCLUSIVE"
    if startup == "PASS" and entities == "PASS":
        return "PASS"
    if startup == "PASS" and entities == "PARTIAL":
        return "PARTIAL"
    return "INCONCLUSIVE"


def exit_code_for_status(status: str) -> int:
    return 1 if status in {"FAIL", "INCONCLUSIVE"} else 0


def render_report(e: dict[str, Any]) -> str:
    count = "UNKNOWN" if e["observed_entity_count"] is None else str(e["observed_entity_count"])
    return "\n".join([
        "## Runtime startup and villager-spawn smoke test",
        f"- Overall status: **{e['overall_status']}**",
        f"- Server startup: **{e['startup_status']}**",
        f"- Entity verification: **{e['entity_status']}**",
        f"- Summon operation 1: **{e['summon_results'][0]['status']}**",
        f"- Summon operation 2: **{e['summon_results'][1]['status']}**",
        f"- Independently observed villager count: **{count}**",
        f"- Workflow run: {e['run_id']} (attempt {e['run_attempt']})",
        f"- Tested commit: {e['commit_sha']}",
        "- Scope: isolated loopback startup, summon commands and testfor; no player trade-UI test.",
        "- Raw console and machine-readable evidence are attached to this workflow run.",
        "",
    ])


def read_from(path: Path, offset: int) -> str:
    try:
        with path.open("rb") as f:
            f.seek(offset)
            return f.read().decode("utf-8", errors="replace")
    except FileNotFoundError:
        return ""


def wait_log(path: Path, offset: int, pattern: re.Pattern[str], timeout: float,
             proc: subprocess.Popen[str] | None = None) -> tuple[str, bool]:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        text = read_from(path, offset)
        if pattern.search(text):
            return text, True
        if proc is not None and proc.poll() is not None:
            return text, False
        time.sleep(0.2)
    return read_from(path, offset), False


def send_command(proc: subprocess.Popen[str], log: Path, command: str,
                 pattern: re.Pattern[str], timeout: float) -> tuple[str, str]:
    offset = log.stat().st_size if log.exists() else 0
    assert proc.stdin is not None
    proc.stdin.write(command + "\n")
    proc.stdin.flush()
    response, matched = wait_log(log, offset, pattern, timeout, proc)
    if not matched:
        return "INCONCLUSIVE", response
    if BAD_RE.search(response):
        return "FAIL", response
    if OK_RE.search(response):
        return "PASS", response
    return "RESPONSE", response


def stop_process(proc: subprocess.Popen[str]) -> None:
    if proc.poll() is None and proc.stdin is not None:
        try:
            proc.stdin.write("stop\n")
            proc.stdin.flush()
        except (BrokenPipeError, OSError):
            pass
    try:
        proc.wait(timeout=15)
    except subprocess.TimeoutExpired:
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=3)


def run_smoke(a: argparse.Namespace) -> int:
    work = Path(a.workdir).resolve()
    out = Path(a.evidence_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    log = out / "runtime-smoke.log"
    trace = out / "runtime.strace"
    status_file = out / "runtime-smoke-status.txt"
    json_file = out / "runtime-smoke-evidence.json"
    report_file = out / "BDS_BINARY_AUDIT_RESULTS.md"
    props = [
        "server-name=BDS-AI-AUDIT", "gamemode=survival", "force-gamemode=false",
        "difficulty=normal", "allow-cheats=true", "max-players=1",
        "online-mode=false", "allow-list=false", "server-port=19192",
        "server-portv6=19193", "server-ip=127.0.0.1", "view-distance=6",
        "tick-distance=4", "max-threads=4", "level-name=AuditWorld",
        "level-seed=126661", "default-player-permission-level=member",
        "texturepack-required=false", "content-log-file-enabled=true", "",
    ]
    (work / "server.properties").write_text("\n".join(props), encoding="utf-8")
    cmd = [str(Path(a.server).resolve())]
    tracer = shutil.which("strace")
    if tracer:
        cmd = [tracer, "-f", "-qq", "-e", "trace=openat,stat,access,connect,bind",
               "-o", str(trace), *cmd]
    startup = "INCONCLUSIVE"
    summons = [
        {"operation": 1, "status": "INCONCLUSIVE", "response": ""},
        {"operation": 2, "status": "INCONCLUSIVE", "response": ""},
    ]
    count = None
    testfor_response = ""
    startup_text = ""
    proc = None
    with log.open("w", encoding="utf-8") as log_stream:
        try:
            proc = subprocess.Popen(cmd, cwd=work, stdin=subprocess.PIPE, stdout=log_stream,
                                    stderr=subprocess.STDOUT, text=True, bufsize=1)
            startup_text, ready = wait_log(log, 0, STARTUP_RE, a.startup_timeout, proc)
            if ready:
                startup = "PASS"
                assert proc.stdin is not None
                proc.stdin.write("tickingarea add circle 0 64 0 4 bds_ai_audit\n")
                proc.stdin.flush()
                time.sleep(2)
                for i, coords in enumerate(("0 64 0", "2 64 0"), 1):
                    result, response = send_command(
                        proc, log, f"summon villager {coords}",
                        re.compile(r"Object successfully summoned|Unable to summon object|"
                                   r"Failed to summon|Could not summon|Syntax error", re.I),
                        a.command_timeout,
                    )
                    if result == "RESPONSE":
                        result = "INCONCLUSIVE"
                    summons[i - 1] = {
                        "operation": i, "status": result, "response": response.strip()[-2000:]
                    }
                testfor_response, found = send_command(
                    proc, log, "testfor @e[type=villager]", TESTFOR_RE, a.command_timeout
                )
                if found:
                    count = parse_entity_count(testfor_response)
            elif proc.poll() is not None:
                startup = "FAIL"
        except (OSError, subprocess.SubprocessError) as ex:
            startup = "FAIL" if proc is not None and proc.poll() is not None else "INCONCLUSIVE"
            startup_text = f"Runtime harness error: {ex}"
        finally:
            if proc is not None:
                stop_process(proc)
    entities = classify_entity_status(summons, count) if startup == "PASS" else "INCONCLUSIVE"
    overall = classify_overall(startup, entities)
    evidence = {
        "schema_version": 1, "run_id": a.run_id, "run_attempt": a.run_attempt,
        "commit_sha": a.commit_sha, "startup_status": startup,
        "startup_evidence": startup_text[-2000:],
        "summon_results": summons, "testfor_response": testfor_response.strip()[-4000:],
        "observed_entity_count": count, "entity_status": entities,
        "overall_status": overall, "log_file": "runtime-smoke.log",
    }
    json_file.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    status_file.write_text(
        f"Overall: {overall}\nStartup: {startup}\nEntities: {entities}\n", encoding="utf-8"
    )
    if not report_file.exists():
        report_file.write_text("# BDS binary audit\n", encoding="utf-8")
    with report_file.open("a", encoding="utf-8") as report:
        report.write("\n" + render_report(evidence))
    print(status_file.read_text(encoding="utf-8"), end="")
    return exit_code_for_status(overall)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--server", required=True)
    p.add_argument("--workdir", required=True)
    p.add_argument("--evidence-dir", default="bds-audit")
    p.add_argument("--run-id", default="unknown")
    p.add_argument("--run-attempt", default="unknown")
    p.add_argument("--commit-sha", default="unknown")
    p.add_argument("--startup-timeout", type=float, default=60)
    p.add_argument("--command-timeout", type=float, default=12)
    return run_smoke(p.parse_args())


if __name__ == "__main__":
    sys.exit(main())
