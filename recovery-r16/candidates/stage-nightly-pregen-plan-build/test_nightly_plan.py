import dataclasses
import fcntl
import hashlib
import json
import os
import pathlib
import tempfile
import unittest
from nightly_plan import Identity, Policy, PlanStore, Refusal

class PlanTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = pathlib.Path(self.temp.name) / "pnx.fix"
        self.server = self.base / "nexuz-bench-nightly-fixture"
        self.world = self.server / "worlds" / "world"
        self.world.mkdir(parents=True)
        self.marker = self.server / "marker"
        self.marker.write_bytes(b"synthetic fixture only\n")
        self.policy = Policy(str(self.base), str(self.server), "marker",
                             hashlib.sha256(self.marker.read_bytes()).hexdigest(), "a"*64)
        self.live = Identity("world", 999, 0, 0, -3, "a"*64)
        self.store = PlanStore(self.policy, self.live)
        self.planfile = self.server / ".nightly-plan" / "plan.json"

    def start(self):
        return self.store.create(radius=192, budget_seconds=100, now=1000)

    def test_roundtrip_stop_resume(self):
        p = self.start()
        self.assertEqual(p, self.store.inspect(now=1001))
        self.assertEqual(p, self.store.revalidate(job_id=p["job_id"], attempt=1, now=1001))
        self.assertNotIn("cursor", p)
        self.assertNotIn("complete", p)
        with self.assertRaises(Refusal):
            self.store.create(radius=192, budget_seconds=100, now=1001)
        with self.assertRaises(Refusal):
            self.store.resume(job_id=p["job_id"], attempt=1, budget_seconds=100, now=1001)
        stopped = self.store.stop_request(job_id=p["job_id"], attempt=1, now=1010)
        self.assertTrue(stopped["stop_requested"])
        self.assertEqual(stopped, self.store.stop_request(job_id=p["job_id"], attempt=1, now=1011))
        with self.assertRaises(Refusal):
            self.store.revalidate(job_id=p["job_id"], attempt=1, now=1011)
        resumed = self.store.resume(job_id=p["job_id"], attempt=1, budget_seconds=50, now=1012)
        self.assertEqual(resumed["attempt"], 2)
        self.assertEqual(resumed["identity"], p["identity"])
        self.assertEqual(resumed["radius"], p["radius"])
        self.assertEqual(resumed["deadline"], 1062)
        self.assertFalse(resumed["stop_requested"])
        with self.assertRaises(Refusal):
            self.store.stop_request(job_id=p["job_id"], attempt=1, now=1013)
        with self.assertRaises(Refusal):
            self.store.revalidate(job_id=p["job_id"], attempt=1, now=1013)
        self.assertEqual(self.store.revalidate(job_id=p["job_id"], attempt=2, now=1013), resumed)

    def test_deadline_and_clock(self):
        p = self.start()
        with self.assertRaises(Refusal):
            self.store.revalidate(job_id=p["job_id"], attempt=1, now=1100)
        with self.assertRaises(Refusal):
            self.store.inspect(now=999)
        self.assertEqual(self.store.resume(job_id=p["job_id"], attempt=1,
                                         budget_seconds=20, now=1100)["attempt"], 2)

    def test_wrong_native_identity(self):
        self.start()
        for change in (dict(seed=1000), dict(center_z=-2), dict(dimension=1),
                       dict(effective_engine_policy_sha256="b"*64), dict(name="other")):
            with self.subTest(change=change):
                wrong = PlanStore(self.policy, dataclasses.replace(self.live, **change))
                with self.assertRaises((Refusal, OSError)):
                    wrong.inspect(now=1001)

    def test_wrong_marker(self):
        self.start()
        self.marker.write_bytes(b"modified")
        with self.assertRaises(Refusal):
            self.store.inspect(now=1001)

    def test_replaced_world_object(self):
        self.start()
        self.world.rename(self.world.with_name("old"))
        self.world.mkdir()
        with self.assertRaises(Refusal):
            self.store.inspect(now=1001)

    def test_symlink_world(self):
        self.start()
        self.world.rename(self.world.with_name("old"))
        self.world.symlink_to(self.world.with_name("old"), target_is_directory=True)
        with self.assertRaises((Refusal, OSError)):
            self.store.inspect(now=1001)

    def test_protected_path(self):
        protected = self.base.parent / "pnx.time"
        protected.mkdir()
        p = dataclasses.replace(self.policy, server=str(protected))
        with self.assertRaises(Refusal):
            PlanStore(p, self.live).create(radius=192, budget_seconds=100, now=1000)
        self.assertEqual(list(protected.iterdir()), [])

    def test_plan_corrupt_and_wrong_schema(self):
        p = self.start()
        for data in (b"{", b'{"a":1,"a":2}', b"x"*16385,
                     json.dumps(dict(p, cursor=17)).encode(),
                     json.dumps(dict(p, radius=True)).encode(),
                     json.dumps(dict(p, deadline=1000)).encode(),
                     json.dumps(dict(p, identity=dict(p["identity"],seed=999.0))).encode()):
            with self.subTest(length=len(data)):
                self.planfile.write_bytes(data)
                with self.assertRaises(Refusal):
                    self.store.inspect(now=1001)
                self.assertEqual(self.planfile.read_bytes(), data)

    def test_plan_symlink(self):
        self.start()
        backup = self.planfile.with_name("backup")
        self.planfile.rename(backup)
        original = backup.read_bytes()
        self.planfile.symlink_to(backup)
        with self.assertRaises((Refusal, OSError)):
            self.store.inspect(now=1001)
        self.assertEqual(backup.read_bytes(), original)

    def test_lock(self):
        self.start()
        lockpath = self.planfile.with_name("lock")
        with lockpath.open("rb+") as f:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with self.assertRaisesRegex(Refusal, "busy"):
                self.store.inspect(now=1001)

    def test_bad_arguments_no_plan(self):
        for radius, budget in ((10000, 100), (31, 100), (True, 100),
                               (192, None), (192, 0), (192, 43201)):
            with self.assertRaises(Refusal):
                self.store.create(radius=radius, budget_seconds=budget, now=1000)
        self.assertFalse(self.planfile.exists())

    def test_permissions_fail_closed(self):
        self.start()
        self.planfile.chmod(0o644)
        with self.assertRaises(Refusal):
            self.store.inspect(now=1001)

    def test_status_missing_does_not_create(self):
        with self.assertRaises((Refusal, OSError)):
            self.store.inspect(now=1000)
        self.assertFalse(self.planfile.parent.exists())

if __name__ == "__main__":
    unittest.main(verbosity=2)
