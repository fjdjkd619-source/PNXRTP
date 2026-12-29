import hashlib,json,sys,unittest
from pathlib import Path
from flagship_hollow_star_abyss import abyss,ROOT
from compose_hollow_abyss_cave_guard import templates,GATE,ROCK,BODY
from compose_boreal_pier_guard import design
HERE=Path(__file__).resolve().parent
E=HERE/'evidence/flagship-hollow-star-abyss-guard'
class HollowAbyssCaveGuardTest(unittest.TestCase):
    def test_exact_finite_templates_and_support(self):
        cells={(x,y,z):m for x,y,z,m in abyss().entries()}
        self.assertEqual(len(cells),449699);self.assertFalse(set(cells)&GATE)
        plan=HERE/'evidence/flagship-echo-labyrinth/stepped-plan.tsv'
        ts=templates(plan,E/'natural-pocket-certificates.tsv',cells)
        self.assertEqual(len(ts),7);self.assertEqual(max(len(t[3]) for t in ts),70)
        self.assertIn('rooted_dirt',ROCK);self.assertNotIn('water',BODY)
        bottom={(x,z):y for (x,y,z),m in cells.items() if y==-57 and m!='air'}
        groups=design(bottom);self.assertEqual((len(bottom),len(groups),sum(len(o) for _,_,o in groups)),(4865,88,528))
        self.assertEqual(max(x[3] for _,_,o in groups for x in o),12)
    def test_source_pinned_not_general_bypass(self):
        sys.path.insert(0,str(HERE.parents[1]/'PNX-Terra-stages1-36-unified-candidate/tools'))
        import r16_guarded_flagship_profile as p
        digest=json.loads((E/'manifest.json').read_text())['script_sha256']
        self.assertEqual(p.PINS[ROOT],digest);self.assertIsNone(p.analyze(b'changed source',ROOT))
if __name__=='__main__':unittest.main()
