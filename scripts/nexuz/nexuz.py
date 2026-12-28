#!/usr/bin/env python3
"""nexuz.py — управление Pterodactyl Client API (Nexuz).

Безопасный CLI для сборки/деплоя PNXRTP на сервере Nexuz:
  * server: статус, лимиты, startup, активности
  * files: list/read/write/upload/download/delete/rename/compress/decompress/chmod
  * power: start/stop/restart/kill (+ verify test instance)
  * console: send command, websocket-логи
  * monitor: CPU/RAM/disk из resources + опциональная запись метрик
  * build: загрузка/скачивание/распаковка сборок (zip)
  * backup: create/list/download/restore/rollback локально (snapshot + restore)
  * test: автоматическое runtime-тестирование (start -> лог-гейты -> stop)

Ключ читается только из ~/.config/nexuz/api.key; никогда не печатается.
"""
from __future__ import annotations

import argparse
import contextlib
import datetime as _dt
import json
import os
import re
import sys
import time
import zipfile
from pathlib import Path
from typing import Any, Iterable, Iterator

import requests

try:
    import websocket  # websocket-client
except Exception:  # pragma: no cover
    websocket = None

PANEL = os.environ.get("NEXUZ_PANEL", "https://mgr.nexuz.ru")
SERVER_ID = os.environ.get("NEXUZ_SERVER_ID", "bc1224dc")
KEY_PATH = Path(os.environ.get("NEXUZ_KEY", str(Path.home() / ".config" / "nexuz" / "api.key")))
STATE_DIR = Path(os.environ.get("NEXUZ_STATE", str(Path.home() / ".local" / "state" / "nexuz")))
API = "/api/client"
GENERATOR_ROOT = "/pnx.gen"
PROTECTED_ROOT = "/pnx.time"
DEFAULT_TIMEOUT = 45
DEFAULT_RETRIES = 4


class NexuzError(RuntimeError):
    pass


def _key() -> str:
    try:
        k = KEY_PATH.read_text(encoding="utf-8").strip()
    except OSError as e:
        raise NexuzError(f"не читается ключ {KEY_PATH}: {e}") from e
    if not k:
        raise NexuzError("пустой API-ключ")
    return k


def redact(text: str) -> str:
    k = _key()
    if k and k in text:
        text = text.replace(k, "[REDACTED]")
    return text


