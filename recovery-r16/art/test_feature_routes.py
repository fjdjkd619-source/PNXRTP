import unittest
import tempfile
from pathlib import Path
import yaml
from feature_routes import ADDON_VERSIONS, insert_route, pin_addons

class FeatureRoutesTest(unittest.TestCase):
    def test_exact_yaml_delta_and_crlf(self):
        for sep,indent in [('\n','  '),('\r\n','    ')]:
            text=sep.join(['id: REGION','type: BIOME','features:','  structures:',indent+'- FANTASY_OLD','attributes:','  density: 5',''])
            got=insert_route(text,'REGION','FANTASY_OLD','FANTASY_NEW')
            self.assertEqual(got,text.replace(indent+'- FANTASY_OLD',indent+'- FANTASY_OLD'+sep+indent+'- FANTASY_NEW'))
            self.assertEqual(yaml.safe_load(got)['attributes'],{'density':5})
    def test_addon_pin_preserves_other_configuration_and_refuses_drift(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); pack=root/'pack.yml'; data='id: PACK\naddons:\n'+''.join(f'  {k}: "1.+"\n' for k in ADDON_VERSIONS)+'generator: NOISE_3D\n'
            pack.write_text(data);pin_addons(root)
            parsed=yaml.safe_load(pack.read_text());self.assertEqual(parsed['addons'],ADDON_VERSIONS);self.assertEqual(parsed['generator'],'NOISE_3D')
            with self.assertRaises(ValueError):pin_addons(root)
            pack.write_text(data.replace('1.+','2.+',1))
            before=pack.read_bytes()
            with self.assertRaises(ValueError):pin_addons(root)
            self.assertEqual(pack.read_bytes(),before)

    def test_rejects_duplicate_wrong_biome_and_bad_anchor(self):
        text='id: REGION\ntype: BIOME\nfeatures:\n  structures:\n  - FANTASY_OLD\n'
        for args in [('WRONG','FANTASY_OLD','FANTASY_NEW'),('REGION','WRONG','FANTASY_NEW'),('REGION','FANTASY_OLD','FANTASY_OLD')]:
            with self.assertRaises((ValueError,KeyError)):insert_route(text,*args)

if __name__=='__main__':unittest.main()
