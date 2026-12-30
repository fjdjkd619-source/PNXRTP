import importlib.util
from pathlib import Path
import tempfile
import unittest
import zipfile
import yaml

spec = importlib.util.spec_from_file_location('prepare_bound_fixture_addons',Path(__file__).with_name('prepare-bound-fixture-addons.py'))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

class PrepareBoundFixtureAddonsTest(unittest.TestCase):
    def fixture(self, wd, *, malformed=None, extra=None, duplicate=False):
        manifest = {'addons': [f'Terra-module-{i}.jar' for i in range(35)], 'addons/bootstrap': ['Terra-loader-a.jar','Terra-loader-b.jar']}
        if malformed: manifest['addons/bootstrap'][1] = malformed
        jar = wd/'test.jar'
        with zipfile.ZipFile(jar,'w') as z:
            z.writestr('resources.yml', yaml.safe_dump(manifest))
            for k, names in manifest.items():
                for name in names: z.writestr(f'{k}/{name}',b'addon')
            z.writestr('terra_default_config.yml',b'true')
            if extra: z.writestr(extra,b'unexpected')
            if duplicate: z.writestr('addons/bootstrap/Terra-loader-a.jar',b'duplicate')
        return jar

    def test_exact_bootstrap_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            wd=Path(d); root=wd/'root'; root.mkdir(); jar=self.fixture(wd)
            m.prepare(jar,root)
            self.assertEqual(len(list((root/'addons').glob('*.jar'))),35)
            self.assertEqual(len(list((root/'addons/bootstrap').glob('*.jar'))),2)
            self.assertEqual((root/'config.yml').read_bytes(),b'true')
            with self.assertRaises(ValueError): m.prepare(jar,root)
    def test_traversal_extra_duplicate_no_mutation(self):
        for options in ({'malformed':'../Terra-escape.jar'},{'extra':'addons/bootstrap/other.jar'},{'duplicate':True}):
            with self.subTest(options=options), tempfile.TemporaryDirectory() as d:
                wd=Path(d); root=wd/'root'; root.mkdir(); jar=self.fixture(wd,**options)
                with self.assertRaises(ValueError): m.prepare(jar,root)
                self.assertEqual(list(root.iterdir()),[])

if __name__ == '__main__': unittest.main()