class Client:
    def __init__(self, timeout: int = DEFAULT_TIMEOUT, retries: int = DEFAULT_RETRIES):
        self.base = PANEL.rstrip("/") + API
        self.sid = SERVER_ID
        self.timeout = timeout
        self.retries = retries
        self.s = requests.Session()
        self.s.headers.update({"Authorization": f"Bearer {_key()}", "Accept": "application/json"})
        self.s.headers["User-Agent"] = "nexuz.py/1.0"

    # --- raw -------------------------------------------------------------
    def request(self, method: str, path: str, **kw) -> requests.Response:
        url = self.base + path
        kw.setdefault("timeout", self.timeout)
        last: Exception | None = None
        for attempt in range(self.retries + 1):
            try:
                r = self.s.request(method, url, **kw)
                if r.status_code in (429, 502, 503, 504) and attempt < self.retries:
                    time.sleep(min(2 ** attempt, 8))
                    continue
                return r
            except requests.RequestException as e:  # сеть/SSL
                last = e
                if attempt < self.retries:
                    time.sleep(min(2 ** attempt, 8))
                    continue
                raise NexuzError(f"{method} {path}: {e}") from e
        raise NexuzError(f"{method} {path}: {last}")

    def j(self, method: str, path: str, **kw) -> Any:
        r = self.request(method, path, **kw)
        if r.status_code >= 400:
            snippet = redact(r.text[:400]).replace("\n", " ")
            raise NexuzError(f"{method} {path} -> HTTP {r.status_code}: {snippet}")
        if not r.content:
            return None
        try:
            return r.json()
        except ValueError:
            return r.text

    # --- server ----------------------------------------------------------
    def info(self) -> dict:
        return self.j("GET", f"/servers/{self.sid}")["attributes"]

    def resources(self) -> dict:
        d = self.j("GET", f"/servers/{self.sid}/resources")
        return d.get("attributes", d)

    def startup(self) -> dict:
        d = self.j("GET", f"/servers/{self.sid}/startup")
        if isinstance(d, dict) and "attributes" in d and "meta" not in d:
            return d["attributes"]
        return d

    def activity(self, page: int = 1) -> list:
        d = self.j("GET", f"/servers/{self.sid}/activity?page={page}")
        return [x.get("attributes", {}) for x in d.get("data", [])]

    # --- files -----------------------------------------------------------
    def list_files(self, directory: str) -> list:
        return [x["attributes"] for x in self.j(
            "GET", f"/servers/{self.sid}/files/list", params={"directory": directory}).get("data", [])]

    def read_file(self, file: str, binary: bool = False):
        r = self.request("GET", f"/servers/{self.sid}/files/contents", params={"file": file})
        if r.status_code >= 400:
            raise NexuzError(f"read {file} -> HTTP {r.status_code}: {redact(r.text[:200])}")
        return r.content if binary else r.text

    def write_file(self, file: str, contents: str) -> None:
        _guard_remote(file)
        self.j("POST", f"/servers/{self.sid}/files/write", json={"file": file, "contents": contents})

    def make_dir(self, root: str, name: str) -> None:
        _guard_remote(root); _guard_remote(root.rstrip("/") + "/" + name)
        self.j("POST", f"/servers/{self.sid}/files/create-folder",
               json={"root": root, "name": name})

    def delete_files(self, root: str, files: Iterable[str]) -> None:
        _guard_remote(root)
        self.j("POST", f"/servers/{self.sid}/files/delete",
               json={"root": root, "files": list(files)})

    def rename_file(self, root: str, from_: str, to: str) -> None:
        _guard_remote(root); _guard_remote(from_); _guard_remote(to)
        self.j("PUT", f"/servers/{self.sid}/files/rename",
               json={"root": root, "files": [{"from": from_, "to": to}]})

    def compress(self, root: str, files: Iterable[str]) -> dict:
        _guard_remote(root)
        for f in files:
            _guard_remote(f if f.startswith('/') else root.rstrip('/') + '/' + f)
        return self.j("POST", f"/servers/{self.sid}/files/compress",
                      json={"root": root, "files": list(files)})

    def decompress(self, root: str, file: str) -> dict:
        _guard_remote(root); _guard_remote(file)
        return self.j("POST", f"/servers/{self.sid}/files/decompress", json={"root": root, "file": file})

    def chmod(self, root: str, files: Iterable[str], mode: str) -> dict:
        # Nexuz ожидает files: [{file, mode}], а не список строк
        _guard_remote(root)
        return self.j("POST", f"/servers/{self.sid}/files/chmod",
                      json={"root": root, "files": [{"file": f, "mode": mode} for f in files]})

    def signed_url(self, file: str) -> str:
        d = self.j("GET", f"/servers/{self.sid}/files/download", params={"file": file})
        return d["attributes"]["url"]

    def download_file(self, file: str, dest: Path, chunk: int = 1 << 20) -> Path:
        url = self.signed_url(file)
        dest.parent.mkdir(parents=True, exist_ok=True)
        with requests.get(url, stream=True, timeout=120) as r:
            r.raise_for_status()
            with open(dest, "wb") as f:
                for part in r.iter_content(chunk):
                    if part:
                        f.write(part)
        return dest

    def upload_file(self, local: Path, remote_dir: str, name: str | None = None) -> dict:
        """Загрузка через signed upload URL Pterodactyl (files/upload)."""
        _guard_remote(remote_dir)
        name = name or local.name
        r = self.request("GET", f"/servers/{self.sid}/files/upload", params={"directory": remote_dir})
        if r.status_code >= 400:
            raise NexuzError(f"upload url -> HTTP {r.status_code}: {redact(r.text[:200])}")
        url = r.json()["attributes"]["url"]
        with open(local, "rb") as fh:
            up = requests.post(url, files={"files": (name, fh, "application/octet-stream")}, timeout=600)
        if up.status_code >= 400:
            raise NexuzError(f"upload {name} -> HTTP {up.status_code}: {up.text[:200]}")
        return {"status": up.status_code, "file": f"{remote_dir.rstrip('/')}/{name}"}

    # --- power -----------------------------------------------------------
    def power(self, action: str, wait: bool = True, timeout: int = 300) -> str:
        if action not in ("start", "stop", "restart", "kill"):
            raise NexuzError(f"неизвестное действие питания: {action}")
        self.j("POST", f"/servers/{self.sid}/power", json={"signal": action})
        if not wait:
            return action
        if action in ("stop", "kill"):
            return self.wait_state({"offline"}, timeout=timeout)
        # На этом egg панель может долго держать state=starting после успешного
        # запуска; реальный признак готовности — строка "Done (" в логе.
        return self.wait_running(timeout=timeout)

    def wait_running(self, timeout: int = 300, interval: float = 2.0,
                     log_path: str = f"{GENERATOR_ROOT}/logs/server.log") -> str:
        """Ждёт реальной готовности: state=running ИЛИ маркер "Done (" в свежем логе."""
        start = time.time()
        baseline = None
        with contextlib.suppress(NexuzError):
            baseline = len(self.read_file(log_path, binary=True))
        deadline = start + timeout
        last = None
        while time.time() < deadline:
            try:
                last = self.state()
                if last == "running":
                    return last
                # если лог обновился/переписан и содержит Done ( — сервер поднялся
                try:
                    body = self.read_file(log_path, binary=True)
                    if baseline is not None and len(body) < baseline:
                        baseline = 0  # лог переписан новым запуском
                    fresh = body[baseline or 0:].decode("utf-8", "replace")
                    if "Done (" in fresh and "Opening server" in fresh:
                        return "running(log)"
                except NexuzError:
                    pass
            except NexuzError:
                pass
            time.sleep(interval)
        raise NexuzError(f"ожидание запуска истекло (последнее состояние: {last})")

    def state(self) -> str:
        return self.resources().get("current_state", "unknown")

    def wait_state(self, states: set, timeout: int = 300, interval: float = 4.0) -> str:
        deadline = time.time() + timeout
        last = None
        while time.time() < deadline:
            try:
                last = self.state()
                if last in states:
                    return last
            except NexuzError:
                pass
            time.sleep(interval)
        raise NexuzError(f"ожидание состояния {sorted(states)} истекло (последнее: {last})")

    def send_command(self, command: str) -> None:
        # Pterodactyl Client API: POST /servers/{id}/command (не /commands)
        r = self.request("POST", f"/servers/{self.sid}/command", json={"command": command})
        if r.status_code >= 400:
            raise NexuzError(f"command -> HTTP {r.status_code}: {redact(r.text[:200])}")

    # --- websocket -------------------------------------------------------
    def websocket_credentials(self) -> dict:
        return self.j("GET", f"/servers/{self.sid}/websocket")["data"]

    @contextlib.contextmanager
    def websocket(self, on_event=None, timeout: float = 10.0, ping: float = 10.0) -> Iterator[dict]:
        if websocket is None:
            raise NexuzError("не установлен websocket-client")
        creds = self.websocket_credentials()
        ws = websocket.create_connection(creds["socket"], timeout=timeout,
                                         header=["Origin: https://mgr.nexuz.ru"],
                                         sslopt={"cert_reqs": 1})
        try:
            ws.send(json.dumps({"event": "auth", "args": [creds["token"]]}))
            handle = {"ws": ws, "closed": False}
            if on_event:
                on_event(handle)
            yield handle
        finally:
            with contextlib.suppress(Exception):
                ws.close()


