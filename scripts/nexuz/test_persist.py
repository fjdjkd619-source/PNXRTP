"""Офлайн-проверка логики persist: python3 -m unittest discover -s scripts/nexuz"""
import unittest
from unittest import mock

import nexuz


class FakeServer:
    """saved = сколько чанков LevelDB отдаёт после перезапуска."""

    def __init__(self, saved):
        self.saved, self.commands, self.log, self.restarted = saved, [], b"old log line\n" * 50, False

    def state(self):
        return "starting"

    def list_files(self, directory):
        if directory.endswith("/worlds"):
            return [{"name": "world"}]
        if directory.endswith("/db"):  # метаданные растут даже без чанков
            return [{"name": "1.log", "is_file": True, "size": 1048576 * (1 + len(self.commands))}]
        return []

    def read_file(self, file, binary=False):
        if file == nexuz.RTP_CONFIG:
            return "#c\ngenerator.world=default\ngenerator.radius=1000\ngenerator.speed=1\n"
        return self.log if binary else self.log.decode()

    def send_command(self, command):
        self.commands.append(command)
        if command == "rtpgen start":
            n = self.saved if self.restarted else 0
            self.log += f"INFO - [PNXRTP]: PNXRTP: indexed {n} saved chunk records in world r16persist\n".encode()

    def power(self, action, **kw):
        self.restarted, self.log = True, b"new log\n"


class PersistTest(unittest.TestCase):
    def run_with(self, saved):
        server = FakeServer(saved)
        with mock.patch.object(nexuz.time, "sleep"):
            return server, nexuz.runtime_persist_test(server, timeout=1)

    def test_metadata_growth_without_chunks_fails(self):
        _, rep = self.run_with(0)
        self.assertFalse(rep["ok"])

    def test_chunks_after_restart_pass(self):
        server, rep = self.run_with(5)
        self.assertTrue(rep["ok"])
        self.assertEqual(rep["saved_chunks_after_restart"], 5)
        self.assertEqual(server.commands[-3:], ["rtpgen world world", "rtpgen radius 1000", "rtpgen speed 1"])

    def test_small_radius_is_refused_before_any_command(self):
        server = FakeServer(5)
        with self.assertRaises(nexuz.NexuzError):
            nexuz.runtime_persist_test(server, radius=32)
        self.assertEqual(server.commands, [])


if __name__ == "__main__":
    unittest.main()
