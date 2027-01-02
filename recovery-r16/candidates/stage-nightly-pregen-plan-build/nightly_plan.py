"""Plan-only Linux helper. No Java/console/API/scheduler actions or DONE evidence.

Trusted adapter MUST derive Identity & Policy from actual verified native world,
immutable launcher and operator approval, not from saved plan or untrusted CLI.
Use a separate lifetime server lease; this short lock serializes sidecar updates.
"""
import contextlib
import dataclasses
import fcntl
import hashlib
import json
import os
import pathlib
import re
import secrets
import stat

LIMIT = 16_384
MAX_SECONDS = 12 * 3600
HEX = re.compile(r"[0-9a-f]{64}")
NAME = re.compile(r"[A-Za-z0-9_-]{1,64}")
SERVER = re.compile(r"nexuz-bench-nightly-[A-Za-z0-9_-]{1,48}")

class Refusal(ValueError):
    pass

def require(test, reason):
    if not test:
        raise Refusal(reason)

def integer(value, low, high, name):
    require(type(value) is int and low <= value <= high, name)
    return value

def clean_path(value):
    p = pathlib.PurePosixPath(value)
    require(p.is_absolute() and p.parts[0] == "/" and p.as_posix() == value and ".." not in p.parts
            and "pnx.time" not in p.parts, "unsafe path")
    return p

