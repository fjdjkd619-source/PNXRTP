#!/usr/bin/env python3
"""Run exact restored bench inventory, including the native-only bed, on actual JARs.

Java's mapping-table omission is not silently discarded. All inventory states
and the eight paired-bed candidate states are exercised by the native adapter.
This separate gate does not change the pinned-phone inventory validator.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

TREE = "d70b6d4215a2f84853dd272beeb94317d36b9f8ded775bb491b882614cb4d2d0"
ART_TREE = "335d9d1072765bc6bac2a05af3ea94d8de2e0b5853002831d8ebebca6fca9c57"
ART_ROUTED_TREE = "1c321b925ce9796fc46eb5bcfc1bb224752f5b6ada6a0d54b8522c351dc7ad63"
STUDY10_ART_TREE = "8b48b53a28df4ca069df7c4320924ab3b8976353b093f524f2f1de4ab7072141"
STUDY11_ART_TREE = "74ba49f70f5f558d1bb9e7235f7b9157989e8db1b69f443f71d36b73d89f45a8"
STUDY09_ART_TREE = "df5560380883c7c551d23bcbf6c4714d198585f619c6e44cd4c4b7333e8a8860"
CLEARANCE_ART_TREE = "89532ff46c596ec56da6dcbc4b5ca8e0c597b9026e54b23494c17246249cd2b1"
PROVIDER_RECOVERY_ART_TREE = "d3ab7b2901b8b768e118d6307e48ecda07f21add8b912e4a25cc2cb68043824f"
STUDY08_ART_TREE = "d4607f34ccc5cfb75152c027779505e995041294d6f68ea29911fd175acdd9d0"
STUDY07_ART_TREE = "b7dfccdd5990d4008576878a46c09aacbdf2c03410e6076ee52908dc2fbda07f"
STUDY06_ART_TREE = "3e6d70e2f8034db5385a1be30dfe430301750e220b0523f4c7e6a4c4a634b08b"
STUDY05_ART_TREE = "a3bd07ca880323b2d6b2325801d5e14833bedaacbf9ee78887865d0ef9bcbdef"
STUDY04_ART_TREE = "c0137703b8f87ffe0780d5573cc5c364471ac697633e19dbd7dda659687c296c"
STUDY03_ART_TREE = "0938753d0232ffe77f6ffcf92600a8b9adc01613f7dfd656118df2ccdc54ba6e"
STUDY03_STATE_SHA256 = "0f3a8fcf41ebc476dd86f42bdc547541044fc8ac0a75fe441fddd616e5a9c0d9"
ART_STATE_SHA256 = "509c1959d2fde75ee9520f55df1b1ea01a7529e3e0c62647e2eb9f3385dd2eb0"
EXPECTED_MISSING = {"minecraft:bed": ["structures/fantasy/fantasy_bandit_den.tesf"]}


def states_for_inventory(data):
    tree = data["summary"]["config_pack_tree_sha256"]
    if tree not in (TREE, ART_TREE, ART_ROUTED_TREE, STUDY03_ART_TREE, STUDY04_ART_TREE, STUDY05_ART_TREE, STUDY06_ART_TREE, STUDY07_ART_TREE, STUDY08_ART_TREE, PROVIDER_RECOVERY_ART_TREE, CLEARANCE_ART_TREE, STUDY09_ART_TREE, STUDY10_ART_TREE, STUDY11_ART_TREE):
        raise ValueError("Wrong exact restored bench/art pack inventory")
    expected_count = 647 if tree == TREE else 650 if tree in (STUDY03_ART_TREE, STUDY04_ART_TREE, STUDY05_ART_TREE, STUDY06_ART_TREE, STUDY07_ART_TREE, STUDY08_ART_TREE, PROVIDER_RECOVERY_ART_TREE, CLEARANCE_ART_TREE, STUDY09_ART_TREE, STUDY10_ART_TREE, STUDY11_ART_TREE) else 651
    audit = data["block_mapping_audit"]
    if audit["missing_block_identifiers"] != EXPECTED_MISSING or audit["dynamic_block_unknown_identifiers"]:
        raise ValueError("Unexpected mapping-table omissions; re-audit before native checks")
    states = set().union(*(audit[k] for k in ("exact_or_normalized_matches", "property_order_only_matches",
                                             "property_subset_compatible_states", "unmatched_property_variants",
                                             "missing_block_identifiers")))
    for schematic in data["schematics"]:
        states.update(schematic["palette_states"])
    if len(states) != expected_count or "minecraft:bed" not in states:
        raise ValueError("Unexpected exact restored bench state count or missing native bed")
    if tree in (ART_TREE, ART_ROUTED_TREE) and hashlib.sha256(("\n".join(sorted(states)) + "\n").encode()).hexdigest() != ART_STATE_SHA256:
        raise ValueError("Exact art inventory state identities have changed")
    if tree in (STUDY03_ART_TREE, STUDY04_ART_TREE, STUDY05_ART_TREE, STUDY06_ART_TREE, STUDY07_ART_TREE, STUDY08_ART_TREE, PROVIDER_RECOVERY_ART_TREE, CLEARANCE_ART_TREE, STUDY09_ART_TREE, STUDY10_ART_TREE, STUDY11_ART_TREE) and hashlib.sha256(("\n".join(sorted(states)) + "\n").encode()).hexdigest() != STUDY03_STATE_SHA256:
        raise ValueError("Exact Study03 inventory state identities have changed")
    for direction in range(4):
        for head in ("false", "true"):
            states.add(f"minecraft:bed[direction={direction},head_piece_bit={head},occupied_bit=false]{{color:14b}}")
    if len(states) != expected_count + 8:
        raise ValueError("Expected eight additional candidate bed states")
    return sorted(states)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("inventory", "core", "adapter"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    data = json.loads(args.inventory.read_text(encoding="utf-8"))
    states = states_for_inventory(data)
    reverse = ["--verify-reverse"] if data["summary"]["config_pack_tree_sha256"] in (ART_ROUTED_TREE, STUDY03_ART_TREE, STUDY04_ART_TREE, STUDY05_ART_TREE, STUDY06_ART_TREE, STUDY07_ART_TREE, STUDY08_ART_TREE, PROVIDER_RECOVERY_ART_TREE, CLEARANCE_ART_TREE, STUDY09_ART_TREE, STUDY10_ART_TREE, STUDY11_ART_TREE) else []
    cp = os.pathsep.join(str(j.resolve(strict=True)) for j in (args.core, args.adapter))
    here = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory(prefix="bench-r16-native-registry-") as temporary:
        root = Path(temporary)
        (root / "states.txt").write_text("\n".join(states) + "\n", encoding="utf-8")
        subprocess.run(["javac", "-proc:none", "-cp", cp, "-d", temporary,
                        str(here / "VerifyPackBlockStates.java"), str(here / "VerifyBenchR16States.java")], check=True)
        subprocess.run(["java", "-Xmx1g", "-cp", temporary + os.pathsep + cp,
                        "VerifyBenchR16States", str(root / "states.txt"), *reverse], check=True)


if __name__ == "__main__":
    main()