# ==========================================================================
# Высокоуровневые операции
# ==========================================================================
def _now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def _state_file(name: str) -> Path:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    return STATE_DIR / name


def _guard_remote(path: str) -> str:
    """Запрет любой записи в /pnx.time (и вложенные пути)."""
    norm = "/" + path.strip("/")
    if norm == PROTECTED_ROOT or norm.startswith(PROTECTED_ROOT + "/"):
        raise NexuzError(f"ЗАПРЕЩЕНО изменять {PROTECTED_ROOT}: {path}")
    return norm


def months(directory: str) -> str:
    return directory.replace("/", "")


def monitor_once(c: Client) -> dict:
    r = c.resources()
    info = c.info()
    lim = info.get("limits", {})
    used = r.get("resources", {})

    def pct(x, limx):
        try:
            return round(100.0 * float(x) / float(limx), 2) if limx else None
        except Exception:
            return None

    mem = used.get("memory_bytes", 0)
    disk = used.get("disk_bytes", 0)
    mem_lim = int(lim.get("memory") or 0) * 1024 * 1024
    disk_lim = int(lim.get("disk") or 0) * 1024 * 1024
    out = {
        "ts": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
        "state": r.get("current_state"),
        "cpu_percent": used.get("cpu_absolute"),
        "cpu_limit_percent": lim.get("cpu"),
        "cpu_pct_of_limit": pct(used.get("cpu_absolute") or 0, lim.get("cpu")),
        "memory_mb": round(mem / 1048576, 1),
        "memory_limit_mb": round(mem_lim / 1048576, 1) if mem_lim else 0,
        "memory_pct": pct(mem, mem_lim),
        "disk_mb": round(disk / 1048576, 1),
        "disk_limit_mb": round(disk_lim / 1048576, 1) if disk_lim else 0,
        "disk_pct": pct(disk, disk_lim),
        "uptime": used.get("uptime"),
        "net_rx": used.get("network_rx_bytes"),
        "net_tx": used.get("network_tx_bytes"),
    }
    return out


def monitor_loop(c: Client, interval: float, count: int | None, csv_path: Path | None) -> None:
    i = 0
    while True:
        m = monitor_once(c)
        line = (f"{m['ts']} state={m['state']} cpu={m['cpu_percent']}%/{m['cpu_limit_percent']}% "
                f"ram={m['memory_mb']}/{m['memory_limit_mb']}MB ({m['memory_pct']}%) "
                f"disk={m['disk_mb']}/{m['disk_limit_mb']}MB ({m['disk_pct']}%)")
        print(line, flush=True)
        if csv_path:
            new = not csv_path.exists()
            with open(csv_path, "a", encoding="utf-8") as f:
                if new:
                    f.write("ts,state,cpu_percent,cpu_limit,ram_mb,ram_limit_mb,ram_pct,disk_mb,disk_limit_mb,disk_pct,uptime\n")
                f.write(",".join(str(x) for x in [
                    m["ts"], m["state"], m["cpu_percent"], m["cpu_limit_percent"],
                    m["memory_mb"], m["memory_limit_mb"], m["memory_pct"],
                    m["disk_mb"], m["disk_limit_mb"], m["disk_pct"], m["uptime"]]) + "\n")
        i += 1
        if count is not None and i >= count:
            return
        time.sleep(interval)


