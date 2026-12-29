import json
from pathlib import Path
import tempfile
import unittest
from native_loot_bridge import transform_exact, read_authoring, marker_snbt, terra_string

def companion():
    return {"schema":"pnxterra.author-side-loot-table","schemaVersion":1,"structure":{"id":"fantasy_test"},"tables":[{
      "id":"test:treasury","version":1,"chest":{"pos":[1,2,-3],"name":"Treasury"},
      "entries":[{"id":"rare_sword","item":"minecraft:diamond_sword","slot":4,"chance":2000,"count":[1,1]}],
      "nativeMarker":{"Table":"test:treasury:v1","Entries":[{"Id":"rare_sword","Slot":4,"Chance":2000,"Min":1,"Max":1,
       "Item":{"Name":"minecraft:diamond_sword","Damage":"0s","tag":{"display":{"Name":"Keeper's blade"},"ench":[{"id":"9s","lvl":"3s"}]}}}]}
    }]}

def chest(rotations=(0,90,180,270), name="Treasury"):
    return "\n".join(f'if(rotationDegrees()=={a}){{block(1,2,-3,"minecraft:chest[facing=north,type=single,waterlogged=false]{{CustomName:\'{name}\',Items:[{{Slot:4b,Name:\'minecraft:bread\',Count:1b}}]}}",true);}}' for a in rotations)+"\n"

class BridgeTest(unittest.TestCase):
    def run_patch(self,text,doc=None):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);before=root/'old';after=root/'new';before.mkdir();after.mkdir()
            src=before/'fantasy_test.tesf';dst=after/src.name;table=root/'table.json'
            src.write_text(text);table.write_text(json.dumps(doc or companion()))
            transform_exact(table,src,dst)
            self.assertEqual(src.read_text(),text)
            return dst.read_text()
    def test_exact_rotation_and_escaped_name(self):
        changed=self.run_patch(chest())
        self.assertEqual(changed.count("PNXTerraLoot:"),4)
        self.assertEqual(changed.count(r"Keeper\\'s blade"),4)
        self.assertNotIn("Items:[",changed)
        self.assertIn("Chance:2000",changed)
        self.assertIn("lvl:3s",changed)
    def test_incomplete_or_duplicate_rotation(self):
        for rotations in ((0,90,180),(0,90,180,180)):
            with self.assertRaises(ValueError):self.run_patch(chest(rotations))
    def test_wrong_name(self):
        with self.assertRaises(ValueError):self.run_patch(chest(name="Other"))
    def test_extra_fixed_chest(self):
        with self.assertRaises(ValueError):self.run_patch(chest()+chest().replace("1,2,-3","2,2,-3"))
    def test_bad_item_keys(self):
        doc=companion();doc["tables"][0]["nativeMarker"]["Entries"][0]["Item"]["Count"]=1
        with self.assertRaises(ValueError):self.run_patch(chest(),doc)
    def test_mismatch_marker_chance(self):
        doc=companion();doc["tables"][0]["nativeMarker"]["Entries"][0]["Chance"]=10000
        with self.assertRaises(ValueError):self.run_patch(chest(),doc)

if __name__=="__main__":unittest.main()
