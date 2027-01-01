#!/usr/bin/env python3
"""Replay the two retained native Stage715 archives, never start a server."""
import hashlib, json, pathlib, subprocess, sys, tempfile, zipfile

ARCHIVES = (
    ("a", 18428086056, "bd793cff0e33ceb30fd7ae787c49edda8f04621de4fd57d6fcebb45cad6549de",
     "a400a2ebb0a9b934969c0832be1a162406defbbc7d38e71f4c23587c34ca9bb6", 80, 107, "5,-7"),
    ("b", 18428186625, "124cd06650460c09572351af79a23c5f7066cc963c469838f84ce455ae896c0d",
     "ed59397a64de6a4554cfb97f501b2075bc2a53715e945ca8cbc2bc58cb37c005", 84, 219, "6,-8"),
)
def digest(b):return hashlib.sha256(b).hexdigest()
def main(argv):
    if len(argv)!=3:raise SystemExit("usage: replay_archives.py stage715-a.zip stage715-b.zip")
    out={}
    with tempfile.TemporaryDirectory(prefix="stage715b-") as directory:
        for (arm,aid,archive_sha,proof_sha,targets,sections,be),name in zip(ARCHIVES,argv[1:]):
            archive=pathlib.Path(name)
            with archive.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==archive_sha
            dest=pathlib.Path(directory)/arm;dest.mkdir()
            with zipfile.ZipFile(archive) as z:
                assert len(z.namelist())==len(set(z.namelist()))
                assert all(not n.startswith('/') and '..' not in pathlib.Path(n).parts for n in z.namelist())
                old_raw=z.read('stage715-proof.json');assert digest(old_raw)==proof_sha
                old=json.loads(old_raw);z.extractall(dest)
            result=subprocess.run([sys.executable,str(pathlib.Path(__file__).with_name('analyze.py')),str(dest)],capture_output=True,text=True)
            fixed=(dest/'stage715-proof.json').read_bytes();p=json.loads(fixed);r=p['rawDiagnostic']
            assert result.returncode==1 and p['issues']==['final target raw/biome/entity/ACK differs from uninterrupted control','retained raw section/metadata byte parity red'], result.stderr
            assert p['pair']==old['pair'] and p['witnessReport']==old['witnessReport']
            assert r['independentDecodeAllTargetsPass'] and r['independentPersistedCellParityPass'] and not r['rawByteParityPass']
            assert not r['canonicalAllCellDifferenceTargets'] and not r['independentPersistedCellDifferenceTargets'] and not r['blockEntityEntryDifferenceTargets']
            assert not r['liveBiomeDifferenceTargets'] and not r['liveBlockLightDifferenceTargets'] and not r['liveSkyLightDifferenceTargets']
            assert not p['productionAcceptance'] and not p['controlledNativeRecoveryPass']
            assert set(r['rawSectionByteDifferenceTargets'])==set(old['rawDiagnostic']['rawSectionByteDifferenceTargets'])
            rows=[{'target':k,**{j:v for j,v in s.items() if j!='palette'},'paletteChanges':[{j:v for j,v in d.items() if j not in ('coldPaletteOrdered','controlPaletteOrdered','coldEntryNbtMetadata','controlEntryNbtMetadata')} for d in s['palette']]} for k,t in r['targets'].items() for s in t['sectionDifferences'] if not s['rawEqual']]
            assert len(r['targets'])==targets and len(rows)==sections and r['metadataDifferenceTargets']==[be]
            meta=r['targets'][be]['rawMetadata'];assert meta['blockEntities']['exactCompoundParityByAbsoluteCoordinates']
            out[arm]={'artifactId':aid,'archiveSha256':archive_sha,'originalProofSha256':proof_sha,'replayedProofSha256':digest(fixed),'pair':p['pair'],'witnessReport':p['witnessReport'],'rawByteParityPass':False,'independentDecodeAllTargetsPass':True,'independentPersistedCellParityPass':True,'metadataDiff':{be:meta},'rawSectionRows':rows,'issues':p['issues'],'release':False}
    print(json.dumps(out,indent=2,sort_keys=True))
if __name__=='__main__':main(sys.argv)