# ==========================================================================
# Бэкапы, откат, сборки, runtime-тест
# ==========================================================================
def list_backups(c: Client) -> list:
    d = c.j("GET", f"/servers/{c.sid}/backups")
    return [x.get("attributes", {}) for x in d.get("data", [])]


def server_backups(c: Client, name: str | None, locked: bool = False, ignore: list | None = None) -> str:
    payload: dict[str, Any] = {"name": name or f"nexuz-{_now()}", "locked": locked}
    if ignore:
        payload["ignored_files"] = ignore
    return c.j("POST", f"/servers/{c.sid}/backups", json=payload)


def restore_backup(c: Client, uuid: str, truncate: bool = True) -> Any:
    return c.j("POST", f"/servers/{c.sid}/backups/{uuid}/restore", json={"truncate": truncate})


def local_snapshot(c: Client, remote_dir: str, dest: Path) -> Path:
    """Локальный откат: скачивает содержимое каталога как zip (через compress/decompress)."""
    _guard_remote(remote_dir)
    dest.mkdir(parents=True, exist_ok=True)
    listing = c.list_files(remote_dir)
    names = [f["name"] for f in listing if f.get("is_file")]
    if not names:
        raise NexuzError(f"в {remote_dir} нет файлов для снимка")
    c.compress(remote_dir, names)
    # compress создаёт архив сам; находим появившийся файл
    after = {f["name"] for f in c.list_files(remote_dir)}
    archives = sorted(n for n in after - set(names) if n.endswith((".zip", ".tar.gz", ".tar")))
    if not archives:
        raise NexuzError("compress не создал архив")
    archive = archives[-1]
    remote_zip = f"{remote_dir.rstrip('/')}/{archive}"
    local = dest / archive
    c.download_file(remote_zip, local)
    c.delete_files(remote_dir, [archive])
    return local


def unpack_local(zip_path: Path, dest: Path) -> Path:
    dest.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(dest)
    return dest


def upload_build(c: Client, zip_path: Path, remote_dir: str, unpack: bool = True,
                 strip_root: bool = True) -> dict:
    """Загрузка сборки: zip -> сервер -> распаковка.

    Факт Nexuz: upload игнорирует directory и кладёт файл в корень "/",
    поэтому zip грузим в "/", распаковываем с root="/".
    Если remote_dir != "/", после распаковки переносим содержимое в remote_dir
    (или возвращаем список того, что появилось, если перенос невозможен).
    """
    _guard_remote(remote_dir)
    zip_path = Path(zip_path)
    if not zip_path.is_file():
        raise NexuzError(f"нет файла сборки: {zip_path}")
    before = {f["name"] for f in c.list_files("/")}
    c.upload_file(zip_path, "/", zip_path.name)
    if not unpack:
        return {"uploaded": "/" + zip_path.name, "unpacked": False, "dir": remote_dir}
    # распаковка по факту работает только из корня
    c.decompress("/", zip_path.name)
    after = {f["name"] for f in c.list_files("/")}
    new_items = sorted(after - before)
    out: dict[str, Any] = {
        "uploaded": "/" + zip_path.name,
        "unpacked": True,
        "remote_dir": remote_dir,
        "new_root_items": new_items,
    }
    if remote_dir.rstrip("/") not in ("", "/"):
        # создать каталог и перенести в него новые элементы
        parent = remote_dir.rstrip("/").rsplit("/", 1)[0] or "/"
        leaf = remote_dir.rstrip("/").rsplit("/", 1)[-1]
        with contextlib.suppress(NexuzError):
            c.make_dir(parent, leaf)
        moved, errors = [], []
        for name in new_items:
            if name == zip_path.name:
                continue
            try:
                c.rename_file("/", name, f"{remote_dir.rstrip('/')}/{name}")
                moved.append(name)
            except NexuzError as e:
                errors.append({"name": name, "error": str(e)[:120]})
        out["moved_to_target"] = moved
        out["move_errors"] = errors
    return out


def deploy_build(c: Client, zip_path: Path, remote_dir: str, keep_backup: bool = True) -> dict:
    """Резервная копия -> загрузка -> распаковка -> проверка."""
    result: dict[str, Any] = {"dir": remote_dir}
    if keep_backup:
        try:
            snap = local_snapshot(c, remote_dir, _state_file("snapshots") / f"{_now()}-{Path(remote_dir).name}")
            result["snapshot"] = str(snap)
        except NexuzError as e:
            result["snapshot_error"] = str(e)
    result.update(upload_build(c, zip_path, remote_dir))
    result["listing"] = [f["name"] for f in c.list_files(remote_dir)]
    return result


