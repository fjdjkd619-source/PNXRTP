from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import verified_catalog_proof as gate
from audit_spawn_village_bounds import HASHES
from r16_bench_natural_profiles import ISLAND


class StaticGateTest(unittest.TestCase):
    def test_existing_proof_and_reject_fallback(self):
        self.assertTrue(gate.verified_static_entry("legacy", "fantasy_village", "generated static interval proof"))
        self.assertFalse(gate.verified_static_entry(gate.BENCH_PACK, "fantasy_village", "generated static interval proof RUNTIME_BOUNDED_FALLBACK"))
        self.assertFalse(gate.verified_static_entry(gate.BENCH_PACK, "fantasy_village", None))

    def test_exact_pack_scoped_and_pinned_proofs(self):
        scoped = gate.BENCH_PACK + "; closed scoped pure-block interval proof incl both conditional outcomes"
        self.assertTrue(gate.verified_static_entry(gate.BENCH_PACK, "fantasy_abandoned_mine", scoped))
        self.assertFalse(gate.verified_static_entry("archive-sha256:" + "0" * 64, "fantasy_abandoned_mine", scoped))
        village = "22666, 22666, 0, fantasy_village.tesf sha256=" + HASHES["fantasy_village"] + "; exact literal-cuboid audit + hash-pinned wrapper"
        self.assertTrue(gate.verified_static_entry(gate.BENCH_PACK, "fantasy_village", village))
        self.assertFalse(gate.verified_static_entry(gate.BENCH_PACK, "fantasy_village", village.replace("22666", "1")))
        natural = "1489427, 1489427, 0, " + gate.BENCH_PACK + f"; Terra 016961c19; exact bench script sha256={ISLAND};"
        self.assertTrue(gate.verified_static_entry(gate.BENCH_PACK, "fantasy_floating_island", natural))
        self.assertFalse(gate.verified_static_entry(gate.BENCH_PACK, "fantasy_dragon_roost", natural))
        self.assertFalse(gate.verified_static_entry(gate.BENCH_PACK, "fantasy_floating_island", natural.replace(ISLAND, "0" * 64)))

    def test_art_pack_requires_exact_authored_hash_and_count(self):
        for sid,(sha,n) in gate.ART_SCRIPTS.items():
            good=f'{n}, {n}, 0, {gate.ART_PACK}; exact literal authored voxel proof sha256={sha};'
            self.assertTrue(gate.verified_static_entry(gate.ART_PACK,sid,good))
            self.assertFalse(gate.verified_static_entry(gate.ART_PACK,sid,"generated static interval proof"))
            self.assertFalse(gate.verified_static_entry(gate.BENCH_PACK,sid,good))
            self.assertFalse(gate.verified_static_entry(gate.ART_PACK,sid,good.replace(sha,'0'*64)))

    def test_routed_tree_requires_its_own_exact_proofs(self):
        scoped=gate.ROUTED_ART_PACK + "; closed scoped pure-block interval proof incl both conditional outcomes"
        self.assertTrue(gate.verified_static_entry(gate.ROUTED_ART_PACK,"fantasy_abandoned_mine",scoped))
        self.assertFalse(gate.verified_static_entry(gate.ART_PACK,"fantasy_abandoned_mine",scoped))
        for sid,(sha,n) in gate.ART_SCRIPTS.items():
            good=f'{n}, {n}, 0, {gate.ROUTED_ART_PACK}; exact literal authored voxel proof sha256={sha};'
            self.assertTrue(gate.verified_static_entry(gate.ROUTED_ART_PACK,sid,good))
            self.assertFalse(gate.verified_static_entry(gate.ROUTED_ART_PACK,sid,good.replace(gate.ROUTED_ART_PACK,gate.ART_PACK)))
            self.assertFalse(gate.verified_static_entry(gate.ROUTED_ART_PACK,sid,good.replace(sha,'0'*64)))
            self.assertFalse(gate.verified_static_entry(gate.ROUTED_ART_PACK,sid,good.replace(f'{n}, {n}, 0,','1, 1, 0,')))

    def test_study03_only_accepts_new_exact_tree_and_counts(self):
        for sid,(sha,n) in {**gate.ART_SCRIPTS, **gate.STUDY03_SCRIPTS}.items():
            good=f'{n}, {n}, 0, {gate.STUDY03_ART_PACK}; exact literal authored voxel proof sha256={sha};'
            self.assertTrue(gate.verified_static_entry(gate.STUDY03_ART_PACK,sid,good))
            self.assertFalse(gate.verified_static_entry(gate.STUDY03_ART_PACK,sid,good.replace(sha,'0'*64)))
            self.assertFalse(gate.verified_static_entry(gate.STUDY03_ART_PACK,sid,good.replace(f'{n}, {n}, 0,','1, 1, 0,')))
            self.assertFalse(gate.verified_static_entry(gate.ROUTED_ART_PACK,sid,good))

    def test_study04_pin_includes_all_twenty_proofs(self):
        for sid,(sha,n) in {**gate.ART_SCRIPTS, **gate.STUDY03_SCRIPTS, **gate.STUDY04_SCRIPTS}.items():
            good=f'{n}, {n}, 0, {gate.STUDY04_ART_PACK}; exact literal authored voxel proof sha256={sha};'
            self.assertTrue(gate.verified_static_entry(gate.STUDY04_ART_PACK,sid,good))
            self.assertFalse(gate.verified_static_entry(gate.STUDY04_ART_PACK,sid,good.replace(sha,'0'*64)))
            self.assertFalse(gate.verified_static_entry(gate.STUDY04_ART_PACK,sid,good.replace(f'{n}, {n}, 0,','1, 1, 0,')))
            self.assertFalse(gate.verified_static_entry(gate.STUDY03_ART_PACK,sid,good))


    def test_study05_pin_includes_all_twenty_five_proofs(self):
        for sid,(sha,n) in {**gate.ART_SCRIPTS, **gate.STUDY03_SCRIPTS, **gate.STUDY04_SCRIPTS, **gate.STUDY05_SCRIPTS}.items():
            good=f'{n}, {n}, 0, {gate.STUDY05_ART_PACK}; exact literal authored voxel proof sha256={sha};'
            self.assertTrue(gate.verified_static_entry(gate.STUDY05_ART_PACK,sid,good))
            self.assertFalse(gate.verified_static_entry(gate.STUDY05_ART_PACK,sid,good.replace(sha,'0'*64)))
            self.assertFalse(gate.verified_static_entry(gate.STUDY05_ART_PACK,sid,good.replace(f'{n}, {n}, 0,','1, 1, 0,')))
            self.assertFalse(gate.verified_static_entry(gate.STUDY04_ART_PACK,sid,good))


    def test_study06_pin_includes_all_thirty_proofs(self):
        for sid,(sha,n) in {**gate.ART_SCRIPTS, **gate.STUDY03_SCRIPTS, **gate.STUDY04_SCRIPTS, **gate.STUDY05_SCRIPTS, **gate.STUDY06_SCRIPTS}.items():
            good=f'{n}, {n}, 0, {gate.STUDY06_ART_PACK}; exact literal authored voxel proof sha256={sha};'
            self.assertTrue(gate.verified_static_entry(gate.STUDY06_ART_PACK,sid,good))
            self.assertFalse(gate.verified_static_entry(gate.STUDY06_ART_PACK,sid,good.replace(sha,'0'*64)))
            self.assertFalse(gate.verified_static_entry(gate.STUDY06_ART_PACK,sid,good.replace(f'{n}, {n}, 0,','1, 1, 0,')))
            self.assertFalse(gate.verified_static_entry(gate.STUDY05_ART_PACK,sid,good))


    def test_study07_pin_includes_all_thirty_one_proofs(self):
        for sid,(sha,n) in {**gate.ART_SCRIPTS, **gate.STUDY03_SCRIPTS, **gate.STUDY04_SCRIPTS, **gate.STUDY05_SCRIPTS, **gate.STUDY06_SCRIPTS, **gate.STUDY07_SCRIPTS}.items():
            good=f'{n}, {n}, 0, {gate.STUDY07_ART_PACK}; exact literal authored voxel proof sha256={sha};'
            self.assertTrue(gate.verified_static_entry(gate.STUDY07_ART_PACK,sid,good))
            self.assertFalse(gate.verified_static_entry(gate.STUDY07_ART_PACK,sid,good.replace(sha,'0'*64)))
            self.assertFalse(gate.verified_static_entry(gate.STUDY07_ART_PACK,sid,good.replace(f'{n}, {n}, 0,','1, 1, 0,')))
            self.assertFalse(gate.verified_static_entry(gate.STUDY06_ART_PACK,sid,good))


    def test_study08_pin_includes_all_thirty_six_proofs(self):
        for sid,(sha,n) in {**gate.ART_SCRIPTS, **gate.STUDY03_SCRIPTS, **gate.STUDY04_SCRIPTS, **gate.STUDY05_SCRIPTS, **gate.STUDY06_SCRIPTS, **gate.STUDY07_SCRIPTS, **gate.STUDY08_SCRIPTS}.items():
            good=f'{n}, {n}, 0, {gate.STUDY08_ART_PACK}; exact literal authored voxel proof sha256={sha};'
            self.assertTrue(gate.verified_static_entry(gate.STUDY08_ART_PACK,sid,good))
            self.assertFalse(gate.verified_static_entry(gate.STUDY08_ART_PACK,sid,good.replace(sha,'0'*64)))
            self.assertFalse(gate.verified_static_entry(gate.STUDY08_ART_PACK,sid,good.replace(f'{n}, {n}, 0,','1, 1, 0,')))
            self.assertFalse(gate.verified_static_entry(gate.STUDY07_ART_PACK,sid,good))

    def test_provider_recovery_requires_its_own_exact_provenance(self):
        authors={**gate.ART_SCRIPTS, **gate.STUDY03_SCRIPTS, **gate.STUDY04_SCRIPTS, **gate.STUDY05_SCRIPTS, **gate.STUDY06_SCRIPTS, **gate.STUDY07_SCRIPTS, **gate.STUDY08_SCRIPTS}
        for sid,(sha,n) in authors.items():
            row=f'{n}, {n}, 0, {gate.PROVIDER_RECOVERY_ART_PACK}; exact literal authored voxel proof sha256={sha};'
            self.assertTrue(gate.verified_static_entry(gate.PROVIDER_RECOVERY_ART_PACK,sid,row))
            self.assertFalse(gate.verified_static_entry(gate.STUDY08_ART_PACK,sid,row))
            self.assertFalse(gate.verified_static_entry(gate.PROVIDER_RECOVERY_ART_PACK,sid,row.replace(sha,'0'*64)))
            self.assertFalse(gate.verified_static_entry(gate.PROVIDER_RECOVERY_ART_PACK,sid,row.replace(f'{n}, {n}, 0,','1, 1, 0,')))

    def test_clearance_pin_never_accepts_previous_four_scripts(self):
        for sid,(sha,n) in gate.CLEARANCE_SCRIPTS.items():
            row=f'{n}, {n}, 0, {gate.CLEARANCE_ART_PACK}; exact literal authored voxel proof sha256={sha};'
            self.assertTrue(gate.verified_static_entry(gate.CLEARANCE_ART_PACK,sid,row))
            old_sha,old_n=gate.STUDY08_SCRIPTS[sid]
            self.assertFalse(gate.verified_static_entry(gate.CLEARANCE_ART_PACK,sid,row.replace(sha,old_sha).replace(f'{n}, {n}, 0,',f'{old_n}, {old_n}, 0,')))
            self.assertFalse(gate.verified_static_entry(gate.PROVIDER_RECOVERY_ART_PACK,sid,row))

    def test_study10_requires_exact_new_crystal_and_trade_profiles(self):
        for sid,(sha,n) in gate.STUDY10_SCRIPTS.items():
            row=f'{n}, {n}, 0, {gate.STUDY10_ART_PACK}; exact literal authored voxel proof sha256={sha};'
            self.assertTrue(gate.verified_static_entry(gate.STUDY10_ART_PACK,sid,row))
            self.assertFalse(gate.verified_static_entry(gate.STUDY09_ART_PACK,sid,row))
            self.assertFalse(gate.verified_static_entry(gate.STUDY10_ART_PACK,sid,row.replace(sha,'0'*64)))
            self.assertFalse(gate.verified_static_entry(gate.STUDY10_ART_PACK,sid,row.replace(f'{n}, {n}, 0,','1, 1, 0,')))

    def test_study09_village_never_inherits_old_reach_profile(self):
        for sid,(sha,n) in gate.STUDY09_SCRIPTS.items():
            row=f'{n}, {n}, 0, {gate.STUDY09_ART_PACK}; exact literal authored voxel proof sha256={sha};'
            self.assertTrue(gate.verified_static_entry(gate.STUDY09_ART_PACK,sid,row))
            self.assertFalse(gate.verified_static_entry(gate.CLEARANCE_ART_PACK,sid,row))
            self.assertFalse(gate.verified_static_entry(gate.STUDY09_ART_PACK,sid,row.replace(sha,'0'*64)))
        self.assertFalse(gate.verified_static_entry(gate.STUDY09_ART_PACK,'fantasy_village','22666, 22666, 0, exact literal-cuboid audit + hash-pinned wrapper'))


if __name__ == "__main__":
    unittest.main()
