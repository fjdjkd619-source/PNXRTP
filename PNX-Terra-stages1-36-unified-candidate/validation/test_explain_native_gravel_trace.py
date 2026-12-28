import importlib.util
from pathlib import Path
import unittest
spec=importlib.util.spec_from_file_location('trace',Path(__file__).with_name('explain-native-gravel-trace.py'))
trace=importlib.util.module_from_spec(spec);spec.loader.exec_module(trace)
LOG='NATIVE_GRAVEL_SOURCE id=1 world=world x=17 y=18 z=15\nNATIVE_GRAVEL_LANDING id=1 world=world x=17 y=14 z=15 replaced=minecraft:water\n'
DIFF='PHYSICAL_MISMATCH x=17 y=18 z=15 layer=0 expected=minecraft:gravel actual=minecraft:air\nPHYSICAL_MISMATCH x=17 y=14 z=15 layer=0 expected=minecraft:water actual=minecraft:gravel\n'
class Trace(unittest.TestCase):
    def test_exact(self):
        self.assertEqual(trace.explain(LOG,DIFF,'world'),[('1',(17,18,15),(17,14,15),'minecraft:water')])
    def test_rejects_missing_or_different_trace(self):
        for log,diff in ((LOG.splitlines()[0],DIFF),(LOG.replace('id=1 world=world x=17 y=14','id=2 world=world x=17 y=14'),DIFF),(LOG+LOG,DIFF),(LOG,DIFF.replace('actual=minecraft:air','actual=minecraft:stone')),(LOG,DIFF.replace('layer=0','layer=1',1)),(LOG,DIFF+'PHYSICAL_MISMATCH x=18 y=14 z=15 layer=0 expected=minecraft:stone actual=minecraft:air\n'),(LOG.replace('world=world','world=nether'),DIFF),(LOG,DIFF+DIFF)):
            with self.subTest(log=log,diff=diff), self.assertRaises(ValueError):trace.explain(log,diff,'world')
if __name__=='__main__':unittest.main()