def wait_log_marker(c: Client, marker: str, timeout: int = 300, since: int = 0,
                    log_path: str = f"{GENERATOR_ROOT}/logs/server.log") -> dict:
    """Ждёт появления маркера в логе сервера (файл читается через API)."""
    deadline = time.time() + timeout
    last_size = since
    while time.time() < deadline:
        try:
            body = c.read_file(log_path, binary=True)
            size = len(body)
            if size != last_size:
                tail = body[last_size:].decode("utf-8", "replace")
                for line in tail.splitlines():
                    if marker in line:
                        return {"found": True, "line": line, "size": size,
                                "ts": _dt.datetime.now(_dt.timezone.utc).isoformat()}
                last_size = size
        except NexuzError:
            pass
        time.sleep(4)
    return {"found": False, "size": last_size}


def runtime_test(c: Client, markers: list[str], timeout: int = 600, stop: bool = True,
                 console: list[str] | None = None) -> dict:
    """Автоматический runtime-тест: старт -> ожидание маркеров -> команды -> стоп."""
    report: dict[str, Any] = {"started_at": _dt.datetime.now(_dt.timezone.utc).isoformat()}
    state = c.state()
    if state != "offline":
        report["skipped"] = f"сервер не остановлен (state={state}); питание не трогаем"
        return report
    report["power"] = c.power("start", wait=True, timeout=180)
    results = []
    for m in markers:
        r = wait_log_marker(c, m, timeout=timeout)
        r["marker"] = m
        results.append(r)
        if not r.get("found"):
            break
    report["markers"] = results
    for cmd in console or []:
        try:
            c.send_command(cmd)
            report.setdefault("commands", []).append({"cmd": cmd, "ok": True})
        except NexuzError as e:
            report.setdefault("commands", []).append({"cmd": cmd, "ok": False, "error": str(e)})
        time.sleep(2)
    if stop:
        report["stop"] = c.power("stop", wait=True, timeout=180)
    report["finished_at"] = _dt.datetime.now(_dt.timezone.utc).isoformat()
    report["ok"] = all(r.get("found") for r in results) and not report.get("commands") is None
    return report


# ==========================================================================
# Runtime-проверка долговременного сохранения (spec 13/42)
# ==========================================================================
def _dir_size(c: Client, directory: str) -> int:
    total = 0
    stack = [directory]
    seen = set()
    while stack:
        d = stack.pop()
        if d in seen:
            continue
        seen.add(d)
        try:
            entries = c.list_files(d)
        except NexuzError:
            continue
        for f in entries:
            p = d.rstrip("/") + "/" + f["name"]
            if f.get("is_file"):
                total += int(f.get("size") or 0)
            else:
                stack.append(p)
    return total


def _wal_files(c: Client) -> list:
    out = []
    try:
        for f in c.list_files(f"{GENERATOR_ROOT}/plugins/PNX-Terra/journal"):
            if f.get("is_file") and f["name"].endswith(".wal"):
                out.append((f["name"], int(f.get("size") or 0), f.get("modified_at")))
    except NexuzError:
        pass
    return out


def persistence_probe(c: Client, world: str, timeout: int = 420) -> dict:
    """Замер размеров LevelDB и WAL до/после ожидания. Только справочные данные.

    Рост db НЕ доказывает сохранение чанков: LevelDB заранее выделяет .log и MANIFEST
    по 1 МиБ, а ядро пишет туда метаданные мира. Доказательство — число записей чанков
    после перезапуска (см. runtime_persist_test).
    """
    db_dir = f"{GENERATOR_ROOT}/worlds/{world}/db"
    rep: dict[str, Any] = {"world": world, "db_bytes_before": _dir_size(c, db_dir),
                           "wal_before": _wal_files(c)}
    time.sleep(timeout)
    rep["db_bytes_after"] = _dir_size(c, db_dir)
    rep["wal_after"] = _wal_files(c)
    rep["db_growth"] = rep["db_bytes_after"] - rep["db_bytes_before"]
    rep["ts"] = _dt.datetime.now(_dt.timezone.utc).isoformat()
    return rep


SERVER_LOG = f"{GENERATOR_ROOT}/logs/server.log"
RTP_CONFIG = f"{GENERATOR_ROOT}/plugins/PNXRTP/config.properties"
MIN_RTPGEN_RADIUS = 100  # PNXRTP отклоняет меньшие значения


def _wait_saved_chunks(c: Client, world: str, since: int, timeout: int = 120) -> int | None:
    """Число чанков, которое PNXRTP прочитал из LevelDB (строка "indexed N ..."), или None."""
    pattern = re.compile(rf"indexed (\d+) saved chunk records in world {re.escape(world)}\s*$")
    deadline = time.time() + timeout
    while time.time() < deadline:
        with contextlib.suppress(NexuzError):
            body = c.read_file(SERVER_LOG, binary=True)
            if len(body) < since:
                since = 0  # лог переписан новым запуском
            for line in body[since:].decode("utf-8", "replace").splitlines():
                m = pattern.search(line)
                if m:
                    return int(m.group(1))
        time.sleep(4)
    return None