def directory(path):
    """No-follow every component; caller owns returned fd."""
    p = clean_path(path)
    fd = os.open("/", os.O_DIRECTORY | os.O_RDONLY)
    try:
        for part in p.parts[1:]:
            nxt = os.open(part, os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = nxt
        return fd
    except BaseException:
        os.close(fd)
        raise

def fingerprint(fd):
    s = os.fstat(fd)
    return [s.st_dev, s.st_ino]

def read_regular(fd, name, limit, private=False):
    require(bool(NAME.fullmatch(name.replace(".", "_"))), "bad filename")
    f = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
    try:
        s = os.fstat(f)
        require(stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and s.st_size <= limit,
                "unsafe regular file")
        if private:
            require(s.st_uid == os.geteuid() and stat.S_IMODE(s.st_mode) == 0o600,
                    "unsafe private file")
        with os.fdopen(f, "rb", closefd=False) as stream:
            data = stream.read(limit + 1)
        require(len(data) <= limit and len(data) == s.st_size, "file changed or oversized")
        return data
    finally:
        os.close(f)

@dataclasses.dataclass(frozen=True)
class Policy:
    # Canonical paths and SHA256 from separately pinned immutable build.
    # This module NEVER creates a marker or derives the expected hash from disk.
    approved_parent: str
    server: str
    marker_file: str
    marker_sha256: str
    engine_policy_sha256: str
    max_radius: int = 192

@dataclasses.dataclass(frozen=True)
class Identity:
    # Must be independently observed from actual native loaded Level, not guess.
    name: str
    seed: int
    dimension: int
    center_x: int
    center_z: int
    effective_engine_policy_sha256: str

def verify(policy, live):
    base = clean_path(policy.approved_parent)
    server = clean_path(policy.server)
    require(base.name == "pnx.fix" and server.parent == base
            and bool(SERVER.fullmatch(server.name)), "not isolated nightly server")
    require(bool(NAME.fullmatch(live.name)) and live.name != "pnx.time", "invalid world name")
    require(bool(HEX.fullmatch(policy.marker_sha256)) and
            bool(HEX.fullmatch(policy.engine_policy_sha256)) and
            live.effective_engine_policy_sha256 == policy.engine_policy_sha256,
            "engine/policy identity mismatch")
    integer(policy.max_radius, 32, 10000, "invalid max radius")
    integer(live.seed, -(1<<63), (1<<63)-1, "invalid seed")
    require(type(live.dimension) is int and live.dimension == 0, "overworld only")
    for x in (live.center_x, live.center_z):
        integer(x, -1_875_000, 1_875_000, "invalid spawn chunk center")
    world = str(server / "worlds" / live.name)
    sfd = directory(str(server))
    try:
        marker = read_regular(sfd, policy.marker_file, LIMIT)
        require(hashlib.sha256(marker).hexdigest() == policy.marker_sha256, "marker mismatch")
        wfd = directory(world)
        try:
            return dict(server=str(server), server_object=fingerprint(sfd), world=world,
                        world_object=fingerprint(wfd), marker_file=policy.marker_file,
                        marker_sha256=policy.marker_sha256,
                        engine_policy_sha256=policy.engine_policy_sha256, name=live.name,
                        seed=live.seed, dimension=live.dimension,
                        center_x=live.center_x, center_z=live.center_z)
        finally:
            os.close(wfd)
    finally:
        os.close(sfd)

def strict_json(data):
    def pairs(items):
        obj = {}
        for k, v in items:
            require(k not in obj, "duplicate JSON key")
            obj[k] = v
        return obj
    try:
        return json.loads(data, object_pairs_hook=pairs)
    except (UnicodeError, json.JSONDecodeError) as e:
        raise Refusal("corrupt plan") from e

class PlanStore:
    """Explicit create, inspect, revalidate, stop request, resume.
    No generated-coordinate cursor, no completion status, no native request.
    All time inputs are trusted integer UTC seconds; owner gate must also use
    a monotonic cutoff for its running process and fail closed on anomalies.
    """
    def __init__(self, policy, live):
        self.policy, self.live = policy, live

    @contextlib.contextmanager
    def _locked(self, *, create=False):
        identity = verify(self.policy, self.live)
        sfd = directory(self.policy.server)
        try:
            require(fingerprint(sfd) == identity["server_object"], "server replaced")
            # Deliberately separate sidecar, never world data or manifest directory.
            if create:
                try:
                    os.mkdir(".nightly-plan", 0o700, dir_fd=sfd)
                    os.fsync(sfd)
                except FileExistsError:
                    pass
            fd = os.open(".nightly-plan", os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW,
                         dir_fd=sfd)
            try:
                s = os.fstat(fd)
                require(s.st_uid == os.geteuid() and stat.S_IMODE(s.st_mode) == 0o700,
                        "unsafe plan directory")
                lock = os.open("lock", os.O_RDWR | (os.O_CREAT if create else 0) | os.O_NOFOLLOW | os.O_NONBLOCK,
                               0o600, dir_fd=fd)
                try:
                    s = os.fstat(lock)
                    require(stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and
                            s.st_uid == os.geteuid() and stat.S_IMODE(s.st_mode) == 0o600,
                            "unsafe lock")
                    try:
                        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    except BlockingIOError as e:
                        raise Refusal("plan busy") from e
                    require(verify(self.policy, self.live) == identity, "world identity changed")
                    yield fd, identity
                finally:
                    os.close(lock)
            finally:
                os.close(fd)
        finally:
            os.close(sfd)

    @staticmethod
    def _load(fd, identity, now, max_radius):
        plan = strict_json(read_regular(fd, "plan.json", LIMIT, private=True))
        require(type(plan) is dict and set(plan) ==
                {"version", "job_id", "identity", "radius", "speed", "attempt",
                 "issued_at", "deadline", "stop_requested"}, "unexpected plan schema")
        require(type(plan["version"]) is int and plan["version"] == 1 and
                type(plan["job_id"]) is str and bool(re.fullmatch(r"[0-9a-f]{32}", plan["job_id"]))
                and plan["identity"] == identity and type(plan["stop_requested"]) is bool,
                "plan identity/schema mismatch")
        # Comparison must reject bool/float masquerading as integer identity.
        require(json.dumps(plan["identity"], sort_keys=True) ==
                json.dumps(identity, sort_keys=True), "noncanonical identity")
        integer(plan["radius"], 32, max_radius, "radius not approved")
        require(type(plan["speed"]) is int and plan["speed"] == 4, "speed changed")
        integer(plan["attempt"], 1, (1<<31)-1, "attempt invalid")
        integer(plan["issued_at"], 1, now, "clock reversed")
        integer(plan["deadline"], plan["issued_at"] + 1,
                plan["issued_at"] + MAX_SECONDS, "deadline invalid")
        return plan

    @staticmethod
    def _write(fd, plan, new=False):
        data = (json.dumps(plan, sort_keys=True, separators=(",", ":")) + "\n").encode()
        require(len(data) <= LIMIT, "oversized plan")
        tmp = "tmp-" + secrets.token_hex(16)
        f = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                    0o600, dir_fd=fd)
        try:
            with os.fdopen(f, "wb") as stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            if new:
                # no overwrite even if another writer violates advisory lock
                os.link(tmp, "plan.json", src_dir_fd=fd, dst_dir_fd=fd,
                        follow_symlinks=False)
                os.unlink(tmp, dir_fd=fd)
            else:
                os.replace(tmp, "plan.json", src_dir_fd=fd, dst_dir_fd=fd)
            os.fsync(fd)
        finally:
            try:
                os.unlink(tmp, dir_fd=fd)
            except FileNotFoundError:
                pass

    @staticmethod
    def _time(now, budget=None):
        integer(now, 1, (1<<62)-MAX_SECONDS, "invalid UTC time")
        if budget is not None:
            integer(budget, 1, MAX_SECONDS, "invalid time budget")

    def create(self, *, radius, budget_seconds, now):
        self._time(now)
        integer(budget_seconds, 1, MAX_SECONDS, "invalid time budget")
        integer(radius, 32, self.policy.max_radius, "radius not approved")
        with self._locked(create=True) as (fd, identity):
            plan = dict(version=1, job_id=secrets.token_hex(16), identity=identity,
                        radius=radius, speed=4, attempt=1, issued_at=now,
                        deadline=now+budget_seconds, stop_requested=False)
            try:
                self._write(fd, plan, new=True)
            except FileExistsError as e:
                raise Refusal("existing plan; do not overwrite") from e
            return plan

    def inspect(self, *, now):
        self._time(now)
        with self._locked() as (fd, identity):
            return self._load(fd, identity, now, self.policy.max_radius)

    def revalidate(self, *, job_id, attempt, now):
        plan = self.inspect(now=now)
        require(plan["job_id"] == job_id and type(attempt) is int and plan["attempt"] == attempt,
                "stale job/attempt")
        require(not plan["stop_requested"] and now < plan["deadline"], "issuance closed")
        return plan

    def stop_request(self, *, job_id, attempt, now):
        self._time(now)
        with self._locked() as (fd, identity):
            plan = self._load(fd, identity, now, self.policy.max_radius)
            require(plan["job_id"] == job_id and type(attempt) is int and plan["attempt"] == attempt,
                    "stale stop request")
            if not plan["stop_requested"]:
                plan["stop_requested"] = True
                self._write(fd, plan)
            return plan

    def resume(self, *, job_id, attempt, budget_seconds, now):
        # Caller MUST prove previous run is drained/stopped or abandoned after
        # exact recovery, and hold exclusive server lifetime lease. Not an
        # arbitrary override of an active attempt.
        self._time(now)
        integer(budget_seconds, 1, MAX_SECONDS, "invalid time budget")
        with self._locked() as (fd, identity):
            plan = self._load(fd, identity, now, self.policy.max_radius)
            require(plan["job_id"] == job_id and type(attempt) is int and plan["attempt"] == attempt,
                    "stale resume request")
            require(plan["stop_requested"] or now >= plan["deadline"], "active attempt")
            integer(attempt+1, 2, (1<<31)-1, "attempt overflow")
            plan.update(attempt=attempt+1, issued_at=now, deadline=now+budget_seconds,
                        stop_requested=False)
            self._write(fd, plan)
            return plan