def _log_size(c: Client) -> int:
    return len(c.read_file(SERVER_LOG, binary=True))


def _rtpgen_settings(c: Client) -> dict:
    """Текущие глобальные настройки генератора, чтобы вернуть их после теста."""
    props = dict(line.split("=", 1) for line in c.read_file(RTP_CONFIG).splitlines()
                 if "=" in line and not line.startswith("#"))
    world = props.get("generator.world", "default")
    return {"world": "world" if world == "default" else world,
            "radius": props.get("generator.radius", "1000"),
            "speed": props.get("generator.speed", "1")}


def runtime_persist_test(c: Client, world: str = "r16persist", seed: int = 20261227,
                         radius: int = MIN_RTPGEN_RADIUS, speed: int = 1,
                         timeout: int = 1800) -> dict:
    """Создать мир -> генерация -> перезапуск -> посчитать чанки, прочитанные из LevelDB.

    ok=True только если после перезапуска в LevelDB есть записи чанков.
    """
    if radius < MIN_RTPGEN_RADIUS:
        raise NexuzError(f"радиус {radius} < {MIN_RTPGEN_RADIUS}: PNXRTP отклонит команду")
    rep: dict[str, Any] = {"world": world, "seed": seed, "radius": radius, "speed": speed, "ok": False}
    if c.state() == "offline":
        rep["power"] = c.power("start", wait=True, timeout=180)
    previous = _rtpgen_settings(c)
    names = [f["name"] for f in c.list_files(f"{GENERATOR_ROOT}/worlds")]
    rep["created"] = world not in names
    if rep["created"]:
        c.send_command(f"world create {world} {seed} terra")
        time.sleep(6)
    try:
        since = _log_size(c)
        for cmd in (f"rtpgen world {world}", f"rtpgen radius {radius}", f"rtpgen speed {speed}",
                    "rtpgen start"):
            c.send_command(cmd)
            time.sleep(2)
        rep["saved_chunks_before"] = _wait_saved_chunks(c, world, since)
        if rep["saved_chunks_before"] is None:
            rep["error"] = "генератор не запустился в тестовом мире"
            return rep
        rep["probe"] = persistence_probe(c, world, timeout=timeout)
        c.send_command("rtpgen stop")
        time.sleep(2)
        # Индекс в памяти считает и несохранённые чанки, поэтому читаем его только после перезапуска.
        c.power("restart", wait=True, timeout=180)
        c.send_command("rtpgen start")
        rep["saved_chunks_after_restart"] = _wait_saved_chunks(c, world, since=0)
        rep["wal_after_restart"] = _wal_files(c)
        rep["ok"] = (rep["saved_chunks_after_restart"] or 0) > rep["saved_chunks_before"]
        return rep
    finally:
        for cmd in ("rtpgen stop", f"rtpgen world {previous['world']}",
                    f"rtpgen radius {previous['radius']}", f"rtpgen speed {previous['speed']}"):
            c.send_command(cmd)
            time.sleep(1)
        rep["finished_at"] = _dt.datetime.now(_dt.timezone.utc).isoformat()


# ==========================================================================
# CLI
# ==========================================================================
def _out(obj: Any) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=2, default=str))


def _parse_size(text: str) -> int:
    text = text.strip().lower()
    mult = 1
    for suffix, m in (("gb", 1 << 30), ("g", 1 << 30), ("mb", 1 << 20), ("m", 1 << 20),
                      ("kb", 1 << 10), ("k", 1 << 10), ("b", 1)):
        if text.endswith(suffix):
            text = text[: -len(suffix)].strip()
            mult = m
            break
    return int(float(text) * mult)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="nexuz.py", description="Управление сервером Nexuz (Pterodactyl Client API)")
    p.add_argument("--server", default=SERVER_ID, help="Server ID (по умолчанию %(default)s)")
    p.add_argument("--panel", default=PANEL, help="URL панели")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("status", help="статус сервера, лимиты, ресурсы")
    s.add_argument("--monitor", type=float, default=0, help="интервал мониторинга, 0 = однократно")
    s.add_argument("--count", type=int, default=None, help="число итераций мониторинга")
    s.add_argument("--csv", default=None, help="писать метрики в CSV")

    sub.add_parser("info", help="атрибуты сервера и startup-переменные")
    sub.add_parser("activity", help="журнал активности панели")

    f = sub.add_parser("files", help="работа с файлами")
    fsub = f.add_subparsers(dest="fcmd", required=True)
    fl = fsub.add_parser("list"); fl.add_argument("directory")
    fc = fsub.add_parser("cat"); fc.add_argument("file"); fc.add_argument("--binary", action="store_true")
    fw = fsub.add_parser("write"); fw.add_argument("file"); fw.add_argument("--from", dest="src", required=True)
    fu = fsub.add_parser("upload"); fu.add_argument("local"); fu.add_argument("directory"); fu.add_argument("--name")
    fd = fsub.add_parser("download"); fd.add_argument("file"); fd.add_argument("dest", nargs="?", default=".")
    fdel = fsub.add_parser("delete"); fdel.add_argument("root"); fdel.add_argument("files", nargs="+")
    fr = fsub.add_parser("rename"); fr.add_argument("root"); fr.add_argument("from_"); fr.add_argument("to")
    fz = fsub.add_parser("compress"); fz.add_argument("root"); fz.add_argument("files", nargs="+")
    fu2 = fsub.add_parser("decompress"); fu2.add_argument("root"); fu2.add_argument("file")
    fch = fsub.add_parser("chmod"); fch.add_argument("root"); fch.add_argument("mode"); fch.add_argument("files", nargs="+")

    pw = sub.add_parser("power", help="управление питанием (влияет на весь сервер)")
    pw.add_argument("action", choices=["start", "stop", "restart", "kill"])
    pw.add_argument("--yes", action="store_true", help="подтвердить (обязательно для restart/kill)")
    pw.add_argument("--timeout", type=int, default=300)

    cm = sub.add_parser("console", help="команда в консоль сервера")
    cm.add_argument("command")
    cm.add_argument("--wait", type=float, default=0, help="ждать N секунд и показать лог-хвост")

    lg = sub.add_parser("logs", help="хвост лога сервера")
    lg.add_argument("--lines", type=int, default=120)
    lg.add_argument("--path", default=f"{GENERATOR_ROOT}/logs/server.log")
    lg.add_argument("--follow", type=float, default=0, help="следить N секунд")
    lg.add_argument("--grep", default=None)

    mon = sub.add_parser("monitor", help="мониторинг CPU/RAM/диска")
    mon.add_argument("--interval", type=float, default=10)
    mon.add_argument("--count", type=int, default=None)
    mon.add_argument("--csv", default=None)

    b = sub.add_parser("backup", help="бэкапы и откат")
    bsub = b.add_subparsers(dest="bcmd", required=True)
    bsub.add_parser("list")
    bcreate = bsub.add_parser("create"); bcreate.add_argument("--name"); bcreate.add_argument("--locked", action="store_true")
    brestore = bsub.add_parser("restore"); brestore.add_argument("uuid"); brestore.add_argument("--yes", action="store_true")
    bsnap = bsub.add_parser("snapshot"); bsnap.add_argument("directory"); bsnap.add_argument("--dest", default=None)
    broll = bsub.add_parser("rollback"); broll.add_argument("directory"); broll.add_argument("zip")

    dep = sub.add_parser("deploy", help="загрузить и распаковать сборку")
    dep.add_argument("zip"); dep.add_argument("directory"); dep.add_argument("--no-unpack", action="store_true")
    dep.add_argument("--no-backup", action="store_true")

    pp = sub.add_parser("persist", help="runtime-проверка долговременного сохранения (WAL/LevelDB)")
    pp.add_argument("--world", default="r16persist")
    pp.add_argument("--seed", type=int, default=20261227)
    pp.add_argument("--radius", type=int, default=MIN_RTPGEN_RADIUS)
    pp.add_argument("--speed", type=int, default=1)
    pp.add_argument("--timeout", type=int, default=1800, help="сколько секунд идёт генерация")
    pp.add_argument("--probe-only", action="store_true", help="только замер, без создания мира")

    t = sub.add_parser("test", help="автоматическое runtime-тестирование")
    t.add_argument("--marker", action="append", default=None, help="маркер в логе (можно повторять)")
    t.add_argument("--timeout", type=int, default=600)
    t.add_argument("--command", action="append", default=None, help="команда в консоль")
    t.add_argument("--no-stop", action="store_true")

    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    global SERVER_ID, PANEL
    SERVER_ID = args.server
    PANEL = args.panel
    c = Client()
    cmd = args.cmd

    try:
        if cmd == "status":
            if args.monitor and args.monitor > 0:
                monitor_loop(c, args.monitor, args.count, Path(args.csv) if args.csv else None)
            else:
                _out(monitor_once(c))

        elif cmd == "info":
            info = c.info()
            startup = c.startup()
            _out({"server": {k: info.get(k) for k in
                             ("identifier", "name", "node", "limits", "feature_limits", "uuid")},
                  "startup": startup})

        elif cmd == "activity":
            _out(c.activity())

        elif cmd == "files":
            if args.fcmd == "list":
                _out(c.list_files(args.directory))
            elif args.fcmd == "cat":
                data = c.read_file(args.file, binary=args.binary)
                if args.binary:
                    sys.stdout.buffer.write(data)
                else:
                    sys.stdout.write(data)
            elif args.fcmd == "write":
                content = Path(args.src).read_text(encoding="utf-8")
                c.write_file(args.file, content)
                _out({"written": args.file, "bytes": len(content.encode())})
            elif args.fcmd == "upload":
                _out(c.upload_file(Path(args.local), args.directory, args.name))
            elif args.fcmd == "download":
                dest = Path(args.dest)
                if dest.is_dir():
                    dest = dest / args.file.rsplit("/", 1)[-1]
                out = c.download_file(args.file, dest)
                _out({"downloaded": str(out), "bytes": out.stat().st_size})
            elif args.fcmd == "delete":
                c.delete_files(args.root, args.files)
                _out({"deleted": args.files, "root": args.root})
            elif args.fcmd == "rename":
                c.rename_file(args.root, args.from_, args.to)
                _out({"renamed": f"{args.from_} -> {args.to}"})
            elif args.fcmd == "compress":
                _out(c.compress(args.root, args.files))
            elif args.fcmd == "decompress":
                _out(c.decompress(args.root, args.file))
            elif args.fcmd == "chmod":
                _out(c.chmod(args.root, args.files, args.mode))

        elif cmd == "power":
            if args.action in ("restart", "kill") and not args.yes:
                print("УПРАВЛЕНИЕ ПИТАНИЕМ ЗАДЕЙСТВУЕТ ВЕСЬ СЕРВЕР. "
                      "Подтвердите --yes (и --yes --check-instance для тестового экземпляра).", file=sys.stderr)
                return 2
            _out({"action": args.action, "state": c.power(args.action, wait=True, timeout=args.timeout)})

        elif cmd == "console":
            c.send_command(args.command)
            _out({"sent": args.command})
            if args.wait:
                time.sleep(args.wait)
                tail = c.read_file(f"{GENERATOR_ROOT}/logs/server.log", binary=True).decode("utf-8", "replace")
                print("\n".join(tail.splitlines()[-60:]))

        elif cmd == "logs":
            data = c.read_file(args.path, binary=True).decode("utf-8", "replace")
            lines = data.splitlines()
            if args.grep:
                lines = [l for l in lines if args.grep in l]
            print("\n".join(lines[-args.lines:]))
            if args.follow:
                size = len(data.encode())
                deadline = time.time() + args.follow
                while time.time() < deadline:
                    time.sleep(3)
                    try:
                        cur = c.read_file(args.path, binary=True)
                    except NexuzError:
                        continue
                    if len(cur) > size:
                        chunk = cur[size:].decode("utf-8", "replace")
                        print(chunk, end="")
                        size = len(cur)

        elif cmd == "monitor":
            monitor_loop(c, args.interval, args.count, Path(args.csv) if args.csv else None)

        elif cmd == "backup":
            if args.bcmd == "list":
                _out(list_backups(c))
            elif args.bcmd == "create":
                _out(server_backups(c, args.name, args.locked))
            elif args.bcmd == "restore":
                if not args.yes:
                    print("Восстановление перезапишет файлы сервера. Нужен --yes.", file=sys.stderr)
                    return 2
                _out(restore_backup(c, args.uuid))
            elif args.bcmd == "snapshot":
                dest = Path(args.dest) if args.dest else _state_file("snapshots")
                _out({"snapshot": str(local_snapshot(c, args.directory, dest))})
            elif args.bcmd == "rollback":
                zip_path = Path(args.zip)
                if not zip_path.is_file():
                    raise NexuzError(f"нет архива отката: {zip_path}")
                # откат: архив снимка содержит относительные пути -> распаковать в корень
                res = upload_build(c, zip_path, args.directory, unpack=True)
                _out({"rolled_back": args.directory, **res})

        elif cmd == "deploy":
            res = deploy_build(c, Path(args.zip), args.directory, keep_backup=not args.no_backup)
            if args.no_unpack:
                res = upload_build(c, Path(args.zip), args.directory, unpack=False)
            _out(res)

        elif cmd == "persist":
            if args.probe_only:
                rep = {"world": args.world,
                       "db_bytes": _dir_size(c, f"{GENERATOR_ROOT}/worlds/{args.world}/db"),
                       "wal": _wal_files(c),
                       "state": c.state()}
                _out(rep)
                return 0
            else:
                rep = runtime_persist_test(c, args.world, args.seed, args.radius,
                                           args.speed, args.timeout)
            _out(rep)
            return 0 if rep.get("ok") else 1

        elif cmd == "test":
            markers = args.marker or ["Done ("]
            rep = runtime_test(c, markers, timeout=args.timeout, stop=not args.no_stop, console=args.command)
            _out(rep)
            return 0 if rep.get("ok") else 1

        else:
            print("неизвестная команда", file=sys.stderr)
            return 2
        return 0
    except NexuzError as e:
        print(f"ОШИБКА: {redact(str(e))}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
